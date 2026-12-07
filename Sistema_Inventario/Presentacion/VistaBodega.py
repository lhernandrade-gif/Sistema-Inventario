import tkinter as tk
from collections.abc import Callable
from tkinter import ttk

from ..Aplicacion.ControladorBodega import ControladorBodega
from .Tema import agregar_campo, crear_tabla
from .VistaBase import VistaBase


class VistaBodega(VistaBase):
    def __init__(
        self,
        master: ttk.Frame,
        controlador: ControladorBodega,
        volver: Callable[[], None],
        reportar: Callable[[str], None],
    ) -> None:
        super().__init__(
            master,
            "Bodegas y secciones",
            "Organiza las ubicaciones físicas donde se almacena el inventario.",
            volver,
            reportar,
        )
        self.controlador = controlador
        self.incluir_inactivas = tk.BooleanVar(master=self, value=False)
        self.incluir_secciones_inactivas = tk.BooleanVar(master=self, value=False)
        self._bodegas = {}
        self._secciones = {}
        self._variables = {
            campo: tk.StringVar(master=self)
            for campo in (
                "bodega_id",
                "bodega_nombre",
                "ubicacion",
                "seccion_id",
                "seccion_nombre",
            )
        }
        self._construir()
        self.cargar_bodegas()

    def _construir(self) -> None:
        self.contenido.columnconfigure(0, weight=1, minsize=380)
        self.contenido.columnconfigure(1, weight=2)
        self.contenido.rowconfigure(0, weight=1)

        formularios = ttk.Frame(self.contenido, style="Page.TFrame")
        formularios.grid(row=0, column=0, sticky="nsew", padx=(0, 14))
        formularios.columnconfigure(0, weight=1)

        bodega = ttk.LabelFrame(
            formularios,
            text="Datos de la bodega",
            padding=(8, 10),
        )
        bodega.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        agregar_campo(bodega, "ID (para editar)", self._variables["bodega_id"], 0)
        agregar_campo(bodega, "Nombre", self._variables["bodega_nombre"], 1)
        agregar_campo(bodega, "Ubicación", self._variables["ubicacion"], 2)
        botones_bodega = ttk.Frame(bodega)
        botones_bodega.grid(
            row=3,
            column=0,
            columnspan=2,
            sticky="e",
            padx=12,
            pady=(10, 4),
        )
        botones_bodega.columnconfigure(0, weight=1)
        botones_bodega.columnconfigure(1, weight=1)
        ttk.Button(
            botones_bodega,
            text="Crear",
            style="Primary.TButton",
            command=self.crear_bodega,
        ).grid(row=0, column=0, sticky="ew", padx=(0, 4), pady=(0, 6))
        ttk.Button(
            botones_bodega,
            text="Guardar cambios",
            command=self.actualizar_bodega,
        ).grid(row=0, column=1, sticky="ew", padx=(4, 0), pady=(0, 6))
        ttk.Button(
            botones_bodega,
            text="Cambiar estado",
            command=self.cambiar_estado_bodega,
        ).grid(row=1, column=0, columnspan=2, sticky="ew")

        seccion = ttk.LabelFrame(
            formularios,
            text="Secciones de la bodega seleccionada",
            padding=(8, 10),
        )
        seccion.grid(row=1, column=0, sticky="ew")
        agregar_campo(seccion, "ID (para editar)", self._variables["seccion_id"], 0)
        agregar_campo(seccion, "Nombre", self._variables["seccion_nombre"], 1)
        botones_seccion = ttk.Frame(seccion)
        botones_seccion.grid(
            row=2,
            column=0,
            columnspan=2,
            sticky="e",
            padx=12,
            pady=(10, 4),
        )
        botones_seccion.columnconfigure(0, weight=1)
        botones_seccion.columnconfigure(1, weight=1)
        ttk.Button(
            botones_seccion,
            text="Crear sección",
            style="Primary.TButton",
            command=self.crear_seccion,
        ).grid(row=0, column=0, sticky="ew", padx=(0, 4), pady=(0, 6))
        ttk.Button(
            botones_seccion,
            text="Guardar cambios",
            command=self.actualizar_seccion,
        ).grid(row=0, column=1, sticky="ew", padx=(4, 0), pady=(0, 6))
        ttk.Button(
            botones_seccion,
            text="Cambiar estado",
            command=self.cambiar_estado_seccion,
        ).grid(row=1, column=0, columnspan=2, sticky="ew")

        listados = ttk.Frame(self.contenido, style="Page.TFrame")
        listados.grid(row=0, column=1, sticky="nsew")
        listados.columnconfigure(0, weight=1)
        listados.rowconfigure(0, weight=1)
        listados.rowconfigure(1, weight=1)

        panel_bodegas = ttk.LabelFrame(
            listados,
            text="Bodegas",
            padding=(10, 8),
        )
        panel_bodegas.grid(row=0, column=0, sticky="nsew", pady=(0, 10))
        panel_bodegas.rowconfigure(1, weight=1)
        panel_bodegas.columnconfigure(0, weight=1)
        ttk.Checkbutton(
            panel_bodegas,
            text="Incluir inactivas",
            variable=self.incluir_inactivas,
            command=self.cargar_bodegas,
        ).grid(row=0, column=0, sticky="w", pady=(0, 8))
        marco_bodegas, self.tabla_bodegas = crear_tabla(
            panel_bodegas,
            (
                ("id", "ID", 55),
                ("nombre", "Nombre", 170),
                ("ubicacion", "Ubicación", 160),
                ("estado", "Estado", 75),
            ),
            alto=7,
        )
        marco_bodegas.grid(row=1, column=0, sticky="nsew")
        self.tabla_bodegas.bind(
            "<<TreeviewSelect>>",
            self._seleccionar_bodega,
        )

        panel_secciones = ttk.LabelFrame(
            listados,
            text="Secciones",
            padding=(10, 8),
        )
        panel_secciones.grid(row=1, column=0, sticky="nsew")
        panel_secciones.rowconfigure(1, weight=1)
        panel_secciones.columnconfigure(0, weight=1)
        ttk.Checkbutton(
            panel_secciones,
            text="Incluir inactivas",
            variable=self.incluir_secciones_inactivas,
            command=self.cargar_secciones,
        ).grid(row=0, column=0, sticky="w", pady=(0, 8))
        marco_secciones, self.tabla_secciones = crear_tabla(
            panel_secciones,
            (
                ("id", "ID", 55),
                ("nombre", "Nombre", 180),
                ("bodega_id", "Bodega", 80),
                ("estado", "Estado", 75),
            ),
            alto=7,
        )
        marco_secciones.grid(row=1, column=0, sticky="nsew")
        self.tabla_secciones.bind(
            "<<TreeviewSelect>>",
            self._seleccionar_seccion,
        )

    def crear_bodega(self) -> None:
        ok, bodega_id = self.ejecutar(
            lambda: self.controlador.crearBodega(
                self._valor("bodega_nombre"),
                self._valor("ubicacion"),
            ),
            "Bodega creada.",
        )
        if ok:
            self.cargar_bodegas(bodega_id)

    def actualizar_bodega(self) -> None:
        try:
            bodega_id = self.entero(
                self._valor("bodega_id"),
                "El ID de la bodega",
            )
        except ValueError as exc:
            self.mostrar_error(exc)
            return
        ok, filas_actualizadas = self.ejecutar(
            lambda: self.controlador.actualizarBodega(
                bodega_id,
                {
                    "nombre": self._valor("bodega_nombre"),
                    "ubicacion": self._valor("ubicacion"),
                },
            ),
            None,
        )
        if ok:
            if filas_actualizadas:
                self._reportar("Bodega actualizada.")
            else:
                self.informar(
                    "No se actualizó ninguna bodega; revisa el ID o verifica "
                    "si los datos ya tenían esos valores."
                )
            self.cargar_bodegas(bodega_id)

    def cambiar_estado_bodega(self) -> None:
        bodega = self._bodega_seleccionada()
        if bodega is None:
            self.informar("Selecciona una bodega de la lista.")
            return
        accion = "desactivar" if bodega.activo else "reactivar"
        if not self.confirmar(
            f"¿Deseas {accion} la bodega «{bodega.nombre}»?"
        ):
            return
        if bodega.activo:
            operacion = lambda: self.controlador.desactivarBodega(bodega.id)
            mensaje = "Bodega desactivada."
        else:
            operacion = lambda: self.controlador.reactivarBodega(bodega.id)
            mensaje = "Bodega reactivada."
        ok, cambiado = self.ejecutar(operacion, None)
        if ok and not cambiado:
            self.informar(
                "No se pudo cambiar el estado. Revisa si la bodega tiene "
                "stock activo o si su estado ya cambió."
            )
        elif ok:
            self._reportar(mensaje)
        if ok:
            self.cargar_bodegas(bodega.id)

    def crear_seccion(self) -> None:
        bodega = self._bodega_seleccionada()
        if bodega is None:
            self.informar("Selecciona primero una bodega activa.")
            return
        ok, _ = self.ejecutar(
            lambda: self.controlador.crearSeccion(
                bodega.id,
                self._valor("seccion_nombre"),
            ),
            "Sección creada.",
        )
        if ok:
            self._variables["seccion_nombre"].set("")
            self.cargar_secciones()

    def actualizar_seccion(self) -> None:
        try:
            seccion_id = self.entero(
                self._valor("seccion_id"),
                "El ID de la sección",
            )
        except ValueError as exc:
            self.mostrar_error(exc)
            return
        ok, filas_actualizadas = self.ejecutar(
            lambda: self.controlador.actualizarSeccion(
                seccion_id,
                {"nombre": self._valor("seccion_nombre")},
            ),
            None,
        )
        if ok:
            if filas_actualizadas:
                self._reportar("Sección actualizada.")
            else:
                self.informar(
                    "No se actualizó ninguna sección; revisa el ID o verifica "
                    "si el nombre ya tenía ese valor."
                )
            self.cargar_secciones()

    def cambiar_estado_seccion(self) -> None:
        seccion = self._seccion_seleccionada()
        if seccion is None:
            self.informar("Selecciona una sección de la lista.")
            return
        accion = "desactivar" if seccion.activo else "reactivar"
        if not self.confirmar(
            f"¿Deseas {accion} la sección «{seccion.nombre}»?"
        ):
            return
        if seccion.activo:
            operacion = lambda: self.controlador.desactivarSeccion(seccion.id)
            mensaje = "Sección desactivada."
        else:
            operacion = lambda: self.controlador.reactivarSeccion(seccion.id)
            mensaje = "Sección reactivada."
        ok, cambiado = self.ejecutar(operacion, None)
        if ok and not cambiado:
            self.informar(
                "No se pudo cambiar el estado. Verifica el stock de la sección "
                "y que su bodega esté activa."
            )
        elif ok:
            self._reportar(mensaje)
        if ok:
            self.cargar_secciones()

    def cargar_bodegas(self, seleccionar_id: int | None = None) -> None:
        if seleccionar_id is None:
            seleccion = self.tabla_bodegas.selection()
            seleccionar_id = int(seleccion[0]) if seleccion else None
        ok, bodegas = self.ejecutar(
            lambda: self.controlador.listarBodegas(
                self.incluir_inactivas.get()
            ),
            "Lista de bodegas actualizada.",
        )
        if not ok:
            return
        self._bodegas = {bodega.id: bodega for bodega in bodegas}
        self.tabla_bodegas.delete(*self.tabla_bodegas.get_children())
        for bodega in bodegas:
            self.tabla_bodegas.insert(
                "",
                "end",
                iid=str(bodega.id),
                values=(
                    bodega.id,
                    bodega.nombre,
                    bodega.ubicacion,
                    "Activa" if bodega.activo else "Inactiva",
                ),
            )
        if seleccionar_id is not None and seleccionar_id in self._bodegas:
            iid = str(seleccionar_id)
            self.tabla_bodegas.selection_set(iid)
            self.tabla_bodegas.focus(iid)
            self.tabla_bodegas.see(iid)
            self._seleccionar_bodega()
        else:
            self._variables["bodega_id"].set("")
            self._variables["bodega_nombre"].set("")
            self._variables["ubicacion"].set("")
            self._variables["seccion_id"].set("")
            self._variables["seccion_nombre"].set("")
            self.tabla_secciones.delete(*self.tabla_secciones.get_children())
            self._secciones.clear()

    def cargar_secciones(self) -> None:
        bodega = self._bodega_seleccionada()
        if bodega is None:
            self.tabla_secciones.delete(*self.tabla_secciones.get_children())
            return
        ok, secciones = self.ejecutar(
            lambda: self.controlador.listarSeccionesPorBodega(
                bodega.id,
                self.incluir_secciones_inactivas.get(),
            ),
            "Lista de secciones actualizada.",
        )
        if not ok:
            return
        self._secciones = {seccion.id: seccion for seccion in secciones}
        self.tabla_secciones.delete(*self.tabla_secciones.get_children())
        for seccion in secciones:
            self.tabla_secciones.insert(
                "",
                "end",
                iid=str(seccion.id),
                values=(
                    seccion.id,
                    seccion.nombre,
                    seccion.bodega_id,
                    "Activa" if seccion.activo else "Inactiva",
                ),
            )

    def _seleccionar_bodega(self, _evento=None) -> None:
        _ = _evento
        bodega = self._bodega_seleccionada()
        if bodega is None:
            return
        self._variables["bodega_id"].set(str(bodega.id))
        self._variables["bodega_nombre"].set(bodega.nombre)
        self._variables["ubicacion"].set(bodega.ubicacion)
        self._variables["seccion_id"].set("")
        self._variables["seccion_nombre"].set("")
        self.cargar_secciones()

    def _seleccionar_seccion(self, _evento=None) -> None:
        _ = _evento
        seccion = self._seccion_seleccionada()
        if seccion is None:
            return
        self._variables["seccion_id"].set(str(seccion.id))
        self._variables["seccion_nombre"].set(seccion.nombre)

    def _bodega_seleccionada(self):
        seleccion = self.tabla_bodegas.selection()
        return self._bodegas.get(int(seleccion[0])) if seleccion else None

    def _seccion_seleccionada(self):
        seleccion = self.tabla_secciones.selection()
        return self._secciones.get(int(seleccion[0])) if seleccion else None

    def _valor(self, campo: str) -> str:
        return self._variables[campo].get().strip()