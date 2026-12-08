import unittest
from unittest.mock import Mock

from Sistema_Inventario.Aplicacion.ControladorUsuario import ControladorUsuario
from Sistema_Inventario.Dominio.Usuario import Usuario
from Sistema_Inventario.Infraestructura.UsuarioRepositorio import UsuarioRepositorio


class UsuarioTests(unittest.TestCase):
    def test_hash_de_contrasena_es_salado_y_verificable(self) -> None:
        usuario = Usuario.crearConContrasena(
            "inventario",
            "una contraseña segura",
        )
        mismo_usuario = Usuario.crearConContrasena(
            "inventario",
            "una contraseña segura",
        )

        self.assertNotIn("una contraseña segura", usuario.password_hash)
        self.assertTrue(usuario.password_hash.startswith("scrypt$"))
        self.assertNotEqual(usuario.password_hash, mismo_usuario.password_hash)
        self.assertTrue(usuario.verificarContrasena("una contraseña segura"))
        self.assertFalse(usuario.verificarContrasena("otra contraseña segura"))

    def test_rechaza_contrasena_corta_al_registrar(self) -> None:
        with self.assertRaisesRegex(ValueError, "al menos 12"):
            Usuario.crearConContrasena("inventario", "corta")

    def test_repositorio_inicia_sesion_con_credenciales_verificadas(self) -> None:
        usuario = Usuario.crearConContrasena(
            "inventario",
            "una contraseña segura",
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
            repositorio.iniciarSesion("inventario", "una contraseña segura")
        )
        db.ejecutarConsulta.assert_called_once_with(
            "SELECT `id`, `nombre`, `password_hash` FROM `usuario` "
            "WHERE `nombre` = %s LIMIT 1",
            ("inventario",),
        )

    def test_repositorio_rechaza_credenciales_incorrectas(self) -> None:
        usuario = Usuario.crearConContrasena(
            "inventario",
            "una contraseña segura",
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
            repositorio.iniciarSesion("inventario", "contraseña incorrecta")
        )

    def test_controlador_registra_solo_el_hash(self) -> None:
        db = Mock()
        db.ejecutarConsulta.return_value = {"lastrowid": 8, "rowcount": 1}
        repositorio = UsuarioRepositorio(db)
        controlador = ControladorUsuario(repositorio)

        usuario_id = controlador.registrarUsuario(
            "inventario",
            "una contraseña segura",
        )

        self.assertEqual(usuario_id, 8)
        sql, parametros = db.ejecutarConsulta.call_args.args
        self.assertEqual(
            sql,
            "INSERT INTO `usuario` (`nombre`, `password_hash`) VALUES (%s, %s)",
        )
        self.assertEqual(parametros[0], "inventario")
        self.assertNotEqual(parametros[1], "una contraseña segura")
        usuario_persistido = Usuario(0, "inventario", parametros[1])
        self.assertTrue(
            usuario_persistido.verificarContrasena("una contraseña segura")
        )


if __name__ == "__main__":
    unittest.main()
