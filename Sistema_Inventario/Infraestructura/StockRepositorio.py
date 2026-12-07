from collections.abc import Mapping
from typing import Any

from pymysql.cursors import Cursor

from .BaseRepositorio import BaseRepositorio


class StockRepositorio(BaseRepositorio):
    @property
    def _tabla(self) -> str:
        return "stock"

    @property
    def _columnas(self) -> tuple[str, ...]:
        return ("producto_id", "seccion_bodega_id", "cantidad")

    def buscarPorProductoYSeccion(
        self,
        producto_id: int,
        seccion_id: int,
    ) -> dict[str, Any] | None:
        sql = (
            "SELECT * FROM `stock` "
            "WHERE `producto_id` = %s AND `seccion_bodega_id` = %s LIMIT 1"
        )
        resultado = self._ejecutarConsultaTraducida(
            sql,
            (producto_id, seccion_id),
        )
        if not isinstance(resultado, list):
            raise TypeError("La consulta no devolvió una lista de filas")
        return resultado[0] if resultado else None

    def buscarPorProductoYSeccionEnTransaccion(
        self,
        producto_id: int,
        seccion_id: int,
        cursor: Cursor,
        bloquear: bool = True,
    ) -> dict[str, Any] | None:
        if not isinstance(bloquear, bool):
            raise TypeError("bloquear debe ser booleano")
        sql = (
            "SELECT * FROM `stock` "
            "WHERE `producto_id` = %s AND `seccion_bodega_id` = %s LIMIT 1"
        )
        if bloquear:
            sql += " FOR UPDATE"
        self._ejecutarCursorTraducido(
            cursor,
            sql,
            (producto_id, seccion_id),
        )
        fila = cursor.fetchone()
        if fila is None:
            return None
        if not isinstance(fila, dict):
            raise TypeError("La consulta no devolvió una fila de stock")
        return fila

    def consultarStock(
        self,
        filtros: Mapping[str, int],
        incluir_inactivos: bool = False,
    ) -> list[dict[str, Any]]:
        if not isinstance(filtros, Mapping):
            raise TypeError("Los filtros deben ser un Mapping")
        if not isinstance(incluir_inactivos, bool):
            raise TypeError("incluir_inactivos debe ser booleano")

        columnas = {
            "producto_id": "st.`producto_id`",
            "bodega_id": "s.`bodega_id`",
            "seccion_bodega_id": "st.`seccion_bodega_id`",
        }
        campos_desconocidos = set(filtros) - columnas.keys()
        if campos_desconocidos:
            raise ValueError(
                "Filtros de stock no permitidos: "
                + ", ".join(sorted(campos_desconocidos))
            )

        sql = (
            "SELECT st.`id` AS `stock_id`, st.`producto_id`, "
            "p.`nombre` AS `producto_nombre`, p.`codigo_barra`, "
            "st.`seccion_bodega_id`, s.`nombre` AS `seccion_nombre`, "
            "s.`bodega_id`, b.`nombre` AS `bodega_nombre`, st.`cantidad` "
            "FROM `stock` AS st "
            "JOIN `producto` AS p ON p.`id` = st.`producto_id` "
            "JOIN `seccion_bodega` AS s "
            "ON s.`id` = st.`seccion_bodega_id` "
            "JOIN `bodega` AS b ON b.`id` = s.`bodega_id`"
        )
        condiciones: list[str] = []
        parametros: list[int] = []
        for campo, columna in columnas.items():
            if campo in filtros:
                condiciones.append(f"{columna} = %s")
                parametros.append(filtros[campo])
        if not incluir_inactivos:
            condiciones.extend(
                ("p.`activo` = TRUE", "s.`activo` = TRUE", "b.`activo` = TRUE")
            )
        if condiciones:
            sql += " WHERE " + " AND ".join(condiciones)
        sql += " ORDER BY p.`nombre`, b.`nombre`, s.`nombre`"

        resultado = self._ejecutarConsultaTraducida(sql, tuple(parametros))
        if not isinstance(resultado, list):
            raise TypeError("La consulta no devolvió una lista de filas")
        return resultado