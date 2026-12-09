
#Import Roles
from persistance.role_dao import RoleDAO
from domain.role import Role

#Import Users
from persistance.user_dao import UserDAO
from domain.user import User

import bcrypt

#Seed Roles
def seed_roles():
    role_dao = RoleDAO()
    roles_to_seed = [
        ("Admin", "Administrador del sistema"),
        ("User", "Usuario regular")
    ]

    for name, description in roles_to_seed:
        existing_role = role_dao.get_by_name(name)
        if existing_role is None:
            role = Role(None, name, description)
            role_dao.create(role)

#Seed Users
def seed_users():
    user_dao = UserDAO()
    users_to_seed = [
        ["Admin", "Juan Topo", "juantopo@viajeaventura.com","admin123", "2023-01-01"],
        ["User", "Maria Montaña", "mariamontaña@viajeaventura.com","user123", "2023-01-02"]
    ]

    #Hash passwords
    for role_name, name, email, password, registration_date in users_to_seed:
        existing_user = user_dao.get_by_email(email)
        if existing_user is None:
            role = RoleDAO().get_by_name(role_name)
            if role is None:
                raise ValueError(
                    f"No se encontró el rol '{role_name}' para crear el usuario inicial."
                )
            password_hash = bcrypt.hashpw(
                password.encode("utf-8"), bcrypt.gensalt()
            ).decode("utf-8")
            new_user = User(
                None, role.id, name, email, password_hash, registration_date
            )
            user_dao.create(new_user)


