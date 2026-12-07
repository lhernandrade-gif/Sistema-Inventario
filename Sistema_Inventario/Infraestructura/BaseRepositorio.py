class BaseRepositorio:
    def __init__(self, db=None):
        if db is None:
            from .BaseDatos import BaseDatos
            db = BaseDatos()
        self.db = db

    def crear(self, entidad):
        raise NotImplementedError

    def leer(self, id):
        raise NotImplementedError

    def actualizar(self, entidad):
        raise NotImplementedError

    def eliminar(self, id):
        raise NotImplementedError


# Compatibilidad con el nombre usado en algunas versiones del diagrama UML.
BaseRepository = BaseRepositorio