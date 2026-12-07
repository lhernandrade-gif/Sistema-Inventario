from .BaseRepositorio import BaseRepositorio


class BodegaRepositorio(BaseRepositorio):
    @property
    def _tabla(self) -> str:
        return "bodega"

    @property
    def _columnas(self) -> tuple[str, ...]:
        return ("nombre", "ubicacion")