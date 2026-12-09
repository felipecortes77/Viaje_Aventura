import sqlite3
import secrets
from datetime import date, datetime
from decimal import Decimal

import pymysql

from domain.booking import Booking
from persistance.connection import open_connection, prefix_sql


class BookingError(Exception):
    pass


class BookingValidationError(BookingError, ValueError):
    pass


class BookingPersistenceError(BookingError, RuntimeError):
    pass


def create_booking(user_id, package_id, spot_quantity, passengers):
    for value, label in (
        (user_id, "El ID del cliente"),
        (package_id, "El ID del paquete"),
        (spot_quantity, "La cantidad de cupos"),
    ):
        if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
            raise BookingValidationError(f"{label} debe ser un entero positivo.")

    if not isinstance(passengers, (list, tuple)):
        raise BookingValidationError("Los pasajeros deben entregarse como una lista.")
    if len(passengers) != spot_quantity:
        raise BookingValidationError(
            "La cantidad de pasajeros debe coincidir con la cantidad de cupos."
        )

    passenger_names = []
    for passenger in passengers:
        if not isinstance(passenger, str) or not passenger.strip():
            raise BookingValidationError("El nombre de cada pasajero es obligatorio.")
        if len(passenger.strip()) > 100:
            raise BookingValidationError(
                "El nombre de cada pasajero no puede superar 100 caracteres."
            )
        passenger_names.append(passenger.strip())

    connection = None
    try:
        connection = open_connection()
        cursor = connection.cursor()
        placeholder = prefix_sql()
        cursor.execute(
            f"""
            SELECT available_spots, total_cost, end_date
            FROM package
            WHERE package_id = {placeholder}
            """,
            (package_id,),
        )
        package_row = cursor.fetchone()
        if package_row is None:
            raise BookingValidationError("No se encontró el paquete seleccionado.")

        available_spots = package_row[0]
        package_cost = Decimal(str(package_row[1]))
        total_cost = package_cost * spot_quantity
        if total_cost > Decimal("99999999.99"):
            raise BookingValidationError(
                "El costo de la reserva supera el máximo permitido."
            )
        end_date = package_row[2]
        if isinstance(end_date, str):
            end_date = date.fromisoformat(end_date)
        if end_date < date.today():
            raise BookingValidationError("El paquete ya no está disponible.")
        if available_spots < spot_quantity:
            raise BookingValidationError("No hay suficientes cupos disponibles.")

        cursor.execute(
            f"""
            UPDATE package
            SET available_spots = available_spots - {placeholder}
            WHERE package_id = {placeholder} AND available_spots >= {placeholder}
            """,
            (spot_quantity, package_id, spot_quantity),
        )
        if cursor.rowcount != 1:
            raise BookingValidationError("No hay suficientes cupos disponibles.")

        booking = Booking(
            user_id=user_id,
            package_id=package_id,
            booking_code=secrets.token_hex(8).upper(),
            spot_quantity=spot_quantity,
            total_cost=total_cost,
            booking_date=datetime.now(),
            status="confirmed",
        )
        cursor.execute(
            f"""
            INSERT INTO booking
                (user_id, package_id, booking_code, spot_quantity, total_cost,
                 booking_date, status)
            VALUES
                ({placeholder}, {placeholder}, {placeholder}, {placeholder},
                 {placeholder}, {placeholder}, {placeholder})
            """,
            (
                booking.user_id,
                booking.package_id,
                booking.booking_code,
                booking.spot_quantity,
                float(booking.total_cost),
                booking.booking_date.strftime("%Y-%m-%d %H:%M:%S"),
                booking.status,
            ),
        )
        booking.booking_id = cursor.lastrowid

        for passenger_name in passenger_names:
            cursor.execute(
                f"""
                INSERT INTO booking_passenger (booking_id, name)
                VALUES ({placeholder}, {placeholder})
                """,
                (booking.booking_id, passenger_name),
            )

        connection.commit()
        return booking
    except BookingError:
        if connection is not None:
            connection.rollback()
        raise
    except (TypeError, ValueError) as error:
        if connection is not None:
            connection.rollback()
        raise BookingValidationError(str(error)) from error
    except (sqlite3.Error, pymysql.MySQLError) as error:
        if connection is not None:
            connection.rollback()
        raise BookingPersistenceError(
            "No se pudo confirmar la reserva."
        ) from error
    finally:
        if connection is not None:
            connection.close()


def get_user_booking_history(user_id):
    if isinstance(user_id, bool) or not isinstance(user_id, int) or user_id <= 0:
        raise BookingValidationError("El ID del cliente debe ser un entero positivo.")

    connection = None
    try:
        connection = open_connection()
        cursor = connection.cursor()
        placeholder = prefix_sql()
        cursor.execute(
            f"""
            SELECT b.booking_code, p.name, p.start_date, p.end_date,
                   b.booking_date, b.status, b.booking_id, p.package_id,
                   p.package_type
            FROM booking b
            JOIN package p ON p.package_id = b.package_id
            WHERE b.user_id = {placeholder}
            ORDER BY b.booking_date DESC
            """,
            (user_id,),
        )
        return cursor.fetchall()
    except (sqlite3.Error, pymysql.MySQLError) as error:
        raise BookingPersistenceError(
            "No se pudo consultar el historial de reservas."
        ) from error
    finally:
        if connection is not None:
            connection.close()


def get_booking_passengers(booking_id):
    if (
        isinstance(booking_id, bool)
        or not isinstance(booking_id, int)
        or booking_id <= 0
    ):
        raise BookingValidationError("El ID de la reserva debe ser un entero positivo.")

    connection = None
    try:
        connection = open_connection()
        cursor = connection.cursor()
        placeholder = prefix_sql()
        cursor.execute(
            f"""
            SELECT name
            FROM booking_passenger
            WHERE booking_id = {placeholder}
            ORDER BY passenger_id
            """,
            (booking_id,),
        )
        names = []
        for row in cursor.fetchall():
            names.append(row[0])
        return names
    except (sqlite3.Error, pymysql.MySQLError) as error:
        raise BookingPersistenceError(
            "No se pudieron consultar los pasajeros de la reserva."
        ) from error
    finally:
        if connection is not None:
            connection.close()


def get_booking_records(package_id=None, period_start=None, period_end=None, status=None):
    if package_id is not None and (
        isinstance(package_id, bool)
        or not isinstance(package_id, int)
        or package_id <= 0
    ):
        raise BookingValidationError("El ID del paquete debe ser un entero positivo.")

    for selected_date, label in (
        (period_start, "La fecha inicial"),
        (period_end, "La fecha final"),
    ):
        if selected_date is not None and (
            not isinstance(selected_date, date) or isinstance(selected_date, datetime)
        ):
            raise BookingValidationError(f"{label} del período no es válida.")

    if (
        period_start is not None
        and period_end is not None
        and period_start > period_end
    ):
        raise BookingValidationError(
            "La fecha inicial no puede ser posterior a la fecha final."
        )

    if status is not None:
        if not isinstance(status, str) or status.strip().lower() not in (
            "confirmed",
            "cancelled",
        ):
            raise BookingValidationError("El estado de la reserva no es válido.")
        status = status.strip().lower()

    connection = None
    try:
        connection = open_connection()
        cursor = connection.cursor()
        placeholder = prefix_sql()
        conditions = []
        values = []

        if package_id is not None:
            conditions.append(f"p.package_id = {placeholder}")
            values.append(package_id)
        if period_start is not None:
            conditions.append(f"p.end_date >= {placeholder}")
            values.append(period_start.isoformat())
        if period_end is not None:
            conditions.append(f"p.start_date <= {placeholder}")
            values.append(period_end.isoformat())
        if status is not None:
            conditions.append(f"LOWER(b.status) = {placeholder}")
            values.append(status)

        query = """
            SELECT b.booking_id, b.booking_code, p.package_id, p.name,
                   p.start_date, p.end_date, b.booking_date, b.status,
                   b.spot_quantity, b.total_cost, u.name, bp.name,
                   p.package_type
            FROM booking b
            JOIN package p ON p.package_id = b.package_id
            JOIN user u ON u.user_id = b.user_id
            LEFT JOIN booking_passenger bp ON bp.booking_id = b.booking_id
        """
        if conditions:
            query += " WHERE " + " AND ".join(conditions)
        query += " ORDER BY b.booking_date DESC, b.booking_id, bp.passenger_id"
        cursor.execute(query, tuple(values))

        records = []
        for row in cursor.fetchall():
            if records and records[-1]["booking_id"] == row[0]:
                if row[11] is not None:
                    records[-1]["passengers"].append(row[11])
                continue

            passengers = []
            if row[11] is not None:
                passengers.append(row[11])
            records.append(
                {
                    "booking_id": row[0],
                    "booking_code": row[1],
                    "package_id": row[2],
                    "package_name": row[3],
                    "start_date": row[4],
                    "end_date": row[5],
                    "booking_date": row[6],
                    "status": row[7],
                    "spot_quantity": row[8],
                    "total_cost": row[9],
                    "customer_name": row[10],
                    "passengers": passengers,
                    "package_type": row[12],
                }
            )
        return records
    except (sqlite3.Error, pymysql.MySQLError) as error:
        raise BookingPersistenceError(
            "No se pudieron consultar las reservas."
        ) from error
    finally:
        if connection is not None:
            connection.close()