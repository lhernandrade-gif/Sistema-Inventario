import unittest
from unittest.mock import Mock, patch

from Sistema_Inventario.Presentacion.AppInventario import AppInventario
from Sistema_Inventario.Presentacion.VistaBusqueda import VistaBusqueda


class PresentacionUXTests(unittest.TestCase):
    def test_busqueda_muestra_estado_booleano_como_texto(self) -> None:
        for valor, esperado in (
            (True, "Activo"),
            (1, "Activo"),
            ("1", "Activo"),
            (False, "Inactivo"),
            (0, "Inactivo"),
            ("0", "Inactivo"),
        ):
            with self.subTest(valor=valor):
                self.assertEqual(
                    VistaBusqueda._formatear_valor("activo", valor),
                    esperado,
                )

    def test_busqueda_mantiene_otros_valores_sin_cambios(self) -> None:
        self.assertEqual(
            VistaBusqueda._formatear_valor("nombre", "Proveedor Uno"),
            "Proveedor Uno",
        )
        self.assertEqual(VistaBusqueda._formatear_valor("nombre", None), "")

    def test_busqueda_normaliza_palabras_de_estado(self) -> None:
        for termino, esperado in (
            ("Activo", "1"),
            (" aCtIvO ", "1"),
            ("Inactivo", "0"),
            ("  INACTIVO  ", "0"),
        ):
            with self.subTest(termino=termino):
                self.assertEqual(
                    VistaBusqueda._normalizar_termino("activo", termino),
                    esperado,
                )

    def test_busqueda_recorta_espacios_en_otros_atributos(self) -> None:
        self.assertEqual(
            VistaBusqueda._normalizar_termino("nombre", "  Central  "),
            "Central",
        )

    def test_buscar_envia_estado_normalizado_a_persistencia(self) -> None:
        vista = VistaBusqueda.__new__(VistaBusqueda)
        vista.tabla = Mock()
        vista.tabla.get.return_value = "bodega"
        vista.atributo = Mock()
        vista.atributo.get.return_value = "activo"
        vista.termino = Mock()
        vista.termino.get.return_value = "  iNaCtIvO "
        vista.base_datos = Mock()
        vista.base_datos.buscarEnTabla.return_value = []
        vista.ejecutar = Mock(
            side_effect=lambda operacion, _mensaje: (True, operacion())
        )
        vista._mostrar_filas = Mock()
        vista._reportar = Mock()

        vista.buscar()

        vista.base_datos.buscarEnTabla.assert_called_once_with(
            "bodega",
            "activo",
            "0",
        )

    @patch("Sistema_Inventario.Presentacion.AppInventario.VistaBusqueda")
    @patch("Sistema_Inventario.Presentacion.AppInventario.tk.Toplevel")
    def test_busqueda_se_abre_en_ventana_independiente(
        self,
        toplevel_mock: Mock,
        vista_mock: Mock,
    ) -> None:
        app = AppInventario.__new__(AppInventario)
        app.ventana = Mock()
        app.controladores = {"base_datos": Mock()}
        app._reportar = Mock()
        ventana_busqueda = toplevel_mock.return_value

        app.mostrar_busqueda()

        toplevel_mock.assert_called_once_with(app.ventana)
        ventana_busqueda.title.assert_called_once()
        ventana_busqueda.geometry.assert_called_once_with("1120x720")
        vista_mock.assert_called_once_with(
            ventana_busqueda,
            app.controladores["base_datos"],
            ventana_busqueda.destroy,
            app._reportar,
        )
        vista_mock.return_value.pack.assert_called_once_with(
            fill="both",
            expand=True,
        )


if __name__ == "__main__":
    unittest.main()
