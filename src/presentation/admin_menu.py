from persistance.auth_service import (
    AuthenticationPersistenceError,
    AuthenticationValidationError,
    get_user_profiles,
    promote_user_to_admin,
)
from presentation.destination_menu import run_destination_menu
from presentation.menu_input import MenuExit, read_menu_input
from presentation.package_menu import package_menu
from presentation.reservation_menu import reservation_menu
from presentation.stage_menu import stage_menu
import os


def _manage_user_roles():
    try:
        users = get_user_profiles()
        if not users:
            print("No hay usuarios registrados.")
            return

        print("\n=== Fichas de usuarios ===")
        for user_id, name, email, registration_date, role_name in users:
            print(
                f"ID: {user_id} | Nombre: {name} | Correo: {email} | "
                f"Fecha de registro: {registration_date} | Rol: {role_name}"
            )

        selected_id = int(read_menu_input("ID del usuario a promover").strip())
        selected_user = next(
            (user for user in users if user[0] == selected_id), None
        )
        if selected_user is None:
            print("No existe un usuario con ese ID.")
            return
        if selected_user[4].lower() != "user":
            print("Solo puedes promover usuarios con rol User.")
            return

        confirmation = read_menu_input(
            f"¿Promover a {selected_user[1]} (ID {selected_id}) a Admin?\n1.- Sí\nPresiona cualquier otra tecla para cancelar "
        ).strip().lower()
        if confirmation not in ("1"):
            print("Promoción cancelada.")
            return

        promote_user_to_admin(selected_id)
        print("El usuario ahora tiene rol Admin.")
    except MenuExit:
        print("Volviendo al menú de administración.")
    except AuthenticationValidationError as error:
        print(f"No se pudo cambiar el rol: {error}")
    except AuthenticationPersistenceError as error:
        print(f"Error de base de datos: {error}")
    except ValueError:
        print("Ingresa un ID de usuario válido.")


def admin_menu(admin_user):
    while True:
        print("\n=== Menú de Administración ===")
        print("1. Administrar Destinos")
        print("2. Administrar Paquetes")
        print("3. Actualizar etapas de viajes")
        print("4. Consultar reservas y pasajeros")
        print("5. Ver fichas y promover usuarios a Admin")
        print("0. Salir")

        choice = input("Selecciona una opción (0 para salir): ")

        if choice == "1":
            run_destination_menu()
        elif choice == "2":
            package_menu()
        elif choice == "3":
            stage_menu(admin_user)
        elif choice == "4":
            reservation_menu()
        elif choice == "5":
            _manage_user_roles()
        elif choice == "0":
            print("Sesión cerrada.")
            if os.name == "nt":
                os.system("cls")
            else:
                os.system("clear")
            return
        else:
            print("Opción no válida. Intenta nuevamente.")