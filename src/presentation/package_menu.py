from datetime import date
from decimal import Decimal, InvalidOperation

from domain.package import PACKAGE_TYPES, Package
from presentation.menu_input import MenuExit, clear_terminal, read_menu_input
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
    notice = None
    while True:
        value = read_menu_input(f"{label} (AAAA-MM-DD)", notice).strip()
        try:
            selected_date = date.fromisoformat(value)
            if selected_date < date.today():
                notice = "La fecha no puede estar en el pasado."
            else:
                return selected_date
        except ValueError:
            notice = "Ingresa una fecha válida con formato AAAA-MM-DD."


def _read_integer(label, minimum=0):
    notice = None
    while True:
        try:
            value = int(read_menu_input(label, notice))
            if value < minimum:
                notice = f"El valor debe ser igual o mayor que {minimum}."
            else:
                return value
        except ValueError:
            notice = "Ingresa un número entero válido."


def _read_decimal(label):
    notice = None
    while True:
        try:
            return Decimal(read_menu_input(label, notice).strip())
        except InvalidOperation:
            notice = "Ingresa un monto numérico válido."


def _select_package_type():
    package_type_options = ["Tipos de paquete:"]
    for package_type_index in range(len(PACKAGE_TYPES)):
        package_type_options.append(
            f"{package_type_index + 1}. {PACKAGE_TYPES[package_type_index]}"
        )
    context = "\n".join(package_type_options)
    print(context)

    notice = None
    while True:
        option = read_menu_input(
            "Selecciona el tipo de paquete", notice, context
        ).strip()
        try:
            package_type_index = int(option) - 1
            if 0 <= package_type_index < len(PACKAGE_TYPES):
                return PACKAGE_TYPES[package_type_index]
            notice = "Selecciona una de las opciones disponibles."
        except ValueError:
            notice = "Ingresa un número válido."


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

    package_type = _select_package_type()
    name = read_menu_input("Nombre del paquete").strip()
    start_date = _read_date("Fecha de inicio")
    end_date = _read_date("Fecha de término")
    total_spots = _read_integer("Cupos totales", 1)
    tax_pct = _read_decimal("Impuesto en porcentaje")
    additional_fees = _read_decimal("Cargos adicionales")
    notice = None
    while True:
        raw_ids = read_menu_input(
            "IDs de destinos separados por coma", notice
        )
        try:
            destination_ids = []
            for value in raw_ids.split(","):
                destination_ids.append(int(value.strip()))
            break
        except ValueError:
            notice = "Ingresa IDs numéricos separados por coma."

    package = Package(
        name=name,
        start_date=start_date,
        end_date=end_date,
        total_spots=total_spots,
        available_spots=total_spots,
        tax_pct=tax_pct,
        additional_fees=additional_fees,
        package_type=package_type,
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
            f"ID: {package.package_id} | {package.name} "
            f"({package.package_type}) | "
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
    notice = None
    while True:
        if notice:
            clear_terminal()
        print(
            "\n=== Menú de paquetes ===\n"
            "1. Crear paquete\n"
            "2. Listar paquetes\n"
            "3. Consultar disponibilidad por fecha\n"
            "0. Volver"
        )
        if notice:
            print(notice)
        option = input("Selecciona una opción (0 para salir): ").strip()
        notice = None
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
                notice = "Opción no válida."
        except (PackageValidationError, TypeError, ValueError) as error:
            notice = f"Datos inválidos: {error}"
        except MenuExit:
            print("Volviendo al menú de administración.")
            return
        except DestinationPersistenceError as error:
            notice = f"Error al consultar los destinos: {error}"
        except PackageError as error:
            notice = f"Error al administrar paquetes: {error}"
