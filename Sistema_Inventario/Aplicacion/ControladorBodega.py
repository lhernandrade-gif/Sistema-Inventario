from ..Infraestructura.BaseDatos import BaseDatos
from ..Infraestructura.BodegaRepositorio import BodegaRepositorio
from ..Infraestructura.SeccionBodegaRepositorio import SeccionBodegaRepositorio


class ControladorBodega:
    def __init__(self, db=None):
        self.db = db or BaseDatos()
        self.db.crearEsquema()
        self.bodegas = BodegaRepositorio(self.db)
        self.secciones = SeccionBodegaRepositorio(self.db)

    def gestionarBodega(self, accion="listar", bodega=None):
        accion = accion.lower()
        if accion == "crear":
            return self.bodegas.crear(bodega)
        if accion == "leer":
            return self.bodegas.leer(bodega)
        if accion == "actualizar":
            return self.bodegas.actualizar(bodega)
        if accion == "eliminar":
            self.bodegas.eliminar(bodega)
            return True
        return self.bodegas.listarTodas()

    def gestionarSeccion(self, accion="listar", seccion=None):
        accion = accion.lower()
        if accion == "crear":
            return self.secciones.crear(seccion)
        if accion == "leer":
            return self.secciones.leer(seccion)
        if accion == "actualizar":
            return self.secciones.actualizar(seccion)
        if accion == "eliminar":
            self.secciones.eliminar(seccion)
            return True
        bodega_id = getattr(seccion, "bodega_id", seccion)
        return self.secciones.listarPorBodega(bodega_id)