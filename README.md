# Sistema de Inventario

Aplicación de escritorio en Python y Tkinter para gestionar el inventario.

## Instalación

Requiere Python 3.10 o superior y MySQL.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

En Windows, activa el entorno con `.venv\Scripts\activate`.

## Configuración de la base de datos

Crea una base de datos MySQL vacía y carga el esquema:

```sql
CREATE DATABASE inventario
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;
```

```bash
mysql -u USUARIO -p inventario < schema.sql
```

Al iniciar la aplicación, registra un usuario desde la pantalla de inicio de
sesión. Las contraseñas se almacenan usando hashes scrypt con sal aleatoria; no
se guardan en texto plano.

Opcionalmente, puedes cargar datos de ejemplo con:

```bash
mysql -u USUARIO -p inventario < datos_prueba.sql
```

## Archivo `.env`

Coloca un archivo `.env` en la raíz del proyecto con este formato:

```dotenv
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=usuario
MYSQL_PASSWORD=contraseña
MYSQL_DATABASE=inventario
```

No subas `.env` al repositorio.

## Ejecución

```bash
python main.py
```

Al iniciar, la aplicación solicita autenticación:

- Usuario: `admin`
- Contraseña: `1130`

La aplicación compara hashes de las credenciales; la contraseña no se almacena
como texto plano.
