from presentation.destination_menu import run_destination_menu
from presentation.package_menu import package_menu
from presentation.reservation_menu import reservation_menu
from presentation.stage_menu import stage_menu
import os


def admin_menu(admin_user):
    while True:
        print("\n=== Menú de Administración ===")
        print("1. Administrar Destinos")
        print("2. Administrar Paquetes")
        print("3. Actualizar etapas de viajes")
        print("4. Consultar reservas y pasajeros")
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
        elif choice == "0":
            print("Sesión cerrada.")
            if os.name == "nt":
                os.system("cls")
            else:
                os.system("clear")
            return
        else:
            print("Opción no válida. Intenta nuevamente.")