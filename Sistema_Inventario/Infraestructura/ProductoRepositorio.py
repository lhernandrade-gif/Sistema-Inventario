from typing import Any

from ..Dominio.CodigoBarra import (
    normalizarCodigoBarra,
    obtenerCodigosEquivalentes,
)
from .BaseRepositorio import BaseRepositorio, ErrorPersistencia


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

    def _obtenerDatos(self, entidad: Any) -> dict[str, Any]:
        datos = super()._obtenerDatos(entidad)
        if "codigo_barra" in datos:
            datos["codigo_barra"] = normalizarCodigoBarra(datos["codigo_barra"])
        return datos

    def buscarPorCodigoBarra(self, codigo_barra: str) -> dict[str, Any] | None:
        codigos = obtenerCodigosEquivalentes(codigo_barra)
        marcadores = ", ".join("%s" for _ in codigos)
        sql = (
            "SELECT * FROM `producto` "
            f"WHERE `codigo_barra` IN ({marcadores}) LIMIT 2"
        )
        resultado = self._ejecutarConsultaTraducida(sql, codigos)
        if not isinstance(resultado, list):
            raise TypeError("La consulta no devolvió una lista de filas")
        if len(resultado) > 1:
            raise ErrorPersistencia(
                "El código coincide con filas UPC-A/EAN-13 distintas; "
                "se requiere resolver la colisión",
                ValueError("El código de barras no identifica una fila única"),
            )
        return resultado[0] if resultado else None
