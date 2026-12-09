from ..Dominio.Usuario import Usuario
from ..Infraestructura.UsuarioRepositorio import UsuarioRepositorio


class ControladorUsuario:
    def __init__(self, repositorio: UsuarioRepositorio) -> None:
        self.repositorio = repositorio

    def registrarUsuario(self, nombre: str, contrasena: str) -> int:
        usuario = Usuario.crearConContrasena(nombre, contrasena)
        return self.repositorio.crear(usuario)

    def iniciarSesion(self, nombre: str, contrasena: str) -> bool:
        nombre = Usuario.validarNombre(nombre)
        if not isinstance(contrasena, str):
            raise TypeError("La contraseña debe ser texto")
        if len(contrasena) > 20:
            raise ValueError("La contraseña no puede exceder 20 caracteres")
        return self.repositorio.iniciarSesion(nombre, contrasena)
