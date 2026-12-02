from persistance.user_dao import UserDAO
import bcrypt
import getpass
import os

def login_menu():
    while True:
        print("=== Menú de Inicio de Sesión ===")
        email = input("Ingrese su correo electrónico: ")
        password = getpass.getpass("Ingrese su contraseña: ")

        user_dao = UserDAO()
        user = user_dao.get_by_email(email)

        if user is None or not bcrypt.checkpw(
            password.encode("utf-8"),
            user.password_hash.encode("utf-8"),
        ):
            print("Correo electrónico o contraseña incorrectos.")
            print("0. Intentar de nuevo")
            print("1. Salir")
            input_option = input("Seleccione una opción: ")
            if input_option == "1":
                print("Saliendo...")
                os.system("cls" if os.name == "nt" else "clear")
                return None
            if input_option != "0":
                print("Opción no válida. Intente de nuevo.")
            else:
                os.system("cls" if os.name == "nt" else "clear")
                continue

        print(f"Bienvenido, {user.name}!")
        return user