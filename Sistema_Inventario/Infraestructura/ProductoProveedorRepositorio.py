from .BaseRepositorio import BaseRepositorio
from ..Dominio.Producto_Proveedor import Producto_Proveedor


class ProductoProveedorRepositorio(BaseRepositorio):
    def crear(self, entidad):
        cursor = self.db.ejecutarConsulta(
            "INSERT INTO producto_proveedor (producto_id, proveedor_id, costo, moneda) VALUES (?, ?, ?, ?)",
            (entidad.producto_id, entidad.proveedor_id, float(entidad.costo), entidad.moneda.upper()),
        )
        entidad.id = cursor.lastrowid
        return entidad

    def leer(self, id):
        fila = self.db.obtenerUno("SELECT * FROM producto_proveedor WHERE id = ?", (id,))
        return self._convertir(fila) if fila else None

    def actualizar(self, entidad):
        self.db.ejecutarConsulta(
            "UPDATE producto_proveedor SET proveedor_id = ?, costo = ?, moneda = ? WHERE id = ?",
            (entidad.proveedor_id, float(entidad.costo), entidad.moneda.upper(), entidad.id),
        )
        return entidad

    def eliminar(self, id):
        self.db.ejecutarConsulta("DELETE FROM producto_proveedor WHERE id = ?", (id,))

    def listarPorProducto(self, producto_id):
        filas = self.db.obtenerFilas(
            """SELECT pp.*, p.nombre AS proveedor_nombre
               FROM producto_proveedor pp JOIN proveedor p ON p.id = pp.proveedor_id
               WHERE pp.producto_id = ? ORDER BY p.nombre""",
            (producto_id,),
        )
        return filas

    def _convertir(self, fila):
        return Producto_Proveedor(
            fila["id"], fila["producto_id"], fila["proveedor_id"], fila["costo"], fila["moneda"]
        )