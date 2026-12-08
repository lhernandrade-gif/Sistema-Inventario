from ..Dominio.Usuario import Usuario
from ..Infraestructura.UsuarioRepositorio import UsuarioRepositorio


class ControladorUsuario:
    def __init__(self, repositorio: UsuarioRepositorio) -> None:
        self.repositorio = repositorio

    def registrarUsuario(self, nombre: str, contrasena: str) -> int:
        usuario = Usuario.crearConContrasena(nombre, contrasena)
        return self.repositorio.crear(usuario)

    def iniciarSesion(self, nombre: str, contrasena: str) -> bool:
        if not isinstance(nombre, str) or not nombre.strip():
            raise ValueError("El nombre de usuario no puede estar vacío")
        if not isinstance(contrasena, str):
            raise TypeError("La contraseña debe ser texto")
        return self.repositorio.iniciarSesion(nombre.strip(), contrasena)
