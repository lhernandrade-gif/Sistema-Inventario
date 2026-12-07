import tkinter as tk
from collections.abc import Callable
from tkinter import ttk

from ..Aplicacion.ControladorInventario import ControladorInventario
from ..Dominio.TipoMovimiento import TipoMovimiento
from .Tema import agregar_campo, crear_tabla
from .ValidacionFormulario import crear_item_movimiento, entero_positivo
from .VistaBase import VistaBase


class VistaMovimientoStock(VistaBase):
    _TIPOS = {
        "Entrada": TipoMovimiento.ENTRADA,
        "Salida": TipoMovimiento.SALIDA,
        "Conciliación": TipoMovimiento.CONCILIACION,
    }

    def __init__(
        self,
        master: ttk.Frame,
        controlador: ControladorInventario,
        volver: Callable[[], None],
        reportar: Callable[[str], None],
        abrir_transferencias: Callable[[], None],
    ) -> None:
        super().__init__(
            master,
            "Inventario",
            "Registra entradas, salidas y conteos físicos, o consulta el stock actual.",
            volver,
            reportar,
        )
        self.controlador = controlador
        self.abrir_transferencias = abrir_transferencias
        self.tipo = tk.StringVar(master=self, value="Entrada")
        self._tipo_confirmado = "Entrada"
        self._items: list[dict[str, int]] = []
        self._variables = {
            campo: tk.StringVar(master=self)
            for campo in (
                "bodega_id",
                "producto_id",
                "seccion_id",
                "cantidad",
            )
        }
        self._construir()
        self.cargar_stock()

    def _construir(self) -> None:
        self.contenido.columnconfigure(0, weight=1, minsize=360)
        self.contenido.columnconfigure(1, weight=2)
        self.contenido.rowconfigure(0, weight=1)

        operaciones = ttk.Frame(self.contenido, style="Page.TFrame")
        operaciones.grid(row=0, column=0, sticky="nsew", padx=(0, 14))
        operaciones.columnconfigure(0, weight=1)

        formulario = ttk.LabelFrame(
            operaciones,
            text="Registrar movimiento",
            padding=(8, 12),
        )
        formulario.grid(row=0, column=0, sticky="ew")
        ttk.Label(formulario, text="Tipo de movimiento").grid(
            row=0,
            column=0,
            sticky="w",
            padx=(12, 16),
            pady=7,
        )
        tipo = ttk.Combobox(
            formulario,
            textvariable=self.tipo,
            values=tuple(self._TIPOS),
            state="readonly",
        )
        tipo.grid(row=0, column=1, sticky="ew", padx=(0, 12), pady=7)
        tipo.bind("<<ComboboxSelected>>", self._cambio_tipo)
        formulario.columnconfigure(1, weight=1)

        campos = (
            ("ID de bodega", "bodega_id"),
            ("ID de producto", "producto_id"),
            ("ID de sección", "seccion_id"),
            ("Cantidad / conteo real", "cantidad"),
        )
        for fila, (etiqueta, campo) in enumerate(campos, start=1):
            agregar_campo(formulario, etiqueta, self._variables[campo], fila)
        ttk.Label(
            formulario,
            text="Para una conciliación, la cantidad es el conteo físico; puede ser 0.",
            style="Muted.TLabel",
            wraplength=310,
        ).grid(
            row=len(campos) + 1,
            column=0,
            columnspan=2,
            sticky="w",
            padx=12,
            pady=(8, 4),
        )
        ttk.Button(
            formulario,
            text="Agregar línea",
            style="Primary.TButton",
            command=self.agregar_linea,
        ).grid(
            row=len(campos) + 2,
            column=0,
            columnspan=2,
            sticky="e",
            padx=12,
            pady=(10, 4),
        )
        lineas = ttk.LabelFrame(
            operaciones,
            text="Líneas del movimiento",
            padding=(8, 8),
        )
        lineas.grid(row=1, column=0, sticky="nsew", pady=(12, 0))
        lineas.columnconfigure(0, weight=1)
        operaciones.rowconfigure(1, weight=1)
        marco_lineas, self.tabla_lineas = crear_tabla(
            lineas,
            (
                ("producto", "ID producto", 85),
                ("seccion", "ID sección", 85),
                ("cantidad", "Cantidad / conteo", 115),
            ),
            alto=6,
        )
        marco_lineas.grid(row=0, column=0, sticky="nsew")
        acciones_lineas = ttk.Frame(lineas)
        acciones_lineas.grid(row=1, column=0, sticky="e", pady=(8, 0))
        ttk.Button(
            acciones_lineas,
            text="Quitar línea seleccionada",
            command=self.quitar_linea,
        ).pack(side="left", padx=(0, 8))
        ttk.Button(
            acciones_lineas,
            text="Registrar movimiento",
            style="Primary.TButton",
            command=self.registrar,
        ).pack(side="left")
        ttk.Button(
            operaciones,
            text="Transferir entre bodegas",
            command=self.abrir_transferencias,
        ).grid(row=2, column=0, sticky="ew", pady=(12, 0))

        panel_stock = ttk.LabelFrame(
            self.contenido,
            text="Stock disponible",
            padding=(10, 10),
        )
        panel_stock.grid(row=0, column=1, sticky="nsew")
        panel_stock.rowconfigure(0, weight=1)
        panel_stock.columnconfigure(0, weight=1)
        marco_tabla, self.tabla = crear_tabla(
            panel_stock,
            (
                ("producto_id", "ID producto", 85),
                ("producto", "Producto", 150),
                ("bodega_id", "ID bodega", 80),
                ("bodega", "Bodega", 120),
                ("seccion_id", "ID sección", 85),
                ("seccion", "Sección", 120),
                ("cantidad", "Cantidad", 80),
            ),
            alto=17,
        )
        marco_tabla.grid(row=0, column=0, sticky="nsew")
        ttk.Button(
            panel_stock,
            text="Actualizar stock",
            command=self.cargar_stock,
        ).grid(row=1, column=0, sticky="e", pady=(10, 0))

    def registrar(self) -> None:
        try:
            bodega_id = entero_positivo(
                self._valor("bodega_id"),
                "El ID de la bodega",
            )
        except ValueError as exc:
            self.mostrar_error(exc)
            return

        if not self._items:
            self.mostrar_error(
                ValueError("Agrega al menos una línea al movimiento")
            )
            return
        tipo = self._TIPOS[self.tipo.get()]
        if tipo is TipoMovimiento.CONCILIACION:
            operacion = lambda: self.controlador.registrarConciliacion(
                bodega_id, list(self._items)
            )
        else:
            if tipo is TipoMovimiento.ENTRADA:
                operacion = lambda: self.controlador.registrarEntrada(
                    bodega_id, list(self._items)
                )
            else:
                operacion = lambda: self.controlador.registrarSalida(
                    bodega_id, list(self._items)
                )
        ok, movimiento_id = self.ejecutar(
            operacion,
            "Movimiento registrado.",
        )
        if ok:
            self.informar(f"Movimiento registrado con ID {movimiento_id}.")
            self._limpiar_campos()
            self._items.clear()
            self._actualizar_tabla_lineas()
            self.cargar_stock()

    def agregar_linea(self) -> None:
        tipo = self._TIPOS[self.tipo.get()]
        try:
            item = crear_item_movimiento(
                tipo,
                self._valor("producto_id"),
                self._valor("seccion_id"),
                self._valor("cantidad"),
            )
        except ValueError as exc:
            self.mostrar_error(exc)
            return
        clave = (item["producto_id"], item["seccion_bodega_id"])
        if any(
            (existente["producto_id"], existente["seccion_bodega_id"]) == clave
            for existente in self._items
        ):
            self.mostrar_error(
                ValueError("Ese producto ya está agregado para la misma sección")
            )
            return
        self._items.append(item)
        self._actualizar_tabla_lineas()
        for campo in ("producto_id", "seccion_id", "cantidad"):
            self._variables[campo].set("")

    def quitar_linea(self) -> None:
        seleccion = self.tabla_lineas.selection()
        if not seleccion:
            self.informar("Selecciona una línea para quitarla.")
            return
        indice = int(seleccion[0])
        del self._items[indice]
        self._actualizar_tabla_lineas()

    def _actualizar_tabla_lineas(self) -> None:
        self.tabla_lineas.delete(*self.tabla_lineas.get_children())
        nombre_cantidad = (
            "cantidad_real"
            if self._TIPOS[self.tipo.get()] is TipoMovimiento.CONCILIACION
            else "cantidad"
        )
        for indice, item in enumerate(self._items):
            self.tabla_lineas.insert(
                "",
                "end",
                iid=str(indice),
                values=(
                    item["producto_id"],
                    item["seccion_bodega_id"],
                    item[nombre_cantidad],
                ),
            )

    def _cambio_tipo(self, _evento=None) -> None:
        nuevo_tipo = self.tipo.get()
        if self._items and not self.confirmar(
            "Cambiar el tipo eliminará las líneas capturadas. ¿Continuar?"
        ):
            self.tipo.set(self._tipo_confirmado)
            return
        if self._items:
            self._items.clear()
            self._actualizar_tabla_lineas()
        self._tipo_confirmado = nuevo_tipo

    def cargar_stock(self) -> None:
        ok, filas = self.ejecutar(
            self.controlador.consultarStock,
            "Stock actualizado.",
        )
        if not ok:
            return
        self.tabla.delete(*self.tabla.get_children())
        for fila in filas:
            self.tabla.insert(
                "",
                "end",
                values=(
                    fila["producto_id"],
                    fila["producto_nombre"],
                    fila["bodega_id"],
                    fila["bodega_nombre"],
                    fila["seccion_bodega_id"],
                    fila["seccion_nombre"],
                    fila["cantidad"],
                ),
            )

    def _limpiar_campos(self) -> None:
        for variable in self._variables.values():
            variable.set("")

    def _valor(self, campo: str) -> str:
        return self._variables[campo].get().strip()