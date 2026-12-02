from domain.destination import Destination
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
import os

def _read_id():
    while True:
        try:
            destination_id = int(input("ID del destino: "))
            if destination_id > 0:
                return destination_id
            print("El ID debe ser mayor que cero.")
        except ValueError:
            print("Ingresa un ID numérico válido.")


def _read_required_text(label, max_length):
    while True:
        value = input(f"{label}: ").strip()
        if not value:
            print(f"El campo {label.lower()} es obligatorio.")
        elif len(value) > max_length:
            print(f"El campo {label.lower()} no puede superar {max_length} caracteres.")
        else:
            return value


def _read_destination_fields():
    name = _read_required_text("Nombre", 100)
    country = _read_required_text("País", 50)
    description = input("Descripción (opcional): ").strip()

    while True:
        try:
            base_price = float(input("Precio base: "))
            break
        except ValueError:
            print("Ingresa un precio numérico válido.")

    status = _read_required_text("Estado", 10)
    return name, country, description, base_price, status


def _show_destination(destination):
    print(
        f"ID: {destination.destination_id} | Nombre: {destination.name} | "
        f"País: {destination.country} | "
        f"Descripción: {destination.description or '-'} | "
        f"Precio base: {destination.base_price:.2f} | "
        f"Estado: {destination.status}"
    )
    input("Presiona Enter para continuar...")


def _create():
    name, country, description, base_price, status = _read_destination_fields()
    destination = Destination(name, country, base_price, status, description)
    saved = create_destination(destination)
    print(f"Destino creado correctamente con ID {saved.destination_id}.")


def _list():
    destinations = get_all_destinations()
    if not destinations:
        print("No hay destinos registrados.")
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
        confirmation = input("¿Confirmas eliminar este destino? (s/n): ").strip().lower()
        if confirmation in ("s", "si", "sí"):
            delete_destination(destination.destination_id)
            print("Destino eliminado correctamente.")
            return
        if confirmation in ("n", "no"):
            print("Eliminación cancelada.")
            return
        print("Respuesta no válida. Escribe 's' para confirmar o 'n' para cancelar.")


def run_destination_menu():
    actions = {
        "1": _create,
        "2": _list,
        "3": _search,
        "4": _update,
        "5": _delete,
    }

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
        option = input("Selecciona una opción: ").strip()
        if option == "0":
            os.system("cls" if os.name == "nt" else "clear")
            return

        action = actions.get(option)
        if action is None:
            print("Opción no válida.")
            continue

        try:
            action()
        except DestinationValidationError as error:
            print(f"Datos inválidos: {error}")
        except DestinationNotFoundError as error:
            print(f"Destino no encontrado: {error}")
        except DestinationInUseError as error:
            print(f"No se puede eliminar el destino: {error}")
        except DestinationPersistenceError as error:
            print(f"Error de base de datos: {error}")
