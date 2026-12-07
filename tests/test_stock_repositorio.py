import unittest
from unittest.mock import Mock

from Sistema_Inventario.Infraestructura.StockRepositorio import StockRepositorio


class StockRepositorioTests(unittest.TestCase):
    def test_busqueda_transaccional_bloquea_fila_de_stock(self) -> None:
        cursor = Mock()
        cursor.fetchone.return_value = {
            "id": 5,
            "producto_id": 7,
            "seccion_bodega_id": 9,
            "cantidad": 12,
        }
        repositorio = StockRepositorio(None)

        resultado = repositorio.buscarPorProductoYSeccionEnTransaccion(
            7,
            9,
            cursor,
        )

        self.assertEqual(resultado["cantidad"], 12)
        cursor.execute.assert_called_once_with(
            "SELECT * FROM `stock` WHERE `producto_id` = %s "
            "AND `seccion_bodega_id` = %s LIMIT 1 FOR UPDATE",
            (7, 9),
        )

    def test_consultar_stock_filtra_y_oculta_inactivos_por_defecto(self) -> None:
        db = Mock()
        db.ejecutarConsulta.return_value = []
        repositorio = StockRepositorio(db)

        resultado = repositorio.consultarStock(
            {"producto_id": 7, "bodega_id": 2}
        )

        self.assertEqual(resultado, [])
        sql, parametros = db.ejecutarConsulta.call_args.args
        self.assertIn("st.`producto_id` = %s", sql)
        self.assertIn("s.`bodega_id` = %s", sql)
        self.assertIn("p.`activo` = TRUE", sql)
        self.assertIn("s.`activo` = TRUE", sql)
        self.assertIn("b.`activo` = TRUE", sql)
        self.assertEqual(parametros, (7, 2))

    def test_consultar_stock_puede_incluir_inactivos(self) -> None:
        db = Mock()
        db.ejecutarConsulta.return_value = []
        repositorio = StockRepositorio(db)

        repositorio.consultarStock({}, incluir_inactivos=True)

        sql = db.ejecutarConsulta.call_args.args[0]
        self.assertNotIn("`activo` = TRUE", sql)

    def test_crear_en_transaccion_reutiliza_cursor_y_devuelve_id(self) -> None:
        cursor = Mock()
        cursor.lastrowid = 41
        repositorio = StockRepositorio(None)

        resultado = repositorio.crearEnTransaccion(
            {"producto_id": 7, "seccion_bodega_id": 9, "cantidad": 3},
            cursor,
        )

        self.assertEqual(resultado, 41)
        cursor.execute.assert_called_once_with(
            "INSERT INTO `stock` (`producto_id`, `seccion_bodega_id`, `cantidad`) "
            "VALUES (%s, %s, %s)",
            (7, 9, 3),
        )


if __name__ == "__main__":
    unittest.main()
