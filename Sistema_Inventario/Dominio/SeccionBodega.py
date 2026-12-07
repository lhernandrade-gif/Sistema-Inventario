from dataclasses import dataclass
from typing import Optional


@dataclass
class SeccionBodega:
    id: Optional[int] = None
    bodega_id: int = 0
    nombre: str = ""