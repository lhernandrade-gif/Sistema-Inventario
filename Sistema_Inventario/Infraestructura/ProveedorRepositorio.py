from .BaseRepositorio import BaseRepositorio
from ..Dominio.Proveedor import Proveedor


class ProveedorRepositorio(BaseRepositorio):
    def crear(self, entidad):
        if not entidad.nombre.strip():
            raise ValueError("El nombre del proveedor es obligatorio")
        cursor = self.db.ejecutarConsulta(
            "INSERT INTO proveedor (nombre, contacto) VALUES (?, ?)",
            (entidad.nombre.strip(), entidad.contacto.strip()),
        )
        entidad.id = cursor.lastrowid
        return entidad

    def leer(self, id):
        fila = self.db.obtenerUno("SELECT * FROM proveedor WHERE id = ?", (id,))
        return Proveedor(fila["id"], fila["nombre"], fila["contacto"]) if fila else None

    def actualizar(self, entidad):
        if entidad.id is None:
            raise ValueError("El proveedor debe tener un id")
        self.db.ejecutarConsulta(
            "UPDATE proveedor SET nombre = ?, contacto = ? WHERE id = ?",
            (entidad.nombre.strip(), entidad.contacto.strip(), entidad.id),
        )
        return entidad

    def eliminar(self, id):
        self.db.ejecutarConsulta("DELETE FROM proveedor WHERE id = ?", (id,))

    def listarTodos(self):
        return [Proveedor(r["id"], r["nombre"], r["contacto"])
                for r in self.db.obtenerFilas("SELECT * FROM proveedor ORDER BY nombre")]