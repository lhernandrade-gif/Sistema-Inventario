class Producto_Proveedor:
    def __init__(
        self,
        id: int,
        producto_id: int,
        proveedor_id: int,
        costo: float,
        moneda: str,
    ) -> None:
        self.id = id
        self.producto_id = producto_id
        self.proveedor_id = proveedor_id
        self.costo = costo
        self.moneda = moneda