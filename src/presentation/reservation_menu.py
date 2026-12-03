from datetime import date

from persistance.booking_dao import (
    BookingError,
    BookingValidationError,
    get_booking_records,
)
from persistance.package_dao import PackageError, get_all_packages


def _status_in_spanish(status):
    if status == "confirmed":
        return "Confirmada"
    if status == "cancelled":
        return "Cancelada"
    return status


def _read_optional_date(label):
    while True:
        value = input(
            f"{label} del viaje (AAAA-MM-DD, Enter para omitir, 0 para volver): "
        ).strip()
        if value == "0":
            return 0
        if not value:
            return None
        try:
            return date.fromisoformat(value)
        except ValueError:
            print("Ingresa una fecha válida con formato AAAA-MM-DD.")


def _select_package():
    packages = get_all_packages()
    if not packages:
        print("No hay paquetes registrados.")
        return 0

    print("Paquetes disponibles:")
    for package in packages:
        print(
            f"{package.package_id}. {package.name} "
            f"({package.start_date} a {package.end_date})"
        )
    while True:
        value = input("ID del paquete (Enter para todos, 0 para volver): ").strip()
        if value == "0":
            return 0
        if not value:
            return None
        try:
            package_id = int(value)
            for package in packages:
                if package.package_id == package_id:
                    return package_id
            print("Ese ID no corresponde a un paquete disponible.")
        except ValueError:
            print("Ingresa un ID numérico válido.")


def _select_status():
    print(
        "Estado de la reserva:\n"
        "1. Todos\n"
        "2. Confirmada\n"
        "3. Cancelada\n"
        "0. Volver"
    )
    while True:
        option = input("Selecciona una opción: ").strip()
        if option == "0":
            return 0
        if option == "1":
            return None
        if option == "2":
            return "confirmed"
        if option == "3":
            return "cancelled"
        print("Selecciona 1, 2 o 3.")


def _show_records(records):
    if not records:
        print("No hay reservas que coincidan con esos filtros.")
        return

    print(f"Se encontraron {len(records)} reserva(s):")
    for record in records:
        passengers = ", ".join(record["passengers"])
        if not passengers:
            passengers = "Sin pasajeros registrados"
        print(
            f"\nCódigo: {record['booking_code']} | "
            f"Cliente: {record['customer_name']} | "
            f"Estado: {_status_in_spanish(record['status'])}"
        )
        print(
            f"Paquete: {record['package_name']} | "
            f"Viaje: {record['start_date']} a {record['end_date']}"
        )
        print(
            f"Cupos: {record['spot_quantity']} | "
            f"Pasajeros: {passengers} | "
            f"Total: ${float(record['total_cost']):.2f}"
        )


def reservation_menu():
    try:
        package_id = _select_package()
        if package_id == 0:
            return

        period_start = _read_optional_date("Fecha inicial")
        if period_start == 0:
            return

        period_end = _read_optional_date("Fecha final")
        if period_end == 0:
            return

        status = _select_status()
        if status == 0:
            return

        records = get_booking_records(
            package_id=package_id,
            period_start=period_start,
            period_end=period_end,
            status=status,
        )
        _show_records(records)
    except BookingValidationError as error:
        print(f"Filtros inválidos: {error}")
    except (BookingError, PackageError) as error:
        print(f"No se pudieron consultar las reservas: {error}")
