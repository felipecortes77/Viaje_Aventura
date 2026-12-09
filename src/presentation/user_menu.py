from datetime import date

from persistance.auth_service import (
    AuthenticationError,
    AuthenticationPersistenceError,
    AuthenticationValidationError,
    update_user_profile,
)
from presentation.menu_input import (
    MenuExit,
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


def _read_integer(label, minimum=1):
    while True:
        try:
            value = int(read_menu_input(label))
            if value < minimum:
                print(f"Ingresa un número igual o mayor que {minimum}.")
            else:
                return value
        except ValueError:
            print("Ingresa un número entero válido.")


def _read_date():
    while True:
        value = read_menu_input("Fecha del paquete (AAAA-MM-DD)").strip()
        try:
            return date.fromisoformat(value)
        except ValueError:
            print("Ingresa una fecha válida con formato AAAA-MM-DD.")


def _show_packages():
    packages = get_all_packages()
    found_package = False

    for package in packages:
        if package.end_date >= date.today():
            found_package = True
            destination_names = ""
            for destination in package.destinations:
                if destination_names:
                    destination_names += ", "
                destination_names += destination.name

            print(
                f"ID: {package.package_id} | {package.name} | "
                f"{package.start_date} a {package.end_date} | "
                f"Cupos: {package.available_spots} | "
                f"Precio por cupo: ${package.total_cost:.2f} | "
                f"Destinos: {destination_names}"
            )

    if not found_package:
        print("No hay paquetes disponibles.")


def _check_availability():
    package_id = _read_integer("ID del paquete")
    selected_date = _read_date()
    spots = get_package_availability(package_id, selected_date)
    print(f"Cupos disponibles para esa fecha: {spots}.")


def _book_package(user):
    _show_packages()
    package_id = _read_integer("ID del paquete que deseas reservar")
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
            f"Fecha de reserva: {booking[4]} | Estado: {booking[5]}"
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
    print(
        "\n=== Mi ficha ===\n"
        f"Nombre: {user.name}\n"
        f"Correo electrónico: {user.email}\n"
        f"Fecha de registro: {user.registration_date}"
    )
    option = input("1. Modificar ficha\n0. Volver\nSelecciona una opción: ").strip()
    if option == "0":
        return user
    if option != "1":
        print("Opción no válida.")
        return user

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
    while True:
        print(
            f"\n=== Menú de cliente: {user.name} ===\n"
            "1. Ver paquetes\n"
            "2. Consultar disponibilidad por fecha\n"
            "3. Reservar un paquete\n"
            "4. Consultar historial de reservas\n"
            "5. Ver o modificar mi ficha\n"
            "0. Cerrar sesión"
        )
        option = input("Selecciona una opción (0 para salir): ").strip()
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
                print("Opción no válida.")
        except AuthenticationValidationError as error:
            print(f"Datos inválidos: {error}")
        except AuthenticationPersistenceError as error:
            print(f"Error de base de datos: {error}")
        except AuthenticationError as error:
            print(f"No se pudo completar la operación: {error}")
        except (
            BookingValidationError,
            PackageValidationError,
            TypeError,
            ValueError,
        ) as error:
            print(f"No se pudo completar la operación: {error}")
        except MenuExit:
            print("Sesión cerrada.")
            return
        except (BookingError, PackageError, PackageDestinationError) as error:
            print(f"Error de base de datos: {error}")
