import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path


class BaseDatos:
    def __init__(self, host=None, user=None, password=None, database=None, db_type=None):
        self.db_type = (db_type or os.getenv("DB_TYPE", "sqlite")).lower()
        self.host = host or os.getenv("DB_HOST", "127.0.0.1")
        self.user = user or os.getenv("DB_USER", "")
        self.password = password or os.getenv("DB_PASSWORD", "")
        self.database = database or os.getenv("DB_NAME", "inventario.db")
        self.conexion = None
        self._en_transaccion = False

    def conectar(self):
        if self.conexion is not None:
            return self.conexion
        if self.db_type == "mysql":
            try:
                import mysql.connector
            except ImportError as exc:
                raise RuntimeError("Instale mysql-connector-python para usar MySQL") from exc
            self.conexion = mysql.connector.connect(
                host=self.host, user=self.user, password=self.password,
                database=self.database, autocommit=False,
            )
        else:
            path = Path(self.database)
            if not path.is_absolute():
                path = Path(__file__).resolve().parents[2] / path
            path.parent.mkdir(parents=True, exist_ok=True)
            self.conexion = sqlite3.connect(str(path), timeout=5)
            self.conexion.row_factory = sqlite3.Row
            self.conexion.execute("PRAGMA foreign_keys = ON")
        return self.conexion

    def desconectar(self):
        if self.conexion is not None:
            self.conexion.close()
            self.conexion = None

    def prepararSQL(self, sql):
        return sql if self.db_type == "sqlite" else sql.replace("?", "%s")

    def ejecutarConsulta(self, sql, params=None):
        conexion = self.conectar()
        cursor = conexion.cursor()
        cursor.execute(self.prepararSQL(sql), tuple(params or []))
        if sql.strip().upper().startswith(("INSERT", "UPDATE", "DELETE")) and not self._en_transaccion:
            conexion.commit()
        return cursor

    def obtenerFilas(self, sql, params=None):
        cursor = self.ejecutarConsulta(sql, params)
        filas = cursor.fetchall()
        if self.db_type == "sqlite":
            return [dict(fila) for fila in filas]
        columnas = [descripcion[0] for descripcion in cursor.description]
        return [dict(zip(columnas, fila)) for fila in filas]

    def obtenerUno(self, sql, params=None):
        cursor = self.ejecutarConsulta(sql, params)
        fila = cursor.fetchone()
        if fila is None:
            return None
        if self.db_type == "sqlite":
            return dict(fila)
        columnas = [descripcion[0] for descripcion in cursor.description]
        return dict(zip(columnas, fila))

    @contextmanager
    def transaccion(self):
        conexion = self.conectar()
        self._en_transaccion = True
        try:
            yield conexion
            conexion.commit()
        except Exception:
            conexion.rollback()
            raise
        finally:
            self._en_transaccion = False

    def crearEsquema(self):
        if self.db_type != "sqlite":
            conexion = self.conectar()
            conexion.cursor().execute("""
                CREATE TABLE IF NOT EXISTS proveedor (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    nombre VARCHAR(255) NOT NULL,
                    contacto VARCHAR(255) NOT NULL DEFAULT ''
                ) ENGINE=InnoDB
            """)
            conexion.cursor().execute("""
                CREATE TABLE IF NOT EXISTS producto (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    nombre VARCHAR(255) NOT NULL,
                    codigo_barra VARCHAR(255) NOT NULL UNIQUE,
                    precio DECIMAL(12,2) NOT NULL DEFAULT 0
                ) ENGINE=InnoDB
            """)
            conexion.cursor().execute("""
                CREATE TABLE IF NOT EXISTS bodega (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    nombre VARCHAR(255) NOT NULL,
                    ubicacion VARCHAR(255) NOT NULL DEFAULT ''
                ) ENGINE=InnoDB
            """)
            conexion.cursor().execute("""
                CREATE TABLE IF NOT EXISTS seccion_bodega (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    bodega_id INT NOT NULL,
                    nombre VARCHAR(255) NOT NULL,
                    UNIQUE(bodega_id, nombre),
                    FOREIGN KEY (bodega_id) REFERENCES bodega(id) ON DELETE CASCADE
                ) ENGINE=InnoDB
            """)
            conexion.cursor().execute("""
                CREATE TABLE IF NOT EXISTS producto_proveedor (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    producto_id INT NOT NULL,
                    proveedor_id INT NOT NULL,
                    costo DECIMAL(12,2) NOT NULL DEFAULT 0,
                    moneda VARCHAR(10) NOT NULL DEFAULT 'USD',
                    UNIQUE(producto_id, proveedor_id),
                    FOREIGN KEY (producto_id) REFERENCES producto(id) ON DELETE CASCADE,
                    FOREIGN KEY (proveedor_id) REFERENCES proveedor(id) ON DELETE CASCADE
                ) ENGINE=InnoDB
            """)
            conexion.cursor().execute("""
                CREATE TABLE IF NOT EXISTS movimiento_stock (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    tipo_movimiento VARCHAR(30) NOT NULL,
                    fecha VARCHAR(50) NOT NULL,
                    origen_bodega_id INT NULL,
                    destino_bodega_id INT NULL,
                    FOREIGN KEY (origen_bodega_id) REFERENCES bodega(id),
                    FOREIGN KEY (destino_bodega_id) REFERENCES bodega(id)
                ) ENGINE=InnoDB
            """)
            conexion.cursor().execute("""
                CREATE TABLE IF NOT EXISTS stock (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    producto_id INT NOT NULL,
                    seccion_bodega_id INT NOT NULL,
                    cantidad INT NOT NULL DEFAULT 0,
                    UNIQUE(producto_id, seccion_bodega_id),
                    FOREIGN KEY (producto_id) REFERENCES producto(id) ON DELETE CASCADE,
                    FOREIGN KEY (seccion_bodega_id) REFERENCES seccion_bodega(id) ON DELETE CASCADE
                ) ENGINE=InnoDB
            """)
            conexion.cursor().execute("""
                CREATE TABLE IF NOT EXISTS detalle_movimiento_stock (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    movimiento_id INT NOT NULL,
                    stock_id INT NOT NULL,
                    cantidad INT NOT NULL,
                    FOREIGN KEY (movimiento_id) REFERENCES movimiento_stock(id) ON DELETE CASCADE,
                    FOREIGN KEY (stock_id) REFERENCES stock(id)
                ) ENGINE=InnoDB
            """)
            conexion.commit()
            return
        conexion = self.conectar()
        conexion.executescript("""
        CREATE TABLE IF NOT EXISTS proveedor (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            contacto TEXT NOT NULL DEFAULT ''
        );
        CREATE TABLE IF NOT EXISTS producto (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            codigo_barra TEXT UNIQUE NOT NULL,
            precio REAL NOT NULL DEFAULT 0
        );
        CREATE TABLE IF NOT EXISTS producto_proveedor (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            producto_id INTEGER NOT NULL REFERENCES producto(id) ON DELETE CASCADE,
            proveedor_id INTEGER NOT NULL REFERENCES proveedor(id) ON DELETE CASCADE,
            costo REAL NOT NULL DEFAULT 0,
            moneda TEXT NOT NULL DEFAULT 'USD',
            UNIQUE(producto_id, proveedor_id)
        );
        CREATE TABLE IF NOT EXISTS bodega (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            ubicacion TEXT NOT NULL DEFAULT ''
        );
        CREATE TABLE IF NOT EXISTS seccion_bodega (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            bodega_id INTEGER NOT NULL REFERENCES bodega(id) ON DELETE CASCADE,
            nombre TEXT NOT NULL,
            UNIQUE(bodega_id, nombre)
        );
        CREATE TABLE IF NOT EXISTS movimiento_stock (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tipo_movimiento TEXT NOT NULL,
            fecha TEXT NOT NULL,
            origen_bodega_id INTEGER REFERENCES bodega(id),
            destino_bodega_id INTEGER REFERENCES bodega(id)
        );
        CREATE TABLE IF NOT EXISTS stock (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            producto_id INTEGER NOT NULL REFERENCES producto(id) ON DELETE CASCADE,
            seccion_bodega_id INTEGER NOT NULL REFERENCES seccion_bodega(id) ON DELETE CASCADE,
            cantidad INTEGER NOT NULL DEFAULT 0 CHECK(cantidad >= 0),
            UNIQUE(producto_id, seccion_bodega_id)
        );
        CREATE TABLE IF NOT EXISTS detalle_movimiento_stock (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            movimiento_id INTEGER NOT NULL REFERENCES movimiento_stock(id) ON DELETE CASCADE,
            stock_id INTEGER NOT NULL REFERENCES stock(id),
            cantidad INTEGER NOT NULL
        );
        """)