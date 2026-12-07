class Producto:
    def __init__(
        self,
        id: int,
        nombre: str,
        codigo_barra: str,
        precio: float,
    ) -> None:
        self.id = id
        self.nombre = nombre
        self.codigo_barra = codigo_barra
        self.precio = precio