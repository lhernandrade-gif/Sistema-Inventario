from abc import ABC, abstractmethod
from collections.abc import Mapping
import re
from typing import Any, Callable, Iterable, TypeVar

import pymysql
from pymysql.cursors import Cursor

from .BaseDatos import BaseDatos, RollbackError


T = TypeVar("T")


class ErrorPersistencia(Exception):
    def __init__(
        self,
        mensaje: str,
        error_original: BaseException,
        error_rollback: BaseException | None = None,
    ) -> None:
        super().__init__(mensaje)
        self.mensaje = mensaje
        self.error_original = error_original
        self.error_rollback = error_rollback
        self.rollback_fallido = error_rollback is not None


class BaseRepositorio(ABC):
    _clave_primaria = "id"

    def __init__(self, db: BaseDatos) -> None:
        self.db = db

    @property
    @abstractmethod
    def _tabla(self) -> str:
        raise NotImplementedError

    @property
    @abstractmethod
    def _columnas(self) -> tuple[str, ...]:
        raise NotImplementedError

    def crear(self, entidad: Any) -> int:
        sql, parametros = self._construirInsercion(entidad)
        resultado = self._ejecutarConsultaTraducida(
            sql,
            parametros,
        )
        if not isinstance(resultado, dict):
            raise TypeError("La inserción no devolvió un resultado de escritura")
        return resultado["lastrowid"]

    def leer(self, id: int) -> dict[str, Any] | None:
        sql, parametros = self._construirLectura(id)
        resultado = self._ejecutarConsultaTraducida(sql, parametros)
        if not isinstance(resultado, list):
            raise TypeError("La consulta de lectura no devolvió filas")
        return resultado[0] if resultado else None

    def actualizar(self, entidad: Any) -> int:
        sql, parametros = self._construirActualizacion(entidad)
        resultado = self._ejecutarConsultaTraducida(
            sql,
            parametros,
        )
        if not isinstance(resultado, dict):
            raise TypeError("La actualización no devolvió un resultado de escritura")
        return resultado["rowcount"]

    def eliminar(self, id: int) -> bool:
        self._validarConfiguracion()
        if id is None:
            raise ValueError("El identificador no puede ser None")

        sql = (
            f"DELETE FROM `{self._tabla}` "
            f"WHERE `{self._clave_primaria}` = %s"
        )
        resultado = self._ejecutarConsultaTraducida(sql, (id,))
        if not isinstance(resultado, dict):
            raise TypeError("La eliminación no devolvió un resultado de escritura")
        return resultado["rowcount"] > 0

    def ejecutarTransaccion(self, operacion: Callable[[Cursor], T]) -> T:
        return self.db.ejecutarTransaccion(operacion)

    def crearEnTransaccion(self, entidad: Any, cursor: Cursor) -> int:
        sql, parametros = self._construirInsercion(entidad)
        self._ejecutarCursorTraducido(cursor, sql, parametros)
        return cursor.lastrowid

    def leerEnTransaccion(
        self,
        id: int,
        cursor: Cursor,
        bloquear: bool = False,
    ) -> dict[str, Any] | None:
        if not isinstance(bloquear, bool):
            raise TypeError("bloquear debe ser booleano")
        sql, parametros = self._construirLectura(id, bloquear)
        self._ejecutarCursorTraducido(cursor, sql, parametros)
        fila = cursor.fetchone()
        if fila is None:
            return None
        if not isinstance(fila, dict):
            raise TypeError("La lectura transaccional no devolvió una fila")
        return fila

    def actualizarEnTransaccion(self, entidad: Any, cursor: Cursor) -> int:
        sql, parametros = self._construirActualizacion(entidad)
        self._ejecutarCursorTraducido(cursor, sql, parametros)
        return cursor.rowcount

    def _construirInsercion(self, entidad: Any) -> tuple[str, tuple[Any, ...]]:
        self._validarConfiguracion()
        datos = self._obtenerDatos(entidad)
        columnas = [columna for columna in self._columnas if columna in datos]
        if not columnas:
            raise ValueError("La entidad no contiene columnas para insertar")
        columnas_sql = ", ".join(f"`{columna}`" for columna in columnas)
        marcadores = ", ".join("%s" for _ in columnas)
        sql = (
            f"INSERT INTO `{self._tabla}` ({columnas_sql}) "
            f"VALUES ({marcadores})"
        )
        parametros = tuple(datos[columna] for columna in columnas)
        return sql, parametros

    def _construirLectura(
        self,
        id: int,
        bloquear: bool = False,
    ) -> tuple[str, tuple[int]]:
        self._validarConfiguracion()
        if id is None:
            raise ValueError("El identificador no puede ser None")
        sql = (
            f"SELECT * FROM `{self._tabla}` "
            f"WHERE `{self._clave_primaria}` = %s LIMIT 1"
        )
        if bloquear:
            sql += " FOR UPDATE"
        return sql, (id,)

    def _construirActualizacion(
        self,
        entidad: Any,
    ) -> tuple[str, tuple[Any, ...]]:
        self._validarConfiguracion()
        datos = self._obtenerDatos(entidad)
        if self._clave_primaria not in datos or datos[self._clave_primaria] is None:
            raise ValueError(
                f"La entidad debe incluir `{self._clave_primaria}` para actualizarse"
            )
        columnas = [columna for columna in self._columnas if columna in datos]
        if not columnas:
            raise ValueError("La entidad no contiene columnas para actualizar")
        asignaciones = ", ".join(f"`{columna}` = %s" for columna in columnas)
        sql = (
            f"UPDATE `{self._tabla}` SET {asignaciones} "
            f"WHERE `{self._clave_primaria}` = %s"
        )
        parametros = tuple(datos[columna] for columna in columnas) + (
            datos[self._clave_primaria],
        )
        return sql, parametros

    def _ejecutarConsultaTraducida(
        self,
        sql: str,
        params: Iterable[Any] | Mapping[str, Any] | None = None,
    ) -> list[dict[str, Any]] | dict[str, int]:
        try:
            return self.db.ejecutarConsulta(sql, params)
        except RollbackError as exc:
            raise ErrorPersistencia(
                "La operación falló y no fue posible revertirla",
                exc.original_error,
                exc.rollback_error,
            ) from exc
        except pymysql.MySQLError as exc:
            raise ErrorPersistencia(
                "No fue posible completar la operación de persistencia",
                exc,
            ) from exc
        except (TypeError, ValueError) as exc:
            raise ErrorPersistencia(
                "Los datos o parámetros de la operación no son válidos",
                exc,
            ) from exc

    @staticmethod
    def _ejecutarCursorTraducido(
        cursor: Cursor,
        sql: str,
        params: Iterable[Any] | Mapping[str, Any] | None = None,
    ) -> None:
        try:
            cursor.execute(sql, params)
        except pymysql.MySQLError as exc:
            raise ErrorPersistencia(
                "No fue posible completar la operación transaccional",
                exc,
            ) from exc
        except (TypeError, ValueError) as exc:
            raise ErrorPersistencia(
                "Los datos o parámetros de la operación transaccional no son válidos",
                exc,
            ) from exc

    def _validarConfiguracion(self) -> None:
        if not self._esIdentificadorValido(self._tabla):
            raise ValueError("El nombre de tabla configurado no es válido")
        if not self._esIdentificadorValido(self._clave_primaria):
            raise ValueError("El nombre de clave primaria configurado no es válido")
        if not isinstance(self._columnas, tuple) or not self._columnas:
            raise ValueError("La subclase debe definir `_columnas`")
        if any(not isinstance(columna, str) for columna in self._columnas):
            raise ValueError("La configuración contiene un nombre de columna no válido")
        if len(set(self._columnas)) != len(self._columnas):
            raise ValueError("La configuración contiene columnas duplicadas")
        if self._clave_primaria in self._columnas:
            raise ValueError("La clave primaria no debe incluirse en `_columnas`")
        if any(not self._esIdentificadorValido(columna) for columna in self._columnas):
            raise ValueError("La configuración contiene un nombre de columna no válido")

    def _obtenerDatos(self, entidad: Any) -> dict[str, Any]:
        if isinstance(entidad, Mapping):
            datos = dict(entidad)
        else:
            try:
                datos = vars(entidad)
            except TypeError as exc:
                raise TypeError(
                    "La entidad debe ser un objeto con atributos o un Mapping"
                ) from exc

        if any(not isinstance(columna, str) for columna in datos):
            raise ValueError("Los nombres de columna de la entidad deben ser texto")

        columnas_permitidas = {*self._columnas, self._clave_primaria}
        columnas_desconocidas = datos.keys() - columnas_permitidas
        if columnas_desconocidas:
            raise ValueError(
                "La entidad contiene columnas no configuradas: "
                + ", ".join(sorted(columnas_desconocidas))
            )
        return datos

    @staticmethod
    def _esIdentificadorValido(identificador: str) -> bool:
        return (
            isinstance(identificador, str)
            and re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", identificador) is not None
        )