from ..Infraestructura.BaseDatos import BaseDatos
from ..Infraestructura.ProductoRepositorio import ProductoRepositorio
from ..Infraestructura.ProductoProveedorRepositorio import ProductoProveedorRepositorio
from ..Infraestructura.APIConsultaCodigoBarra import APIConsultaCodigoBarra
from ..Infraestructura.APIConversorMoneda import APIConversorMoneda


class ControladorProducto:
    def __init__(self, db=None, api_codigo=None, api_moneda=None):
        self.db = db or BaseDatos()
        self.db.crearEsquema()
        self.productos = ProductoRepositorio(self.db)
        self.producto_proveedor = ProductoProveedorRepositorio(self.db)
        self.api_codigo = api_codigo or APIConsultaCodigoBarra()
        self.api_moneda = api_moneda or APIConversorMoneda()

    def gestionarProducto(self, accion="listar", producto=None):
        accion = accion.lower()
        if accion == "crear":
            return self.productos.crear(producto)
        if accion == "leer":
            return self.productos.leer(producto)
        if accion == "actualizar":
            return self.productos.actualizar(producto)
        if accion == "eliminar":
            self.productos.eliminar(producto)
            return True
        return self.productos.listarTodos()

    def buscarYRegistrarPorCodigo(self, codigo_barra):
        codigo_barra = str(codigo_barra).strip()
        existente = self.productos.buscarPorCodigoBarra(codigo_barra)
        if existente:
            return existente
        datos = self.api_codigo.consultarCodigo(codigo_barra)
        from ..Dominio.Producto import Producto
        return self.productos.crear(Producto(
            nombre=datos["nombre"], codigo_barra=codigo_barra, precio=float(datos.get("precio", 0)),
        ))

    def listarAsociaciones(self, producto_id):
        return self.producto_proveedor.listarPorProducto(producto_id)

    def asociarProveedor(self, asociacion):
        return self.producto_proveedor.crear(asociacion)

    def calcularPrecios(self, producto_id, moneda_destino):
        producto = self.productos.leer(producto_id)
        if not producto:
            raise ValueError("Producto no encontrado")
        asociaciones = self.producto_proveedor.listarPorProducto(producto_id)
        resultados = []
        for asociacion in asociaciones:
            monto = float(asociacion["costo"])
            convertido = self.api_moneda.convertirMoneda(
                monto, asociacion["moneda"], moneda_destino,
            )
            resultados.append({
                "proveedor": asociacion["proveedor_nombre"],
                "costo_original": monto,
                "moneda": moneda_destino.upper(),
                "costo_convertido": convertido,
            })
        return resultados