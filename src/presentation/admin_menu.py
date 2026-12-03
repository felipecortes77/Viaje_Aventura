from presentation.destination_menu import run_destination_menu
from presentation.package_menu import package_menu
from presentation.reservation_menu import reservation_menu
from presentation.stage_menu import stage_menu
from persistance.role_dao import RoleDAO
from persistance.user_dao import UserDAO
import os


def show_users():
    user_dao = UserDAO()
    while True:
        users = user_dao.get_all()
        if not users:
            print("No hay usuarios registrados.")
            return

        roles = {role.id: role.name for role in RoleDAO().get_all()}
        print("\n=== Fichas de usuarios ===")
        for user in users:
            print(
                f"ID: {user.id} | Nombre: {user.name} | Correo: {user.email} | "
                f"Fecha de registro: {user.registration_date} | "
                f"Rol: {roles.get(user.role_id, 'Desconocido')}"
            )

        print("1. Actualizar rol de usuario")
        print("0. Volver al menú principal")

        opcion = input("Selecciona una opción: ")
        if opcion == "1":
            try:
                user_id = int(input("Ingresa el ID del usuario a actualizar: "))
            except ValueError:
                print("Ingresa un ID de usuario válido.")
                continue

            user = user_dao.get_by_id(user_id)
            if user is None:
                print("Usuario no encontrado.")
                continue

            current_role = roles.get(user.role_id)
            if current_role is not None and current_role.lower() == "admin":
                print("No se puede actualizar el rol de un administrador.")
                continue

            print("Roles disponibles:")
            for role_id, role_name in roles.items():
                print(f"{role_id}. {role_name}")
            try:
                new_role_id = int(input("Ingresa el nuevo ID de rol: "))
            except ValueError:
                print("Ingresa un ID de rol válido.")
                continue

            if new_role_id not in roles:
                print("El rol indicado no existe.")
                continue

            if user_dao.update_role(user.id, new_role_id):
                print("Rol de usuario actualizado exitosamente.")
            else:
                print("No se pudo actualizar el rol del usuario.")
        elif opcion == "0":
            return
        else:
            print("Opción no válida.")


def admin_menu(admin_user):
    while True:
        print("\n=== Menú de Administración ===")
        print("1. Administrar Destinos")
        print("2. Administrar Paquetes")
        print("3. Actualizar etapas de viajes")
        print("4. Consultar reservas y pasajeros")
        print("5. Ver fichas de usuarios")
        print("0. Salir")

        choice = input("Selecciona una opción: ")

        if choice == "1":
            run_destination_menu()
        elif choice == "2":
            package_menu()
        elif choice == "3":
            stage_menu(admin_user)
        elif choice == "4":
            reservation_menu()
        elif choice == "5":
            show_users()
        elif choice == "0":
            print("Sesión cerrada.")
            if os.name == "nt":
                os.system("cls")
            else:
                os.system("clear")
            return
        else:
            print("Opción no válida. Intenta nuevamente.")