from datetime import datetime
from .BaseRepositorio import BaseRepositorio
from ..Dominio.MovimientoStock import MovimientoStock
from ..Dominio.TipoMovimiento import TipoMovimiento


class MovimientoStockRepositorio(BaseRepositorio):
    def crear(self, entidad):
        tipo = entidad.tipo_movimiento.value if isinstance(entidad.tipo_movimiento, TipoMovimiento) else str(entidad.tipo_movimiento)
        fecha = entidad.fecha.isoformat() if isinstance(entidad.fecha, datetime) else str(entidad.fecha)
        cursor = self.db.ejecutarConsulta(
            """INSERT INTO movimiento_stock
               (tipo_movimiento, fecha, origen_bodega_id, destino_bodega_id)
               VALUES (?, ?, ?, ?)""",
            (tipo, fecha, entidad.origen_bodega_id, entidad.destino_bodega_id),
        )
        entidad.id = cursor.lastrowid
        return entidad

    def leer(self, id):
        fila = self.db.obtenerUno("SELECT * FROM movimiento_stock WHERE id = ?", (id,))
        return self._convertir(fila) if fila else None

    def actualizar(self, entidad):
        tipo = entidad.tipo_movimiento.value if isinstance(entidad.tipo_movimiento, TipoMovimiento) else str(entidad.tipo_movimiento)
        self.db.ejecutarConsulta(
            "UPDATE movimiento_stock SET tipo_movimiento = ?, origen_bodega_id = ?, destino_bodega_id = ? WHERE id = ?",
            (tipo, entidad.origen_bodega_id, entidad.destino_bodega_id, entidad.id),
        )
        return entidad

    def eliminar(self, id):
        self.db.ejecutarConsulta("DELETE FROM movimiento_stock WHERE id = ?", (id,))

    def listarPorTipo(self, tipo):
        valor = tipo.value if isinstance(tipo, TipoMovimiento) else str(tipo)
        filas = self.db.obtenerFilas(
            "SELECT * FROM movimiento_stock WHERE tipo_movimiento = ? ORDER BY id DESC",
            (valor,),
        )
        return [self._convertir(fila) for fila in filas]

    def listarTodos(self):
        filas = self.db.obtenerFilas("SELECT * FROM movimiento_stock ORDER BY id DESC")
        return [self._convertir(fila) for fila in filas]

    def _convertir(self, fila):
        return MovimientoStock(
            fila["id"], TipoMovimiento(fila["tipo_movimiento"]), fila["fecha"],
            fila["origen_bodega_id"], fila["destino_bodega_id"],
        )