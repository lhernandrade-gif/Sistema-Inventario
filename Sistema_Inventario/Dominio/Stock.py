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

    def aumentar(self, cantidad: int) -> None:
        if isinstance(cantidad, bool) or not isinstance(cantidad, int):
            raise TypeError("La cantidad debe ser un entero")
        if cantidad <= 0:
            raise ValueError("La cantidad debe ser positiva")
        self.cantidad += cantidad

    def disminuir(self, cantidad: int) -> None:
        if isinstance(cantidad, bool) or not isinstance(cantidad, int):
            raise TypeError("La cantidad debe ser un entero")
        if cantidad <= 0:
            raise ValueError("La cantidad debe ser positiva")
        if cantidad > self.cantidad:
            raise ValueError("No hay stock suficiente")
        self.cantidad -= cantidad

    def conciliar(self, cantidad_real: int) -> None:
        if isinstance(cantidad_real, bool) or not isinstance(cantidad_real, int):
            raise TypeError("La cantidad real debe ser un entero")
        if cantidad_real < 0:
            raise ValueError("La cantidad real no puede ser negativa")
        self.cantidad = cantidad_real