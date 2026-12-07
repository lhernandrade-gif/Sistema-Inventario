import tkinter as tk
from tkinter import ttk
from .VistaProveedor import VistaProveedor
from .VistaProducto import VistaProducto
from .VistaBodega import VistaBodega
from .VistaMovimientoStock import VistaMovimientoStock
from .VistaTransferencia import VistaTransferencia


class AppInventario(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Sistema de Control de Inventario")
        self.geometry("1100x650")
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True)
        self.vistas = {
            "proveedores": VistaProveedor(self.notebook),
            "productos": VistaProducto(self.notebook),
            "bodegas": VistaBodega(self.notebook),
            "movimientos": VistaMovimientoStock(self.notebook),
            "transferencias": VistaTransferencia(self.notebook),
        }
        for nombre, vista in self.vistas.items():
            titulos = {
                "proveedores": "Proveedores", "productos": "Productos",
                "bodegas": "Bodegas", "movimientos": "Movimientos",
                "transferencias": "Transferencias",
            }
            self.notebook.add(vista, text=titulos[nombre])

    def iniciar(self):
        self.mainloop()

    def mostrarVista(self, nombre_vista):
        claves = {
            "proveedor": "proveedores", "proveedores": "proveedores",
            "producto": "productos", "productos": "productos",
            "bodega": "bodegas", "bodegas": "bodegas",
            "movimiento": "movimientos", "movimientos": "movimientos",
            "transferencia": "transferencias", "transferencias": "transferencias",
        }
        clave = claves.get(str(nombre_vista).lower())
        if clave:
            self.notebook.select(self.vistas[clave])