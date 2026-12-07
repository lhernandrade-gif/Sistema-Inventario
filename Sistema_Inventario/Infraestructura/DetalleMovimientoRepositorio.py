from typing import Any

from .BaseRepositorio import BaseRepositorio


class DetalleMovimientoRepositorio(BaseRepositorio):
    @property
    def _tabla(self) -> str:
        return "detalle_movimiento_stock"

    @property
    def _columnas(self) -> tuple[str, ...]:
        return ("movimiento_id", "stock_id", "cantidad")

    def listarPorMovimiento(self, movimiento_id: int) -> list[dict[str, Any]]:
        sql = "SELECT * FROM `detalle_movimiento_stock` WHERE `movimiento_id` = %s"
        resultado = self._ejecutarConsultaTraducida(sql, (movimiento_id,))
        if not isinstance(resultado, list):
            raise TypeError("La consulta no devolvió una lista de filas")
        return resultado