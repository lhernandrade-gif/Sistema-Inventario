import tkinter as tk
from collections.abc import Callable
from tkinter import ttk

from ..Aplicacion.ControladorInventario import ControladorInventario
from .Tema import agregar_campo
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
        formulario = ttk.LabelFrame(
            self.contenido,
            text="Datos de la transferencia",
            padding=(8, 14),
        )
        formulario.pack(fill="x", anchor="n")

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
            text="Registrar transferencia",
            style="Primary.TButton",
            command=self.registrar,
        ).grid(
            row=9,
            column=0,
            columnspan=2,
            sticky="e",
            padx=12,
            pady=(14, 4),
        )

    def registrar(self) -> None:
        try:
            bodega_origen = self.entero(
                self._valor("bodega_origen"),
                "La bodega de origen",
            )
            seccion_origen = self.entero(
                self._valor("seccion_origen"),
                "La sección de origen",
            )
            bodega_destino = self.entero(
                self._valor("bodega_destino"),
                "La bodega de destino",
            )
            seccion_destino = self.entero(
                self._valor("seccion_destino"),
                "La sección de destino",
            )
            producto_id = self.entero(
                self._valor("producto_id"),
                "El ID del producto",
            )
            cantidad = self.entero(self._valor("cantidad"), "La cantidad")
        except ValueError as exc:
            self.mostrar_error(exc)
            return

        ok, movimiento_id = self.ejecutar(
            lambda: self.controlador.registrarTransferencia(
                bodega_origen,
                bodega_destino,
                [
                    {
                        "producto_id": producto_id,
                        "seccion_origen_id": seccion_origen,
                        "seccion_destino_id": seccion_destino,
                        "cantidad": cantidad,
                    }
                ],
            ),
            "Transferencia registrada.",
        )
        if ok:
            self.informar(f"Transferencia registrada con ID {movimiento_id}.")
            for variable in self._variables.values():
                variable.set("")

    def _valor(self, campo: str) -> str:
        return self._variables[campo].get().strip()