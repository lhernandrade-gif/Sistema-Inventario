class Proveedor:
    def __init__(
        self,
        id: int,
        nombre: str,
        correo: str,
        telefono: str | None = None,
        persona_contacto: str | None = None,
        activo: bool = True,
        direccion: str | None = None,
        ciudad: str | None = None,
        pais: str | None = None,
    ) -> None:
        self.id = id
        self.nombre = nombre
        self.correo = correo
        self.telefono = telefono
        self.persona_contacto = persona_contacto
        self.activo = activo
        self.direccion = direccion
        self.ciudad = ciudad
        self.pais = pais