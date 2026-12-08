import unittest
from unittest.mock import Mock, patch

import main


class MainTests(unittest.TestCase):
    @patch("main.AppInventario")
    @patch("main.crear_controladores")
    @patch("main.ControladorUsuario")
    @patch("main.UsuarioRepositorio")
    @patch("main.BaseDatos")
    @patch("main.VistaInicioSesion")
    @patch("main.tk.Tk")
    def test_main_crea_y_ejecuta_la_aplicacion(
        self,
        tk_mock: Mock,
        inicio_sesion_mock: Mock,
        base_datos_mock: Mock,
        usuario_repositorio_mock: Mock,
        controlador_usuario_mock: Mock,
        crear_controladores_mock: Mock,
        app_mock: Mock,
    ) -> None:
        ventana = tk_mock.return_value
        base_datos = base_datos_mock.return_value
        repositorio_usuario = usuario_repositorio_mock.return_value
        controlador_usuario = controlador_usuario_mock.return_value

        main.main()

        tk_mock.assert_called_once_with()
        usuario_repositorio_mock.assert_called_once_with(base_datos)
        controlador_usuario_mock.assert_called_once_with(repositorio_usuario)
        inicio_sesion_mock.assert_called_once()
        self.assertIs(inicio_sesion_mock.call_args.args[0], ventana)
        self.assertIs(inicio_sesion_mock.call_args.args[1], controlador_usuario)
        crear_controladores_mock.assert_not_called()
        app_mock.assert_not_called()
        ventana.winfo_children.return_value = [Mock()]
        inicio_sesion_mock.call_args.args[2]()
        ventana.winfo_children.return_value[0].destroy.assert_called_once_with()
        crear_controladores_mock.assert_called_once_with(base_datos)
        app_mock.assert_called_once_with(
            ventana,
            crear_controladores_mock.return_value,
        )
        ventana.mainloop.assert_called_once_with()


if __name__ == "__main__":
    unittest.main()
