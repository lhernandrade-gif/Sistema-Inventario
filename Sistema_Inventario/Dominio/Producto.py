class Producto:
    def __init__(
        self,
        id: int,
        nombre: str,
        codigo_barra: str,
        precio: float,
        marca: str | None = None,
        modelo: str | None = None,
        descripcion: str | None = None,
        activo: bool = True,
    ) -> None:
        self.id = id
        self.nombre = nombre
        self.codigo_barra = codigo_barra
        self.precio = precio
        self.marca = marca
        self.modelo = modelo
        self.descripcion = descripcion
        self.activo = activo
