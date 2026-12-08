import unittest
from unittest.mock import Mock, call

from Sistema_Inventario.Aplicacion.ControladorProveedor import ControladorProveedor
from Sistema_Inventario.Dominio.Proveedor import Proveedor


class ControladorProveedorTests(unittest.TestCase):
    def setUp(self) -> None:
        self.repositorio = Mock()
        self.controlador = ControladorProveedor(self.repositorio)

    def test_crear_normaliza_datos_y_entrega_entidad_al_repositorio(self) -> None:
        self.repositorio.crear.return_value = 12

        resultado = self.controlador.crearProveedor(
            "  Proveedor Uno ",
            " correo@ejemplo.test ",
            " +56 9 1234 5678 ",
            " Ana ",
            " Av. Siempre Viva 123 ",
            " Santiago ",
            " Chile ",
        )

        self.assertEqual(resultado, 12)
        self.repositorio.crear.assert_called_once()
        proveedor = self.repositorio.crear.call_args.args[0]
        self.assertIsInstance(proveedor, Proveedor)
        self.assertEqual(
            (
                proveedor.id,
                proveedor.nombre,
                proveedor.correo,
                proveedor.telefono,
                proveedor.persona_contacto,
                proveedor.activo,
                proveedor.direccion,
                proveedor.ciudad,
                proveedor.pais,
            ),
            (
                0,
                "Proveedor Uno",
                "correo@ejemplo.test",
                "+56 9 1234 5678",
                "Ana",
                True,
                "Av. Siempre Viva 123",
                "Santiago",
                "Chile",
            ),
        )

    def test_crear_permite_datos_de_contacto_opcionales_vacios(self) -> None:
        self.repositorio.crear.return_value = 1

        self.controlador.crearProveedor(
            "Proveedor Uno",
            "correo@ejemplo.test",
            " ",
            direccion=" ",
        )

        proveedor = self.repositorio.crear.call_args.args[0]
        self.assertIsNone(proveedor.telefono)
        self.assertIsNone(proveedor.persona_contacto)
        self.assertIsNone(proveedor.direccion)
        self.assertIsNone(proveedor.ciudad)
        self.assertIsNone(proveedor.pais)

    def test_obtener_convierte_fila_activa_a_entidad_de_dominio(self) -> None:
        self.repositorio.leer.return_value = {
            "id": 7,
            "nombre": "Proveedor Uno",
            "correo": "correo@ejemplo.test",
            "telefono": None,
            "persona_contacto": None,
            "activo": True,
            "direccion": "Av. Siempre Viva 123",
            "ciudad": "Santiago",
            "pais": "Chile",
        }

        resultado = self.controlador.obtenerProveedor(7)

        self.assertIsInstance(resultado, Proveedor)
        self.assertEqual(
            (resultado.id, resultado.nombre, resultado.correo, resultado.activo),
            (7, "Proveedor Uno", "correo@ejemplo.test", True),
        )
        self.assertEqual(resultado.direccion, "Av. Siempre Viva 123")
        self.assertEqual(resultado.ciudad, "Santiago")
        self.assertEqual(resultado.pais, "Chile")
        self.repositorio.leer.assert_called_once_with(7)

    def test_obtener_oculta_inactivos_salvo_solicitud_explicita(self) -> None:
        self.repositorio.leer.return_value = {
            "id": 7,
            "nombre": "Proveedor Uno",
            "correo": "correo@ejemplo.test",
            "telefono": None,
            "persona_contacto": None,
            "activo": False,
            "direccion": None,
        }

        self.assertIsNone(self.controlador.obtenerProveedor(7))
        resultado = self.controlador.obtenerProveedor(7, incluir_inactivos=True)

        self.assertIsInstance(resultado, Proveedor)
        self.assertFalse(resultado.activo)

    def test_listar_excluye_inactivos_por_defecto(self) -> None:
        self.repositorio.listarPorEstado.return_value = []

        self.assertEqual(self.controlador.listarProveedores(), [])

        self.repositorio.listarPorEstado.assert_called_once_with(True)

    def test_listar_puede_incluir_inactivos(self) -> None:
        self.repositorio.listarPorEstado.return_value = []

        self.assertEqual(
            self.controlador.listarProveedores(incluir_inactivos=True),
            [],
        )

        self.repositorio.listarPorEstado.assert_called_once_with(None)

    def test_actualizar_cambia_solo_los_campos_enviados(self) -> None:
        self.repositorio.actualizar.return_value = 1

        resultado = self.controlador.actualizarProveedor(
            7,
            {
                "telefono": " 123 ",
                "persona_contacto": None,
                "direccion": " Av. Uno 123 ",
                "ciudad": " Santiago ",
                "pais": " Chile ",
            },
        )

        self.assertEqual(resultado, 1)
        self.repositorio.actualizar.assert_called_once_with(
            {
                "id": 7,
                "telefono": "123",
                "persona_contacto": None,
                "direccion": "Av. Uno 123",
                "ciudad": "Santiago",
                "pais": "Chile",
            }
        )

    def test_actualizar_rechaza_correo_vacio_y_campos_no_permitidos(self) -> None:
        for cambios in (
            {"correo": " "},
            {"direccion": "x" * 256},
            {"ciudad": "x" * 151},
            {"pais": "x" * 101},
            {"activo": False},
            {},
        ):
            with self.subTest(cambios=cambios):
                with self.assertRaises(ValueError):
                    self.controlador.actualizarProveedor(7, cambios)
        self.repositorio.actualizar.assert_not_called()

    def test_desactivar_y_reactivar_cambian_estado_sin_eliminar(self) -> None:
        self.repositorio.actualizar.side_effect = [1, 1]

        self.assertTrue(self.controlador.desactivarProveedor(7))
        self.assertTrue(self.controlador.reactivarProveedor(7))

        self.assertEqual(
            self.repositorio.actualizar.call_args_list,
            [
                call({"id": 7, "activo": False}),
                call({"id": 7, "activo": True}),
            ],
        )
        self.repositorio.eliminar.assert_not_called()

    def test_validaciones_no_invocan_persistencia(self) -> None:
        casos = (
            (
                lambda: self.controlador.crearProveedor(
                    "",
                    "correo@ejemplo.test",
                ),
                ValueError,
            ),
            (lambda: self.controlador.crearProveedor("Proveedor", ""), ValueError),
            (
                lambda: self.controlador.crearProveedor(
                    "Proveedor",
                    "correo@ejemplo.test",
                    direccion="x" * 256,
                ),
                ValueError,
            ),
            (lambda: self.controlador.obtenerProveedor(True), TypeError),
            (lambda: self.controlador.listarProveedores(1), TypeError),
            (
                lambda: self.controlador.actualizarProveedor(
                    7,
                    {"desconocido": 1},
                ),
                ValueError,
            ),
        )
        for accion, error in casos:
            with self.subTest(error=error):
                with self.assertRaises(error):
                    accion()
        self.repositorio.crear.assert_not_called()
        self.repositorio.leer.assert_not_called()
        self.repositorio.listarPorEstado.assert_not_called()
        self.repositorio.actualizar.assert_not_called()


if __name__ == "__main__":
    unittest.main()
