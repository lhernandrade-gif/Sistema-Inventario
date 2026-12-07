from dataclasses import dataclass
from typing import Optional


@dataclass
class Detalle_MovimientoStock:
    id: Optional[int] = None
    movimiento_id: int = 0
    stock_id: int = 0
    cantidad: int = 0