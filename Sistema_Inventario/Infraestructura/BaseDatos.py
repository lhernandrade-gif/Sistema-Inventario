import os
from collections.abc import Callable
from pathlib import Path
from typing import Any, Iterable, Mapping, TypeVar

import pymysql
from dotenv import load_dotenv
from pymysql.cursors import DictCursor


T = TypeVar("T")


load_dotenv(
    dotenv_path=Path(__file__).resolve().parents[2] / ".env",
    override=False,
)


class RollbackError(pymysql.MySQLError):
    def __init__(
        self,
        original_error: BaseException,
        rollback_error: pymysql.MySQLError,
    ) -> None:
        message = "La consulta falló y el rollback no pudo completarse"
        BaseException.__init__(self, message)
        self.original_error = original_error
        self.rollback_error = rollback_error


class BaseDatos:
    _CODIGOS_CONEXION_PERDIDA = frozenset({2006, 2013, 2055})
    _TABLAS_BUSQUEDA = (
        "bodega",
        "proveedor",
        "producto",
        "producto_proveedor",
        "seccion_bodega",
        "stock",
        "movimiento_stock",
        "detalle_movimiento_stock",
    )

    def __init__(
        self,
        host: str | None = None,
        port: int | None = None,
        user: str | None = None,
        password: str | None = None,
        database: str | None = None,
    ) -> None:
        self.host = host or os.getenv("MYSQL_HOST", "localhost")
        puerto_configurado = port if port is not None else os.getenv("MYSQL_PORT", "3306")
        try:
            self.port = int(puerto_configurado)
        except (TypeError, ValueError) as exc:
            raise ValueError("MYSQL_PORT debe contener un puerto entero válido") from exc
        if not 1 <= self.port <= 65535:
            raise ValueError("El puerto MySQL debe estar entre 1 y 65535")
        self.user = user or os.getenv("MYSQL_USER", "")
        self.password = password or os.getenv("MYSQL_PASSWORD", "")
        self.database = database or os.getenv("MYSQL_DATABASE", "")
        self.conexion: pymysql.connections.Connection | None = None

    def conectar(self) -> pymysql.connections.Connection:
        if self.conexion is not None:
            return self.conexion

        try:
            self.conexion = pymysql.connect(
                host=self.host,
                port=self.port,
                user=self.user,
                password=self.password,
                database=self.database,
                charset="utf8mb4",
                cursorclass=DictCursor,
                autocommit=False,
            )
        except pymysql.MySQLError:
            self.conexion = None
            raise
        return self.conexion

    def desconectar(self) -> None:
        if self.conexion is not None:
            try:
                self.conexion.close()
            except pymysql.MySQLError:
                raise
            finally:
                self.conexion = None

    def listarTablasBusqueda(self) -> tuple[str, ...]:
        return self._TABLAS_BUSQUEDA

    def listarAtributosTabla(self, tabla: str) -> tuple[str, ...]:
        if tabla not in self._TABLAS_BUSQUEDA:
            raise ValueError("La tabla seleccionada no está disponible para búsqueda")
        resultado = self.ejecutarConsulta(f"DESCRIBE `{tabla}`")
        if not isinstance(resultado, list):
            raise TypeError("La descripción de la tabla no devolvió atributos")
        atributos: list[str] = []
        for fila in resultado:
            nombre = fila.get("Field")
            if isinstance(nombre, str) and nombre:
                atributos.append(nombre)
        if not atributos:
            raise ValueError("La tabla seleccionada no tiene atributos")
        return tuple(atributos)

    def buscarEnTabla(
        self,
        tabla: str,
        atributo: str,
        termino: str,
        limite: int = 500,
    ) -> list[dict[str, Any]]:
        if tabla not in self._TABLAS_BUSQUEDA:
            raise ValueError("La tabla seleccionada no está disponible para búsqueda")
        if not isinstance(atributo, str) or not atributo:
            raise ValueError("Debe seleccionar un atributo")
        atributos = self.listarAtributosTabla(tabla)
        if atributo not in atributos:
            raise ValueError("El atributo seleccionado no pertenece a la tabla")
        if not isinstance(termino, str) or not termino.strip():
            raise ValueError("Ingrese un término de búsqueda")
        if not isinstance(limite, int) or isinstance(limite, bool) or limite < 1:
            raise ValueError("El límite debe ser un entero positivo")

        sql = (
            f"SELECT * FROM `{tabla}` "
            f"WHERE CAST(`{atributo}` AS CHAR) LIKE %s "
            "LIMIT %s"
        )
        resultado = self.ejecutarConsulta(sql, (f"%{termino.strip()}%", limite))
        if not isinstance(resultado, list):
            raise TypeError("La búsqueda no devolvió filas")
        return resultado

    def ejecutarConsulta(
        self,
        sql: str,
        params: Iterable[Any] | Mapping[str, Any] | None = None,
    ) -> list[dict[str, Any]] | dict[str, int]:
        if not isinstance(sql, str) or not sql.strip():
            raise ValueError("La consulta SQL no puede estar vacía")

        conexion = self.conectar()
        try:
            with conexion.cursor() as cursor:
                cursor.execute(sql, params)

                if sql.lstrip().upper().startswith(
                    ("SELECT", "SHOW", "DESCRIBE", "WITH", "EXPLAIN")
                ):
                    filas = list(cursor.fetchall())
                    conexion.commit()
                    return filas

                conexion.commit()
                return {
                    "rowcount": cursor.rowcount,
                    "lastrowid": cursor.lastrowid,
                }
        except (pymysql.MySQLError, TypeError, ValueError) as exc:
            try:
                conexion.rollback()
            except pymysql.MySQLError as rollback_error:
                if self._esConexionPerdida(exc) or self._esConexionPerdida(
                    rollback_error
                ):
                    self._invalidarConexion(conexion)
                raise RollbackError(exc, rollback_error) from exc
            if self._esConexionPerdida(exc):
                self._invalidarConexion(conexion)
            raise

    def ejecutarTransaccion(
        self,
        operacion: Callable[[pymysql.cursors.Cursor], T],
    ) -> T:
        if not callable(operacion):
            raise TypeError("La operación transaccional debe ser invocable")

        conexion = self.conectar()
        try:
            with conexion.cursor() as cursor:
                resultado = operacion(cursor)
            conexion.commit()
            return resultado
        except Exception as exc:
            error_original = getattr(exc, "error_original", exc)
            try:
                conexion.rollback()
            except pymysql.MySQLError as rollback_error:
                if (
                    self._esConexionPerdida(exc)
                    or self._esConexionPerdida(error_original)
                    or self._esConexionPerdida(rollback_error)
                ):
                    self._invalidarConexion(conexion)
                raise RollbackError(exc, rollback_error) from exc
            if self._esConexionPerdida(exc) or self._esConexionPerdida(
                error_original
            ):
                self._invalidarConexion(conexion)
            raise

    @classmethod
    def _esConexionPerdida(cls, error: BaseException) -> bool:
        return (
            isinstance(error, pymysql.MySQLError)
            and bool(error.args)
            and error.args[0] in cls._CODIGOS_CONEXION_PERDIDA
        )

    def _invalidarConexion(
        self,
        conexion: pymysql.connections.Connection,
    ) -> None:
        if self.conexion is conexion:
            self.conexion = None
