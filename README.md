# Viajes Aventura

Proyecto para apoyar la gestión de reservas turísticas de **Viajes Aventura**.
Incluye el esquema de base de datos, clases de dominio y operaciones de
persistencia para algunas entidades del sistema.

## Estado actual

El proyecto incluye:

- Conexión configurable para SQLite o MySQL/MariaDB.
- Creación de tablas para roles, usuarios, destinos, paquetes y reservas.
- Clases de dominio para roles, usuarios, destinos, paquetes, reservas y la
  relación entre paquetes y destinos.
- Operaciones CRUD para roles, usuarios y destinos.
- Un menú de consola para crear, listar, buscar, actualizar y eliminar destinos.
  La eliminación solicita confirmación antes de borrar.

Los menús para usuarios, roles, paquetes y reservas todavía están pendientes.
También falta completar las operaciones de persistencia para paquetes, reservas
y la relación entre paquetes y destinos.

## Estructura del proyecto

```text
Viaje_Aventura/
├── .env.example
├── README.md
├── requirements.txt
├── docs/
│   ├── Modelo fisico y requerimientos.pdf
│   └── ia.txt
└── src/
    ├── main.py
    ├── domain/
    │   ├── booking.py
    │   ├── destination.py
    │   ├── package.py
    │   ├── package_destination.py
    │   ├── role.py
    │   └── user.py
    ├── persistance/
    │   ├── booking_dao.py
    │   ├── connection.py
    │   ├── create_db.py
    │   ├── destination_dao.py
    │   ├── package_dao.py
    │   ├── package_destination_dao.py
    │   ├── role_dao.py
    │   ├── seed_db.py
    │   └── user_dao.py
    └── presentation/
        └── destination_menu.py
```

## Modelo de datos

El esquema de `src/persistance/create_db.py` crea estas seis tablas:

| Tabla | Propósito |
| --- | --- |
| `role` | Nombre y descripción del rol de un usuario. |
| `user` | Rol, nombre, correo, contraseña almacenada como hash y fecha de registro. |
| `destination` | Nombre, país, descripción, precio base y estado de un destino. |
| `package` | Nombre, fechas, cupos, impuestos, cargos adicionales y costo total. |
| `package_destination` | Destinos incluidos en paquetes, con lugar, fechas de visita y estado. |
| `booking` | Usuario, paquete, código, cantidad de cupos, costo, fecha y estado de la reserva. |

Las claves foráneas mantienen la relación entre usuarios y roles, paquetes y
destinos, y reservas con sus usuarios y paquetes.

## Requisitos

- Python 3.10 o posterior.
- Dependencias incluidas en `requirements.txt`.
- SQLite para desarrollo local o MySQL/MariaDB.

## Instalación

Desde la carpeta raíz del proyecto, crea un entorno virtual:

```powershell
python -m venv .venv
```

En Windows, actívalo e instala las dependencias:

```powershell
.\.venv\Scripts\activate
pip install -r requirements.txt
```

En macOS o Linux:

```bash
source .venv/bin/activate
pip install -r requirements.txt
```

## Configuración de la base de datos

Crea un archivo `.env` en la carpeta raíz. Puedes usar `.env.example` como
referencia.

Para SQLite:

```env
DB_ENGINE=sqlite
DB_NAME=ecotech.db
```

Para MySQL/MariaDB:

```env
DB_ENGINE=mysql
DB_HOST=localhost
DB_PORT=3306
DB_USER=tu_usuario
DB_PASSWORD=tu_contraseña
DB_NAME=viajes_aventura
```

Si no defines `DB_ENGINE`, se utiliza SQLite. Si tampoco defines `DB_NAME`, se
utiliza `ecotech.db`.

## Ejecución

Para crear las tablas e iniciar el menú de destinos:

```powershell
python src\main.py
```

En el menú puedes crear, listar, buscar, actualizar y eliminar destinos.
Selecciona `0` para salir. Antes de eliminar un destino, el programa pide
confirmación.

También puedes crear o comprobar el esquema sin abrir el menú:

```powershell
python src\persistance\create_db.py
```

## Trabajo con ramas

Clona el repositorio y entra en su carpeta:

```bash
git clone https://github.com/felipecortes77/Viaje_Aventura.git
cd Viaje_Aventura
```

Antes de comenzar un cambio, actualiza `main` y crea una rama:

```bash
git switch main
git pull origin main
git switch -c tipo/descripcion-corta
```

Usa el prefijo adecuado para el cambio:

- `feature/`: agregar una funcionalidad.
- `fix/`: corregir un error.
- `docs/`: actualizar la documentación.

Guarda y publica tus cambios:

```bash
git status
git diff
git add nombre-del-archivo
git commit -m "tipo: descripción del cambio"
git push -u origin tipo/descripcion-corta
```

Después, crea un Pull Request en GitHub con `main` como rama base. Una persona
con permisos debe revisar y aprobar los cambios antes de fusionarlos.

## Dependencias principales

- `python-dotenv`: carga la configuración desde `.env`.
- `PyMySQL`: permite conectarse a MySQL/MariaDB.
- `bcrypt`: disponible para el manejo de contraseñas seguras.
