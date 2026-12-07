from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, List
from .TipoMovimiento import TipoMovimiento


@dataclass
class MovimientoStock:
    id: Optional[int] = None
    tipo_movimiento: TipoMovimiento = TipoMovimiento.ENTRADA
    fecha: datetime = field(default_factory=datetime.now)
    origen_bodega_id: Optional[int] = None
    destino_bodega_id: Optional[int] = None
    detalles: List["Detalle_MovimientoStock"] = field(default_factory=list)

    def agregarDetalle(self, detalle: "Detalle_MovimientoStock") -> None:
        self.detalles.append(detalle)