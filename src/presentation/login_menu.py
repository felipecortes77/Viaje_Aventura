from persistance.auth_service import (
    AuthenticationError,
    AuthenticationPersistenceError,
    AuthenticationValidationError,
    authenticate_user,
    register_user,
)
from presentation.menu_input import (
    MenuExit,
    clear_terminal,
    read_menu_input,
    read_menu_password,
)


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
        return None
    print(f"Bienvenido, {user.name}.")
    return user


def login_menu():
    notice = None
    while True:
        if notice:
            clear_terminal()
        print(
            "\n=== Viajes Aventura ===\n"
            "1. Iniciar sesión\n"
            "2. Registrarse\n"
            "0. Salir"
        )
        if notice:
            print(notice)
        option = input("Selecciona una opción (0 para salir): ").strip()
        notice = None

        if option == "0":
            return None
        if option not in ("1", "2"):
            notice = "Opción no válida."
            continue

        try:
            if option == "1":
                user = _login()
                if user is not None:
                    return user
                notice = "Correo electrónico o contraseña incorrectos."
            else:
                _register()
        except AuthenticationValidationError as error:
            notice = f"Datos inválidos: {error}"
        except MenuExit:
            notice = "Saliendo de Viajes Aventura."
            return None
        except AuthenticationPersistenceError as error:
            notice = f"Error de base de datos: {error}"
        except AuthenticationError as error:
            notice = f"No se pudo completar la operación: {error}"
