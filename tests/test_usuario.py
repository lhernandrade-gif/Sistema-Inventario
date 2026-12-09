import unittest
from unittest.mock import Mock

from Sistema_Inventario.Aplicacion.ControladorUsuario import ControladorUsuario
from Sistema_Inventario.Dominio.Usuario import Usuario
from Sistema_Inventario.Infraestructura.UsuarioRepositorio import UsuarioRepositorio


class UsuarioTests(unittest.TestCase):
    def test_hash_de_contrasena_es_salado_y_verificable(self) -> None:
        usuario = Usuario.crearConContrasena(
            "inventario",
            "Abcdef1-",
        )
        mismo_usuario = Usuario.crearConContrasena(
            "inventario",
            "Abcdef1-",
        )

        self.assertNotIn("Abcdef1-", usuario.password_hash)
        self.assertTrue(usuario.password_hash.startswith("scrypt$"))
        self.assertNotEqual(usuario.password_hash, mismo_usuario.password_hash)
        self.assertTrue(usuario.verificarContrasena("Abcdef1-"))
        self.assertFalse(usuario.verificarContrasena("otra contraseña segura"))

    def test_rechaza_contrasena_corta_al_registrar(self) -> None:
        with self.assertRaisesRegex(ValueError, "al menos 8"):
            Usuario.crearConContrasena("inventario", "Abc12-7")

    def test_rechaza_contrasena_sin_letra_numero_o_simbolo(self) -> None:
        for contrasena in ("1234567-", "Abcdefg-", "Abcdefg1"):
            with self.subTest(contrasena=contrasena):
                with self.assertRaises(ValueError):
                    Usuario.crearConContrasena("inventario", contrasena)

    def test_acepta_contrasena_en_el_limite_maximo(self) -> None:
        contrasena = "A1-" + "x" * 17
        usuario = Usuario.crearConContrasena("inventario", contrasena)

        self.assertTrue(usuario.verificarContrasena(contrasena))

    def test_rechaza_nombre_o_contrasena_mayor_a_20_caracteres(self) -> None:
        with self.assertRaisesRegex(ValueError, "nombre de usuario.*20"):
            Usuario.crearConContrasena("u" * 21, "Abcdef1-")
        with self.assertRaisesRegex(ValueError, "contraseña.*20"):
            Usuario.crearConContrasena("inventario", "A1-" + "x" * 18)

    def test_repositorio_inicia_sesion_con_credenciales_verificadas(self) -> None:
        usuario = Usuario.crearConContrasena(
            "inventario",
            "Abcdef1-",
        )
        db = Mock()
        db.ejecutarConsulta.return_value = [
            {
                "id": 4,
                "nombre": "inventario",
                "password_hash": usuario.password_hash,
            }
        ]
        repositorio = UsuarioRepositorio(db)

        self.assertTrue(
            repositorio.iniciarSesion("inventario", "Abcdef1-")
        )
        db.ejecutarConsulta.assert_called_once_with(
            "SELECT `id`, `nombre`, `password_hash` FROM `usuario` "
            "WHERE `nombre` = %s LIMIT 1",
            ("inventario",),
        )

    def test_repositorio_rechaza_credenciales_incorrectas(self) -> None:
        usuario = Usuario.crearConContrasena(
            "inventario",
            "Abcdef1-",
        )
        db = Mock()
        db.ejecutarConsulta.return_value = [
            {
                "id": 4,
                "nombre": "inventario",
                "password_hash": usuario.password_hash,
            }
        ]
        repositorio = UsuarioRepositorio(db)

        self.assertFalse(
            repositorio.iniciarSesion("inventario", "Wrong1-123")
        )

    def test_controlador_registra_solo_el_hash(self) -> None:
        db = Mock()
        db.ejecutarConsulta.return_value = {"lastrowid": 8, "rowcount": 1}
        repositorio = UsuarioRepositorio(db)
        controlador = ControladorUsuario(repositorio)

        usuario_id = controlador.registrarUsuario(
            "inventario",
            "Abcdef1-",
        )

        self.assertEqual(usuario_id, 8)
        sql, parametros = db.ejecutarConsulta.call_args.args
        self.assertEqual(
            sql,
            "INSERT INTO `usuario` (`nombre`, `password_hash`) VALUES (%s, %s)",
        )
        self.assertEqual(parametros[0], "inventario")
        self.assertNotEqual(parametros[1], "Abcdef1-")
        usuario_persistido = Usuario(0, "inventario", parametros[1])
        self.assertTrue(
            usuario_persistido.verificarContrasena("Abcdef1-")
        )


if __name__ == "__main__":
    unittest.main()
