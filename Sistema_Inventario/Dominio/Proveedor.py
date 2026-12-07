from dataclasses import dataclass
from typing import Optional


@dataclass
class Proveedor:
    id: Optional[int] = None
    nombre: str = ""
    contacto: str = ""