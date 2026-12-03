import getpass


class MenuExit(Exception):
    pass


def read_menu_input(prompt):
    prompt = prompt.strip()
    value = input(f"{prompt} (0 para salir): ")
    if value.strip() == "0":
        raise MenuExit()
    return value


def read_menu_password(prompt):
    prompt = prompt.strip()
    value = getpass.getpass(f"{prompt} (0 para salir): ")
    if value.strip() == "0":
        raise MenuExit()
    return value
