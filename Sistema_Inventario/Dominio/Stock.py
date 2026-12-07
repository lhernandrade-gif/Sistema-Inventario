from dataclasses import dataclass
from typing import Optional


@dataclass
class Stock:
    id: Optional[int] = None
    producto_id: int = 0
    seccion_bodega_id: int = 0
    cantidad: int = 0

    def aumentar(self, cantidad: int) -> None:
        if cantidad < 0:
            raise ValueError("La cantidad debe ser positiva")
        self.cantidad += cantidad

    def disminuir(self, cantidad: int) -> None:
        if cantidad < 0:
            raise ValueError("La cantidad debe ser positiva")
        if cantidad > self.cantidad:
            raise ValueError("Stock insuficiente")
        self.cantidad -= cantidad

    def conciliar(self, cantidad_real: int) -> None:
        if cantidad_real < 0:
            raise ValueError("La cantidad real no puede ser negativa")
        self.cantidad = cantidad_real