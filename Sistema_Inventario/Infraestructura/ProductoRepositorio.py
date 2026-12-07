from .BaseRepositorio import BaseRepositorio
from ..Dominio.Producto import Producto


class ProductoRepositorio(BaseRepositorio):
    def crear(self, entidad):
        if not entidad.nombre.strip() or not entidad.codigo_barra.strip():
            raise ValueError("Nombre y código de barras son obligatorios")
        cursor = self.db.ejecutarConsulta(
            "INSERT INTO producto (nombre, codigo_barra, precio) VALUES (?, ?, ?)",
            (entidad.nombre.strip(), entidad.codigo_barra.strip(), float(entidad.precio)),
        )
        entidad.id = cursor.lastrowid
        return entidad

    def leer(self, id):
        fila = self.db.obtenerUno("SELECT * FROM producto WHERE id = ?", (id,))
        return Producto(fila["id"], fila["nombre"], fila["codigo_barra"], fila["precio"]) if fila else None

    def actualizar(self, entidad):
        if entidad.id is None:
            raise ValueError("El producto debe tener un id")
        self.db.ejecutarConsulta(
            "UPDATE producto SET nombre = ?, codigo_barra = ?, precio = ? WHERE id = ?",
            (entidad.nombre.strip(), entidad.codigo_barra.strip(), float(entidad.precio), entidad.id),
        )
        return entidad

    def eliminar(self, id):
        self.db.ejecutarConsulta("DELETE FROM producto WHERE id = ?", (id,))

    def listarTodos(self):
        return [Producto(r["id"], r["nombre"], r["codigo_barra"], r["precio"])
                for r in self.db.obtenerFilas("SELECT * FROM producto ORDER BY nombre")]

    def buscarPorCodigoBarra(self, codigo_barra):
        fila = self.db.obtenerUno("SELECT * FROM producto WHERE codigo_barra = ?", (codigo_barra,))
        return Producto(fila["id"], fila["nombre"], fila["codigo_barra"], fila["precio"]) if fila else None