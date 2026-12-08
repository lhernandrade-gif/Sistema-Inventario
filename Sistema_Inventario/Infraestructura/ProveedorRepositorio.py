from typing import Any

from .BaseRepositorio import BaseRepositorio


class ProveedorRepositorio(BaseRepositorio):
    @property
    def _tabla(self) -> str:
        return "proveedor"

    @property
    def _columnas(self) -> tuple[str, ...]:
        return (
            "nombre",
            "correo",
            "telefono",
            "persona_contacto",
            "direccion",
            "ciudad",
            "pais",
            "activo",
        )

    def listarPorEstado(self, activo: bool | None) -> list[dict[str, Any]]:
        sql = "SELECT * FROM `proveedor`"
        parametros: tuple[bool, ...] = ()
        if activo is not None:
            if not isinstance(activo, bool):
                raise TypeError("El estado activo debe ser booleano o None")
            sql += " WHERE `activo` = %s"
            parametros = (activo,)
        resultado = self._ejecutarConsultaTraducida(sql, parametros)
        if not isinstance(resultado, list):
            raise TypeError("La consulta no devolvió una lista de filas")
        return resultado