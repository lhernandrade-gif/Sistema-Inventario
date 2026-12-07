from datetime import date

from .Detalle_MovimientoStock import Detalle_MovimientoStock
from .TipoMovimiento import TipoMovimiento


class MovimientoStock:
    def __init__(
        self,
        id: int,
        tipo_movimiento: TipoMovimiento,
        fecha: date,
        origen_bodega_id: int | None,
        destino_bodega_id: int | None,
    ) -> None:
        self.id = id
        self.tipo_movimiento = tipo_movimiento
        self.fecha = fecha
        self.origen_bodega_id = origen_bodega_id
        self.destino_bodega_id = destino_bodega_id
        self.detalles: list[Detalle_MovimientoStock] = []

    def agregarDetalle(self, detalle: Detalle_MovimientoStock) -> None:
        if not isinstance(detalle, Detalle_MovimientoStock):
            raise TypeError("El detalle debe ser un Detalle_MovimientoStock")
        if detalle.movimiento_id != self.id:
            raise ValueError("El detalle pertenece a otro movimiento")
        if isinstance(detalle.cantidad, bool) or not isinstance(
            detalle.cantidad,
            int,
        ):
            raise TypeError("La cantidad del detalle debe ser un entero")
        if detalle.cantidad < 0 or (
            detalle.cantidad == 0
            and self.tipo_movimiento is not TipoMovimiento.CONCILIACION
        ):
            raise ValueError(
                "La cantidad debe ser positiva, salvo el conteo cero en conciliaciones"
            )
        if any(
            detalle_existente.stock_id == detalle.stock_id
            for detalle_existente in self.detalles
        ):
            raise ValueError("Ya existe un detalle para este stock")
        self.detalles.append(detalle)