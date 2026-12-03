from persistance.create_db import create_tables
from persistance.role_dao import RoleDAO
from persistance.seed_db import seed_roles, seed_users
from presentation.admin_menu import admin_menu
from presentation.login_menu import login_menu
from presentation.user_menu import user_menu


def main():
    create_tables()
    seed_roles()
    seed_users()
    print("Base de datos preparada correctamente.")

    while True:
        logged_in_user = login_menu()
        if logged_in_user is None:
            print("Hasta pronto.")
            return

        role = RoleDAO().get_by_id(logged_in_user.role_id)
        if role is not None and role.name.lower() == "admin":
            admin_menu(logged_in_user)
        else:
            user_menu(logged_in_user)


if __name__ == "__main__":
    main()