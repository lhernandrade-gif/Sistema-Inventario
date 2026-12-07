class Bodega:
    def __init__(
        self,
        id: int,
        nombre: str,
        ubicacion: str,
        activo: bool = True,
    ) -> None:
        self.id = id
        self.nombre = nombre
        self.ubicacion = ubicacion
        self.activo = activo