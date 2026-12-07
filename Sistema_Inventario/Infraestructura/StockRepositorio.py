from .BaseRepositorio import BaseRepositorio
from ..Dominio.Stock import Stock


class StockRepositorio(BaseRepositorio):
    def crear(self, entidad):
        cursor = self.db.ejecutarConsulta(
            "INSERT INTO stock (producto_id, seccion_bodega_id, cantidad) VALUES (?, ?, ?)",
            (entidad.producto_id, entidad.seccion_bodega_id, entidad.cantidad),
        )
        entidad.id = cursor.lastrowid
        return entidad

    def leer(self, id):
        fila = self.db.obtenerUno("SELECT * FROM stock WHERE id = ?", (id,))
        return Stock(fila["id"], fila["producto_id"], fila["seccion_bodega_id"], fila["cantidad"]) if fila else None

    def actualizar(self, entidad):
        self.db.ejecutarConsulta(
            "UPDATE stock SET cantidad = ? WHERE id = ?",
            (entidad.cantidad, entidad.id),
        )
        return entidad

    def eliminar(self, id):
        self.db.ejecutarConsulta("DELETE FROM stock WHERE id = ?", (id,))

    def buscarPorProductoYSeccion(self, producto_id, seccion_id):
        fila = self.db.obtenerUno(
            "SELECT * FROM stock WHERE producto_id = ? AND seccion_bodega_id = ?",
            (producto_id, seccion_id),
        )
        return Stock(fila["id"], fila["producto_id"], fila["seccion_bodega_id"], fila["cantidad"]) if fila else None

    def consultarStock(self, filtros=None):
        filtros = filtros or {}
        sql = """SELECT s.*, p.nombre AS producto, p.codigo_barra,
                        sec.nombre AS seccion, b.id AS bodega_id, b.nombre AS bodega
                 FROM stock s
                 JOIN producto p ON p.id = s.producto_id
                 JOIN seccion_bodega sec ON sec.id = s.seccion_bodega_id
                 JOIN bodega b ON b.id = sec.bodega_id WHERE 1=1"""
        params = []
        if filtros.get("producto_id"):
            sql += " AND s.producto_id = ?"; params.append(filtros["producto_id"])
        if filtros.get("seccion_id"):
            sql += " AND s.seccion_bodega_id = ?"; params.append(filtros["seccion_id"])
        if filtros.get("bodega_id"):
            sql += " AND b.id = ?"; params.append(filtros["bodega_id"])
        sql += " ORDER BY b.nombre, sec.nombre, p.nombre"
        return self.db.obtenerFilas(sql, params)