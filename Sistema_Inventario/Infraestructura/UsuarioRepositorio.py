from ..Dominio.Usuario import Usuario
from .BaseRepositorio import BaseRepositorio


class UsuarioRepositorio(BaseRepositorio):
    @property
    def _tabla(self) -> str:
        return "usuario"

    @property
    def _columnas(self) -> tuple[str, ...]:
        return ("nombre", "password_hash")

    def iniciarSesion(self, nombre: str, contrasena: str) -> bool:
        if not isinstance(nombre, str) or not nombre.strip():
            raise ValueError("El nombre de usuario no puede estar vacío")
        if not isinstance(contrasena, str):
            raise TypeError("La contraseña debe ser texto")

        sql = (
            "SELECT `id`, `nombre`, `password_hash` FROM `usuario` "
            "WHERE `nombre` = %s LIMIT 1"
        )
        resultado = self._ejecutarConsultaTraducida(sql, (nombre.strip(),))
        if not isinstance(resultado, list):
            raise TypeError("La consulta de inicio de sesión no devolvió filas")
        if not resultado:
            return False

        fila = resultado[0]
        usuario = Usuario(fila["id"], fila["nombre"], fila["password_hash"])
        return usuario.verificarContrasena(contrasena)
