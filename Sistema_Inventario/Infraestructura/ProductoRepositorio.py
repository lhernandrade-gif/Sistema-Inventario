from typing import Any

from .BaseRepositorio import BaseRepositorio


class ProductoRepositorio(BaseRepositorio):
    @property
    def _tabla(self) -> str:
        return "producto"

    @property
    def _columnas(self) -> tuple[str, ...]:
        return (
            "nombre",
            "codigo_barra",
            "marca",
            "modelo",
            "descripcion",
            "precio",
        )

    def buscarPorCodigoBarra(self, codigo_barra: str) -> dict[str, Any] | None:
        sql = "SELECT * FROM `producto` WHERE `codigo_barra` = %s LIMIT 1"
        resultado = self._ejecutarConsultaTraducida(sql, (codigo_barra,))
        if not isinstance(resultado, list):
            raise TypeError("La consulta no devolvió una lista de filas")
        return resultado[0] if resultado else None