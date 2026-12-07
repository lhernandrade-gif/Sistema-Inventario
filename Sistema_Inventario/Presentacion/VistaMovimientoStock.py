import tkinter as tk
from collections.abc import Callable
from tkinter import ttk

from ..Aplicacion.ControladorInventario import ControladorInventario
from ..Dominio.TipoMovimiento import TipoMovimiento
from .Tema import agregar_campo, crear_tabla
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
            text="Registrar movimiento",
            style="Primary.TButton",
            command=self.registrar,
        ).grid(
            row=len(campos) + 2,
            column=0,
            columnspan=2,
            sticky="e",
            padx=12,
            pady=(10, 4),
        )
        ttk.Button(
            operaciones,
            text="Transferir entre bodegas",
            command=self.abrir_transferencias,
        ).grid(row=1, column=0, sticky="ew", pady=(12, 0))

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
            bodega_id = self.entero(
                self._valor("bodega_id"),
                "El ID de la bodega",
            )
            producto_id = self.entero(
                self._valor("producto_id"),
                "El ID del producto",
            )
            seccion_id = self.entero(
                self._valor("seccion_id"),
                "El ID de la sección",
            )
            cantidad = self.entero(
                self._valor("cantidad"),
                "La cantidad",
            )
        except ValueError as exc:
            self.mostrar_error(exc)
            return

        tipo = self._TIPOS[self.tipo.get()]
        if tipo is TipoMovimiento.CONCILIACION:
            item = {
                "producto_id": producto_id,
                "seccion_bodega_id": seccion_id,
                "cantidad_real": cantidad,
            }
            operacion = lambda: self.controlador.registrarConciliacion(
                bodega_id,
                [item],
            )
        else:
            item = {
                "producto_id": producto_id,
                "seccion_bodega_id": seccion_id,
                "cantidad": cantidad,
            }
            if tipo is TipoMovimiento.ENTRADA:
                operacion = lambda: self.controlador.registrarEntrada(
                    bodega_id,
                    [item],
                )
            else:
                operacion = lambda: self.controlador.registrarSalida(
                    bodega_id,
                    [item],
                )
        ok, movimiento_id = self.ejecutar(
            operacion,
            "Movimiento registrado.",
        )
        if ok:
            self.informar(f"Movimiento registrado con ID {movimiento_id}.")
            self._limpiar_campos()
            self.cargar_stock()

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