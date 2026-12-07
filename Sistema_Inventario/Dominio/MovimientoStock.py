from datetime import date

from .TipoMovimiento import TipoMovimiento


class MovimientoStock:
    def __init__(
        self,
        id: int,
        tipo_movimiento: TipoMovimiento,
        fecha: date,
        origen_bodega_id: int,
        destino_bodega_id: int,
    ) -> None:
        self.id = id
        self.tipo_movimiento = tipo_movimiento
        self.fecha = fecha
        self.origen_bodega_id = origen_bodega_id
        self.destino_bodega_id = destino_bodega_id