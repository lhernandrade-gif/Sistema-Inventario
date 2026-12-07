import unittest
from unittest.mock import Mock

from Sistema_Inventario.Infraestructura.ProductoRepositorio import (
    ProductoRepositorio,
)


class ProductoRepositorioTests(unittest.TestCase):
    def test_listar_por_estado_consulta_productos_activos(self) -> None:
        db = Mock()
        db.ejecutarConsulta.return_value = []
        repositorio = ProductoRepositorio(db)

        self.assertEqual(repositorio.listarPorEstado(True), [])

        db.ejecutarConsulta.assert_called_once_with(
            "SELECT * FROM `producto` WHERE `activo` = %s",
            (True,),
        )

    def test_baja_logica_requiere_no_tener_stock_positivo(self) -> None:
        db = Mock()
        db.ejecutarConsulta.return_value = {"rowcount": 1}
        repositorio = ProductoRepositorio(db)

        self.assertTrue(repositorio.desactivarSiSinStockActivo(7))

        sql = db.ejecutarConsulta.call_args.args[0]
        self.assertIn("UPDATE `producto` AS p", sql)
        self.assertIn("WHERE s.`producto_id` = p.`id` AND s.`cantidad` > 0", sql)
        self.assertEqual(db.ejecutarConsulta.call_args.args[1], (7,))


if __name__ == "__main__":
    unittest.main()
