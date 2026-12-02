from persistance.create_db import create_tables
from persistance.seed_db import seed_roles, seed_users
from presentation.admin_menu import admin_menu
from presentation.user_menu import user_menu
from presentation.login_menu import login_menu

def main():
    create_tables()
    seed_roles()
    seed_users()
    print("Base de datos preparada correctamente.")
    logined_user = login_menu()
    if logined_user:
        if logined_user.role_id == 1:  
            admin_menu()
        else:
            user_menu()

if __name__ == "__main__":
    main()