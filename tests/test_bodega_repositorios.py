import unittest
from unittest.mock import Mock

from Sistema_Inventario.Infraestructura.BodegaRepositorio import BodegaRepositorio
from Sistema_Inventario.Infraestructura.SeccionBodegaRepositorio import (
    SeccionBodegaRepositorio,
)


class BodegaRepositorioTests(unittest.TestCase):
    def test_bodega_lista_por_estado(self) -> None:
        db = Mock()
        db.ejecutarConsulta.return_value = []
        repositorio = BodegaRepositorio(db)

        resultado = repositorio.listarPorEstado(True)

        self.assertEqual(resultado, [])
        db.ejecutarConsulta.assert_called_once_with(
            "SELECT * FROM `bodega` WHERE `activo` = %s ORDER BY `nombre`",
            (True,),
        )

    def test_baja_logica_de_bodega_es_condicional_y_en_cascada(self) -> None:
        db = Mock()
        db.ejecutarConsulta.return_value = {"rowcount": 1}
        repositorio = BodegaRepositorio(db)

        self.assertTrue(repositorio.desactivarConSecciones(10))

        sql = db.ejecutarConsulta.call_args.args[0]
        self.assertIn("LEFT JOIN `seccion_bodega`", sql)
        self.assertIn("LEFT JOIN (", sql)
        self.assertIn("WHERE st.`cantidad` > 0", sql)
        self.assertIn("GROUP BY sb.`bodega_id`", sql)
        self.assertIn("SET b.`activo` = FALSE, s.`activo` = FALSE", sql)
        self.assertIn("stock_activo.`bodega_id` IS NULL", sql)
        self.assertEqual(db.ejecutarConsulta.call_args.args[1], (10,))


class SeccionBodegaRepositorioTests(unittest.TestCase):
    def test_listar_por_bodega_filtra_seccion_y_bodega_activas(self) -> None:
        db = Mock()
        db.ejecutarConsulta.return_value = []
        repositorio = SeccionBodegaRepositorio(db)

        resultado = repositorio.listarPorBodega(10)

        self.assertEqual(resultado, [])
        db.ejecutarConsulta.assert_called_once_with(
            "SELECT s.* FROM `seccion_bodega` AS s "
            "JOIN `bodega` AS b ON b.`id` = s.`bodega_id` "
            "WHERE s.`bodega_id` = %s "
            "AND s.`activo` = TRUE AND b.`activo` = TRUE "
            "ORDER BY s.`nombre`",
            (10,),
        )

    def test_listar_por_bodega_incluye_inactivas_sin_filtro_de_estado(self) -> None:
        db = Mock()
        db.ejecutarConsulta.return_value = []
        repositorio = SeccionBodegaRepositorio(db)

        resultado = repositorio.listarPorBodega(10, incluir_inactivas=True)

        self.assertEqual(resultado, [])
        sql = db.ejecutarConsulta.call_args.args[0]
        self.assertIn("WHERE s.`bodega_id` = %s", sql)
        self.assertNotIn("s.`activo` = TRUE", sql)
        self.assertNotIn("b.`activo` = TRUE", sql)

    def test_inhabilitar_seccion_solo_si_no_tiene_stock_positivo(self) -> None:
        db = Mock()
        db.ejecutarConsulta.return_value = {"rowcount": 1}
        repositorio = SeccionBodegaRepositorio(db)

        self.assertTrue(repositorio.desactivarSiSinStockActivo(20))

        sql = db.ejecutarConsulta.call_args.args[0]
        self.assertIn("WHERE `cantidad` > 0", sql)
        self.assertIn("AND stock_activo.`seccion_bodega_id` IS NULL", sql)
        self.assertEqual(db.ejecutarConsulta.call_args.args[1], (20,))

    def test_reactivar_seccion_exige_bodega_activa(self) -> None:
        db = Mock()
        db.ejecutarConsulta.return_value = {"rowcount": 1}
        repositorio = SeccionBodegaRepositorio(db)

        self.assertTrue(repositorio.reactivarSiBodegaActiva(20))

        sql = db.ejecutarConsulta.call_args.args[0]
        self.assertIn("JOIN `bodega` AS b", sql)
        self.assertIn("AND b.`activo` = TRUE", sql)
        self.assertEqual(db.ejecutarConsulta.call_args.args[1], (20,))


if __name__ == "__main__":
    unittest.main()
