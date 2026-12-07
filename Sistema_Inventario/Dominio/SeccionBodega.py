class SeccionBodega:
    def __init__(
        self,
        id: int,
        bodega_id: int,
        nombre: str,
        activo: bool = True,
    ) -> None:
        self.id = id
        self.bodega_id = bodega_id
        self.nombre = nombre
        self.activo = activo