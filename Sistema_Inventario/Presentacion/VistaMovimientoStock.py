import tkinter as tk
from tkinter import ttk, messagebox
from ..Aplicacion.ControladorInventario import ControladorInventario


class VistaMovimientoStock(ttk.Frame):
    def __init__(self, master, controlador=None):
        super().__init__(master)
        self.controlador = controlador or ControladorInventario()
        self._crearFormulario()

    def _crearFormulario(self):
        form = ttk.Frame(self); form.pack(fill="x", padx=10, pady=8)
        for i, texto in enumerate(("Bodega ID", "Sección ID", "Producto ID", "Cantidad")):
            ttk.Label(form, text=texto).grid(row=0, column=i)
        self.bodega = ttk.Entry(form, width=10); self.bodega.grid(row=1, column=0)
        self.seccion = ttk.Entry(form, width=10); self.seccion.grid(row=1, column=1)
        self.producto = ttk.Entry(form, width=10); self.producto.grid(row=1, column=2)
        self.cantidad = ttk.Entry(form, width=10); self.cantidad.grid(row=1, column=3)
        ttk.Button(form, text="Entrada", command=lambda: self.capturarMovimiento("entrada")).grid(row=1, column=4, padx=4)
        ttk.Button(form, text="Salida", command=lambda: self.capturarMovimiento("salida")).grid(row=1, column=5)
        ttk.Button(form, text="Conciliar", command=lambda: self.capturarMovimiento("conciliacion")).grid(row=1, column=6)
        ttk.Button(form, text="Actualizar stock", command=self.mostrarStock).grid(row=1, column=7, padx=4)
        self.tabla = ttk.Treeview(self, columns=("bodega", "seccion", "producto", "codigo", "cantidad"), show="headings")
        for col, texto in (("bodega", "Bodega"), ("seccion", "Sección"), ("producto", "Producto"),
                           ("codigo", "Código"), ("cantidad", "Cantidad")):
            self.tabla.heading(col, text=texto)
        self.tabla.pack(fill="both", expand=True, padx=10, pady=8)
        self.mostrarStock()

    def capturarMovimiento(self, tipo):
        try:
            bodega_id = int(self.bodega.get())
            item = {
                "producto_id": int(self.producto.get()),
                "cantidad": int(self.cantidad.get()),
                "seccion_id": int(self.seccion.get()) if self.seccion.get() else None,
            }
            if tipo == "entrada":
                self.controlador.registrarEntrada(bodega_id, [item])
            elif tipo == "salida":
                self.controlador.registrarSalida(bodega_id, [item])
            else:
                item["cantidad_real"] = int(self.cantidad.get())
                self.controlador.registrarConciliacion(bodega_id, [item])
            self.mostrarResultado(f"{tipo.capitalize()} registrada correctamente")
            self.mostrarStock()
        except Exception as exc:
            messagebox.showerror("Error", str(exc))

    def mostrarStock(self):
        for fila in self.tabla.get_children():
            self.tabla.delete(fila)
        for fila in self.controlador.consultarStock():
            self.tabla.insert("", tk.END, values=(fila["bodega"], fila["seccion"], fila["producto"],
                                                   fila["codigo_barra"], fila["cantidad"]))

    def mostrarResultado(self, texto):
        messagebox.showinfo("Movimiento", texto)