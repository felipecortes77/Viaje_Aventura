import sqlite3
from datetime import date, datetime

import pymysql

from domain.package_destination import PackageDestination
from persistance.connection import open_connection, prefix_sql


class PackageDestinationError(Exception):
    pass


class PackageDestinationValidationError(PackageDestinationError, ValueError):
    pass


class PackageDestinationNotFoundError(PackageDestinationError, LookupError):
    pass


class PackageDestinationPersistenceError(PackageDestinationError, RuntimeError):
    pass


class PackageDestinationDAO:
    def create(self, connection, package_destination: PackageDestination):
        placeholder = prefix_sql()
        connection.cursor().execute(
            f"""
            INSERT INTO package_destination
                (package_id, destination_id, place, visit_start_date, visit_end_date, status)
            VALUES
                ({placeholder}, {placeholder}, {placeholder}, {placeholder}, {placeholder}, {placeholder})
            """,
            (
                package_destination.package_id,
                package_destination.destination_id,
                package_destination.place,
                package_destination.visit_start_date.isoformat(),
                package_destination.visit_end_date.isoformat(),
                package_destination.status,
            ),
        )

    def get_by_package_id(self, package_id: int) -> list[PackageDestination]:
        if (
            isinstance(package_id, bool)
            or not isinstance(package_id, int)
            or package_id <= 0
        ):
            raise PackageDestinationValidationError(
                "El ID del paquete debe ser un entero positivo."
            )
        placeholder = prefix_sql()
        connection = None
        try:
            connection = open_connection()
            cursor = connection.cursor()
            cursor.execute(
                f"""
                SELECT package_id, destination_id, place, visit_start_date, visit_end_date, status
                FROM package_destination
                WHERE package_id = {placeholder}
                ORDER BY visit_start_date, destination_id
                """,
                (package_id,),
            )
            rows = cursor.fetchall()
            package_destinations = []
            for row in rows:
                start_date = row[3]
                if not isinstance(start_date, date):
                    start_date = date.fromisoformat(start_date)

                end_date = row[4]
                if not isinstance(end_date, date):
                    end_date = date.fromisoformat(end_date)

                package_destination = PackageDestination(
                    row[0], row[1], row[2], start_date, end_date, row[5]
                )
                package_destinations.append(package_destination)
            return package_destinations
        except (sqlite3.Error, pymysql.MySQLError) as error:
            raise PackageDestinationPersistenceError(
                "No se pudieron consultar las etapas del paquete."
            ) from error
        finally:
            if connection is not None:
                connection.close()

    def update_status(
        self,
        package_id: int,
        destination_id: int,
        new_status: str,
        admin_user_id: int,
    ):
        valid_statuses = ("pending", "in_progress", "completed")
        for value, label in (
            (package_id, "El ID del paquete"),
            (destination_id, "El ID del destino"),
            (admin_user_id, "El ID del administrador"),
        ):
            if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
                raise PackageDestinationValidationError(
                    f"{label} debe ser un entero positivo."
                )
        if not isinstance(new_status, str) or new_status not in valid_statuses:
            raise PackageDestinationValidationError("El estado de la etapa no es válido.")

        connection = None
        try:
            connection = open_connection()
            cursor = connection.cursor()
            placeholder = prefix_sql()

            cursor.execute(
                f"""
                SELECT r.name
                FROM user u
                JOIN role r ON r.role_id = u.role_id
                WHERE u.user_id = {placeholder}
                """,
                (admin_user_id,),
            )
            role = cursor.fetchone()
            if role is None or role[0].lower() != "admin":
                raise PackageDestinationValidationError(
                    "Solo un administrador puede actualizar etapas."
                )

            cursor.execute(
                f"""
                SELECT status
                FROM package_destination
                WHERE package_id = {placeholder} AND destination_id = {placeholder}
                """,
                (package_id, destination_id),
            )
            stage = cursor.fetchone()
            if stage is None:
                raise PackageDestinationNotFoundError(
                    "No se encontró la etapa seleccionada."
                )

            cursor.execute(
                f"""
                INSERT INTO package_destination_history
                    (package_id, destination_id, previous_status, new_status,
                     changed_at, admin_user_id)
                VALUES
                    ({placeholder}, {placeholder}, {placeholder}, {placeholder},
                     {placeholder}, {placeholder})
                """,
                (
                    package_id,
                    destination_id,
                    stage[0],
                    new_status,
                    datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    admin_user_id,
                ),
            )
            cursor.execute(
                f"""
                UPDATE package_destination
                SET status = {placeholder}
                WHERE package_id = {placeholder} AND destination_id = {placeholder}
                """,
                (new_status, package_id, destination_id),
            )
            connection.commit()
        except PackageDestinationError:
            if connection is not None:
                connection.rollback()
            raise
        except (sqlite3.Error, pymysql.MySQLError) as error:
            if connection is not None:
                connection.rollback()
            raise PackageDestinationPersistenceError(
                "No se pudo actualizar la etapa."
            ) from error
        finally:
            if connection is not None:
                connection.close()

    def get_status_history(self, package_id: int, destination_id: int):
        for value, label in (
            (package_id, "El ID del paquete"),
            (destination_id, "El ID del destino"),
        ):
            if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
                raise PackageDestinationValidationError(
                    f"{label} debe ser un entero positivo."
                )
        placeholder = prefix_sql()
        connection = None
        try:
            connection = open_connection()
            cursor = connection.cursor()
            cursor.execute(
                f"""
                SELECT h.previous_status, h.new_status, h.changed_at, u.name
                FROM package_destination_history h
                JOIN user u ON u.user_id = h.admin_user_id
                WHERE h.package_id = {placeholder}
                  AND h.destination_id = {placeholder}
                ORDER BY h.history_id
                """,
                (package_id, destination_id),
            )
            return cursor.fetchall()
        except (sqlite3.Error, pymysql.MySQLError) as error:
            raise PackageDestinationPersistenceError(
                "No se pudo consultar el historial de etapas."
            ) from error
        finally:
            if connection is not None:
                connection.close()