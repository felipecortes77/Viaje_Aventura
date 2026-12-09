import sqlite3
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

import pymysql

from domain.destination import Destination
from persistance.connection import open_connection, prefix_sql


class DestinationError(Exception):
    """Base exception for destination operations."""


class DestinationValidationError(DestinationError, ValueError):
    """Raised when destination data is invalid."""


class DestinationNotFoundError(DestinationError, LookupError):
    """Raised when a destination does not exist."""


class DestinationPersistenceError(DestinationError, RuntimeError):
    """Raised when a database operation fails."""


class DestinationInUseError(DestinationPersistenceError):
    """Raised when another record uses the destination."""


def _execute_query(query, values=(), result_type="rowcount"):
    connection = None

    try:
        connection = open_connection()
        cursor = connection.cursor()
        cursor.execute(query, values)

        if result_type == "one":
            result = cursor.fetchone()
        elif result_type == "all":
            result = cursor.fetchall()
        elif result_type == "last_id":
            result = cursor.lastrowid
        else:
            result = cursor.rowcount

        connection.commit()
        return result
    except (sqlite3.IntegrityError, pymysql.err.IntegrityError) as error:
        if connection is not None:
            connection.rollback()

        is_foreign_key_error = "foreign key" in str(error).lower()
        if isinstance(error, pymysql.err.IntegrityError):
            is_foreign_key_error = error.args[0] == 1451

        if is_foreign_key_error:
            raise DestinationInUseError(
                "No se puede eliminar el destino porque está asociado a otros registros."
            ) from error
        raise DestinationPersistenceError(
            "No se pudieron guardar los cambios del destino."
        ) from error
    except (sqlite3.Error, pymysql.MySQLError) as error:
        if connection is not None:
            connection.rollback()
        raise DestinationPersistenceError(
            "Ocurrió un error al acceder a los destinos."
        ) from error
    finally:
        if connection is not None:
            connection.close()


def _validate_id(destination_id):
    if isinstance(destination_id, bool) or not isinstance(destination_id, int):
        raise DestinationValidationError("El ID del destino debe ser un número entero.")
    if destination_id <= 0:
        raise DestinationValidationError("El ID del destino debe ser mayor que cero.")


def _validate_destination(destination, check_id=False):
    if not isinstance(destination, Destination):
        raise DestinationValidationError(
            "El registro debe ser una instancia de Destination."
        )

    if check_id:
        _validate_id(destination.destination_id)
    elif destination.destination_id is not None:
        raise DestinationValidationError(
            "El ID debe estar vacío al crear un destino."
        )

    fields = (
        ("nombre", destination.name, 100),
        ("país", destination.country, 50),
        ("estado", destination.status, 10),
    )
    for field_name, value, max_length in fields:
        if not isinstance(value, str):
            raise DestinationValidationError(
                f"El {field_name} del destino debe ser texto."
            )
        if not value.strip():
            raise DestinationValidationError(
                f"El {field_name} del destino es obligatorio."
            )
        if len(value) > max_length:
            raise DestinationValidationError(
                f"El {field_name} del destino no puede superar {max_length} caracteres."
            )

    if destination.description is not None and not isinstance(
        destination.description, str
    ):
        raise DestinationValidationError(
            "La descripción debe ser texto o estar vacía."
        )
    if destination.status.strip().lower() not in ("active", "inactive"):
        raise DestinationValidationError(
            "El estado del destino debe ser activo o inactivo."
        )

    price = destination.base_price
    if isinstance(price, bool) or not isinstance(price, (int, float, Decimal)):
        raise DestinationValidationError("El precio base debe ser un número válido.")

    try:
        price = Decimal(str(price))
        if not price.is_finite() or price < 0:
            raise DestinationValidationError(
                "El precio base debe ser un número finito no negativo."
            )
        if price > Decimal("99999999.99"):
            raise DestinationValidationError(
                "El precio base no puede superar 99999999.99."
            )
        if price != price.quantize(Decimal("0.01")):
            raise DestinationValidationError(
                "El precio base admite como máximo dos decimales."
            )
    except InvalidOperation as error:
        raise DestinationValidationError(
            "El precio base debe ser un número válido."
        ) from error


def _destination_from_row(row):
    return Destination(
        destination_id=row[0],
        name=row[1],
        country=row[2],
        description=row[3],
        base_price=float(row[4]),
        status=row[5],
    )


def create_destination(destination):
    _validate_destination(destination)
    placeholder = prefix_sql()
    query = f"""
        INSERT INTO destination (name, country, description, base_price, status)
        VALUES ({placeholder}, {placeholder}, {placeholder}, {placeholder}, {placeholder})
    """
    values = (
        destination.name,
        destination.country,
        destination.description,
        float(destination.base_price),
        destination.status.strip().lower(),
    )
    destination.destination_id = _execute_query(query, values, "last_id")
    return destination


def get_destination_by_id(destination_id):
    _validate_id(destination_id)
    placeholder = prefix_sql()
    query = f"""
        SELECT destination_id, name, country, description, base_price, status
        FROM destination
        WHERE destination_id = {placeholder}
    """
    row = _execute_query(query, (destination_id,), "one")

    if row is None:
        raise DestinationNotFoundError(
            f"No se encontró el destino con ID {destination_id}."
        )
    return _destination_from_row(row)


def get_all_destinations(country=None, status=None):
    conditions = []
    values = []
    placeholder = prefix_sql()

    if country is not None and not isinstance(country, str):
        raise DestinationValidationError("El filtro de país debe ser texto.")
    if country and country.strip():
        conditions.append(f"LOWER(country) = LOWER({placeholder})")
        values.append(country.strip())
    if status is not None and not isinstance(status, str):
        raise DestinationValidationError("El filtro de estado debe ser texto.")
    if status and status.strip():
        normalized_status = status.strip().lower()
        if normalized_status == "activo":
            normalized_status = "active"
        elif normalized_status == "inactivo":
            normalized_status = "inactive"
        if normalized_status not in ("active", "inactive"):
            raise DestinationValidationError(
                "El filtro de estado debe ser activo o inactivo."
            )
        conditions.append(f"LOWER(status) = LOWER({placeholder})")
        values.append(normalized_status)

    query = """
        SELECT destination_id, name, country, description, base_price, status
        FROM destination
    """
    if conditions:
        query += " WHERE " + " AND ".join(conditions)
    query += " ORDER BY destination_id"
    rows = _execute_query(query, tuple(values), "all")
    destinations = []
    for row in rows:
        destinations.append(_destination_from_row(row))
    return destinations


def update_destination(destination):
    _validate_destination(destination, check_id=True)
    placeholder = prefix_sql()
    query = f"""
        UPDATE destination
        SET name = {placeholder},
            country = {placeholder},
            description = {placeholder},
            base_price = {placeholder},
            status = {placeholder}
        WHERE destination_id = {placeholder}
    """
    values = (
        destination.name,
        destination.country,
        destination.description,
        float(destination.base_price),
        destination.status.strip().lower(),
        destination.destination_id,
    )
    changed_rows = _execute_query(query, values)

    if changed_rows == 0:
        get_destination_by_id(destination.destination_id)

    return destination


def delete_destination(destination_id):
    _validate_id(destination_id)
    placeholder = prefix_sql()
    connection = None

    try:
        connection = open_connection()
        cursor = connection.cursor()
        cursor.execute(
            f"""
            SELECT d.destination_id
            FROM destination d
            WHERE d.destination_id = {placeholder}
            """,
            (destination_id,),
        )
        if cursor.fetchone() is None:
            raise DestinationNotFoundError(
                f"No se encontró el destino con ID {destination_id}."
            )

        cursor.execute(
            f"""
            SELECT b.booking_id
            FROM booking b
            JOIN package p ON p.package_id = b.package_id
            JOIN package_destination pd ON pd.package_id = p.package_id
            WHERE pd.destination_id = {placeholder}
              AND LOWER(b.status) NOT IN ('cancelled', 'canceled')
              AND p.end_date >= CURRENT_DATE
            LIMIT 1
            """,
            (destination_id,),
        )
        if cursor.fetchone() is not None:
            raise DestinationInUseError(
                "No se puede eliminar el destino porque tiene reservas vigentes."
            )

        cursor.execute(
            f"""
            SELECT p.package_id, p.tax_pct, p.additional_fees
            FROM package p
            JOIN package_destination pd ON pd.package_id = p.package_id
            WHERE pd.destination_id = {placeholder}
            """,
            (destination_id,),
        )
        affected_packages = cursor.fetchall()
        cursor.execute(
            f"DELETE FROM package_destination WHERE destination_id = {placeholder}",
            (destination_id,),
        )

        for package_id, tax_pct, additional_fees in affected_packages:
            cursor.execute(
                f"""
                SELECT SUM(d.base_price)
                FROM destination d
                JOIN package_destination pd ON pd.destination_id = d.destination_id
                WHERE pd.package_id = {placeholder}
                """,
                (package_id,),
            )
            destination_total = cursor.fetchone()[0]
            if destination_total is None:
                cursor.execute(
                    f"""
                    UPDATE package SET available_spots = 0, total_cost = 0
                    WHERE package_id = {placeholder}
                    """,
                    (package_id,),
                )
            else:
                subtotal = Decimal(str(destination_total)) + Decimal(
                    str(additional_fees or 0)
                )
                total = (
                    subtotal
                    * (Decimal("1") + Decimal(str(tax_pct)) / Decimal("100"))
                ).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
                cursor.execute(
                    f"UPDATE package SET total_cost = {placeholder} WHERE package_id = {placeholder}",
                    (float(total), package_id),
                )

        cursor.execute(
            f"DELETE FROM destination WHERE destination_id = {placeholder}",
            (destination_id,),
        )
        connection.commit()
    except DestinationError:
        if connection is not None:
            connection.rollback()
        raise
    except (sqlite3.Error, pymysql.MySQLError) as error:
        if connection is not None:
            connection.rollback()
        raise DestinationPersistenceError(
            "Ocurrió un error al eliminar el destino."
        ) from error
    finally:
        if connection is not None:
            connection.close()
