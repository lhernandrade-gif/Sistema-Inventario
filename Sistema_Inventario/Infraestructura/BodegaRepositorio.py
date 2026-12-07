from .BaseRepositorio import BaseRepositorio
from ..Dominio.Bodega import Bodega


class BodegaRepositorio(BaseRepositorio):
    def crear(self, entidad):
        if not entidad.nombre.strip():
            raise ValueError("El nombre de la bodega es obligatorio")
        cursor = self.db.ejecutarConsulta(
            "INSERT INTO bodega (nombre, ubicacion) VALUES (?, ?)",
            (entidad.nombre.strip(), entidad.ubicacion.strip()),
        )
        entidad.id = cursor.lastrowid
        return entidad

    def leer(self, id):
        fila = self.db.obtenerUno("SELECT * FROM bodega WHERE id = ?", (id,))
        return Bodega(fila["id"], fila["nombre"], fila["ubicacion"]) if fila else None

    def actualizar(self, entidad):
        self.db.ejecutarConsulta(
            "UPDATE bodega SET nombre = ?, ubicacion = ? WHERE id = ?",
            (entidad.nombre.strip(), entidad.ubicacion.strip(), entidad.id),
        )
        return entidad

    def eliminar(self, id):
        self.db.ejecutarConsulta("DELETE FROM bodega WHERE id = ?", (id,))

    def listarTodas(self):
        return [Bodega(r["id"], r["nombre"], r["ubicacion"])
                for r in self.db.obtenerFilas("SELECT * FROM bodega ORDER BY nombre")]