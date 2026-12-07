from dataclasses import dataclass
from typing import Optional


@dataclass
class Producto:
    id: Optional[int] = None
    nombre: str = ""
    codigo_barra: str = ""
    precio: float = 0.0