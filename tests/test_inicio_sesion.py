import unittest
from unittest.mock import Mock, patch

from Sistema_Inventario.Presentacion.Tema import crear_tabla
from Sistema_Inventario.Presentacion.VistaInicioSesion import VistaInicioSesion


class InicioSesionTests(unittest.TestCase):
    @patch("Sistema_Inventario.Presentacion.VistaInicioSesion.messagebox.showerror")
    def test_rechaza_credenciales_y_limpia_contrasena(
        self,
        mostrar_error_mock: Mock,
    ) -> None:
        vista = VistaInicioSesion.__new__(VistaInicioSesion)
        vista.usuario = Mock()
        vista.usuario.get.return_value = "inventario"
        vista.contrasena = Mock()
        vista.contrasena.get.return_value = "incorrecta"
        vista.entrada_contrasena = Mock()
        vista.controlador = Mock()
        vista.controlador.iniciarSesion.return_value = False
        vista.winfo_toplevel = Mock(return_value=Mock())

        vista._intentar_inicio()

        vista.controlador.iniciarSesion.assert_called_once_with(
            "inventario",
            "incorrecta",
        )
        vista.contrasena.set.assert_called_once_with("")
        vista.entrada_contrasena.focus_set.assert_called_once_with()
        mostrar_error_mock.assert_called_once()

    @patch("Sistema_Inventario.Presentacion.VistaInicioSesion.messagebox.showerror")
    def test_abre_aplicacion_despues_de_autenticar(
        self,
        _mostrar_error_mock: Mock,
    ) -> None:
        vista = VistaInicioSesion.__new__(VistaInicioSesion)
        vista.usuario = Mock()
        vista.usuario.get.return_value = "inventario"
        vista.contrasena = Mock()
        vista.contrasena.get.return_value = "una contraseña segura"
        vista.controlador = Mock()
        vista.controlador.iniciarSesion.return_value = True
        vista._al_autenticar = Mock()

        vista._intentar_inicio()

        vista._al_autenticar.assert_called_once_with()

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
