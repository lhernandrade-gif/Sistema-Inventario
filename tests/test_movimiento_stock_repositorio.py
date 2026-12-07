import unittest
from datetime import date

from Sistema_Inventario.Dominio.Detalle_MovimientoStock import (
    Detalle_MovimientoStock,
)
from Sistema_Inventario.Dominio.MovimientoStock import MovimientoStock
from Sistema_Inventario.Dominio.TipoMovimiento import TipoMovimiento
from Sistema_Inventario.Infraestructura.MovimientoStockRepositorio import (
    MovimientoStockRepositorio,
)


class MovimientoStockRepositorioTests(unittest.TestCase):
    def test_serializa_encabezado_sin_incluir_detalles(self) -> None:
        movimiento = MovimientoStock(
            1,
            TipoMovimiento.ENTRADA,
            date(2026, 12, 7),
            2,
            3,
        )
        movimiento.agregarDetalle(Detalle_MovimientoStock(1, 1, 4, 6))
        repositorio = MovimientoStockRepositorio(None)

        datos = repositorio._obtenerDatos(movimiento)

        self.assertEqual(
            datos,
            {
                "id": 1,
                "tipo_movimiento": "ENTRADA",
                "fecha": date(2026, 12, 7),
                "origen_bodega_id": 2,
                "destino_bodega_id": 3,
            },
        )


if __name__ == "__main__":
    unittest.main()
