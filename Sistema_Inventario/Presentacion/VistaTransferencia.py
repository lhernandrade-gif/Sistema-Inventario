import tkinter as tk
from collections.abc import Callable
from tkinter import ttk

from ..Aplicacion.ControladorInventario import ControladorInventario
from .Tema import agregar_campo, crear_tabla
from .ValidacionFormulario import crear_item_transferencia, entero_positivo
from .VistaBase import VistaBase


class VistaTransferencia(VistaBase):
    def __init__(
        self,
        master: ttk.Frame,
        controlador: ControladorInventario,
        volver: Callable[[], None],
        reportar: Callable[[str], None],
    ) -> None:
        super().__init__(
            master,
            "Transferencia entre bodegas",
            "Mueve una cantidad de un producto desde una sección de origen a otra.",
            volver,
            reportar,
        )
        self.controlador = controlador
        self._items: list[dict[str, int]] = []
        self._variables = {
            campo: tk.StringVar(master=self)
            for campo in (
                "bodega_origen",
                "seccion_origen",
                "bodega_destino",
                "seccion_destino",
                "producto_id",
                "cantidad",
            )
        }
        self._construir()

    def _construir(self) -> None:
        self.contenido.columnconfigure(0, weight=1)
        self.contenido.rowconfigure(1, weight=1)
        formulario = ttk.LabelFrame(
            self.contenido,
            text="Datos de la transferencia",
            padding=(8, 14),
        )
        formulario.grid(row=0, column=0, sticky="ew")

        ttk.Label(
            formulario,
            text="Origen",
            style="Section.TLabel",
        ).grid(row=0, column=0, columnspan=2, sticky="w", padx=12, pady=(4, 8))
        agregar_campo(
            formulario,
            "ID de bodega de origen",
            self._variables["bodega_origen"],
            1,
        )
        agregar_campo(
            formulario,
            "ID de sección de origen",
            self._variables["seccion_origen"],
            2,
        )
        ttk.Label(
            formulario,
            text="Destino",
            style="Section.TLabel",
        ).grid(row=3, column=0, columnspan=2, sticky="w", padx=12, pady=(14, 8))
        agregar_campo(
            formulario,
            "ID de bodega de destino",
            self._variables["bodega_destino"],
            4,
        )
        agregar_campo(
            formulario,
            "ID de sección de destino",
            self._variables["seccion_destino"],
            5,
        )
        ttk.Separator(formulario).grid(
            row=6,
            column=0,
            columnspan=2,
            sticky="ew",
            padx=12,
            pady=12,
        )
        agregar_campo(
            formulario,
            "ID de producto",
            self._variables["producto_id"],
            7,
        )
        agregar_campo(
            formulario,
            "Cantidad",
            self._variables["cantidad"],
            8,
        )
        ttk.Button(
            formulario,
            text="Agregar línea",
            style="Primary.TButton",
            command=self.agregar_linea,
        ).grid(
            row=9,
            column=0,
            columnspan=2,
            sticky="e",
            padx=12,
            pady=(14, 4),
        )
        lineas = ttk.LabelFrame(
            self.contenido,
            text="Productos a transferir",
            padding=(10, 10),
        )
        lineas.grid(row=1, column=0, sticky="nsew", pady=(12, 0))
        lineas.columnconfigure(0, weight=1)
        marco_tabla, self.tabla_lineas = crear_tabla(
            lineas,
            (
                ("producto", "ID producto", 100),
                ("origen", "ID sección origen", 130),
                ("destino", "ID sección destino", 140),
                ("cantidad", "Cantidad", 100),
            ),
            alto=6,
        )
        marco_tabla.grid(row=0, column=0, sticky="nsew")
        acciones = ttk.Frame(lineas)
        acciones.grid(row=1, column=0, sticky="e", pady=(8, 0))
        ttk.Button(
            acciones,
            text="Quitar línea seleccionada",
            command=self.quitar_linea,
        ).pack(side="left", padx=(0, 8))
        ttk.Button(
            acciones,
            text="Registrar transferencia",
            style="Primary.TButton",
            command=self.registrar,
        ).pack(side="left")

    def registrar(self) -> None:
        try:
            bodega_origen = entero_positivo(
                self._valor("bodega_origen"),
                "La bodega de origen",
            )
            bodega_destino = entero_positivo(
                self._valor("bodega_destino"),
                "La bodega de destino",
            )
        except ValueError as exc:
            self.mostrar_error(exc)
            return

        if not self._items:
            self.mostrar_error(
                ValueError("Agrega al menos un producto a la transferencia")
            )
            return
        ok, movimiento_id = self.ejecutar(
            lambda: self.controlador.registrarTransferencia(
                bodega_origen,
                bodega_destino,
                list(self._items),
            ),
            "Transferencia registrada.",
        )
        if ok:
            self.informar(f"Transferencia registrada con ID {movimiento_id}.")
            for variable in self._variables.values():
                variable.set("")
            self._items.clear()
            self._actualizar_tabla_lineas()

    def agregar_linea(self) -> None:
        try:
            item = crear_item_transferencia(
                self._valor("producto_id"),
                self._valor("seccion_origen"),
                self._valor("seccion_destino"),
                self._valor("cantidad"),
            )
        except ValueError as exc:
            self.mostrar_error(exc)
            return
        clave_origen = (item["producto_id"], item["seccion_origen_id"])
        clave_destino = (item["producto_id"], item["seccion_destino_id"])
        if any(
            (existente["producto_id"], existente["seccion_origen_id"])
            == clave_origen
            or (
                existente["producto_id"],
                existente["seccion_destino_id"],
            )
            == clave_destino
            for existente in self._items
        ):
            self.mostrar_error(
                ValueError(
                    "No se puede repetir el producto en una sección de origen "
                    "o destino"
                )
            )
            return
        self._items.append(item)
        self._actualizar_tabla_lineas()
        for campo in (
            "producto_id",
            "seccion_origen",
            "seccion_destino",
            "cantidad",
        ):
            self._variables[campo].set("")

    def quitar_linea(self) -> None:
        seleccion = self.tabla_lineas.selection()
        if not seleccion:
            self.informar("Selecciona una línea para quitarla.")
            return
        del self._items[int(seleccion[0])]
        self._actualizar_tabla_lineas()

    def _actualizar_tabla_lineas(self) -> None:
        self.tabla_lineas.delete(*self.tabla_lineas.get_children())
        for indice, item in enumerate(self._items):
            self.tabla_lineas.insert(
                "",
                "end",
                iid=str(indice),
                values=(
                    item["producto_id"],
                    item["seccion_origen_id"],
                    item["seccion_destino_id"],
                    item["cantidad"],
                ),
            )

    def _valor(self, campo: str) -> str:
        return self._variables[campo].get().strip()