import unittest
from unittest.mock import Mock, patch

import main


class MainTests(unittest.TestCase):
    @patch("main.AppInventario")
    @patch("main.crear_controladores")
    @patch("main.VistaInicioSesion")
    @patch("main.tk.Tk")
    def test_main_crea_y_ejecuta_la_aplicacion(
        self,
        tk_mock: Mock,
        inicio_sesion_mock: Mock,
        crear_controladores_mock: Mock,
        app_mock: Mock,
    ) -> None:
        ventana = tk_mock.return_value
        controladores = crear_controladores_mock.return_value

        main.main()

        tk_mock.assert_called_once_with()
        inicio_sesion_mock.assert_called_once()
        self.assertIs(inicio_sesion_mock.call_args.args[0], ventana)
        crear_controladores_mock.assert_not_called()
        app_mock.assert_not_called()
        ventana.winfo_children.return_value = [Mock()]
        inicio_sesion_mock.call_args.args[1]()
        ventana.winfo_children.return_value[0].destroy.assert_called_once_with()
        crear_controladores_mock.assert_called_once_with()
        app_mock.assert_called_once_with(ventana, controladores)
        ventana.mainloop.assert_called_once_with()


if __name__ == "__main__":
    unittest.main()
