import unittest
from unittest.mock import Mock

from Sistema_Inventario.Aplicacion.ControladorInventario import (
    ControladorInventario,
)
from Sistema_Inventario.Dominio.Detalle_MovimientoStock import (
    Detalle_MovimientoStock,
)
from Sistema_Inventario.Dominio.MovimientoStock import MovimientoStock
from Sistema_Inventario.Dominio.Stock import Stock
from Sistema_Inventario.Dominio.TipoMovimiento import TipoMovimiento


class ControladorInventarioTests(unittest.TestCase):
    def setUp(self) -> None:
        self.bodegas = Mock()
        self.secciones = Mock()
        self.productos = Mock()
        self.stock = Mock()
        self.movimientos = Mock()
        self.detalles = Mock()
        self.cursor = Mock()
        self.movimientos.ejecutarTransaccion.side_effect = (
            lambda operacion: operacion(self.cursor)
        )
        self.controlador = ControladorInventario(
            self.bodegas,
            self.secciones,
            self.productos,
            self.stock,
            self.movimientos,
            self.detalles,
        )

    def _prepararReferencias(self, bodega_id: int = 2, seccion_id: int = 5) -> None:
        self.bodegas.leerEnTransaccion.return_value = {
            "id": bodega_id,
            "activo": True,
        }
        self.secciones.leerEnTransaccion.return_value = {
            "id": seccion_id,
            "bodega_id": bodega_id,
            "activo": True,
        }
        self.productos.leerEnTransaccion.return_value = {
            "id": 9,
            "activo": True,
        }

    def test_entrada_crea_stock_movimiento_y_detalle_en_transaccion(self) -> None:
        self._prepararReferencias()
        self.stock.buscarPorProductoYSeccionEnTransaccion.return_value = None
        self.movimientos.crearEnTransaccion.return_value = 101
        self.stock.crearEnTransaccion.return_value = 201

        resultado = self.controlador.registrarEntrada(
            2,
            [{"producto_id": 9, "seccion_bodega_id": 5, "cantidad": 4}],
        )

        self.assertEqual(resultado, 101)
        self.movimientos.ejecutarTransaccion.assert_called_once()
        movimiento = self.movimientos.crearEnTransaccion.call_args.args[0]
        self.assertIsInstance(movimiento, MovimientoStock)
        self.assertEqual(
            (
                movimiento.tipo_movimiento,
                movimiento.origen_bodega_id,
                movimiento.destino_bodega_id,
            ),
            (TipoMovimiento.ENTRADA, None, 2),
        )
        stock = self.stock.crearEnTransaccion.call_args.args[0]
        self.assertIsInstance(stock, Stock)
        self.assertEqual(
            (stock.producto_id, stock.seccion_bodega_id, stock.cantidad),
            (9, 5, 4),
        )
        detalle = self.detalles.crearEnTransaccion.call_args.args[0]
        self.assertIsInstance(detalle, Detalle_MovimientoStock)
        self.assertEqual(
            (detalle.movimiento_id, detalle.stock_id, detalle.cantidad),
            (101, 201, 4),
        )

    def test_salida_rechaza_stock_insuficiente_antes_de_crear_movimiento(self) -> None:
        self._prepararReferencias()
        self.stock.buscarPorProductoYSeccionEnTransaccion.return_value = {
            "id": 201,
            "producto_id": 9,
            "seccion_bodega_id": 5,
            "cantidad": 3,
        }

        with self.assertRaisesRegex(ValueError, "No hay stock suficiente"):
            self.controlador.registrarSalida(
                2,
                [{"producto_id": 9, "seccion_bodega_id": 5, "cantidad": 4}],
            )

        self.movimientos.crearEnTransaccion.assert_not_called()
        self.stock.actualizarEnTransaccion.assert_not_called()

    def test_transferencia_descuenta_origen_y_aumenta_destino(self) -> None:
        self.bodegas.leerEnTransaccion.side_effect = [
            {"id": 2, "activo": True},
            {"id": 3, "activo": True},
        ]
        self.secciones.leerEnTransaccion.side_effect = [
            {"id": 5, "bodega_id": 2, "activo": True},
            {"id": 7, "bodega_id": 3, "activo": True},
        ]
        self.productos.leerEnTransaccion.return_value = {"id": 9, "activo": True}
        self.stock.buscarPorProductoYSeccionEnTransaccion.side_effect = [
            {
                "id": 201,
                "producto_id": 9,
                "seccion_bodega_id": 5,
                "cantidad": 10,
            },
            None,
        ]
        self.movimientos.crearEnTransaccion.return_value = 102
        self.stock.crearEnTransaccion.return_value = 202

        resultado = self.controlador.registrarTransferencia(
            2,
            3,
            [
                {
                    "producto_id": 9,
                    "seccion_origen_id": 5,
                    "seccion_destino_id": 7,
                    "cantidad": 4,
                }
            ],
        )

        self.assertEqual(resultado, 102)
        self.assertEqual(
            self.stock.actualizarEnTransaccion.call_args.args[0],
            {"id": 201, "cantidad": 6},
        )
        destino = self.stock.crearEnTransaccion.call_args.args[0]
        self.assertEqual((destino.seccion_bodega_id, destino.cantidad), (7, 4))
        self.assertEqual(
            [
                self.detalles.crearEnTransaccion.call_args_list[0].args[0].cantidad,
                self.detalles.crearEnTransaccion.call_args_list[1].args[0].cantidad,
            ],
            [4, 4],
        )

    def test_conciliacion_registra_conteo_cero_en_el_detalle(self) -> None:
        self._prepararReferencias()
        self.stock.buscarPorProductoYSeccionEnTransaccion.return_value = {
            "id": 201,
            "producto_id": 9,
            "seccion_bodega_id": 5,
            "cantidad": 3,
        }
        self.movimientos.crearEnTransaccion.return_value = 103

        self.controlador.registrarConciliacion(
            2,
            [{"producto_id": 9, "seccion_bodega_id": 5, "cantidad_real": 0}],
        )

        self.stock.actualizarEnTransaccion.assert_called_once_with(
            {"id": 201, "cantidad": 0},
            self.cursor,
        )
        detalle = self.detalles.crearEnTransaccion.call_args.args[0]
        self.assertEqual(detalle.cantidad, 0)
        movimiento = self.movimientos.crearEnTransaccion.call_args.args[0]
        self.assertEqual(movimiento.tipo_movimiento, TipoMovimiento.CONCILIACION)

    def test_consultar_stock_valida_filtros_y_delega(self) -> None:
        self.stock.consultarStock.return_value = [{"cantidad": 8}]

        resultado = self.controlador.consultarStock(
            {"bodega_id": 2, "incluir_inactivos": True}
        )

        self.assertEqual(resultado, [{"cantidad": 8}])
        self.stock.consultarStock.assert_called_once_with(
            {"bodega_id": 2},
            True,
        )
        with self.assertRaises(ValueError):
            self.controlador.consultarStock({"campo_no_admitido": 1})
        with self.assertRaises(TypeError):
            self.controlador.consultarStock({"producto_id": True})

    def test_rechaza_transferencia_a_la_misma_bodega_antes_de_transaccion(self) -> None:
        with self.assertRaises(ValueError):
            self.controlador.registrarTransferencia(
                2,
                2,
                [
                    {
                        "producto_id": 9,
                        "seccion_origen_id": 5,
                        "seccion_destino_id": 7,
                        "cantidad": 1,
                    }
                ],
            )

        self.movimientos.ejecutarTransaccion.assert_not_called()

    def test_rechaza_items_duplicados_en_una_misma_seccion(self) -> None:
        with self.assertRaises(ValueError):
            self.controlador.registrarEntrada(
                2,
                [
                    {"producto_id": 9, "seccion_bodega_id": 5, "cantidad": 1},
                    {"producto_id": 9, "seccion_bodega_id": 5, "cantidad": 2},
                ],
            )

        self.movimientos.ejecutarTransaccion.assert_not_called()


if __name__ == "__main__":
    unittest.main()
