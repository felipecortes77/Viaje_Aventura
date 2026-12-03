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


def register_user(name, email, password):
    if not isinstance(name, str) or not name.strip() or len(name.strip()) > 100:
        raise AuthenticationValidationError(
            "El nombre es obligatorio y no puede superar 100 caracteres."
        )

    if isinstance(email, str):
        email = email.strip().lower()
    else:
        email = ""
    if len(email) > 100 or not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        raise AuthenticationValidationError("Ingresa un correo electrónico válido.")

    if not isinstance(password, str) or len(password.encode("utf-8")) < 8:
        raise AuthenticationValidationError(
            "La contraseña debe tener al menos 8 caracteres."
        )
    if len(password.encode("utf-8")) > 72:
        raise AuthenticationValidationError(
            "La contraseña no puede superar 72 bytes."
        )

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
            name.strip(),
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
