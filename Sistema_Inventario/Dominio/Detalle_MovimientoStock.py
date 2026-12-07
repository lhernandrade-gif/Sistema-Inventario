class Detalle_MovimientoStock:
    def __init__(
        self,
        id: int,
        movimiento_id: int,
        stock_id: int,
        cantidad: int,
    ) -> None:
        self.id = id
        self.movimiento_id = movimiento_id
        self.stock_id = stock_id
        self.cantidad = cantidad