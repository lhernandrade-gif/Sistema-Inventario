from .BaseRepositorio import BaseRepositorio


class ProveedorRepositorio(BaseRepositorio):
    @property
    def _tabla(self) -> str:
        return "proveedor"

    @property
    def _columnas(self) -> tuple[str, ...]:
        return ("nombre", "contacto")