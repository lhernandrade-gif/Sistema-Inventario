import tkinter as tk
from collections.abc import Callable
from tkinter import ttk

from ..Aplicacion.ControladorBodega import ControladorBodega
from ..Aplicacion.ControladorInventario import ControladorInventario
from ..Aplicacion.ControladorProducto import ControladorProducto
from .Tema import agregar_campo, crear_tabla
from .ValidacionFormulario import crear_item_transferencia, entero_positivo
from .VistaBase import VistaBase


class VistaTransferencia(VistaBase):
    def __init__(
        self,
        master: ttk.Frame,
        controlador: ControladorInventario,
        controlador_bodega: ControladorBodega,
        controlador_producto: ControladorProducto,
        volver: Callable[[], None],
        reportar: Callable[[str], None],
    ) -> None:
        super().__init__(
            master,
            "Transferencia entre bodegas",
            "Busca bodegas, secciones y productos por nombre para obtener sus ID.",
            volver,
            reportar,
        )
        self.controlador = controlador
        self.controlador_bodega = controlador_bodega
        self.controlador_producto = controlador_producto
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
        self._agregar_campo_busqueda(
            formulario,
            "ID de bodega de origen",
            "bodega_origen",
            1,
            lambda: self._buscar_bodega("bodega_origen"),
        )
        self._agregar_campo_busqueda(
            formulario,
            "ID de sección de origen",
            "seccion_origen",
            2,
            lambda: self._buscar_seccion(
                "seccion_origen",
                "bodega_origen",
            ),
        )
        ttk.Label(
            formulario,
            text="Destino",
            style="Section.TLabel",
        ).grid(row=3, column=0, columnspan=2, sticky="w", padx=12, pady=(14, 8))
        self._agregar_campo_busqueda(
            formulario,
            "ID de bodega de destino",
            "bodega_destino",
            4,
            lambda: self._buscar_bodega("bodega_destino"),
        )
        self._agregar_campo_busqueda(
            formulario,
            "ID de sección de destino",
            "seccion_destino",
            5,
            lambda: self._buscar_seccion(
                "seccion_destino",
                "bodega_destino",
            ),
        )
        ttk.Separator(formulario).grid(
            row=6,
            column=0,
            columnspan=2,
            sticky="ew",
            padx=12,
            pady=12,
        )
        self._agregar_campo_busqueda(
            formulario,
            "ID de producto",
            "producto_id",
            7,
            self._buscar_producto,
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

    def _agregar_campo_busqueda(
        self,
        parent: ttk.Frame,
        etiqueta: str,
        campo: str,
        fila: int,
        buscar: Callable[[], None],
    ) -> None:
        agregar_campo(parent, etiqueta, self._variables[campo], fila)
        ttk.Button(
            parent,
            text="Buscar",
            command=buscar,
        ).grid(row=fila, column=2, sticky="w", padx=(0, 12), pady=7)

    def _buscar_bodega(self, campo: str) -> None:
        self._abrir_busqueda(
            campo,
            "bodega",
            lambda: [
                (bodega.id, bodega.nombre)
                for bodega in self.controlador_bodega.listarBodegas()
            ],
        )

    def _buscar_seccion(self, campo: str, campo_bodega: str) -> None:
        try:
            bodega_id = entero_positivo(
                self._valor(campo_bodega),
                "El ID de la bodega",
            )
        except ValueError as exc:
            self.mostrar_error(exc)
            return
        self._abrir_busqueda(
            campo,
            "sección",
            lambda: [
                (seccion.id, seccion.nombre)
                for seccion in self.controlador_bodega.listarSeccionesPorBodega(
                    bodega_id
                )
            ],
        )

    def _buscar_producto(self) -> None:
        self._abrir_busqueda(
            "producto_id",
            "producto",
            lambda: [
                (producto.id, producto.nombre)
                for producto in self.controlador_producto.listarProductos()
            ],
        )

    def _abrir_busqueda(
        self,
        campo: str,
        tipo_entidad: str,
        cargar_opciones: Callable[[], list[tuple[int, str]]],
    ) -> None:
        ok, opciones = self.ejecutar(cargar_opciones, None)
        if not ok:
            return

        ventana = tk.Toplevel(self)
        ventana.title(f"Buscar {tipo_entidad}")
        ventana.transient(self.winfo_toplevel())
        ventana.geometry("520x420")
        ventana.columnconfigure(0, weight=1)
        ventana.rowconfigure(3, weight=1)

        ttk.Label(
            ventana,
            text=f"Escribe parte del nombre de {tipo_entidad}:",
        ).grid(row=0, column=0, sticky="w", padx=12, pady=(12, 4))
        busqueda = tk.StringVar(master=ventana)
        entrada = ttk.Entry(ventana, textvariable=busqueda)
        entrada.grid(row=1, column=0, sticky="ew", padx=12, pady=(0, 4))
        resultado = tk.StringVar(master=ventana)
        ttk.Label(
            ventana,
            textvariable=resultado,
            style="Muted.TLabel",
        ).grid(row=2, column=0, sticky="w", padx=12, pady=(0, 6))

        marco_tabla, tabla = crear_tabla(
            ventana,
            (
                ("id", "ID", 80),
                ("nombre", "Nombre", 360),
            ),
            alto=10,
        )
        marco_tabla.grid(row=3, column=0, sticky="nsew", padx=12)

        def filtrar(_evento: tk.Event | None = None) -> None:
            _ = _evento
            termino = busqueda.get().strip().casefold()
            tabla.delete(*tabla.get_children())
            coincidencias = [
                (identificador, nombre)
                for identificador, nombre in opciones
                if termino in nombre.casefold()
            ]
            for identificador, nombre in coincidencias:
                tabla.insert(
                    "",
                    "end",
                    iid=str(identificador),
                    values=(identificador, nombre),
                )
            resultado.set(f"{len(coincidencias)} resultado(s)")

        def seleccionar(_evento: tk.Event | None = None) -> None:
            _ = _evento
            seleccion = tabla.selection()
            if not seleccion:
                return
            self._variables[campo].set(seleccion[0])
            ventana.destroy()

        entrada.bind("<KeyRelease>", filtrar)
        tabla.bind("<Double-1>", seleccionar)
        tabla.bind("<Return>", seleccionar)
        botones = ttk.Frame(ventana)
        botones.grid(row=4, column=0, sticky="e", padx=12, pady=12)
        ttk.Button(
            botones,
            text="Cancelar",
            command=ventana.destroy,
        ).pack(side="left", padx=(0, 8))
        ttk.Button(
            botones,
            text="Usar ID seleccionado",
            style="Primary.TButton",
            command=seleccionar,
        ).pack(side="left")
        filtrar()
        entrada.focus_set()
        ventana.grab_set()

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