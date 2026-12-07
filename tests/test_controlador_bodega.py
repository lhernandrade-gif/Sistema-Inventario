import unittest
from unittest.mock import Mock, call

from Sistema_Inventario.Aplicacion.ControladorBodega import ControladorBodega
from Sistema_Inventario.Dominio.Bodega import Bodega
from Sistema_Inventario.Dominio.SeccionBodega import SeccionBodega


class ControladorBodegaTests(unittest.TestCase):
    def setUp(self) -> None:
        self.bodegas = Mock()
        self.secciones = Mock()
        self.controlador = ControladorBodega(self.bodegas, self.secciones)

    def test_crear_bodega_limpia_campos_y_devuelve_id(self) -> None:
        self.bodegas.crear.return_value = 10

        resultado = self.controlador.crearBodega(" Bodega Central ", " Santiago ")

        self.assertEqual(resultado, 10)
        bodega = self.bodegas.crear.call_args.args[0]
        self.assertIsInstance(bodega, Bodega)
        self.assertEqual(
            (bodega.id, bodega.nombre, bodega.ubicacion, bodega.activo),
            (0, "Bodega Central", "Santiago", True),
        )

    def test_listar_bodegas_oculta_inactivas_por_defecto(self) -> None:
        self.bodegas.listarPorEstado.return_value = []

        self.assertEqual(self.controlador.listarBodegas(), [])

        self.bodegas.listarPorEstado.assert_called_once_with(True)

    def test_listar_bodegas_puede_incluir_inactivas(self) -> None:
        self.bodegas.listarPorEstado.return_value = []

        self.controlador.listarBodegas(incluir_inactivas=True)

        self.bodegas.listarPorEstado.assert_called_once_with(None)

    def test_actualizar_bodega_parcialmente(self) -> None:
        self.bodegas.actualizar.return_value = 1

        resultado = self.controlador.actualizarBodega(10, {"ubicacion": "Norte"})

        self.assertEqual(resultado, 1)
        self.bodegas.actualizar.assert_called_once_with(
            {"id": 10, "ubicacion": "Norte"}
        )

    def test_baja_y_reactivacion_de_bodega_son_operaciones_separadas(self) -> None:
        self.bodegas.desactivarConSecciones.return_value = True
        self.bodegas.actualizar.return_value = 1

        self.assertTrue(self.controlador.desactivarBodega(10))
        self.assertTrue(self.controlador.reactivarBodega(10))

        self.bodegas.desactivarConSecciones.assert_called_once_with(10)
        self.bodegas.actualizar.assert_called_once_with(
            {"id": 10, "activo": True}
        )

    def test_crear_seccion_requiere_bodega_activa(self) -> None:
        self.bodegas.leer.return_value = {
            "id": 10,
            "nombre": "Central",
            "ubicacion": "Santiago",
            "activo": True,
        }
        self.secciones.crear.return_value = 20

        resultado = self.controlador.crearSeccion(10, " Pasillo A ")

        self.assertEqual(resultado, 20)
        seccion = self.secciones.crear.call_args.args[0]
        self.assertIsInstance(seccion, SeccionBodega)
        self.assertEqual(
            (seccion.id, seccion.bodega_id, seccion.nombre, seccion.activo),
            (0, 10, "Pasillo A", True),
        )

    def test_crear_seccion_rechaza_bodega_inexistente_o_inactiva(self) -> None:
        for bodega in (
            None,
            {"id": 10, "activo": False},
        ):
            with self.subTest(bodega=bodega):
                self.bodegas.leer.return_value = bodega
                with self.assertRaises(ValueError):
                    self.controlador.crearSeccion(10, "Pasillo A")
        self.secciones.crear.assert_not_called()

    def test_listar_secciones_delega_filtro_de_inactivas(self) -> None:
        self.secciones.listarPorBodega.return_value = []

        self.controlador.listarSeccionesPorBodega(10)
        self.controlador.listarSeccionesPorBodega(10, incluir_inactivas=True)

        self.assertEqual(
            self.secciones.listarPorBodega.call_args_list,
            [call(10, False), call(10, True)],
        )

    def test_obtener_seccion_oculta_si_la_bodega_esta_inactiva(self) -> None:
        self.secciones.leer.return_value = {
            "id": 20,
            "bodega_id": 10,
            "nombre": "Pasillo A",
            "activo": False,
        }
        self.bodegas.leer.return_value = {
            "id": 10,
            "nombre": "Central",
            "ubicacion": "Santiago",
            "activo": False,
        }

        self.assertIsNone(self.controlador.obtenerSeccion(20))
        resultado = self.controlador.obtenerSeccion(20, incluir_inactivas=True)

        self.assertIsInstance(resultado, SeccionBodega)
        self.assertFalse(resultado.activo)

    def test_actualizar_seccion_solo_permite_cambiar_nombre(self) -> None:
        self.secciones.actualizar.return_value = 1

        resultado = self.controlador.actualizarSeccion(20, {"nombre": "Pasillo B"})

        self.assertEqual(resultado, 1)
        self.secciones.actualizar.assert_called_once_with(
            {"id": 20, "nombre": "Pasillo B"}
        )

        with self.assertRaises(ValueError):
            self.controlador.actualizarSeccion(20, {"bodega_id": 11})

    def test_baja_y_reactivacion_de_seccion_delegan_reglas_de_estado(self) -> None:
        self.secciones.desactivarSiSinStockActivo.return_value = True
        self.secciones.reactivarSiBodegaActiva.return_value = True

        self.assertTrue(self.controlador.desactivarSeccion(20))
        self.assertTrue(self.controlador.reactivarSeccion(20))

        self.secciones.desactivarSiSinStockActivo.assert_called_once_with(20)
        self.secciones.reactivarSiBodegaActiva.assert_called_once_with(20)

    def test_rechaza_datos_invalidos_antes_de_persistir(self) -> None:
        acciones = (
            (lambda: self.controlador.crearBodega("", "Santiago"), ValueError),
            (lambda: self.controlador.crearBodega("Central", ""), ValueError),
            (lambda: self.controlador.crearSeccion(True, "Pasillo A"), TypeError),
            (
                lambda: self.controlador.actualizarBodega(
                    10,
                    {"desconocido": "valor"},
                ),
                ValueError,
            ),
        )
        for accion, error in acciones:
            with self.subTest(error=error):
                with self.assertRaises(error):
                    accion()
        self.bodegas.crear.assert_not_called()
        self.secciones.crear.assert_not_called()
        self.bodegas.actualizar.assert_not_called()


if __name__ == "__main__":
    unittest.main()
