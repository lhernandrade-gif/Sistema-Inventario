import unittest
from datetime import date

from Sistema_Inventario.Dominio.Detalle_MovimientoStock import (
    Detalle_MovimientoStock,
)
from Sistema_Inventario.Dominio.MovimientoStock import MovimientoStock
from Sistema_Inventario.Dominio.TipoMovimiento import TipoMovimiento


class MovimientoStockTests(unittest.TestCase):
    def setUp(self) -> None:
        self.movimiento = MovimientoStock(
            1,
            TipoMovimiento.ENTRADA,
            date(2026, 12, 7),
            2,
            3,
        )

    def test_agregar_detalle_asocia_el_detalle_al_movimiento(self) -> None:
        detalle = Detalle_MovimientoStock(1, 1, 4, 6)

        self.movimiento.agregarDetalle(detalle)

        self.assertEqual(self.movimiento.detalles, [detalle])

    def test_agregar_detalle_rechaza_detalle_de_otro_movimiento(self) -> None:
        detalle = Detalle_MovimientoStock(1, 99, 4, 6)

        with self.assertRaises(ValueError):
            self.movimiento.agregarDetalle(detalle)

        self.assertEqual(self.movimiento.detalles, [])

    def test_agregar_detalle_rechaza_cantidad_no_positiva(self) -> None:
        detalle = Detalle_MovimientoStock(1, 1, 4, 0)

        with self.assertRaises(ValueError):
            self.movimiento.agregarDetalle(detalle)

        self.assertEqual(self.movimiento.detalles, [])

    def test_conciliacion_permite_registrar_conteo_cero(self) -> None:
        movimiento = MovimientoStock(
            2,
            TipoMovimiento.CONCILIACION,
            date(2026, 12, 7),
            None,
            None,
        )

        movimiento.agregarDetalle(Detalle_MovimientoStock(1, 2, 4, 0))

        self.assertEqual(movimiento.detalles[0].cantidad, 0)

    def test_agregar_detalle_rechaza_stock_duplicado(self) -> None:
        primer_detalle = Detalle_MovimientoStock(1, 1, 4, 6)
        segundo_detalle = Detalle_MovimientoStock(2, 1, 4, 3)
        self.movimiento.agregarDetalle(primer_detalle)

        with self.assertRaises(ValueError):
            self.movimiento.agregarDetalle(segundo_detalle)

        self.assertEqual(self.movimiento.detalles, [primer_detalle])


if __name__ == "__main__":
    unittest.main()
