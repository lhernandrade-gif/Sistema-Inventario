from typing import Any

from .BaseRepositorio import BaseRepositorio


class SeccionBodegaRepositorio(BaseRepositorio):
    @property
    def _tabla(self) -> str:
        return "seccion_bodega"

    @property
    def _columnas(self) -> tuple[str, ...]:
        return ("bodega_id", "nombre", "activo")

    def listarPorBodega(
        self,
        bodega_id: int,
        incluir_inactivas: bool = False,
    ) -> list[dict[str, Any]]:
        if not isinstance(incluir_inactivas, bool):
            raise TypeError("incluir_inactivas debe ser booleano")
        sql = (
            "SELECT s.* FROM `seccion_bodega` AS s "
            "JOIN `bodega` AS b ON b.`id` = s.`bodega_id` "
            "WHERE s.`bodega_id` = %s"
        )
        parametros: tuple[int, ...] = (bodega_id,)
        if not incluir_inactivas:
            sql += " AND s.`activo` = TRUE AND b.`activo` = TRUE"
        sql += " ORDER BY s.`nombre`"
        resultado = self._ejecutarConsultaTraducida(sql, parametros)
        if not isinstance(resultado, list):
            raise TypeError("La consulta no devolvió una lista de filas")
        return resultado

    def desactivarSiSinStockActivo(self, seccion_id: int) -> bool:
        sql = (
            "UPDATE `seccion_bodega` AS s "
            "LEFT JOIN ("
            "SELECT `seccion_bodega_id` FROM `stock` "
            "WHERE `cantidad` > 0 GROUP BY `seccion_bodega_id`"
            ") AS stock_activo "
            "ON stock_activo.`seccion_bodega_id` = s.`id` "
            "SET s.`activo` = FALSE "
            "WHERE s.`id` = %s AND s.`activo` = TRUE "
            "AND stock_activo.`seccion_bodega_id` IS NULL"
        )
        resultado = self._ejecutarConsultaTraducida(sql, (seccion_id,))
        if not isinstance(resultado, dict):
            raise TypeError("La baja de sección no devolvió un resultado de escritura")
        return resultado["rowcount"] > 0

    def reactivarSiBodegaActiva(self, seccion_id: int) -> bool:
        sql = (
            "UPDATE `seccion_bodega` AS s "
            "JOIN `bodega` AS b ON b.`id` = s.`bodega_id` "
            "SET s.`activo` = TRUE "
            "WHERE s.`id` = %s AND s.`activo` = FALSE "
            "AND b.`activo` = TRUE"
        )
        resultado = self._ejecutarConsultaTraducida(sql, (seccion_id,))
        if not isinstance(resultado, dict):
            raise TypeError("La reactivación de sección no devolvió un resultado")
        return resultado["rowcount"] > 0