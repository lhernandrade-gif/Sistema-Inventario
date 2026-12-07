import unittest

from Sistema_Inventario.Dominio.TipoMovimiento import TipoMovimiento
from Sistema_Inventario.Presentacion.ValidacionFormulario import (
    crear_item_movimiento,
    crear_item_transferencia,
)


class ValidacionFormularioTests(unittest.TestCase):
    def test_conciliacion_acepta_conteo_cero(self) -> None:
        self.assertEqual(
            crear_item_movimiento(
                TipoMovimiento.CONCILIACION,
                "12",
                "34",
                "0",
            ),
            {
                "producto_id": 12,
                "seccion_bodega_id": 34,
                "cantidad_real": 0,
            },
        )

    def test_movimiento_normal_rechaza_cantidad_cero(self) -> None:
        with self.assertRaisesRegex(ValueError, "positivo"):
            crear_item_movimiento(
                TipoMovimiento.ENTRADA,
                "12",
                "34",
                "0",
            )

    def test_transferencia_construye_ids_de_origen_y_destino(self) -> None:
        self.assertEqual(
            crear_item_transferencia("5", "8", "9", "2"),
            {
                "producto_id": 5,
                "seccion_origen_id": 8,
                "seccion_destino_id": 9,
                "cantidad": 2,
            },
        )

    def test_movimiento_rechaza_id_vacio(self) -> None:
        with self.assertRaisesRegex(ValueError, "entero"):
            crear_item_movimiento(
                TipoMovimiento.SALIDA,
                "",
                "34",
                "1",
            )


if __name__ == "__main__":
    unittest.main()
