from ..Infraestructura.BaseDatos import BaseDatos
from ..Infraestructura.ProveedorRepositorio import ProveedorRepositorio
from ..Dominio.Proveedor import Proveedor


class ControladorProveedor:
    def __init__(self, db=None):
        self.db = db or BaseDatos()
        self.db.crearEsquema()
        self.repositorio = ProveedorRepositorio(self.db)

    def gestionarProveedor(self, accion="listar", proveedor=None):
        accion = accion.lower()
        if accion == "crear":
            return self.repositorio.crear(proveedor)
        if accion == "leer":
            return self.repositorio.leer(proveedor)
        if accion == "actualizar":
            return self.repositorio.actualizar(proveedor)
        if accion == "eliminar":
            self.repositorio.eliminar(proveedor)
            return True
        return self.repositorio.listarTodos()