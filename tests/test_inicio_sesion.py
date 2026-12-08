import unittest
from unittest.mock import Mock, patch

from Sistema_Inventario.Presentacion.Tema import crear_tabla
from Sistema_Inventario.Presentacion.VistaInicioSesion import (
    VistaInicioSesion,
    validar_credenciales,
)


class InicioSesionTests(unittest.TestCase):
    def test_acepta_las_credenciales_configuradas(self) -> None:
        self.assertTrue(validar_credenciales("admin", "1130"))

    def test_rechaza_credenciales_invalidas(self) -> None:
        for usuario, contrasena in (
            ("otro", "1130"),
            ("admin", "incorrecta"),
            ("", ""),
        ):
            with self.subTest(usuario=usuario):
                self.assertFalse(validar_credenciales(usuario, contrasena))

    @patch(
        "Sistema_Inventario.Presentacion.VistaInicioSesion.validar_credenciales",
        return_value=False,
    )
    def test_muestra_mensaje_rojo_al_rechazar_credenciales(
        self,
        _validar_mock: Mock,
    ) -> None:
        vista = VistaInicioSesion.__new__(VistaInicioSesion)
        vista.usuario = Mock()
        vista.usuario.get.return_value = "admin"
        vista.contrasena = Mock()
        vista.contrasena.get.return_value = "incorrecta"
        vista.mensaje = Mock()
        vista.entrada_contrasena = Mock()

        vista._intentar_inicio()

        vista.mensaje.set.assert_called_once_with(
            "El usuario o la contraseña son incorrectos."
        )
        vista.contrasena.set.assert_called_once_with("")
        vista.entrada_contrasena.focus_set.assert_called_once_with()

    @patch("Sistema_Inventario.Presentacion.Tema.ttk.Scrollbar")
    @patch("Sistema_Inventario.Presentacion.Tema.ttk.Treeview")
    @patch("Sistema_Inventario.Presentacion.Tema.ttk.Frame")
    def test_tabla_conecta_deslizadores_vertical_y_horizontal(
        self,
        frame_mock: Mock,
        treeview_mock: Mock,
        scrollbar_mock: Mock,
    ) -> None:
        marco = frame_mock.return_value
        tabla = treeview_mock.return_value
        barra_vertical = Mock()
        barra_horizontal = Mock()
        scrollbar_mock.side_effect = [barra_vertical, barra_horizontal]

        crear_tabla(Mock(), (("nombre", "Nombre", 140),))

        self.assertEqual(scrollbar_mock.call_count, 2)
        self.assertEqual(
            tabla.configure.call_args.kwargs,
            {
                "yscrollcommand": barra_vertical.set,
                "xscrollcommand": barra_horizontal.set,
            },
        )
        barra_vertical.grid.assert_called_once_with(row=0, column=1, sticky="ns")
        barra_horizontal.grid.assert_called_once_with(
            row=1,
            column=0,
            sticky="ew",
        )
        marco.rowconfigure.assert_called_once_with(0, weight=1)
        marco.columnconfigure.assert_called_once_with(0, weight=1)


if __name__ == "__main__":
    unittest.main()
