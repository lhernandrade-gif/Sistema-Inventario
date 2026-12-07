import tkinter as tk
from tkinter import ttk, messagebox
from ..Aplicacion.ControladorProveedor import ControladorProveedor
from ..Dominio.Proveedor import Proveedor


class VistaProveedor(ttk.Frame):
    def __init__(self, master, controlador=None):
        super().__init__(master)
        self.controlador = controlador or ControladorProveedor()
        self._crearFormulario()

    def _crearFormulario(self):
        formulario = ttk.Frame(self); formulario.pack(fill="x", padx=10, pady=8)
        ttk.Label(formulario, text="Nombre").grid(row=0, column=0, sticky="w")
        ttk.Label(formulario, text="Contacto").grid(row=0, column=1, sticky="w")
        self.nombre = ttk.Entry(formulario, width=32); self.nombre.grid(row=1, column=0, padx=(0,8))
        self.contacto = ttk.Entry(formulario, width=32); self.contacto.grid(row=1, column=1)
        ttk.Button(formulario, text="Guardar", command=self.capturarProveedor).grid(row=1, column=2, padx=8)
        ttk.Button(formulario, text="Actualizar", command=self.actualizarSeleccionado).grid(row=1, column=3)

        self.tabla = ttk.Treeview(self, columns=("id", "nombre", "contacto"), show="headings")
        for col, titulo in (("id", "ID"), ("nombre", "Nombre"), ("contacto", "Contacto")):
            self.tabla.heading(col, text=titulo)
        self.tabla.pack(fill="both", expand=True, padx=10, pady=8)
        ttk.Button(self, text="Eliminar seleccionado", command=self.eliminarSeleccionado).pack(pady=5)
        self.mostrarResultados()

    def capturarProveedor(self):
        try:
            proveedor = Proveedor(nombre=self.nombre.get(), contacto=self.contacto.get())
            self.controlador.gestionarProveedor("crear", proveedor)
            self.nombre.delete(0, tk.END); self.contacto.delete(0, tk.END)
            self.mostrarResultados()
            messagebox.showinfo("Proveedor", "Proveedor guardado correctamente")
        except Exception as exc:
            messagebox.showerror("Error", str(exc))

    def actualizarSeleccionado(self):
        seleccionado = self.tabla.selection()
        if not seleccionado:
            messagebox.showwarning("Proveedor", "Seleccione un registro")
            return
        proveedor = Proveedor(
            id=int(self.tabla.item(seleccionado[0], "values")[0]),
            nombre=self.nombre.get(), contacto=self.contacto.get(),
        )
        try:
            self.controlador.gestionarProveedor("actualizar", proveedor)
            self.mostrarResultados()
        except Exception as exc:
            messagebox.showerror("Error", str(exc))

    def eliminarSeleccionado(self):
        seleccionado = self.tabla.selection()
        if seleccionado:
            id = int(self.tabla.item(seleccionado[0], "values")[0])
            self.controlador.gestionarProveedor("eliminar", id)
            self.mostrarResultados()

    def mostrarResultados(self):
        for fila in self.tabla.get_children():
            self.tabla.delete(fila)
        for proveedor in self.controlador.gestionarProveedor():
            self.tabla.insert("", tk.END, values=(proveedor.id, proveedor.nombre, proveedor.contacto))