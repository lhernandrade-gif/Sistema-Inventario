from typing import Any

from .BaseRepositorio import BaseRepositorio


class BodegaRepositorio(BaseRepositorio):
    @property
    def _tabla(self) -> str:
        return "bodega"

    @property
    def _columnas(self) -> tuple[str, ...]:
        return ("nombre", "ubicacion", "activo")

    def listarPorEstado(self, activo: bool | None) -> list[dict[str, Any]]:
        sql = "SELECT * FROM `bodega`"
        parametros: tuple[bool, ...] = ()
        if activo is not None:
            if not isinstance(activo, bool):
                raise TypeError("El estado activo debe ser booleano o None")
            sql += " WHERE `activo` = %s"
            parametros = (activo,)
        sql += " ORDER BY `nombre`"
        resultado = self._ejecutarConsultaTraducida(sql, parametros)
        if not isinstance(resultado, list):
            raise TypeError("La consulta no devolvió una lista de filas")
        return resultado

    def desactivarConSecciones(self, bodega_id: int) -> bool:
        sql = (
            "UPDATE `bodega` AS b "
            "LEFT JOIN `seccion_bodega` AS s ON s.`bodega_id` = b.`id` "
            "LEFT JOIN ("
            "SELECT sb.`bodega_id` FROM `stock` AS st "
            "JOIN `seccion_bodega` AS sb "
            "ON sb.`id` = st.`seccion_bodega_id` "
            "WHERE st.`cantidad` > 0 GROUP BY sb.`bodega_id`"
            ") AS stock_activo "
            "ON stock_activo.`bodega_id` = b.`id` "
            "SET b.`activo` = FALSE, s.`activo` = FALSE "
            "WHERE b.`id` = %s AND b.`activo` = TRUE "
            "AND stock_activo.`bodega_id` IS NULL"
        )
        resultado = self._ejecutarConsultaTraducida(sql, (bodega_id,))
        if not isinstance(resultado, dict):
            raise TypeError("La baja de bodega no devolvió un resultado de escritura")
        return resultado["rowcount"] > 0