import tkinter as tk
from importlib import import_module
from tkinter import ttk


class AppInventario(tk.Tk):
    VISTAS = (
        ("proveedores", "Proveedores", "VistaProveedor"),
        ("productos", "Productos", "VistaProducto"),
        ("bodegas", "Bodegas", "VistaBodega"),
        ("movimientos", "Movimientos", "VistaMovimientoStock"),
        ("transferencias", "Transferencias", "VistaTransferencia"),
    )

    def __init__(self):
        super().__init__()
        self.title("Sistema de Inventario")
        self.geometry("1100x700")
        self.minsize(800, 560)

        self._vistas = {}
        self._vista_activa = None

        self.columnconfigure(0, weight=0)
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)

        self._crear_menu_lateral()
        self._crear_area_contenido()
        self.iniciar()

    def _crear_menu_lateral(self):
        contenedor = ttk.Frame(self, padding=12)
        contenedor.grid(row=0, column=0, sticky="ns")

        ttk.Label(
            contenedor,
            text="INVENTARIO",
            font=("TkDefaultFont", 12, "bold"),
            anchor="center",
        ).pack(fill="x", pady=(0, 16))

        for nombre_vista, etiqueta, _ in self.VISTAS:
            boton = ttk.Button(
                contenedor,
                text=etiqueta,
                command=lambda nombre=nombre_vista: self.mostrarVista(nombre),
            )
            boton.pack(fill="x", pady=3)

    def _crear_area_contenido(self):
        self._area_contenido = ttk.Frame(self, padding=20)
        self._area_contenido.grid(row=0, column=1, sticky="nsew")
        self._area_contenido.rowconfigure(0, weight=1)
        self._area_contenido.columnconfigure(0, weight=1)

    def iniciar(self):
        self.mostrarVista("proveedores")

    def mostrarVista(self, nombre_vista):
        nombre_normalizado = str(nombre_vista).strip().lower()

        for nombre, _, clase in self.VISTAS:
            if nombre_normalizado in (nombre, clase.lower()):
                nombre_normalizado = nombre
                break

        if nombre_normalizado not in dict(
            (nombre, clase) for nombre, _, clase in self.VISTAS
        ):
            raise ValueError(
                "Vista desconocida. Opciones validas: "
                + ", ".join(nombre for nombre, _, _ in self.VISTAS)
            )

        for vista in self._vistas.values():
            vista.grid_remove()

        if nombre_normalizado not in self._vistas:
            vista = self._crear_vista(nombre_normalizado)
            vista.grid(row=0, column=0, sticky="nsew")
            self._vistas[nombre_normalizado] = vista
        else:
            vista = self._vistas[nombre_normalizado]
            vista.grid(row=0, column=0, sticky="nsew")

        self._vista_activa = nombre_normalizado

    def _crear_vista(self, nombre_vista):
        configuracion = next(
            item for item in self.VISTAS if item[0] == nombre_vista
        )
        _, etiqueta, nombre_clase = configuracion

        nombre_modulo = (
            f"Vista{nombre_clase.removeprefix('Vista')}"
        )

        try:
            if __package__:
                modulo = import_module(f".{nombre_modulo}", __package__)
            else:
                modulo = import_module(
                    f"Sistema_Inventario.Presentacion.{nombre_modulo}"
                )
        except Exception as error:
            return self._crear_placeholder(
                etiqueta,
                f"No fue posible cargar esta vista: {error}",
            )

        clase_vista = getattr(modulo, nombre_clase, None)

        if clase_vista is not None:
            try:
                return clase_vista(self._area_contenido)
            except Exception as error:
                return self._crear_placeholder(
                    etiqueta,
                    f"No fue posible cargar esta vista: {error}",
                )

        return self._crear_placeholder(
            etiqueta,
            "Esta vista aun no ha sido implementada.",
        )

    def _crear_placeholder(self, titulo, mensaje):
        marco = ttk.Frame(self._area_contenido)
        marco.rowconfigure(0, weight=1)
        marco.columnconfigure(0, weight=1)

        contenido = ttk.Frame(marco)
        contenido.grid(row=0, column=0)

        ttk.Label(
            contenido,
            text=titulo,
            font=("TkDefaultFont", 18, "bold"),
        ).pack(pady=(0, 10))

        ttk.Label(
            contenido,
            text=mensaje,
            foreground="#555555",
            justify="center",
        ).pack()

        return marco


if __name__ == "__main__":
    app = AppInventario()
    app.mainloop()