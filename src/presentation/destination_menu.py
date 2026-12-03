import os

from domain.destination import Destination
from presentation.menu_input import MenuExit, read_menu_input
from persistance.destination_dao import (
    DestinationInUseError,
    DestinationNotFoundError,
    DestinationPersistenceError,
    DestinationValidationError,
    create_destination,
    delete_destination,
    get_all_destinations,
    get_destination_by_id,
    update_destination,
)


def _read_id():
    while True:
        try:
            destination_id = int(read_menu_input("ID del destino"))
            if destination_id > 0:
                return destination_id
            print("El ID debe ser mayor que cero.")
        except ValueError:
            print("Ingresa un ID numérico válido.")


def _read_required_text(label, max_length):
    while True:
        value = read_menu_input(label).strip()
        if not value:
            print(f"El campo {label.lower()} es obligatorio.")
        elif len(value) > max_length:
            print(f"El campo {label.lower()} no puede superar {max_length} caracteres.")
        else:
            return value


def _read_destination_fields():
    name = _read_required_text("Nombre", 100)
    country = _read_required_text("País", 50)
    description = read_menu_input("Descripción (opcional)").strip()

    while True:
        try:
            base_price = float(read_menu_input("Precio base"))
            break
        except ValueError:
            print("Ingresa un precio numérico válido.")

    while True:
        status = read_menu_input("Estado (activo/inactivo)").strip().lower()
        if status in ("activo", "active"):
            status = "active"
            break
        if status in ("inactivo", "inactive"):
            status = "inactive"
            break
        print("El estado debe ser activo o inactivo.")
    return name, country, description, base_price, status


def _show_destination(destination):
    print(
        f"ID: {destination.destination_id} | Nombre: {destination.name} | "
        f"País: {destination.country} | "
        f"Descripción: {destination.description or '-'} | "
        f"Precio base: {destination.base_price:.2f} | "
        f"Estado: {destination.status}"
    )
    read_menu_input("Presiona Enter para continuar")


def _create():
    name, country, description, base_price, status = _read_destination_fields()
    destination = Destination(name, country, base_price, status, description)
    saved = create_destination(destination)
    print(f"Destino creado correctamente con ID {saved.destination_id}.")


def _list():
    country = read_menu_input("Filtrar por país (Enter para todos)").strip()
    status = read_menu_input("Filtrar por estado (Enter para todos)").strip()
    destinations = get_all_destinations(country or None, status or None)
    if not destinations:
        print("No se encontraron destinos con esos filtros.")
        return
    for destination in destinations:
        _show_destination(destination)


def _search():
    _show_destination(get_destination_by_id(_read_id()))


def _update():
    destination_id = _read_id()
    get_destination_by_id(destination_id)
    name, country, description, base_price, status = _read_destination_fields()
    destination = Destination(
        name, country, base_price, status, description, destination_id
    )
    update_destination(destination)
    print("Destino actualizado correctamente.")


def _delete():
    destination = get_destination_by_id(_read_id())
    _show_destination(destination)

    while True:
        confirmation = read_menu_input(
            "¿Confirmas eliminar este destino? (s/n)"
        ).strip().lower()
        if confirmation in ("s", "si", "sí"):
            delete_destination(destination.destination_id)
            print("Destino eliminado correctamente.")
            return
        if confirmation in ("n", "no"):
            print("Eliminación cancelada.")
            return
        print("Respuesta no válida. Escribe 's' para confirmar o 'n' para cancelar.")


def run_destination_menu():
    while True:
        print(
            "\n=== Menú de destinos ===\n"
            "1. Crear destino\n"
            "2. Listar destinos\n"
            "3. Buscar destino por ID\n"
            "4. Actualizar destino\n"
            "5. Eliminar destino\n"
            "0. Salir"
        )
        option = input("Selecciona una opción (0 para salir): ").strip()
        if option == "0":
            if os.name == "nt":
                os.system("cls")
            else:
                os.system("clear")
            return

        try:
            if option == "1":
                _create()
            elif option == "2":
                _list()
            elif option == "3":
                _search()
            elif option == "4":
                _update()
            elif option == "5":
                _delete()
            else:
                print("Opción no válida.")
        except DestinationValidationError as error:
            print(f"Datos inválidos: {error}")
        except MenuExit:
            print("Volviendo al menú de administración.")
            return
        except DestinationNotFoundError as error:
            print(f"Destino no encontrado: {error}")
        except DestinationInUseError as error:
            print(f"No se puede eliminar el destino: {error}")
        except DestinationPersistenceError as error:
            print(f"Error de base de datos: {error}")
