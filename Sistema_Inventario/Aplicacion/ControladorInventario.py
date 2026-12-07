from ..Infraestructura.BaseDatos import BaseDatos
from ..Infraestructura.StockRepositorio import StockRepositorio
from ..Infraestructura.MovimientoStockRepositorio import MovimientoStockRepositorio
from ..Infraestructura.DetalleMovimientoRepositorio import DetalleMovimientoRepositorio
from ..Infraestructura.SeccionBodegaRepositorio import SeccionBodegaRepositorio
from ..Dominio.MovimientoStock import MovimientoStock
from ..Dominio.Detalle_MovimientoStock import Detalle_MovimientoStock
from ..Dominio.Stock import Stock
from ..Dominio.TipoMovimiento import TipoMovimiento


class ControladorInventario:
    def __init__(self, db=None):
        self.db = db or BaseDatos()
        self.db.crearEsquema()
        self.stock = StockRepositorio(self.db)
        self.movimientos = MovimientoStockRepositorio(self.db)
        self.detalles = DetalleMovimientoRepositorio(self.db)
        self.secciones = SeccionBodegaRepositorio(self.db)

    def _seccionesDeBodega(self, bodega_id):
        return self.secciones.listarPorBodega(bodega_id)

    def _resolverSeccion(self, bodega_id, item):
        seccion_id = item.get("seccion_id") or item.get("seccion_bodega_id")
        if seccion_id:
            seccion = self.secciones.leer(seccion_id)
            if not seccion or seccion.bodega_id != bodega_id:
                raise ValueError("La sección no pertenece a la bodega indicada")
            return seccion_id
        secciones = self._seccionesDeBodega(bodega_id)
        if len(secciones) != 1:
            raise ValueError("Indique una sección válida")
        return secciones[0].id

    def _obtenerOCrearStock(self, producto_id, seccion_id):
        stock = self.stock.buscarPorProductoYSeccion(producto_id, seccion_id)
        if stock is None:
            stock = self.stock.crear(Stock(
                producto_id=producto_id, seccion_bodega_id=seccion_id, cantidad=0,
            ))
        return stock

    def _guardarMovimiento(self, tipo, origen=None, destino=None):
        return self.movimientos.crear(MovimientoStock(
            tipo_movimiento=tipo, origen_bodega_id=origen, destino_bodega_id=destino,
        ))

    def registrarEntrada(self, bodega_id, lista_items):
        if not lista_items:
            raise ValueError("Debe indicar al menos un producto")
        with self.db.transaccion():
            movimiento = self._guardarMovimiento(TipoMovimiento.ENTRADA, destino=bodega_id)
            for item in lista_items:
                producto_id = int(item["producto_id"])
                cantidad = int(item["cantidad"])
                if cantidad < 0:
                    raise ValueError("La cantidad debe ser positiva")
                seccion_id = self._resolverSeccion(bodega_id, item)
                stock = self._obtenerOCrearStock(producto_id, seccion_id)
                stock.aumentar(cantidad)
                self.stock.actualizar(stock)
                self.detalles.crear(Detalle_MovimientoStock(
                    movimiento_id=movimiento.id, stock_id=stock.id, cantidad=cantidad,
                ))
        return movimiento

    def registrarSalida(self, bodega_id, lista_items):
        if not lista_items:
            raise ValueError("Debe indicar al menos un producto")
        with self.db.transaccion():
            movimiento = self._guardarMovimiento(TipoMovimiento.SALIDA, origen=bodega_id)
            for item in lista_items:
                producto_id = int(item["producto_id"])
                cantidad = int(item["cantidad"])
                seccion_id = self._resolverSeccion(bodega_id, item)
                stock = self.stock.buscarPorProductoYSeccion(producto_id, seccion_id)
                if stock is None:
                    raise ValueError("No existe stock para el producto indicado")
                stock.disminuir(cantidad)
                self.stock.actualizar(stock)
                self.detalles.crear(Detalle_MovimientoStock(
                    movimiento_id=movimiento.id, stock_id=stock.id, cantidad=cantidad,
                ))
        return movimiento

    def registrarTransferencia(self, bodega_origen_id, bodega_destino_id, lista_items):
        if bodega_origen_id == bodega_destino_id:
            raise ValueError("El origen y el destino deben ser distintos")
        if not lista_items:
            raise ValueError("Debe indicar al menos un producto")
        with self.db.transaccion():
            movimiento = self._guardarMovimiento(
                TipoMovimiento.TRANSFERENCIA, bodega_origen_id, bodega_destino_id,
            )
            for item in lista_items:
                producto_id = int(item["producto_id"])
                cantidad = int(item["cantidad"])
                origen_item = {
                    "seccion_id": item.get("seccion_origen_id") or item.get("seccion_id"),
                }
                destino_item = {
                    "seccion_id": item.get("seccion_destino_id"),
                }
                seccion_origen = self._resolverSeccion(bodega_origen_id, origen_item)
                seccion_destino = self._resolverSeccion(bodega_destino_id, destino_item)
                origen = self.stock.buscarPorProductoYSeccion(producto_id, seccion_origen)
                if origen is None:
                    raise ValueError("No existe stock en la bodega de origen")
                origen.disminuir(cantidad)
                destino = self._obtenerOCrearStock(producto_id, seccion_destino)
                destino.aumentar(cantidad)
                self.stock.actualizar(origen)
                self.stock.actualizar(destino)
                self.detalles.crear(Detalle_MovimientoStock(
                    movimiento_id=movimiento.id, stock_id=origen.id, cantidad=cantidad,
                ))
        return movimiento

    def registrarConciliacion(self, bodega_id, lista_items):
        if not lista_items:
            raise ValueError("Debe indicar al menos un producto")
        with self.db.transaccion():
            movimiento = self._guardarMovimiento(TipoMovimiento.CONCILIACION, destino=bodega_id)
            for item in lista_items:
                producto_id = int(item["producto_id"])
                cantidad_real = int(item.get("cantidad_real", item.get("cantidad")))
                seccion_id = self._resolverSeccion(bodega_id, item)
                stock = self._obtenerOCrearStock(producto_id, seccion_id)
                stock.conciliar(cantidad_real)
                self.stock.actualizar(stock)
                self.detalles.crear(Detalle_MovimientoStock(
                    movimiento_id=movimiento.id, stock_id=stock.id,
                    cantidad=cantidad_real,
                ))
        return movimiento

    def consultarStock(self, filtros=None):
        return self.stock.consultarStock(filtros)

    def listarPorTipo(self, tipo):
        return self.movimientos.listarPorTipo(tipo)

    def listarTodosMovimientos(self):
        return self.movimientos.listarTodos()

    def listarPorMovimiento(self, movimiento_id):
        return self.detalles.listarPorMovimiento(movimiento_id)