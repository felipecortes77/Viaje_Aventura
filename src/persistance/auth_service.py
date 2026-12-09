import re
import sqlite3
from datetime import date

import bcrypt
import pymysql

from domain.user import User
from persistance.role_dao import RoleDAO
from persistance.user_dao import UserDAO


class AuthenticationError(Exception):
    pass


class AuthenticationValidationError(AuthenticationError, ValueError):
    pass


class AuthenticationPersistenceError(AuthenticationError, RuntimeError):
    pass


def _validate_name(name):
    if not isinstance(name, str) or not name.strip() or len(name.strip()) > 100:
        raise AuthenticationValidationError(
            "El nombre es obligatorio y no puede superar 100 caracteres."
        )
    return name.strip()


def _normalize_email(email):
    if isinstance(email, str):
        email = email.strip().lower()
    else:
        email = ""
    if len(email) > 100 or not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        raise AuthenticationValidationError("Ingresa un correo electrónico válido.")
    return email


def _validate_password(password):
    if not isinstance(password, str) or len(password.encode("utf-8")) < 8:
        raise AuthenticationValidationError(
            "La contraseña debe tener al menos 8 caracteres."
        )
    if len(password.encode("utf-8")) > 72:
        raise AuthenticationValidationError(
            "La contraseña no puede superar 72 bytes."
        )


def register_user(name, email, password):
    name = _validate_name(name)
    email = _normalize_email(email)
    _validate_password(password)

    user_dao = UserDAO()
    try:
        if user_dao.get_by_email(email) is not None:
            raise AuthenticationValidationError(
                "Ya existe una cuenta con ese correo."
            )

        role = RoleDAO().get_by_name("User")
        if role is None:
            raise AuthenticationPersistenceError(
                "No está configurado el rol de cliente."
            )

        password_hash = bcrypt.hashpw(
            password.encode("utf-8"), bcrypt.gensalt()
        ).decode("utf-8")
        user = User(
            None,
            role.id,
            name,
            email,
            password_hash,
            date.today().isoformat(),
        )
        return user_dao.create(user)
    except AuthenticationError:
        raise
    except (sqlite3.Error, pymysql.MySQLError) as error:
        raise AuthenticationPersistenceError(
            "No se pudo crear la cuenta."
        ) from error


def update_user_profile(user, name=None, email=None, password=None):
    if name is None and email is None and password is None:
        raise AuthenticationValidationError(
            "Indica al menos un dato para actualizar."
        )

    if name is not None:
        name = _validate_name(name)
    else:
        name = user.name

    if email is not None:
        email = _normalize_email(email)
    else:
        email = user.email

    if password is not None:
        _validate_password(password)
        password_hash = bcrypt.hashpw(
            password.encode("utf-8"), bcrypt.gensalt()
        ).decode("utf-8")
    else:
        password_hash = user.password_hash

    user_dao = UserDAO()
    try:
        if email != user.email:
            existing_user = user_dao.get_by_email(email)
            if existing_user is not None and existing_user.id != user.id:
                raise AuthenticationValidationError(
                    "Ya existe una cuenta con ese correo."
                )

        updated_user = User(
            user.id,
            user.role_id,
            name,
            email,
            password_hash,
            user.registration_date,
        )
        if not user_dao.update(updated_user):
            raise AuthenticationPersistenceError(
                "No se encontró la cuenta que deseas actualizar."
            )
        return updated_user
    except AuthenticationError:
        raise
    except (sqlite3.Error, pymysql.MySQLError) as error:
        raise AuthenticationPersistenceError(
            "No se pudo actualizar la ficha."
        ) from error


def get_user_profiles():
    try:
        return UserDAO().get_all_profiles()
    except (sqlite3.Error, pymysql.MySQLError) as error:
        raise AuthenticationPersistenceError(
            "No se pudieron consultar las fichas de usuario."
        ) from error


def promote_user_to_admin(user_id):
    if isinstance(user_id, bool) or not isinstance(user_id, int) or user_id <= 0:
        raise AuthenticationValidationError(
            "El ID del usuario debe ser un entero positivo."
        )

    user_dao = UserDAO()
    role_dao = RoleDAO()
    try:
        user = user_dao.get_by_id(user_id)
        if user is None:
            raise AuthenticationValidationError(
                "No se encontró el usuario seleccionado."
            )

        user_role = role_dao.get_by_name("User")
        admin_role = role_dao.get_by_name("Admin")
        if user_role is None or admin_role is None:
            raise AuthenticationPersistenceError(
                "No están configurados los roles de usuario y administrador."
            )
        if user.role_id != user_role.id:
            raise AuthenticationValidationError(
                "Solo se pueden promover cuentas con rol User."
            )
        if not user_dao.update_role(user_id, user_role.id, admin_role.id):
            raise AuthenticationValidationError(
                "La cuenta ya no tiene el rol User y no puede promoverse."
            )
    except AuthenticationError:
        raise
    except (sqlite3.Error, pymysql.MySQLError) as error:
        raise AuthenticationPersistenceError(
            "No se pudo cambiar el rol del usuario."
        ) from error


def authenticate_user(email, password):
    if not isinstance(email, str) or not isinstance(password, str):
        return None

    try:
        user = UserDAO().get_by_email(email.strip().lower())
        if user is None:
            return None
        password_matches = bcrypt.checkpw(
            password.encode("utf-8"), user.password_hash.encode("utf-8")
        )
        if password_matches:
            return user
        return None
    except ValueError:
        return None
    except (sqlite3.Error, pymysql.MySQLError) as error:
        raise AuthenticationPersistenceError(
            "No se pudo iniciar sesión."
        ) from error
