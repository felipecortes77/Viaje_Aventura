from datetime import date
from decimal import Decimal, InvalidOperation

from domain.package import Package
from presentation.menu_input import MenuExit, read_menu_input
from persistance.destination_dao import (
    DestinationPersistenceError,
    get_all_destinations,
)
from persistance.package_dao import (
    PackageError,
    PackageValidationError,
    create_package,
    get_all_packages,
    get_package_availability,
)


def _read_date(label):
    while True:
        value = read_menu_input(f"{label} (AAAA-MM-DD)").strip()
        try:
            return date.fromisoformat(value)
        except ValueError:
            print("Ingresa una fecha válida con formato AAAA-MM-DD.")


def _read_integer(label, minimum=0):
    while True:
        try:
            value = int(read_menu_input(label))
            if value < minimum:
                print(f"El valor debe ser igual o mayor que {minimum}.")
            else:
                return value
        except ValueError:
            print("Ingresa un número entero válido.")


def _read_decimal(label):
    while True:
        try:
            return Decimal(read_menu_input(label).strip())
        except InvalidOperation:
            print("Ingresa un monto numérico válido.")


def _create_package():
    destinations = get_all_destinations(status="active")
    if not destinations:
        print("No hay destinos activos para agregar a un paquete.")
        return

    print("Destinos activos:")
    for destination in destinations:
        print(
            f"{destination.destination_id}. {destination.name} "
            f"({destination.country}) - ${destination.base_price:.2f}"
        )

    name = read_menu_input("Nombre del paquete").strip()
    start_date = _read_date("Fecha de inicio")
    end_date = _read_date("Fecha de término")
    total_spots = _read_integer("Cupos totales", 1)
    tax_pct = _read_decimal("Impuesto en porcentaje")
    additional_fees = _read_decimal("Cargos adicionales")
    raw_ids = read_menu_input("IDs de destinos separados por coma")
    try:
        destination_ids = []
        for value in raw_ids.split(","):
            destination_ids.append(int(value.strip()))
    except ValueError:
        print("Ingresa IDs numéricos separados por coma.")
        return

    package = Package(
        name=name,
        start_date=start_date,
        end_date=end_date,
        total_spots=total_spots,
        available_spots=total_spots,
        tax_pct=tax_pct,
        additional_fees=additional_fees,
    )
    saved = create_package(package, destination_ids)
    print(
        f"Paquete creado correctamente con ID {saved.package_id}. "
        f"Costo total: ${saved.total_cost:.2f}"
    )


def _list_packages():
    packages = get_all_packages()
    if not packages:
        print("No hay paquetes registrados.")
        return

    for package in packages:
        names = ""
        for destination in package.destinations:
            if names:
                names += ", "
            names += destination.name
        print(
            f"ID: {package.package_id} | {package.name} | "
            f"{package.start_date} a {package.end_date} | "
            f"Cupos: {package.available_spots}/{package.total_spots} | "
            f"Total: ${package.total_cost:.2f} | Destinos: {names}"
        )


def _check_availability():
    package_id = _read_integer("ID del paquete", 1)
    selected_date = _read_date("Fecha a consultar")
    spots = get_package_availability(package_id, selected_date)
    print(f"Cupos disponibles para esa fecha: {spots}.")


def package_menu():
    while True:
        print(
            "\n=== Menú de paquetes ===\n"
            "1. Crear paquete\n"
            "2. Listar paquetes\n"
            "3. Consultar disponibilidad por fecha\n"
            "0. Volver"
        )
        option = input("Selecciona una opción (0 para salir): ").strip()
        if option == "0":
            return
        try:
            if option == "1":
                _create_package()
            elif option == "2":
                _list_packages()
            elif option == "3":
                _check_availability()
            else:
                print("Opción no válida.")
        except (PackageValidationError, TypeError, ValueError) as error:
            print(f"Datos inválidos: {error}")
        except MenuExit:
            print("Volviendo al menú de administración.")
            return
        except DestinationPersistenceError as error:
            print(f"Error al consultar los destinos: {error}")
        except PackageError as error:
            print(f"Error al administrar paquetes: {error}")
