from dataclasses import dataclass
from typing import Optional


@dataclass
class Bodega:
    id: Optional[int] = None
    nombre: str = ""
    ubicacion: str = ""