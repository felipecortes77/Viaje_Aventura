import sqlite3
from datetime import date, datetime
from decimal import Decimal

import pymysql

from domain.destination import Destination
from domain.package import Package
from domain.package_destination import PackageDestination
from persistance.connection import open_connection, prefix_sql
from persistance.package_destination_dao import PackageDestinationDAO


class PackageError(Exception):
    pass


class PackageValidationError(PackageError, ValueError):
    pass


class PackageNotFoundError(PackageError, LookupError):
    pass


class PackagePersistenceError(PackageError, RuntimeError):
    pass


def _read_date(value):
    if isinstance(value, date):
        return value
    return date.fromisoformat(value)


def _package_from_row(row):
    return Package(
        name=row[1],
        start_date=_read_date(row[2]),
        end_date=_read_date(row[3]),
        total_spots=row[4],
        available_spots=row[5],
        tax_pct=Decimal(str(row[6])),
        additional_fees=Decimal(str(row[7] or 0)),
        total_cost=Decimal(str(row[8])),
        package_id=row[0],
        package_type=row[9],
    )


def _load_destinations(connection, package_id):
    placeholder = prefix_sql()
    cursor = connection.cursor()
    cursor.execute(
        f"""
        SELECT d.destination_id, d.name, d.country, d.description, d.base_price, d.status
        FROM destination d
        JOIN package_destination pd ON pd.destination_id = d.destination_id
        WHERE pd.package_id = {placeholder}
        ORDER BY pd.visit_start_date, d.destination_id
        """,
        (package_id,),
    )
    destinations = []
    for row in cursor.fetchall():
        destination = Destination(
            destination_id=row[0],
            name=row[1],
            country=row[2],
            description=row[3],
            base_price=float(row[4]),
            status=row[5],
        )
        destinations.append(destination)
    return destinations


def _load_package(connection, row):
    package = _package_from_row(row)
    for destination in _load_destinations(connection, package.package_id):
        package.add_destination(destination)
    return package


def create_package(package, destination_ids):
    if not isinstance(package, Package):
        raise PackageValidationError("El registro debe ser un paquete válido.")
    if package.package_id is not None:
        raise PackageValidationError("El ID debe estar vacío al crear un paquete.")
    if package.start_date < date.today():
        raise PackageValidationError(
            "La fecha de inicio del paquete no puede estar en el pasado."
        )
    if not isinstance(destination_ids, (list, tuple)) or not destination_ids:
        raise PackageValidationError("El paquete debe incluir al menos un destino.")
    for destination_id in destination_ids:
        if (
            isinstance(destination_id, bool)
            or not isinstance(destination_id, int)
            or destination_id <= 0
        ):
            raise PackageValidationError("Cada ID de destino debe ser un entero positivo.")
    for index in range(len(destination_ids)):
        for other_index in range(index + 1, len(destination_ids)):
            if destination_ids[index] == destination_ids[other_index]:
                raise PackageValidationError(
                    "No se puede repetir un destino en el paquete."
                )

    connection = None
    try:
        connection = open_connection()
        cursor = connection.cursor()
        placeholder = prefix_sql()
        destinations = []

        for destination_id in destination_ids:
            cursor.execute(
                f"""
                SELECT destination_id, name, country, description, base_price, status
                FROM destination
                WHERE destination_id = {placeholder}
                """,
                (destination_id,),
            )
            row = cursor.fetchone()
            if row is None:
                raise PackageValidationError(
                    f"No existe el destino con ID {destination_id}."
                )
            if row[5].lower() != "active":
                raise PackageValidationError(
                    f"El destino {row[1]} no está activo."
                )
            destination = Destination(
                destination_id=row[0],
                name=row[1],
                country=row[2],
                description=row[3],
                base_price=float(row[4]),
                status=row[5],
            )
            destinations.append(destination)
            package.add_destination(destination)

        package.calculate_total()
        cursor.execute(
            f"""
            INSERT INTO package
                (name, start_date, end_date, total_spots, available_spots,
                 tax_pct, additional_fees, total_cost, package_type)
            VALUES
                ({placeholder}, {placeholder}, {placeholder}, {placeholder},
                 {placeholder}, {placeholder}, {placeholder}, {placeholder},
                 {placeholder})
            """,
            (
                package.name,
                package.start_date.isoformat(),
                package.end_date.isoformat(),
                package.total_spots,
                package.available_spots,
                float(package.tax_pct),
                float(package.additional_fees),
                float(package.total_cost),
                package.package_type,
            ),
        )
        package_id = cursor.lastrowid
        relation_dao = PackageDestinationDAO()
        for destination in destinations:
            relation_dao.create(
                connection,
                PackageDestination(
                    package_id=package_id,
                    destination_id=destination.destination_id,
                    place=destination.name,
                    visit_start_date=package.start_date,
                    visit_end_date=package.end_date,
                    status="pending",
                ),
            )

        connection.commit()
        package.package_id = package_id
        return package
    except PackageError:
        if connection is not None:
            connection.rollback()
        raise
    except (sqlite3.Error, pymysql.MySQLError) as error:
        if connection is not None:
            connection.rollback()
        raise PackagePersistenceError(
            "Ocurrió un error al guardar el paquete."
        ) from error
    finally:
        if connection is not None:
            connection.close()


def get_package_by_id(package_id):
    if (
    isinstance(package_id, bool)
    or not isinstance(package_id, int)
    or package_id <= 0
    ):
        raise PackageValidationError("El ID del paquete debe ser un entero positivo.")

    placeholder = prefix_sql()
    connection = None
    try:
        connection = open_connection()
        cursor = connection.cursor()
        cursor.execute(
            f"""
            SELECT package_id, name, start_date, end_date, total_spots,
                available_spots, tax_pct, additional_fees, total_cost,
                package_type
            FROM package
            WHERE package_id = {placeholder}
            """,
            (package_id,),
        )
        row = cursor.fetchone()
        if row is None:
            raise PackageNotFoundError(
                f"No se encontró el paquete con ID {package_id}."
            )
        return _load_package(connection, row)
    except PackageError:
        raise
    except (sqlite3.Error, pymysql.MySQLError) as error:
        raise PackagePersistenceError(
            "Ocurrió un error al consultar el paquete."
        ) from error
    finally:
        if connection is not None:
            connection.close()


def get_all_packages():
    connection = None
    try:
        connection = open_connection()
        cursor = connection.cursor()
        cursor.execute(
            """
            SELECT package_id, name, start_date, end_date, total_spots,
                   available_spots, tax_pct, additional_fees, total_cost,
                   package_type
            FROM package
            ORDER BY package_id
            """
        )
        packages = []
        for row in cursor.fetchall():
            packages.append(_load_package(connection, row))
        return packages
    except (sqlite3.Error, pymysql.MySQLError) as error:
        raise PackagePersistenceError(
            "Ocurrió un error al listar los paquetes."
        ) from error
    finally:
        if connection is not None:
            connection.close()


def get_package_availability(package_id, selected_date):
    if not isinstance(selected_date, date) or isinstance(selected_date, datetime):
        raise PackageValidationError("La fecha consultada no es válida.")
    if selected_date < date.today():
        raise PackageValidationError("La fecha consultada no puede estar en el pasado.")
    package = get_package_by_id(package_id)
    if not package.start_date <= selected_date <= package.end_date:
        raise PackageValidationError(
            "La fecha consultada debe estar entre el inicio y término del paquete."
        )
    return package.available_spots