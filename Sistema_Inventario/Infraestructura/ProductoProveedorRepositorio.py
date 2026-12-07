from typing import Any

from .BaseRepositorio import BaseRepositorio


class ProductoProveedorRepositorio(BaseRepositorio):
    @property
    def _tabla(self) -> str:
        return "producto_proveedor"

    @property
    def _columnas(self) -> tuple[str, ...]:
        return ("producto_id", "proveedor_id", "costo", "moneda")

    def listarPorProducto(self, producto_id: int) -> list[dict[str, Any]]:
        sql = "SELECT * FROM `producto_proveedor` WHERE `producto_id` = %s"
        resultado = self._ejecutarConsultaTraducida(sql, (producto_id,))
        if not isinstance(resultado, list):
            raise TypeError("La consulta no devolvió una lista de filas")
        return resultado