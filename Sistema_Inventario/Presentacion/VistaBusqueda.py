import tkinter as tk
from collections.abc import Callable
from tkinter import ttk

from ..Infraestructura.BaseDatos import BaseDatos
from .VistaBase import VistaBase


class VistaBusqueda(VistaBase):
    def __init__(
        self,
        master: ttk.Frame,
        base_datos: BaseDatos,
        volver: Callable[[], None],
        reportar: Callable[[str], None],
    ) -> None:
        super().__init__(
            master,
            "Buscar registros",
            "Selecciona una tabla y atributo para localizar filas y copiar su ID.",
            volver,
            reportar,
            texto_volver="Cerrar búsqueda",
        )
        self.base_datos = base_datos
        self.tabla = tk.StringVar(master=self)
        self.atributo = tk.StringVar(master=self)
        self.termino = tk.StringVar(master=self)
        self._atributos: tuple[str, ...] = ()
        self._filas: list[dict[str, object]] = []
        self._construir()
        self.combobox_tabla["values"] = self.base_datos.listarTablasBusqueda()

    def _construir(self) -> None:
        self.contenido.columnconfigure(0, weight=1)
        self.contenido.rowconfigure(2, weight=1)

        filtros = ttk.Frame(self.contenido, style="Page.TFrame")
        filtros.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        for columna in range(5):
            filtros.columnconfigure(columna, weight=1 if columna < 3 else 0)

        ttk.Label(filtros, text="Tabla").grid(
            row=0,
            column=0,
            sticky="w",
            padx=(0, 8),
        )
        self.combobox_tabla = ttk.Combobox(
            filtros,
            textvariable=self.tabla,
            state="readonly",
            width=24,
        )
        self.combobox_tabla.grid(row=0, column=1, sticky="ew", padx=(0, 16))
        self.combobox_tabla.bind("<<ComboboxSelected>>", self._tabla_seleccionada)

        ttk.Label(filtros, text="Atributo").grid(
            row=0,
            column=2,
            sticky="w",
            padx=(0, 8),
        )
        self.combobox_atributo = ttk.Combobox(
            filtros,
            textvariable=self.atributo,
            state="readonly",
            width=24,
        )
        self.combobox_atributo.grid(row=0, column=3, sticky="ew")

        busqueda = ttk.Frame(self.contenido, style="Page.TFrame")
        busqueda.grid(row=1, column=0, sticky="ew", pady=(0, 12))
        busqueda.columnconfigure(0, weight=1)
        ttk.Entry(
            busqueda,
            textvariable=self.termino,
        ).grid(row=0, column=0, sticky="ew", padx=(0, 8))
        ttk.Button(
            busqueda,
            text="Buscar",
            style="Primary.TButton",
            command=self.buscar,
        ).grid(row=0, column=1)

        listado = ttk.LabelFrame(
            self.contenido,
            text="Coincidencias",
            padding=(10, 8),
        )
        listado.grid(row=2, column=0, sticky="nsew")
        listado.columnconfigure(0, weight=1)
        listado.rowconfigure(0, weight=1)
        self.marco_tabla = ttk.Frame(listado)
        self.marco_tabla.grid(row=0, column=0, sticky="nsew")
        self.marco_tabla.columnconfigure(0, weight=1)
        self.marco_tabla.rowconfigure(0, weight=1)

        ttk.Button(
            listado,
            text="Copiar ID",
            command=self.copiar_id,
        ).grid(row=1, column=0, sticky="e", pady=(10, 0))

    def _tabla_seleccionada(self, evento: object | None = None) -> None:
        del evento
        tabla = self.tabla.get().strip()
        if not tabla:
            return

        def cargar_atributos() -> tuple[str, ...]:
            return self.base_datos.listarAtributosTabla(tabla)

        correcto, atributos = self.ejecutar(cargar_atributos, None)
        if not correcto:
            self.atributo.set("")
            self.combobox_atributo["values"] = ()
            return
        self._atributos = tuple(atributos)
        self.combobox_atributo["values"] = self._atributos
        self.atributo.set("")
        self._limpiar_tabla()

    def buscar(self) -> None:
        tabla = self.tabla.get().strip()
        atributo = self.atributo.get().strip()
        termino = self._normalizar_termino(atributo, self.termino.get())
        if not tabla:
            self.informar("Seleccione una tabla.")
            return
        if not atributo:
            self.informar("Seleccione un atributo.")
            return
        if not termino:
            self.informar("Ingrese un término de búsqueda.")
            return

        correcto, filas = self.ejecutar(
            lambda: self.base_datos.buscarEnTabla(
                tabla,
                atributo,
                termino,
            ),
            None,
        )
        if correcto:
            self._filas = filas
            self._mostrar_filas()
            self._reportar(
                f"Búsqueda completada: {len(filas)} coincidencia(s)."
            )

    def _mostrar_filas(self) -> None:
        atributos = self._atributos
        if not atributos:
            atributos = tuple(self._filas[0].keys()) if self._filas else ()
        for widget in self.marco_tabla.winfo_children():
            widget.destroy()
        if not atributos:
            return

        columnas = tuple(
            (
                atributos[indice],
                atributos[indice].replace("_", " ").title(),
                140,
            )
            for indice in range(len(atributos))
        )
        tabla = ttk.Treeview(
            self.marco_tabla,
            columns=tuple(columna[0] for columna in columnas),
            show="headings",
            height=12,
            selectmode="browse",
        )
        for atributo, encabezado, ancho in columnas:
            tabla.heading(atributo, text=encabezado)
            tabla.column(atributo, width=ancho, minwidth=70, anchor="w")

        vertical = ttk.Scrollbar(
            self.marco_tabla,
            orient="vertical",
            command=tabla.yview,
        )
        horizontal = ttk.Scrollbar(
            self.marco_tabla,
            orient="horizontal",
            command=tabla.xview,
        )
        tabla.configure(
            yscrollcommand=vertical.set,
            xscrollcommand=horizontal.set,
        )
        tabla.grid(row=0, column=0, sticky="nsew")
        vertical.grid(row=0, column=1, sticky="ns")
        horizontal.grid(row=1, column=0, sticky="ew")
        self.tabla_resultados = tabla

        for fila in self._filas:
            valores = tuple(
                self._formatear_valor(atributo, fila.get(atributo))
                for atributo in atributos
            )
            tabla.insert("", "end", values=valores)

    @staticmethod
    def _formatear_valor(atributo: str, valor: object) -> str:
        if valor is None:
            return ""
        if atributo == "activo":
            if valor is True or valor == 1 or valor == "1":
                return "Activo"
            if valor is False or valor == 0 or valor == "0":
                return "Inactivo"
        return str(valor)

    @staticmethod
    def _normalizar_termino(atributo: str, termino: str) -> str:
        termino = termino.strip()
        if atributo.casefold() == "activo":
            estados = {"activo": "1", "inactivo": "0"}
            return estados.get(termino.casefold(), termino)
        return termino

    def _limpiar_tabla(self) -> None:
        for widget in self.marco_tabla.winfo_children():
            widget.destroy()
        self._filas = []

    def copiar_id(self) -> None:
        if not hasattr(self, "tabla_resultados"):
            self.informar("No hay resultados seleccionados.")
            return
        seleccion = self.tabla_resultados.selection()
        if not seleccion:
            self.informar("Seleccione una fila.")
            return
        indice = self.tabla_resultados.index(seleccion[0])
        if indice >= len(self._filas):
            self.informar("No se pudo determinar la fila seleccionada.")
            return
        fila = self._filas[indice]
        identificador = fila.get("id")
        if identificador is None:
            self.informar("La tabla seleccionada no tiene un atributo ID.")
            return
        texto = str(identificador)
        self.clipboard_clear()
        self.clipboard_append(texto)
        self.informar(f"ID copiado: {texto}")
