# Viajes Aventura

Aplicación de consola para administrar destinos y paquetes turísticos, registrar
clientes y gestionar reservas.

## Funcionalidades

- Inicio y cierre de sesión para administradores y clientes.
- Registro de clientes con validación de datos y contraseñas cifradas.
- Administración de destinos: crear, listar, buscar, modificar y eliminar.
- Filtros de destinos por país y estado.
- Confirmación antes de eliminar un destino; se bloquea si tiene reservas
  vigentes.
- Administración de paquetes con uno o más destinos, fechas, cupos, impuestos y
  cargos adicionales, clasificados como Aventura, Cultural o Descanso.
- Cálculo del costo del paquete y consulta de cupos disponibles para una fecha.
- Reserva de paquetes con pasajeros identificados, código de confirmación y
  descuento transaccional de cupos.
- Actualización de etapas del viaje por parte del administrador, con fecha,
  responsable e historial visible para el cliente.
- Consulta administrativa de reservas y pasajeros, con filtros por paquete,
  fechas del viaje y estado de la reserva.
- Consulta del historial de reservas, pasajeros y etapas del viaje.
- Consulta y modificación de la ficha del cliente, incluyendo nombre, correo
  electrónico y contraseña.
- Consulta administrativa de las fichas y roles de todos los usuarios, con
  opción de promover cuentas de `User` a `Admin`.
- Persistencia configurable para SQLite o MySQL/MariaDB.

## Estructura del proyecto

```text
Viaje_Aventura/
├── .env.example
├── README.md
├── requirements.txt
├── docs/
│   ├── Modelo fisico y requerimientos.pdf
│   └── ia.txt
├── src/
│   ├── main.py
│   ├── domain/
│   │   ├── booking.py
│   │   ├── destination.py
│   │   ├── package.py
│   │   ├── package_destination.py
│   │   ├── role.py
│   │   └── user.py
│   ├── persistance/
│   │   ├── auth_service.py
│   │   ├── booking_dao.py
│   │   ├── connection.py
│   │   ├── create_db.py
│   │   ├── destination_dao.py
│   │   ├── package_dao.py
│   │   ├── package_destination_dao.py
│   │   ├── role_dao.py
│   │   ├── seed_db.py
│   │   └── user_dao.py
│   └── presentation/
│       ├── admin_menu.py
│       ├── destination_menu.py
│       ├── login_menu.py
│       ├── menu_input.py
│       ├── package_menu.py
│       ├── reservation_menu.py
│       ├── stage_menu.py
│       └── user_menu.py
```

## Modelo de datos

El esquema de `src/persistance/create_db.py` crea estas ocho tablas:

| Tabla | Propósito |
| --- | --- |
| `role` | Nombre y descripción del rol de un usuario. |
| `user` | Rol, nombre, correo, contraseña almacenada como hash y fecha de registro. |
| `destination` | Nombre, país, descripción, precio base y estado de un destino. |
| `package` | Nombre, tipo (Aventura, Cultural o Descanso), fechas, cupos, impuestos, cargos adicionales y costo total. |
| `package_destination` | Destinos incluidos en paquetes, con lugar, fechas de visita y estado. |
| `booking` | Usuario, paquete, código, cantidad de cupos, costo, fecha y estado de la reserva. |
| `booking_passenger` | Pasajeros asociados a cada reserva. |
| `package_destination_history` | Cambios de estado de las etapas, con fecha y administrador responsable. |

Las claves foráneas mantienen la relación entre usuarios y roles, paquetes y
destinos, y reservas con sus usuarios y paquetes.

## Requisitos

- Python 3.10 o posterior.
- Dependencias incluidas en `requirements.txt`.
- SQLite para desarrollo local o MySQL/MariaDB.

## Instalación

Desde la carpeta raíz del proyecto, copia y pega estos comandos en PowerShell
para crear y activar el entorno virtual e instalar los requisitos:

```powershell
python -m venv .venv
source .venv/Scripts/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

En macOS o Linux:

```bash
source .venv/bin/activate
pip install -r requirements.txt
```

Para salirse

```powershell
deactivate
```

## Configuración de la base de datos

Crea un archivo `.env` en la carpeta raíz. Puedes usar `.env.example` como
referencia.

Para SQLite:

```env
DB_ENGINE=sqlite
DB_NAME=viajeaventura.db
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
utiliza `viajeaventura.db`.

## Ejecución

Para crear las tablas, cargar los roles y usuarios iniciales, e iniciar sesión:

```powershell
python src\main.py
```

El administrador puede gestionar destinos y paquetes, y actualizar las etapas
de los viajes. Al crear un paquete, selecciona su tipo: Aventura, Cultural o
Descanso. Los clientes pueden consultar la oferta, elegir uno de esos tipos y
reservar paquetes indicando los nombres de sus pasajeros, además de revisar el historial
de reservas y etapas. Selecciona `0` en el menú correspondiente para cerrar
sesión o salir. Durante los formularios también puedes ingresar `0` para
cancelar y salir del menú actual. Los avisos de validación se muestran junto al
campo que se está corrigiendo, sin acumular mensajes anteriores en la terminal.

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
