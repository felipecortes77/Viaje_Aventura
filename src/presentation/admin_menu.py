from presentation.destination_menu import run_destination_menu
from presentation.login_menu import login_menu
import os

def admin_menu():
    while True:
        print("\n=== Menú de Administración ===")
        print("1. Administrar Destinos")
        print("0. Salir")

        choice = input("Selecciona una opción: ")

        if choice == "1":
            run_destination_menu()
        elif choice == "0":
            print("Saliendo...")
            os.system("cls" if os.name == "nt" else "clear")
            login_menu()
        else:
            print("Opción no válida. Intenta nuevamente.")