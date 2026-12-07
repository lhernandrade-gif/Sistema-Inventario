import tkinter as tk
from tkinter import ttk, messagebox
from ..Aplicacion.ControladorProducto import ControladorProducto
from ..Dominio.Producto import Producto


class VistaProducto(ttk.Frame):
    def __init__(self, master, controlador=None):
        super().__init__(master)
        self.controlador = controlador or ControladorProducto()
        self._crearFormulario()

    def _crearFormulario(self):
        form = ttk.Frame(self); form.pack(fill="x", padx=10, pady=8)
        ttk.Label(form, text="Nombre").grid(row=0, column=0)
        ttk.Label(form, text="Código de barras").grid(row=0, column=1)
        ttk.Label(form, text="Precio").grid(row=0, column=2)
        self.nombre = ttk.Entry(form, width=24); self.nombre.grid(row=1, column=0)
        self.codigo = ttk.Entry(form, width=22); self.codigo.grid(row=1, column=1)
        self.precio = ttk.Entry(form, width=12); self.precio.grid(row=1, column=2)
        ttk.Button(form, text="Buscar/registrar", command=self.capturarCodigoBarra).grid(row=1, column=3, padx=5)
        ttk.Button(form, text="Guardar", command=self.capturarProducto).grid(row=1, column=4)
        self.tabla = ttk.Treeview(self, columns=("id", "nombre", "codigo", "precio"), show="headings")
        for col, text in (("id", "ID"), ("nombre", "Nombre"), ("codigo", "Código"), ("precio", "Precio")):
            self.tabla.heading(col, text=text)
        self.tabla.pack(fill="both", expand=True, padx=10, pady=8)
        ttk.Button(self, text="Eliminar", command=self.eliminarSeleccionado).pack(pady=5)
        self.mostrarResultados()

    def capturarProducto(self):
        try:
            producto = Producto(
                nombre=self.nombre.get(), codigo_barra=self.codigo.get(),
                precio=float(self.precio.get() or 0),
            )
            self.controlador.gestionarProducto("crear", producto)
            self.mostrarResultados()
            messagebox.showinfo("Producto", "Producto guardado")
        except Exception as exc:
            messagebox.showerror("Error", str(exc))

    def capturarCodigoBarra(self):
        try:
            producto = self.controlador.buscarYRegistrarPorCodigo(self.codigo.get())
            self.nombre.delete(0, tk.END); self.nombre.insert(0, producto.nombre)
            self.precio.delete(0, tk.END); self.precio.insert(0, str(producto.precio))
            self.mostrarResultados()
        except Exception as exc:
            messagebox.showerror("Código de barras", str(exc))

    def eliminarSeleccionado(self):
        seleccionado = self.tabla.selection()
        if seleccionado:
            id = int(self.tabla.item(seleccionado[0], "values")[0])
            self.controlador.gestionarProducto("eliminar", id)
            self.mostrarResultados()

    def mostrarResultados(self):
        for fila in self.tabla.get_children():
            self.tabla.delete(fila)
        for producto in self.controlador.gestionarProducto():
            self.tabla.insert("", tk.END, values=(
                producto.id, producto.nombre, producto.codigo_barra, producto.precio,
            ))