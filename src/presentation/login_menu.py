from persistance.auth_service import (
    AuthenticationError,
    AuthenticationPersistenceError,
    AuthenticationValidationError,
    authenticate_user,
    register_user,
)
from presentation.menu_input import MenuExit, read_menu_input, read_menu_password


def _register():
    name = read_menu_input("Nombre").strip()
    email = read_menu_input("Correo electrónico").strip()
    password = read_menu_password("Contraseña")
    user = register_user(name, email, password)
    print(f"Cuenta creada correctamente para {user.name}.")


def _login():
    email = read_menu_input("Correo electrónico").strip()
    password = read_menu_password("Contraseña")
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
            "2. Registrarse\n"
            "0. Salir"
        )
        option = input("Selecciona una opción (0 para salir): ").strip()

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
        except MenuExit:
            print("Saliendo de Viajes Aventura.")
            return None
        except AuthenticationPersistenceError as error:
            print(f"Error de base de datos: {error}")
        except AuthenticationError as error:
            print(f"No se pudo completar la operación: {error}")
