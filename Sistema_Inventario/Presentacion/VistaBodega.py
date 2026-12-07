import tkinter as tk
from tkinter import ttk, messagebox
from ..Aplicacion.ControladorBodega import ControladorBodega
from ..Dominio.Bodega import Bodega
from ..Dominio.SeccionBodega import SeccionBodega


class VistaBodega(ttk.Frame):
    def __init__(self, master, controlador=None):
        super().__init__(master)
        self.controlador = controlador or ControladorBodega()
        self._crearFormulario()

    def _crearFormulario(self):
        form = ttk.Frame(self); form.pack(fill="x", padx=10, pady=8)
        ttk.Label(form, text="Bodega").grid(row=0, column=0)
        ttk.Label(form, text="Ubicación").grid(row=0, column=1)
        ttk.Label(form, text="Sección").grid(row=0, column=2)
        self.nombre = ttk.Entry(form, width=25); self.nombre.grid(row=1, column=0)
        self.ubicacion = ttk.Entry(form, width=25); self.ubicacion.grid(row=1, column=1)
        self.seccion = ttk.Entry(form, width=20); self.seccion.grid(row=1, column=2)
        ttk.Button(form, text="Guardar bodega", command=lambda: self.gestionarBodega("crear")).grid(row=1, column=3, padx=5)
        ttk.Button(form, text="Guardar sección", command=lambda: self.gestionarSeccion("crear")).grid(row=1, column=4)
        self.tabla = ttk.Treeview(self, columns=("id", "nombre", "ubicacion"), show="headings")
        for col, text in (("id", "ID"), ("nombre", "Nombre"), ("ubicacion", "Ubicación")):
            self.tabla.heading(col, text=text)
        self.tabla.pack(fill="both", expand=True, padx=10, pady=8)
        self.mostrarResultados()

    def gestionarBodega(self, accion="listar"):
        try:
            if accion == "crear":
                self.controlador.gestionarBodega("crear", Bodega(
                    nombre=self.nombre.get(), ubicacion=self.ubicacion.get(),
                ))
                messagebox.showinfo("Bodega", "Bodega guardada")
            self.mostrarResultados()
        except Exception as exc:
            messagebox.showerror("Error", str(exc))

    def gestionarSeccion(self, accion="listar"):
        seleccionado = self.tabla.selection()
        if not seleccionado:
            messagebox.showwarning("Sección", "Seleccione una bodega")
            return
        bodega_id = int(self.tabla.item(seleccionado[0], "values")[0])
        try:
            self.controlador.gestionarSeccion("crear", SeccionBodega(
                bodega_id=bodega_id, nombre=self.seccion.get(),
            ))
            messagebox.showinfo("Sección", "Sección guardada")
        except Exception as exc:
            messagebox.showerror("Error", str(exc))

    def mostrarResultados(self):
        for fila in self.tabla.get_children():
            self.tabla.delete(fila)
        for bodega in self.controlador.gestionarBodega():
            self.tabla.insert("", tk.END, values=(bodega.id, bodega.nombre, bodega.ubicacion))