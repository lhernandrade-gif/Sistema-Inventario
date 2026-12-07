from .BaseRepositorio import BaseRepositorio
from ..Dominio.SeccionBodega import SeccionBodega


class SeccionBodegaRepositorio(BaseRepositorio):
    def crear(self, entidad):
        cursor = self.db.ejecutarConsulta(
            "INSERT INTO seccion_bodega (bodega_id, nombre) VALUES (?, ?)",
            (entidad.bodega_id, entidad.nombre.strip()),
        )
        entidad.id = cursor.lastrowid
        return entidad

    def leer(self, id):
        fila = self.db.obtenerUno("SELECT * FROM seccion_bodega WHERE id = ?", (id,))
        return SeccionBodega(fila["id"], fila["bodega_id"], fila["nombre"]) if fila else None

    def actualizar(self, entidad):
        self.db.ejecutarConsulta(
            "UPDATE seccion_bodega SET bodega_id = ?, nombre = ? WHERE id = ?",
            (entidad.bodega_id, entidad.nombre.strip(), entidad.id),
        )
        return entidad

    def eliminar(self, id):
        self.db.ejecutarConsulta("DELETE FROM seccion_bodega WHERE id = ?", (id,))

    def listarPorBodega(self, bodega_id):
        return [SeccionBodega(r["id"], r["bodega_id"], r["nombre"])
                for r in self.db.obtenerFilas(
                    "SELECT * FROM seccion_bodega WHERE bodega_id = ? ORDER BY nombre",
                    (bodega_id,),
                )]