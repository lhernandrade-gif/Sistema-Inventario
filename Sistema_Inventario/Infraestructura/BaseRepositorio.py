from abc import ABC, abstractmethod
from typing import Any, Iterable, Mapping

import pymysql

from .BaseDatos import BaseDatos, RollbackError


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
    def __init__(self, db: BaseDatos) -> None:
        self.db = db

    def ejecutarConsultaTraducida(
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

    @abstractmethod
    def crear(self, entidad: Any) -> Any:
        raise NotImplementedError

    @abstractmethod
    def leer(self, id: int) -> Any | None:
        raise NotImplementedError

    @abstractmethod
    def actualizar(self, entidad: Any) -> Any:
        raise NotImplementedError

    @abstractmethod
    def eliminar(self, id: int) -> bool:
        raise NotImplementedError