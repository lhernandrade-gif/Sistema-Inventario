from .BaseRepositorio import BaseRepositorio
from ..Dominio.Detalle_MovimientoStock import Detalle_MovimientoStock


class DetalleMovimientoRepositorio(BaseRepositorio):
    def crear(self, entidad):
        cursor = self.db.ejecutarConsulta(
            "INSERT INTO detalle_movimiento_stock (movimiento_id, stock_id, cantidad) VALUES (?, ?, ?)",
            (entidad.movimiento_id, entidad.stock_id, entidad.cantidad),
        )
        entidad.id = cursor.lastrowid
        return entidad

    def leer(self, id):
        fila = self.db.obtenerUno("SELECT * FROM detalle_movimiento_stock WHERE id = ?", (id,))
        return Detalle_MovimientoStock(fila["id"], fila["movimiento_id"], fila["stock_id"], fila["cantidad"]) if fila else None

    def actualizar(self, entidad):
        self.db.ejecutarConsulta(
            "UPDATE detalle_movimiento_stock SET stock_id = ?, cantidad = ? WHERE id = ?",
            (entidad.stock_id, entidad.cantidad, entidad.id),
        )
        return entidad

    def eliminar(self, id):
        self.db.ejecutarConsulta("DELETE FROM detalle_movimiento_stock WHERE id = ?", (id,))

    def listarPorMovimiento(self, movimiento_id):
        return [Detalle_MovimientoStock(r["id"], r["movimiento_id"], r["stock_id"], r["cantidad"])
                for r in self.db.obtenerFilas(
                    "SELECT * FROM detalle_movimiento_stock WHERE movimiento_id = ?",
                    (movimiento_id,),
                )]