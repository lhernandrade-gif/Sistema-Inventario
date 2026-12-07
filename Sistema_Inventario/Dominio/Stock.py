class Stock:
    def __init__(
        self,
        id: int,
        producto_id: int,
        seccion_bodega_id: int,
        cantidad: int,
    ) -> None:
        self.id = id
        self.producto_id = producto_id
        self.seccion_bodega_id = seccion_bodega_id
        self.cantidad = cantidad