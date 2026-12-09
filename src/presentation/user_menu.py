from datetime import date

from domain.package import PACKAGE_TYPES
from persistance.auth_service import (
    AuthenticationError,
    AuthenticationPersistenceError,
    AuthenticationValidationError,
    update_user_profile,
)
from presentation.menu_input import (
    MenuExit,
    clear_terminal,
    read_menu_input,
    read_menu_password,
)
from persistance.booking_dao import (
    BookingError,
    BookingValidationError,
    create_booking,
    get_booking_passengers,
    get_user_booking_history,
)
from persistance.package_dao import (
    PackageError,
    PackageValidationError,
    get_all_packages,
    get_package_availability,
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


def _read_integer(label, minimum=1, maximum=None, context=None, notice=None):
    while True:
        try:
            value = int(read_menu_input(label, notice, context))
            if value < minimum:
                notice = f"Ingresa un número igual o mayor que {minimum}."
            elif maximum is not None and value > maximum:
                notice = f"Ingresa un número igual o menor que {maximum}."
            else:
                return value
        except ValueError:
            notice = "Ingresa un número entero válido."


def _read_date():
    notice = None
    while True:
        value = read_menu_input("Fecha del paquete (AAAA-MM-DD)", notice).strip()
        try:
            return date.fromisoformat(value)
        except ValueError:
            notice = "Ingresa una fecha válida con formato AAAA-MM-DD."


def _get_available_packages(package_type=None):
    packages = get_all_packages()
    available_packages = []
    for package in packages:
        if package.end_date >= date.today() and (
            package_type is None or package.package_type == package_type
        ):
            available_packages.append(package)
    return available_packages


def _show_packages(package_type=None):
    packages = _get_available_packages(package_type)
    if not packages:
        print("No hay paquetes disponibles para ese tipo.")
        return

    for package in packages:
        destination_names = ""
        for destination in package.destinations:
            if destination_names:
                destination_names += ", "
            destination_names += destination.name

        print(
            f"ID: {package.package_id} | {package.name} "
            f"({package.package_type}) | "
            f"{package.start_date} a {package.end_date} | "
            f"Cupos: {package.available_spots} | "
            f"Precio por cupo: ${package.total_cost:.2f} | "
            f"Destinos: {destination_names}"
        )


def _check_availability():
    package_id = _read_integer("ID del paquete")
    selected_date = _read_date()
    spots = get_package_availability(package_id, selected_date)
    print(f"Cupos disponibles para esa fecha: {spots}.")


def _book_package(user):
    package_type_options = ["Tipos de paquete:"]
    for package_type_index in range(len(PACKAGE_TYPES)):
        package_type_options.append(
            f"{package_type_index + 1}. {PACKAGE_TYPES[package_type_index]}"
        )

    package_type_option = _read_integer(
        "Tipo de paquete",
        1,
        len(PACKAGE_TYPES),
        "\n".join(package_type_options),
    )
    package_type = PACKAGE_TYPES[package_type_option - 1]

    packages = _get_available_packages(package_type)
    if not packages:
        print(f"No hay paquetes disponibles de tipo {package_type}.")
        return
    _show_packages(package_type)

    package_lines = [f"Paquetes disponibles de tipo {package_type}:"]
    for package in packages:
        package_lines.append(f"{package.package_id}. {package.name}")
    package_context = "\n".join(package_lines)
    notice = None
    while True:
        package_id = _read_integer(
            "ID del paquete que deseas reservar",
            context=package_context,
            notice=notice,
        )
        selected_package = None
        for package in packages:
            if package.package_id == package_id:
                selected_package = package
                break
        if selected_package is not None:
            break
        notice = "El ID no corresponde a un paquete disponible de ese tipo."

    quantity = _read_integer("Cantidad de cupos")
    passengers = []
    for passenger_number in range(1, quantity + 1):
        passenger_name = read_menu_input(
            f"Nombre completo del pasajero {passenger_number}"
        ).strip()
        passengers.append(passenger_name)

    confirmation = read_menu_input(
        f"¿Confirmas la reserva de {quantity} cupo(s) para "
        f"{', '.join(passengers)}? (s/n)"
    ).strip().lower()
    if confirmation not in ("s", "si", "sí"):
        print("Reserva cancelada.")
        return

    booking = create_booking(user.id, package_id, quantity, passengers)
    print(
        f"Reserva confirmada. Tu código es {booking.booking_code}. "
        f"Total: ${booking.total_cost:.2f}"
    )


def _show_history(user):
    bookings = get_user_booking_history(user.id)
    if not bookings:
        print("No tienes reservas registradas.")
        return

    print("=== Historial de reservas ===")
    package_destination_dao = PackageDestinationDAO()
    for booking in bookings:
        print(
            f"Código: {booking[0]} | Paquete: {booking[1]} | "
            f"Fechas: {booking[2]} a {booking[3]} | "
            f"Fecha de reserva: {booking[4]} | Estado: {booking[5]} | "
            f"Tipo: {booking[8]}"
        )
        passengers = get_booking_passengers(booking[6])
        passenger_names = ", ".join(passengers)
        print(f"Pasajeros: {passenger_names if passenger_names else 'Sin datos'}")

        stages = package_destination_dao.get_by_package_id(booking[7])
        if not stages:
            print("Etapas del viaje: no hay etapas registradas.")
            continue

        print("Etapas del viaje:")
        for stage in stages:
            print(
                f"- {stage.place}: {_status_in_spanish(stage.status)}"
            )
            updates = package_destination_dao.get_status_history(
                booking[7], stage.destination_id
            )
            for update in updates:
                print(
                    f"  {_status_in_spanish(update[0])} → "
                    f"{_status_in_spanish(update[1])} | "
                    f"Fecha: {update[2]} | Responsable: {update[3]}"
                )


def _manage_profile(user):
    profile_context = (
        "\n=== Mi ficha ===\n"
        f"Nombre: {user.name}\n"
        f"Correo electrónico: {user.email}\n"
        f"Fecha de registro: {user.registration_date}"
    )
    notice = None
    while True:
        if notice:
            clear_terminal()
        print(profile_context)
        if notice:
            print(notice)
        option = input(
            "1. Modificar ficha\n0. Volver\nSelecciona una opción: "
        ).strip()
        if option == "0":
            return user
        if option == "1":
            break
        notice = "Opción no válida."

    name = read_menu_input("Nuevo nombre (vacío para mantener el actual)").strip()
    email = read_menu_input(
        "Nuevo correo electrónico (vacío para mantener el actual)"
    ).strip()
    password = read_menu_password(
        "Nueva contraseña (vacío para mantener la actual)"
    )
    if not name and not email and not password:
        print("No se realizaron cambios.")
        input("Presione enter para continuar")
        return user
        

    updated_user = update_user_profile(
        user,
        name=name or None,
        email=email or None,
        password=password or None,
    )
    print("Tu ficha se actualizó correctamente.")
    input("Presione enter para continuar")
    return updated_user
    


def user_menu(user):
    notice = None
    while True:
        if notice:
            clear_terminal()
        print(
            f"\n=== Menú de cliente: {user.name} ===\n"
            "1. Ver paquetes\n"
            "2. Consultar disponibilidad por fecha\n"
            "3. Reservar un paquete\n"
            "4. Consultar historial de reservas\n"
            "5. Ver o modificar mi ficha\n"
            "0. Cerrar sesión"
        )
        if notice:
            print(notice)
        option = input("Selecciona una opción (0 para salir): ").strip()
        notice = None
        if option == "0":
            print("Sesión cerrada.")
            return

        try:
            if option == "1":
                _show_packages()
            elif option == "2":
                _check_availability()
            elif option == "3":
                _book_package(user)
            elif option == "4":
                _show_history(user)
            elif option == "5":
                user = _manage_profile(user)
            else:
                notice = "Opción no válida."
        except AuthenticationValidationError as error:
            notice = f"Datos inválidos: {error}"
        except AuthenticationPersistenceError as error:
            notice = f"Error de base de datos: {error}"
        except AuthenticationError as error:
            notice = f"No se pudo completar la operación: {error}"
        except (
            BookingValidationError,
            PackageValidationError,
            TypeError,
            ValueError,
        ) as error:
            notice = f"No se pudo completar la operación: {error}"
        except MenuExit:
            print("Sesión cerrada.")
            return
        except (BookingError, PackageError, PackageDestinationError) as error:
            notice = f"Error de base de datos: {error}"
