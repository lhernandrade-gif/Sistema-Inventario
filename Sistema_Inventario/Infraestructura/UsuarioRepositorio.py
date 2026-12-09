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
        nombre = Usuario.validarNombre(nombre)
        if not isinstance(contrasena, str):
            raise TypeError("La contraseña debe ser texto")
        if len(contrasena) > 20:
            raise ValueError("La contraseña no puede exceder 20 caracteres")

        sql = (
            "SELECT `id`, `nombre`, `password_hash` FROM `usuario` "
            "WHERE `nombre` = %s LIMIT 1"
        )
        resultado = self._ejecutarConsultaTraducida(sql, (nombre,))
        if not isinstance(resultado, list):
            raise TypeError("La consulta de inicio de sesión no devolvió filas")
        if not resultado:
            return False

        fila = resultado[0]
        usuario = Usuario(fila["id"], fila["nombre"], fila["password_hash"])
        return usuario.verificarContrasena(contrasena)
