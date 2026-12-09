from persistance.package_dao import PackageError, get_all_packages
from presentation.menu_input import (
    MenuExit,
    clear_terminal,
    read_menu_input,
)
from persistance.package_destination_dao import (
    PackageDestinationDAO,
    PackageDestinationError,
)


def _status_in_spanish(status):
    if status == "pending":
        return "Pendiente"
    if status == "in_progress":
        return "En curso"
    if status == "completed":
        return "Completada"
    return status


def _read_id(context):
    notice = None
    while True:
        value = read_menu_input("ID del paquete", notice, context).strip()
        try:
            package_id = int(value)
            if package_id > 0:
                return package_id
            notice = "El ID debe ser mayor que cero."
        except ValueError:
            notice = "Ingresa un ID numérico válido."


def _select_status():
    context = "1. Pendiente\n2. En curso\n3. Completada"
    print(context)
    notice = None
    while True:
        option = read_menu_input(
            "Selecciona el nuevo estado", notice, context
        ).strip()
        if option == "1":
            return "pending"
        if option == "2":
            return "in_progress"
        if option == "3":
            return "completed"
        notice = "Selecciona 1, 2 o 3."


def _show_history(package_destination_dao, package_id, destination_id):
    history = package_destination_dao.get_status_history(
        package_id, destination_id
    )
    if not history:
        print("Esta etapa todavía no tiene actualizaciones.")
        return

    print("Historial de actualizaciones:")
    for update in history:
        print(
            f"{_status_in_spanish(update[0])} → "
            f"{_status_in_spanish(update[1])} | "
            f"Fecha: {update[2]} | Responsable: {update[3]}"
        )


def stage_menu(admin_user):
    package_destination_dao = PackageDestinationDAO()
    notice = None

    while True:
        try:
            packages = get_all_packages()
        except PackageError as error:
            print(f"Error al consultar los paquetes: {error}")
            return

        if not packages:
            print("No hay paquetes para administrar.")
            return

        if notice:
            clear_terminal()
        package_lines = ["=== Paquetes ==="]
        for package in packages:
            package_lines.append(
                f"{package.package_id}. {package.name} "
                f"({package.package_type})"
            )
        package_lines.append(
            "Ingresa 0 en cualquier momento para volver al menú de administración."
        )
        package_context = "\n".join(package_lines)
        print(package_context)
        if notice:
            print(notice)
            notice = None

        try:
            package_id = _read_id(package_context)
        except MenuExit:
            print("Volviendo al menú de administración.")
            return

        try:
            stages = package_destination_dao.get_by_package_id(package_id)
            if not stages:
                print("El paquete no contiene etapas.")
                continue

            print("\n=== Etapas del paquete ===")
            for stage in stages:
                print(
                    f"Destino {stage.destination_id}: {stage.place} "
                    f"| Estado actual: {_status_in_spanish(stage.status)}"
                )
            destination_id = int(read_menu_input("ID del destino que actualizarás"))
            selected_stage = None
            for stage in stages:
                if stage.destination_id == destination_id:
                    selected_stage = stage
                    break

            if selected_stage is None:
                notice = "Ese destino no pertenece al paquete seleccionado."
                continue

            _show_history(
                package_destination_dao,
                package_id,
                selected_stage.destination_id,
            )
            new_status = _select_status()
            package_destination_dao.update_status(
                package_id,
                selected_stage.destination_id,
                new_status,
                admin_user.id,
            )
            print("Etapa actualizada correctamente.")
            _show_history(
                package_destination_dao,
                package_id,
                selected_stage.destination_id,
            )
        except (ValueError, TypeError) as error:
            notice = f"Datos inválidos: {error}"
        except MenuExit:
            print("Volviendo al menú de administración.")
            return
        except PackageDestinationError as error:
            notice = f"Error al actualizar la etapa: {error}"
        except PackageError as error:
            notice = f"Error al consultar el paquete: {error}"
