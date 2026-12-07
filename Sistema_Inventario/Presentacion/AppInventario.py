import tkinter as tk
from collections.abc import Mapping
from tkinter import ttk
from typing import Any

from ..Aplicacion.ControladorBodega import ControladorBodega
from ..Aplicacion.ControladorInventario import ControladorInventario
from ..Aplicacion.ControladorProducto import ControladorProducto
from ..Aplicacion.ControladorProveedor import ControladorProveedor
from ..Infraestructura.APIConsultaCodigoBarra import APIConsultaCodigoBarra
from ..Infraestructura.APIConversorMoneda import APIConversorMoneda
from ..Infraestructura.BaseDatos import BaseDatos
from ..Infraestructura.BodegaRepositorio import BodegaRepositorio
from ..Infraestructura.DetalleMovimientoRepositorio import (
    DetalleMovimientoRepositorio,
)
from ..Infraestructura.MovimientoStockRepositorio import (
    MovimientoStockRepositorio,
)
from ..Infraestructura.ProductoProveedorRepositorio import (
    ProductoProveedorRepositorio,
)
from ..Infraestructura.ProductoRepositorio import ProductoRepositorio
from ..Infraestructura.ProveedorRepositorio import ProveedorRepositorio
from ..Infraestructura.SeccionBodegaRepositorio import (
    SeccionBodegaRepositorio,
)
from ..Infraestructura.StockRepositorio import StockRepositorio
from .Tema import FONDO, crear_encabezado, configurar_tema
from .VistaBodega import VistaBodega
from .VistaBusqueda import VistaBusqueda
from .VistaMovimientoStock import VistaMovimientoStock
from .VistaProducto import VistaProducto
from .VistaProveedor import VistaProveedor
from .VistaTransferencia import VistaTransferencia


class AppInventario:
    def __init__(
        self,
        ventana: tk.Tk,
        controladores: Mapping[str, Any],
    ) -> None:
        self.ventana = ventana
        self.controladores = controladores
        self.estado = tk.StringVar(master=ventana, value="Aplicación lista.")
        self.ventana.title("Sistema de Inventario")
        self.ventana.geometry("1120x760")
        self.ventana.minsize(900, 640)
        self.ventana.configure(background=FONDO)
        configurar_tema(ventana)

        self.contenedor = ttk.Frame(ventana, style="Page.TFrame")
        self.contenedor.pack(fill="both", expand=True)
        self.pie = ttk.Label(
            ventana,
            textvariable=self.estado,
            anchor="w",
            padding=(18, 10),
            style="Status.TLabel",
        )
        self.pie.pack(fill="x", side="bottom", padx=28, pady=(0, 14))
        self.mostrar_menu()

    def mostrar_menu(self) -> None:
        self._limpiar()
        pagina = ttk.Frame(self.contenedor, style="Page.TFrame", padding=(52, 40, 52, 28))
        pagina.pack(fill="both", expand=True)

        encabezado = crear_encabezado(
            pagina,
            "Control de inventario",
            "Administra productos, proveedores, bodegas y movimientos de stock.",
        )
        encabezado.pack(fill="x", pady=(0, 38))

        ttk.Label(pagina, text="¿Qué necesitas hacer?", style="Section.TLabel").pack(
            anchor="w",
            pady=(0, 18),
        )
        acciones = ttk.Frame(pagina, style="Page.TFrame")
        acciones.pack(fill="both", expand=True, padx=8)
        for columna in range(2):
            acciones.columnconfigure(columna, weight=1, uniform="acciones")
        for fila in range(2):
            acciones.rowconfigure(fila, weight=1, uniform="acciones")

        opciones = (
            ("Productos\nGestionar catálogo", self.mostrar_productos),
            ("Proveedores\nAdministrar contactos", self.mostrar_proveedores),
            ("Bodegas y secciones\nOrganizar ubicaciones", self.mostrar_bodegas),
            ("Inventario\nEntradas, salidas y conciliaciones", self.mostrar_inventario),
        )
        for indice, (texto, accion) in enumerate(opciones):
            boton = ttk.Button(
                acciones,
                text=texto,
                style="Card.TButton",
                command=accion,
            )
            boton.grid(
                row=indice // 2,
                column=indice % 2,
                sticky="nsew",
                padx=8,
                pady=8,
            )

        ttk.Button(
            pagina,
            text="Buscar registros",
            command=self.mostrar_busqueda,
        ).pack(anchor="e", pady=(14, 0))

    def mostrar_productos(self) -> None:
        self._mostrar(
            VistaProducto,
            self.controladores["producto"],
            self.controladores["proveedor"],
            self.mostrar_menu,
            self._reportar,
        )

    def mostrar_proveedores(self) -> None:
        self._mostrar(
            VistaProveedor,
            self.controladores["proveedor"],
            self.mostrar_menu,
            self._reportar,
        )

    def mostrar_bodegas(self) -> None:
        self._mostrar(
            VistaBodega,
            self.controladores["bodega"],
            self.mostrar_menu,
            self._reportar,
        )

    def mostrar_inventario(self) -> None:
        self._mostrar(
            VistaMovimientoStock,
            self.controladores["inventario"],
            self.mostrar_menu,
            self._reportar,
            self.mostrar_transferencia,
        )

    def mostrar_transferencia(self) -> None:
        self._mostrar(
            VistaTransferencia,
            self.controladores["inventario"],
            self.mostrar_inventario,
            self._reportar,
        )

    def mostrar_busqueda(self) -> None:
        self._mostrar(
            VistaBusqueda,
            self.controladores["base_datos"],
            self.mostrar_menu,
            self._reportar,
        )

    def _mostrar(self, vista: type[ttk.Frame], *argumentos: Any) -> None:
        self._limpiar()
        vista(self.contenedor, *argumentos).pack(fill="both", expand=True)

    def _limpiar(self) -> None:
        for widget in self.contenedor.winfo_children():
            widget.destroy()

    def _reportar(self, mensaje: str) -> None:
        self.estado.set(mensaje)


def crear_controladores() -> dict[str, Any]:
    base_datos = BaseDatos()
    bodega_repositorio = BodegaRepositorio(base_datos)
    seccion_repositorio = SeccionBodegaRepositorio(base_datos)
    producto_repositorio = ProductoRepositorio(base_datos)
    proveedor_repositorio = ProveedorRepositorio(base_datos)
    producto_proveedor_repositorio = ProductoProveedorRepositorio(base_datos)
    stock_repositorio = StockRepositorio(base_datos)
    movimiento_repositorio = MovimientoStockRepositorio(base_datos)
    detalle_repositorio = DetalleMovimientoRepositorio(base_datos)

    return {
        "base_datos": base_datos,
        "bodega": ControladorBodega(bodega_repositorio, seccion_repositorio),
        "producto": ControladorProducto(
            producto_repositorio,
            producto_proveedor_repositorio,
            proveedor_repositorio,
            APIConsultaCodigoBarra(),
            APIConversorMoneda(),
        ),
        "proveedor": ControladorProveedor(proveedor_repositorio),
        "inventario": ControladorInventario(
            bodega_repositorio,
            seccion_repositorio,
            producto_repositorio,
            stock_repositorio,
            movimiento_repositorio,
            detalle_repositorio,
        ),
    }


def main() -> None:
    ventana = tk.Tk()
    AppInventario(ventana, crear_controladores())
    ventana.mainloop()


if __name__ == "__main__":
    main()