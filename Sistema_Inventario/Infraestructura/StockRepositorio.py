from typing import Any

from .BaseRepositorio import BaseRepositorio


class StockRepositorio(BaseRepositorio):
    @property
    def _tabla(self) -> str:
        return "stock"

    @property
    def _columnas(self) -> tuple[str, ...]:
        return ("producto_id", "seccion_bodega_id", "cantidad")

    def buscarPorProductoYSeccion(
        self,
        producto_id: int,
        seccion_id: int,
    ) -> dict[str, Any] | None:
        sql = (
            "SELECT * FROM `stock` "
            "WHERE `producto_id` = %s AND `seccion_bodega_id` = %s LIMIT 1"
        )
        resultado = self._ejecutarConsultaTraducida(
            sql,
            (producto_id, seccion_id),
        )
        if not isinstance(resultado, list):
            raise TypeError("La consulta no devolvió una lista de filas")
        return resultado[0] if resultado else None