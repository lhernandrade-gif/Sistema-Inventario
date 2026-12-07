from typing import Any

from .BaseRepositorio import BaseRepositorio


class SeccionBodegaRepositorio(BaseRepositorio):
    @property
    def _tabla(self) -> str:
        return "seccion_bodega"

    @property
    def _columnas(self) -> tuple[str, ...]:
        return ("bodega_id", "nombre")

    def listarPorBodega(self, bodega_id: int) -> list[dict[str, Any]]:
        sql = "SELECT * FROM `seccion_bodega` WHERE `bodega_id` = %s"
        resultado = self._ejecutarConsultaTraducida(sql, (bodega_id,))
        if not isinstance(resultado, list):
            raise TypeError("La consulta no devolvió una lista de filas")
        return resultado