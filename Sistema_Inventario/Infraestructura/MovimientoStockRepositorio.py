from typing import Any

from ..Dominio.TipoMovimiento import TipoMovimiento

from .BaseRepositorio import BaseRepositorio


class MovimientoStockRepositorio(BaseRepositorio):
    @property
    def _tabla(self) -> str:
        return "movimiento_stock"

    @property
    def _columnas(self) -> tuple[str, ...]:
        return (
            "tipo_movimiento",
            "fecha",
            "origen_bodega_id",
            "destino_bodega_id",
        )

    def _obtenerDatos(self, entidad: Any) -> dict[str, Any]:
        datos = dict(super()._obtenerDatos(entidad))
        tipo_movimiento = datos.get("tipo_movimiento")
        if isinstance(tipo_movimiento, TipoMovimiento):
            datos["tipo_movimiento"] = tipo_movimiento.value
        return datos

    def listarPorTipo(
        self,
        tipo: TipoMovimiento | str,
    ) -> list[dict[str, Any]]:
        tipo_valor = tipo.value if isinstance(tipo, TipoMovimiento) else tipo
        sql = "SELECT * FROM `movimiento_stock` WHERE `tipo_movimiento` = %s"
        resultado = self._ejecutarConsultaTraducida(sql, (tipo_valor,))
        if not isinstance(resultado, list):
            raise TypeError("La consulta no devolvió una lista de filas")
        return resultado