import unittest
from decimal import Decimal
from unittest.mock import Mock, call

from Sistema_Inventario.Aplicacion.ControladorProducto import ControladorProducto
from Sistema_Inventario.Dominio.Producto import Producto
from Sistema_Inventario.Dominio.Producto_Proveedor import Producto_Proveedor
from Sistema_Inventario.Infraestructura.APIConversorMoneda import (
    APIConversorMoneda,
    ErrorConversionMoneda,
)


class ControladorProductoTests(unittest.TestCase):
    def setUp(self) -> None:
        self.productos = Mock()
        self.relaciones = Mock()
        self.proveedores = Mock()
        self.api_codigo = Mock()
        self.api_moneda = Mock()
        self.api_moneda.normalizarMoneda.side_effect = (
            APIConversorMoneda.normalizarMoneda
        )
        self.controlador = ControladorProducto(
            self.productos,
            self.relaciones,
            self.proveedores,
            self.api_codigo,
            self.api_moneda,
        )

    def test_crear_normaliza_datos_y_codigo_upc_a(self) -> None:
        self.productos.crear.return_value = 15

        resultado = self.controlador.crearProducto(
            "  Café ",
            "012345678905",
            Decimal("12.50"),
            " Marca ",
        )

        self.assertEqual(resultado, 15)
        producto = self.productos.crear.call_args.args[0]
        self.assertIsInstance(producto, Producto)
        self.assertEqual(
            (
                producto.id,
                producto.nombre,
                producto.codigo_barra,
                producto.precio,
                producto.marca,
                producto.activo,
            ),
            (0, "Café", "0012345678905", 12.5, "Marca", True),
        )

    def test_listar_oculta_inactivos_por_defecto(self) -> None:
        self.productos.listarPorEstado.return_value = []

        self.assertEqual(self.controlador.listarProductos(), [])

        self.productos.listarPorEstado.assert_called_once_with(True)

    def test_actualizar_es_parcial_y_rechaza_precio_negativo(self) -> None:
        self.productos.actualizar.return_value = 1

        self.assertEqual(
            self.controlador.actualizarProducto(7, {"precio": "18.25"}),
            1,
        )
        self.productos.actualizar.assert_called_once_with(
            {"id": 7, "precio": 18.25}
        )

        with self.assertRaises(ValueError):
            self.controlador.actualizarProducto(7, {"precio": -1})
        self.assertEqual(self.productos.actualizar.call_count, 1)

    def test_baja_logica_se_delega_con_regla_de_stock(self) -> None:
        self.productos.desactivarSiSinStockActivo.return_value = True

        self.assertTrue(self.controlador.desactivarProducto(7))

        self.productos.desactivarSiSinStockActivo.assert_called_once_with(7)

    def test_busqueda_local_precede_a_la_api(self) -> None:
        fila = {
            "id": 7,
            "nombre": "Café",
            "codigo_barra": "0012345678905",
            "precio": Decimal("12.50"),
            "marca": None,
            "modelo": None,
            "descripcion": None,
            "activo": True,
        }
        self.productos.buscarPorCodigoBarra.return_value = fila

        resultado = self.controlador.buscarYRegistrarPorCodigo("012345678905")

        self.assertIsInstance(resultado, Producto)
        self.assertEqual(resultado.id, 7)
        self.api_codigo.consultarCodigo.assert_not_called()

    def test_busqueda_externa_devuelve_borrador_sin_persistirlo(self) -> None:
        self.productos.buscarPorCodigoBarra.return_value = None
        borrador = {
            "nombre": "Café",
            "codigo_barra": "0012345678905",
            "marca": None,
            "modelo": None,
            "descripcion": None,
        }
        self.api_codigo.consultarCodigo.return_value = borrador

        resultado = self.controlador.buscarYRegistrarPorCodigo("012345678905")

        self.assertEqual(resultado, borrador)
        self.api_codigo.consultarCodigo.assert_called_once_with("0012345678905")
        self.productos.crear.assert_not_called()

    def test_asociar_proveedor_exige_ambas_entidades_activas(self) -> None:
        self.productos.leer.return_value = {"id": 7, "activo": True}
        self.proveedores.leer.return_value = {"id": 9, "activo": True}
        self.relaciones.crear.return_value = 21

        resultado = self.controlador.asociarProveedor(
            7,
            9,
            Decimal("4.25"),
            " usd ",
        )

        self.assertEqual(resultado, 21)
        relacion = self.relaciones.crear.call_args.args[0]
        self.assertIsInstance(relacion, Producto_Proveedor)
        self.assertEqual(
            (
                relacion.id,
                relacion.producto_id,
                relacion.proveedor_id,
                relacion.costo,
                relacion.moneda,
            ),
            (0, 7, 9, 4.25, "USD"),
        )

    def test_calcular_precios_omite_proveedor_inactivo_y_aísla_fallos(self) -> None:
        self.productos.leer.return_value = {"id": 7, "activo": True}
        self.relaciones.listarPorProducto.return_value = [
            {"proveedor_id": 9, "costo": Decimal("4.25"), "moneda": "USD"},
            {"proveedor_id": 10, "costo": Decimal("5"), "moneda": "EUR"},
            {"proveedor_id": 11, "costo": Decimal("6"), "moneda": "BRL"},
        ]
        self.proveedores.leer.side_effect = [
            {"id": 9, "nombre": "Proveedor Uno", "activo": True},
            {"id": 10, "nombre": "Proveedor Inactivo", "activo": False},
            {"id": 11, "nombre": "Proveedor Tres", "activo": True},
        ]
        self.api_moneda.convertirMoneda.side_effect = [
            Decimal("3820"),
            ErrorConversionMoneda("Servicio no disponible"),
        ]

        resultados = self.controlador.calcularPrecios(7, " clp ")

        self.assertEqual(len(resultados), 2)
        self.assertEqual(resultados[0]["costo_convertido"], Decimal("3820"))
        self.assertIsNone(resultados[0]["error"])
        self.assertIsNone(resultados[1]["costo_convertido"])
        self.assertEqual(resultados[1]["error"], "Servicio no disponible")
        self.assertEqual(
            self.proveedores.leer.call_args_list,
            [call(9), call(10), call(11)],
        )
        self.assertEqual(self.api_moneda.convertirMoneda.call_count, 2)


if __name__ == "__main__":
    unittest.main()
