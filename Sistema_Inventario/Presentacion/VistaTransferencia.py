import tkinter as tk
from tkinter import ttk, messagebox
from ..Aplicacion.ControladorInventario import ControladorInventario


class VistaTransferencia(ttk.Frame):
    def __init__(self, master, controlador=None):
        super().__init__(master)
        self.controlador = controlador or ControladorInventario()
        self._crearFormulario()

    def _crearFormulario(self):
        form = ttk.Frame(self); form.pack(fill="x", padx=10, pady=10)
        campos = (
            ("Origen", "origen"), ("Destino", "destino"),
            ("Sección origen", "seccion_origen"), ("Sección destino", "seccion_destino"),
            ("Producto", "producto"), ("Cantidad", "cantidad"),
        )
        self.entradas = {}
        for i, (texto, clave) in enumerate(campos):
            ttk.Label(form, text=texto).grid(row=0, column=i)
            entrada = ttk.Entry(form, width=12)
            entrada.grid(row=1, column=i)
            self.entradas[clave] = entrada
        ttk.Button(form, text="Transferir", command=self.capturarTransferencia).grid(row=1, column=6, padx=8)
        self.resultado = ttk.Label(self, text="")
        self.resultado.pack(pady=10)

    def capturarTransferencia(self):
        try:
            item = {
                "producto_id": int(self.entradas["producto"].get()),
                "cantidad": int(self.entradas["cantidad"].get()),
                "seccion_origen_id": int(self.entradas["seccion_origen"].get()) if self.entradas["seccion_origen"].get() else None,
                "seccion_destino_id": int(self.entradas["seccion_destino"].get()) if self.entradas["seccion_destino"].get() else None,
            }
            movimiento = self.controlador.registrarTransferencia(
                int(self.entradas["origen"].get()),
                int(self.entradas["destino"].get()),
                [item],
            )
            self.mostrarResultado(movimiento)
        except Exception as exc:
            messagebox.showerror("Error", str(exc))

    def mostrarResultado(self, movimiento):
        texto = f"Transferencia #{movimiento.id} registrada correctamente"
        self.resultado.configure(text=texto)
        messagebox.showinfo("Transferencia", texto)