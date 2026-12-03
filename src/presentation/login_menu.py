import getpass

from persistance.auth_service import (
    AuthenticationError,
    AuthenticationPersistenceError,
    AuthenticationValidationError,
    authenticate_user,
    register_user,
)


def _register():
    name = input("Nombre: ").strip()
    email = input("Correo electrónico: ").strip()
    password = getpass.getpass("Contraseña: ")
    user = register_user(name, email, password)
    print(f"Cuenta creada correctamente para {user.name}.")


def _login():
    email = input("Correo electrónico: ").strip()
    password = getpass.getpass("Contraseña: ")
    user = authenticate_user(email, password)
    if user is None:
        print("Correo electrónico o contraseña incorrectos.")
        return None
    print(f"Bienvenido, {user.name}.")
    return user


def login_menu():
    while True:
        print(
            "\n=== Viajes Aventura ===\n"
            "1. Iniciar sesión\n"
            "2. Registrar cliente\n"
            "0. Salir"
        )
        option = input("Selecciona una opción: ").strip()

        if option == "0":
            return None
        if option not in ("1", "2"):
            print("Opción no válida.")
            continue

        try:
            if option == "1":
                user = _login()
                if user is not None:
                    return user
            else:
                _register()
        except AuthenticationValidationError as error:
            print(f"Datos inválidos: {error}")
        except AuthenticationPersistenceError as error:
            print(f"Error de base de datos: {error}")
        except AuthenticationError as error:
            print(f"No se pudo completar la operación: {error}")
