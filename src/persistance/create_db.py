from persistance.connection import open_connection, get_engine


def create_tables():
    connection = None
    try:
        connection = open_connection()
        cursor = connection.cursor()

        if get_engine() == "sqlite":
            cursor.execute("PRAGMA foreign_keys = ON;")

            sql_role = '''
                CREATE TABLE IF NOT EXISTS role (
                    role_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL UNIQUE,
                    description TEXT
                )
            '''
            sql_user = '''
                CREATE TABLE IF NOT EXISTS user (
                    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    role_id INTEGER NOT NULL,
                    name TEXT NOT NULL,
                    email TEXT NOT NULL UNIQUE,
                    password_hash TEXT NOT NULL,
                    registration_date DATE NOT NULL,
                    FOREIGN KEY (role_id) REFERENCES role(role_id)
                )
            '''
            sql_package = '''
                CREATE TABLE IF NOT EXISTS package (
                    package_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    start_date DATE NOT NULL,
                    end_date DATE NOT NULL,
                    total_spots INTEGER NOT NULL,
                    available_spots INTEGER NOT NULL,
                    tax_pct REAL NOT NULL,
                    additional_fees REAL,
                    total_cost REAL NOT NULL,
                    package_type TEXT NOT NULL DEFAULT 'Aventura'
                )
            '''
            sql_destination = '''
                CREATE TABLE IF NOT EXISTS destination (
                    destination_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    country TEXT NOT NULL,
                    description TEXT,
                    base_price REAL NOT NULL,
                    status TEXT NOT NULL
                )
            '''
            sql_package_destination = '''
                CREATE TABLE IF NOT EXISTS package_destination (
                    package_id INTEGER NOT NULL,
                    destination_id INTEGER NOT NULL,
                    place TEXT NOT NULL,
                    visit_start_date DATE NOT NULL,
                    visit_end_date DATE NOT NULL,
                    status TEXT NOT NULL,
                    PRIMARY KEY (package_id, destination_id),
                    FOREIGN KEY (package_id) REFERENCES package(package_id),
                    FOREIGN KEY (destination_id) REFERENCES destination(destination_id)
                )
            '''
            sql_booking = '''
                CREATE TABLE IF NOT EXISTS booking (
                    booking_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    package_id INTEGER NOT NULL,
                    booking_code TEXT NOT NULL,
                    spot_quantity INTEGER NOT NULL,
                    total_cost REAL NOT NULL,
                    booking_date DATETIME NOT NULL,
                    status TEXT NOT NULL,
                    FOREIGN KEY (user_id) REFERENCES user(user_id),
                    FOREIGN KEY (package_id) REFERENCES package(package_id)
                )
            '''
            sql_booking_passenger = '''
                CREATE TABLE IF NOT EXISTS booking_passenger (
                    passenger_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    booking_id INTEGER NOT NULL,
                    name TEXT NOT NULL,
                    FOREIGN KEY (booking_id) REFERENCES booking(booking_id)
                )
            '''
            sql_package_destination_history = '''
                CREATE TABLE IF NOT EXISTS package_destination_history (
                    history_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    package_id INTEGER NOT NULL,
                    destination_id INTEGER NOT NULL,
                    previous_status TEXT NOT NULL,
                    new_status TEXT NOT NULL,
                    changed_at DATETIME NOT NULL,
                    admin_user_id INTEGER NOT NULL,
                    FOREIGN KEY (admin_user_id) REFERENCES user(user_id)
                )
            '''
        else:
            sql_role = '''
                CREATE TABLE IF NOT EXISTS role (
                    role_id INT PRIMARY KEY AUTO_INCREMENT,
                    name VARCHAR(50) NOT NULL UNIQUE,
                    description VARCHAR(255)
                )
            '''
            sql_user = '''
                CREATE TABLE IF NOT EXISTS user (
                    user_id INT PRIMARY KEY AUTO_INCREMENT,
                    role_id INT NOT NULL,
                    name VARCHAR(100) NOT NULL,
                    email VARCHAR(100) NOT NULL UNIQUE,
                    password_hash VARCHAR(255) NOT NULL,
                    registration_date DATE NOT NULL,
                    FOREIGN KEY (role_id) REFERENCES role(role_id)
                )
            '''
            sql_package = '''
                CREATE TABLE IF NOT EXISTS package (
                    package_id INT PRIMARY KEY AUTO_INCREMENT,
                    name VARCHAR(100) NOT NULL,
                    start_date DATE NOT NULL,
                    end_date DATE NOT NULL,
                    total_spots INT NOT NULL,
                    available_spots INT NOT NULL,
                    tax_pct DECIMAL(4,2) NOT NULL,
                    additional_fees DECIMAL(10,2),
                    total_cost DECIMAL(10,2) NOT NULL,
                    package_type VARCHAR(20) NOT NULL DEFAULT 'Aventura'
                )
            '''
            sql_destination = '''
                CREATE TABLE IF NOT EXISTS destination (
                    destination_id INT PRIMARY KEY AUTO_INCREMENT,
                    name VARCHAR(100) NOT NULL,
                    country VARCHAR(50) NOT NULL,
                    description TEXT,
                    base_price DECIMAL(10,2) NOT NULL,
                    status VARCHAR(10) NOT NULL
                )
            '''
            sql_package_destination = '''
                CREATE TABLE IF NOT EXISTS package_destination (
                    package_id INT NOT NULL,
                    destination_id INT NOT NULL,
                    place VARCHAR(100) NOT NULL,
                    visit_start_date DATE NOT NULL,
                    visit_end_date DATE NOT NULL,
                    status VARCHAR(20) NOT NULL,
                    PRIMARY KEY (package_id, destination_id),
                    FOREIGN KEY (package_id) REFERENCES package(package_id),
                    FOREIGN KEY (destination_id) REFERENCES destination(destination_id)
                )
            '''
            sql_booking = '''
                CREATE TABLE IF NOT EXISTS booking (
                    booking_id INT PRIMARY KEY AUTO_INCREMENT,
                    user_id INT NOT NULL,
                    package_id INT NOT NULL,
                    booking_code VARCHAR(20) NOT NULL,
                    spot_quantity INT NOT NULL,
                    total_cost DECIMAL(10,2) NOT NULL,
                    booking_date DATETIME NOT NULL,
                    status VARCHAR(20) NOT NULL,
                    FOREIGN KEY (user_id) REFERENCES user(user_id),
                    FOREIGN KEY (package_id) REFERENCES package(package_id)
                )
            '''
            sql_booking_passenger = '''
                CREATE TABLE IF NOT EXISTS booking_passenger (
                    passenger_id INT PRIMARY KEY AUTO_INCREMENT,
                    booking_id INT NOT NULL,
                    name VARCHAR(100) NOT NULL,
                    FOREIGN KEY (booking_id) REFERENCES booking(booking_id)
                )
            '''
            sql_package_destination_history = '''
                CREATE TABLE IF NOT EXISTS package_destination_history (
                    history_id INT PRIMARY KEY AUTO_INCREMENT,
                    package_id INT NOT NULL,
                    destination_id INT NOT NULL,
                    previous_status VARCHAR(20) NOT NULL,
                    new_status VARCHAR(20) NOT NULL,
                    changed_at DATETIME NOT NULL,
                    admin_user_id INT NOT NULL,
                    FOREIGN KEY (admin_user_id) REFERENCES user(user_id)
                )
            '''

        cursor.execute(sql_role)
        cursor.execute(sql_user)
        cursor.execute(sql_package)
        cursor.execute(sql_destination)
        cursor.execute(sql_package_destination)
        cursor.execute(sql_booking)
        cursor.execute(sql_booking_passenger)
        cursor.execute(sql_package_destination_history)

        if get_engine() == "sqlite":
            cursor.execute("PRAGMA table_info(package)")
            package_columns = cursor.fetchall()
            has_package_type = False
            for column in package_columns:
                if column[1] == "package_type":
                    has_package_type = True
                    break
            if not has_package_type:
                cursor.execute(
                    """
                    ALTER TABLE package
                    ADD COLUMN package_type TEXT NOT NULL DEFAULT 'Aventura'
                    """
                )
        else:
            cursor.execute("SHOW COLUMNS FROM package LIKE 'package_type'")
            if cursor.fetchone() is None:
                cursor.execute(
                    """
                    ALTER TABLE package
                    ADD COLUMN package_type VARCHAR(20) NOT NULL DEFAULT 'Aventura'
                    """
                )

        cursor.execute(
            """
            UPDATE package_destination
            SET status = 'pending'
            WHERE status = 'planned'
            """
        )

        connection.commit()

    except Exception:
        if connection is not None:
            connection.rollback()
        raise

    finally:
        if connection is not None:
            connection.close()


if __name__ == "__main__":
    create_tables()
    print("Base de datos preparada correctamente.")