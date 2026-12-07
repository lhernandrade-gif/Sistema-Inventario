from dataclasses import dataclass
from typing import Optional


@dataclass
class Producto_Proveedor:
    id: Optional[int] = None
    producto_id: int = 0
    proveedor_id: int = 0
    costo: float = 0.0
    moneda: str = "USD"