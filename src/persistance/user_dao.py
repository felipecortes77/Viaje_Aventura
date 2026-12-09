from typing import List, Optional

from domain.user import User
from persistance.connection import open_connection, prefix_sql


class UserDAO:
    @staticmethod
    def _to_user(row) -> User:
        return User(
            row[0],
            row[1],
            row[2],
            row[3],
            row[4],
            str(row[5]),
        )

    def create(self, user: User) -> User:
        placeholder = prefix_sql()
        connection = open_connection()
        try:
            cursor = connection.cursor()
            cursor.execute(
                f"INSERT INTO user "
                f"(role_id, name, email, password_hash, registration_date) "
                f"VALUES ({placeholder}, {placeholder}, {placeholder}, {placeholder}, {placeholder})",
                (
                    user.role_id,
                    user.name,
                    user.email,
                    user.password_hash,
                    user.registration_date,
                ),
            )
            user_id = cursor.lastrowid
            connection.commit()
            return User(
                user_id,
                user.role_id,
                user.name,
                user.email,
                user.password_hash,
                user.registration_date,
            )
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def get_by_id(self, user_id: int) -> Optional[User]:
        placeholder = prefix_sql()
        connection = open_connection()
        try:
            cursor = connection.cursor()
            cursor.execute(
                f"SELECT user_id, role_id, name, email, password_hash, registration_date "
                f"FROM user WHERE user_id = {placeholder}",
                (user_id,),
            )
            row = cursor.fetchone()
            if row is None:
                return None
            return self._to_user(row)
        finally:
            connection.close()

    def get_by_role_id(self, role_id: int) -> List[User]:
        placeholder = prefix_sql()
        connection = open_connection()
        try:
            cursor = connection.cursor()
            cursor.execute(
                f"SELECT user_id, role_id, name, email, password_hash, registration_date "
                f"FROM user WHERE role_id = {placeholder}",
                (role_id,),
            )
            users = []
            for row in cursor.fetchall():
                users.append(self._to_user(row))
            return users
        finally:
            connection.close()

    def get_by_email(self, email: str) -> Optional[User]:
        placeholder = prefix_sql()
        connection = open_connection()
        try:
            cursor = connection.cursor()
            cursor.execute(
                f"SELECT user_id, role_id, name, email, password_hash, registration_date "
                f"FROM user WHERE email = {placeholder}",
                (email,),
            )
            row = cursor.fetchone()
            if row is None:
                return None
            return self._to_user(row)
        finally:
            connection.close()

    def get_all(self) -> List[User]:
        connection = open_connection()
        try:
            cursor = connection.cursor()
            cursor.execute(
                "SELECT user_id, role_id, name, email, password_hash, registration_date "
                "FROM user ORDER BY user_id"
            )
            users = []
            for row in cursor.fetchall():
                users.append(self._to_user(row))
            return users
        finally:
            connection.close()

    def get_all_profiles(self):
        connection = open_connection()
        try:
            cursor = connection.cursor()
            cursor.execute(
                "SELECT u.user_id, u.name, u.email, u.registration_date, r.name "
                "FROM user u JOIN role r ON r.role_id = u.role_id "
                "ORDER BY u.user_id"
            )
            return cursor.fetchall()
        finally:
            connection.close()

    def update_role(self, user_id: int, current_role_id: int, new_role_id: int) -> bool:
        placeholder = prefix_sql()
        connection = open_connection()
        try:
            cursor = connection.cursor()
            cursor.execute(
                f"UPDATE user SET role_id = {placeholder} "
                f"WHERE user_id = {placeholder} AND role_id = {placeholder}",
                (new_role_id, user_id, current_role_id),
            )
            updated = cursor.rowcount > 0
            connection.commit()
            return updated
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def update(self, user: User) -> bool:
        placeholder = prefix_sql()
        connection = open_connection()
        try:
            cursor = connection.cursor()
            cursor.execute(
                f"UPDATE user SET role_id = {placeholder}, name = {placeholder}, "
                f"email = {placeholder}, password_hash = {placeholder}, "
                f"registration_date = {placeholder} WHERE user_id = {placeholder}",
                (
                    user.role_id,
                    user.name,
                    user.email,
                    user.password_hash,
                    user.registration_date,
                    user.id,
                ),
            )
            updated = cursor.rowcount > 0
            connection.commit()
            return updated
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def delete(self, user_id: int) -> bool:
        placeholder = prefix_sql()
        connection = open_connection()
        try:
            cursor = connection.cursor()
            cursor.execute(
                f"DELETE FROM user WHERE user_id = {placeholder}",
                (user_id,),
            )
            deleted = cursor.rowcount > 0
            connection.commit()
            return deleted
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()