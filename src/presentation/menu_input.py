import getpass
import os


def clear_terminal():
    if os.name == "nt":
        os.system("cls")
    else:
        os.system("clear")


class MenuExit(Exception):
    pass


def read_menu_input(prompt, notice=None, context=None):
    if notice:
        clear_terminal()
        if context:
            print(context)
        print(notice)
    prompt = prompt.strip()
    value = input(f"{prompt} (0 para salir): ")
    if value.strip() == "0":
        raise MenuExit()
    return value


def read_menu_password(prompt, notice=None, context=None):
    if notice:
        clear_terminal()
        if context:
            print(context)
        print(notice)
    prompt = prompt.strip()
    value = getpass.getpass(f"{prompt} (0 para salir): ")
    if value.strip() == "0":
        raise MenuExit()
    return value
