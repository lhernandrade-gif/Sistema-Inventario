import os
import tempfile
import unittest

from Sistema_Inventario.Infraestructura.BaseDatos import BaseDatos
from Sistema_Inventario.Dominio.Bodega import Bodega
from Sistema_Inventario.Dominio.SeccionBodega import SeccionBodega
from Sistema_Inventario.Dominio.Producto import Producto
from Sistema_Inventario.Aplicacion.ControladorBodega import ControladorBodega
from Sistema_Inventario.Aplicacion.ControladorProducto import ControladorProducto
from Sistema_Inventario.Aplicacion.ControladorInventario import ControladorInventario


class InventarioIntegrationTest(unittest.TestCase):
    def setUp(self):
        descriptor, self.path = tempfile.mkstemp(suffix=".db")
        os.close(descriptor)
        self.db = BaseDatos(database=self.path)
        self.db.crearEsquema()

    def tearDown(self):
        self.db.desconectar()
        os.remove(self.path)

    def test_entrada_salida_y_transferencia(self):
        bodegas = ControladorBodega(self.db)
        origen = bodegas.gestionarBodega("crear", Bodega(nombre="Origen"))
        destino = bodegas.gestionarBodega("crear", Bodega(nombre="Destino"))
        sec_origen = bodegas.gestionarSeccion("crear", SeccionBodega(
            bodega_id=origen.id, nombre="A",
        ))
        sec_destino = bodegas.gestionarSeccion("crear", SeccionBodega(
            bodega_id=destino.id, nombre="B",
        ))
        productos = ControladorProducto(self.db)
        producto = productos.gestionarProducto("crear", Producto(
            nombre="Cable", codigo_barra="123456", precio=10,
        ))
        inventario = ControladorInventario(self.db)
        inventario.registrarEntrada(origen.id, [{
            "producto_id": producto.id, "seccion_id": sec_origen.id, "cantidad": 10,
        }])
        inventario.registrarTransferencia(origen.id, destino.id, [{
            "producto_id": producto.id,
            "seccion_origen_id": sec_origen.id,
            "seccion_destino_id": sec_destino.id,
            "cantidad": 4,
        }])

        stock = inventario.consultarStock()
        cantidades = {(fila["bodega"], fila["cantidad"]) for fila in stock}
        self.assertIn(("Origen", 6), cantidades)
        self.assertIn(("Destino", 4), cantidades)

    def test_salida_no_permite_stock_negativo(self):
        bodegas = ControladorBodega(self.db)
        origen = bodegas.gestionarBodega("crear", Bodega(nombre="Origen"))
        sec = bodegas.gestionarSeccion("crear", SeccionBodega(
            bodega_id=origen.id, nombre="A",
        ))
        productos = ControladorProducto(self.db)
        producto = productos.gestionarProducto("crear", Producto(
            nombre="Cable", codigo_barra="999", precio=10,
        ))
        inventario = ControladorInventario(self.db)
        inventario.registrarEntrada(origen.id, [{
            "producto_id": producto.id, "seccion_id": sec.id, "cantidad": 2,
        }])

        with self.assertRaises(ValueError):
            inventario.registrarSalida(origen.id, [{
                "producto_id": producto.id, "seccion_id": sec.id, "cantidad": 5,
            }])

        stock = inventario.consultarStock({"bodega_id": origen.id})
        self.assertEqual(stock[0]["cantidad"], 2)


if __name__ == "__main__":
    unittest.main()
