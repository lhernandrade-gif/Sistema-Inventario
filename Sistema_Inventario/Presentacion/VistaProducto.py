import tkinter as tk
from collections.abc import Callable
from decimal import Decimal, InvalidOperation
from tkinter import ttk

from ..Aplicacion.ControladorProducto import ControladorProducto
from .Tema import agregar_campo, crear_tabla
from .VistaBase import VistaBase


class VistaProducto(VistaBase):
    def __init__(
        self,
        master: ttk.Frame,
        controlador: ControladorProducto,
        volver: Callable[[], None],
        reportar: Callable[[str], None],
    ) -> None:
        super().__init__(
            master,
            "Productos",
            "Registra y actualiza el catálogo. Selecciona una fila para editarla.",
            volver,
            reportar,
        )
        self.controlador = controlador
        self.incluir_inactivos = tk.BooleanVar(master=self, value=False)
        self._productos = {}
        self._variables = {
            campo: tk.StringVar(master=self)
            for campo in (
                "id",
                "nombre",
                "codigo_barra",
                "precio",
                "marca",
                "modelo",
                "descripcion",
            )
        }
        self._construir()
        self.cargar()

    def _construir(self) -> None:
        self.contenido.columnconfigure(0, weight=1, minsize=360)
        self.contenido.columnconfigure(1, weight=2)
        self.contenido.rowconfigure(0, weight=1)

        formulario = ttk.LabelFrame(
            self.contenido,
            text="Datos del producto",
            padding=(8, 12),
        )
        formulario.grid(row=0, column=0, sticky="nsew", padx=(0, 14))
        campos = (
            ("ID (para editar)", "id"),
            ("Nombre", "nombre"),
            ("Código de barras", "codigo_barra"),
            ("Precio", "precio"),
            ("Marca", "marca"),
            ("Modelo", "modelo"),
            ("Descripción", "descripcion"),
        )
        for fila, (etiqueta, campo) in enumerate(campos):
            agregar_campo(formulario, etiqueta, self._variables[campo], fila)

        botones = ttk.Frame(formulario)
        botones.grid(
            row=len(campos),
            column=0,
            columnspan=2,
            sticky="e",
            padx=12,
            pady=(12, 4),
        )
        for columna in range(2):
            botones.columnconfigure(columna, weight=1)
        ttk.Button(
            botones,
            text="Crear producto",
            style="Primary.TButton",
            command=self.crear,
        ).grid(row=0, column=1, sticky="ew", padx=(4, 0), pady=(0, 6))
        ttk.Button(
            botones,
            text="Guardar cambios",
            command=self.actualizar,
        ).grid(row=1, column=1, sticky="ew", padx=(4, 0))
        ttk.Button(
            botones,
            text="Cambiar estado",
            command=self.cambiar_estado,
        ).grid(row=1, column=0, sticky="ew", padx=(0, 4))
        ttk.Button(
            botones,
            text="Limpiar",
            command=self.limpiar,
        ).grid(row=0, column=0, sticky="ew", padx=(0, 4), pady=(0, 6))

        listado = ttk.LabelFrame(
            self.contenido,
            text="Catálogo",
            padding=(10, 10),
        )
        listado.grid(row=0, column=1, sticky="nsew")
        listado.rowconfigure(1, weight=1)
        listado.columnconfigure(0, weight=1)
        ttk.Checkbutton(
            listado,
            text="Incluir productos inactivos",
            variable=self.incluir_inactivos,
            command=self.cargar,
        ).grid(row=0, column=0, sticky="w", pady=(0, 10))
        marco_tabla, self.tabla = crear_tabla(
            listado,
            (
                ("id", "ID", 55),
                ("nombre", "Nombre", 170),
                ("codigo", "Código de barras", 130),
                ("precio", "Precio", 90),
                ("activo", "Estado", 75),
            ),
            alto=16,
        )
        marco_tabla.grid(row=1, column=0, sticky="nsew")
        self.tabla.bind("<<TreeviewSelect>>", self._seleccionar)
        ttk.Button(
            listado,
            text="Actualizar lista",
            command=self.cargar,
        ).grid(row=2, column=0, sticky="e", pady=(10, 0))

    def crear(self) -> None:
        try:
            precio = self._leer_precio()
        except ValueError as exc:
            self.mostrar_error(exc)
            return
        ok, _ = self.ejecutar(
            lambda: self.controlador.crearProducto(
                self._valor("nombre"),
                self._valor("codigo_barra"),
                precio,
                self._opcional("marca"),
                self._opcional("modelo"),
                self._opcional("descripcion"),
            ),
            "Producto creado.",
        )
        if ok:
            self.limpiar()
            self.cargar()

    def actualizar(self) -> None:
        try:
            producto_id = self.entero(self._valor("id"), "El ID del producto")
            cambios = {
                "nombre": self._valor("nombre"),
                "codigo_barra": self._valor("codigo_barra"),
                "precio": self._leer_precio(),
                "marca": self._opcional("marca"),
                "modelo": self._opcional("modelo"),
                "descripcion": self._opcional("descripcion"),
            }
        except ValueError as exc:
            self.mostrar_error(exc)
            return
        ok, filas_actualizadas = self.ejecutar(
            lambda: self.controlador.actualizarProducto(producto_id, cambios),
            None,
        )
        if ok:
            if filas_actualizadas:
                self._reportar("Producto actualizado.")
            else:
                self.informar(
                    "No se actualizó ningún producto; revisa el ID o verifica "
                    "si los datos ya tenían esos valores."
                )
            self.cargar()

    def cambiar_estado(self) -> None:
        producto = self._producto_seleccionado()
        if producto is None:
            self.informar("Selecciona un producto de la lista.")
            return
        accion = "desactivar" if producto.activo else "reactivar"
        if not self.confirmar(f"¿Deseas {accion} el producto «{producto.nombre}»?"):
            return
        if producto.activo:
            operacion = lambda: self.controlador.desactivarProducto(producto.id)
            mensaje = "Producto desactivado."
        else:
            operacion = lambda: self.controlador.reactivarProducto(producto.id)
            mensaje = "Producto reactivado."
        ok, cambiado = self.ejecutar(operacion, None)
        if ok and not cambiado:
            self.informar(
                "No se pudo cambiar el estado. Un producto con stock activo "
                "no se puede desactivar."
            )
        elif ok:
            self._reportar(mensaje)
        if ok:
            self.cargar()

    def cargar(self) -> None:
        ok, productos = self.ejecutar(
            lambda: self.controlador.listarProductos(
                self.incluir_inactivos.get()
            ),
            "Catálogo actualizado.",
        )
        if not ok:
            return
        self._productos = {producto.id: producto for producto in productos}
        self.tabla.delete(*self.tabla.get_children())
        for producto in productos:
            self.tabla.insert(
                "",
                "end",
                iid=str(producto.id),
                values=(
                    producto.id,
                    producto.nombre,
                    producto.codigo_barra,
                    f"{producto.precio:.2f}",
                    "Activo" if producto.activo else "Inactivo",
                ),
            )

    def limpiar(self) -> None:
        for campo in self._variables:
            self._variables[campo].set("")

    def _seleccionar(self, _evento=None) -> None:
        _ = _evento
        producto = self._producto_seleccionado()
        if producto is None:
            return
        valores = {
            "id": producto.id,
            "nombre": producto.nombre,
            "codigo_barra": producto.codigo_barra,
            "precio": producto.precio,
            "marca": producto.marca,
            "modelo": producto.modelo,
            "descripcion": producto.descripcion,
        }
        for campo, valor in valores.items():
            self._variables[campo].set("" if valor is None else str(valor))

    def _producto_seleccionado(self):
        seleccion = self.tabla.selection()
        return self._productos.get(int(seleccion[0])) if seleccion else None

    def _valor(self, campo: str) -> str:
        return self._variables[campo].get().strip()

    def _opcional(self, campo: str) -> str | None:
        return self._valor(campo) or None

    def _leer_precio(self) -> Decimal:
        try:
            return Decimal(self._valor("precio"))
        except InvalidOperation as exc:
            raise ValueError("El precio debe ser un monto numérico válido") from exc
