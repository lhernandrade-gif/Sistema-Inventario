import tkinter as tk
from collections.abc import Callable
from tkinter import ttk

from ..Aplicacion.ControladorProveedor import ControladorProveedor
from .Tema import agregar_campo, crear_tabla
from .VistaBase import VistaBase


class VistaProveedor(VistaBase):
    def __init__(
        self,
        master: ttk.Frame,
        controlador: ControladorProveedor,
        volver: Callable[[], None],
        reportar: Callable[[str], None],
    ) -> None:
        super().__init__(
            master,
            "Proveedores",
            "Mantén los datos de contacto y el estado de cada proveedor.",
            volver,
            reportar,
        )
        self.controlador = controlador
        self.incluir_inactivos = tk.BooleanVar(master=self, value=False)
        self._proveedores = {}
        self._variables = {
            campo: tk.StringVar(master=self)
            for campo in (
                "id",
                "nombre",
                "correo",
                "telefono",
                "persona_contacto",
                "direccion",
                "ciudad",
                "pais",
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
            text="Datos del proveedor",
            padding=(8, 12),
        )
        formulario.grid(row=0, column=0, sticky="nsew", padx=(0, 14))
        campos = (
            ("ID (para editar)", "id"),
            ("Nombre", "nombre"),
            ("Correo", "correo"),
            ("Teléfono", "telefono"),
            ("Persona de contacto", "persona_contacto"),
            ("Dirección", "direccion"),
            ("Ciudad", "ciudad"),
            ("País", "pais"),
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
        botones.columnconfigure(0, weight=1)
        botones.columnconfigure(1, weight=1)
        ttk.Button(
            botones,
            text="Limpiar",
            command=self.limpiar,
        ).grid(row=0, column=0, sticky="ew", padx=(0, 4), pady=(0, 6))
        ttk.Button(
            botones,
            text="Crear proveedor",
            style="Primary.TButton",
            command=self.crear,
        ).grid(row=0, column=1, sticky="ew", padx=(4, 0), pady=(0, 6))
        ttk.Button(
            botones,
            text="Guardar cambios",
            command=self.actualizar,
        ).grid(row=1, column=0, sticky="ew", padx=(0, 4))
        ttk.Button(
            botones,
            text="Cambiar estado",
            command=self.cambiar_estado,
        ).grid(row=1, column=1, sticky="ew", padx=(4, 0))

        listado = ttk.LabelFrame(
            self.contenido,
            text="Proveedores registrados",
            padding=(10, 10),
        )
        listado.grid(row=0, column=1, sticky="nsew")
        listado.rowconfigure(1, weight=1)
        listado.columnconfigure(0, weight=1)
        ttk.Checkbutton(
            listado,
            text="Incluir proveedores inactivos",
            variable=self.incluir_inactivos,
            command=self.cargar,
        ).grid(row=0, column=0, sticky="w", pady=(0, 10))
        marco_tabla, self.tabla = crear_tabla(
            listado,
            (
                ("id", "ID", 55),
                ("nombre", "Nombre", 140),
                ("correo", "Correo", 160),
                ("telefono", "Teléfono", 90),
                ("direccion", "Dirección", 160),
                ("ciudad", "Ciudad", 120),
                ("pais", "País", 100),
                ("estado", "Estado", 70),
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
        ok, _ = self.ejecutar(
            lambda: self.controlador.crearProveedor(
                self._valor("nombre"),
                self._valor("correo"),
                self._opcional("telefono"),
                self._opcional("persona_contacto"),
                self._opcional("direccion"),
                self._opcional("ciudad"),
                self._opcional("pais"),
            ),
            "Proveedor creado.",
        )
        if ok:
            self.limpiar()
            self.cargar()

    def actualizar(self) -> None:
        try:
            proveedor_id = self.entero(
                self._valor("id"),
                "El ID del proveedor",
            )
        except ValueError as exc:
            self.mostrar_error(exc)
            return
        cambios = {
            "nombre": self._valor("nombre"),
            "correo": self._valor("correo"),
            "telefono": self._opcional("telefono"),
            "persona_contacto": self._opcional("persona_contacto"),
            "direccion": self._opcional("direccion"),
            "ciudad": self._opcional("ciudad"),
            "pais": self._opcional("pais"),
        }
        ok, filas_actualizadas = self.ejecutar(
            lambda: self.controlador.actualizarProveedor(proveedor_id, cambios),
            None,
        )
        if ok:
            if filas_actualizadas:
                self._reportar("Proveedor actualizado.")
            else:
                self.informar(
                    "No se actualizó ningún proveedor; revisa el ID o verifica "
                    "si los datos ya tenían esos valores."
                )
            self.cargar()

    def cambiar_estado(self) -> None:
        proveedor = self._proveedor_seleccionado()
        if proveedor is None:
            self.informar("Selecciona un proveedor de la lista.")
            return
        accion = "desactivar" if proveedor.activo else "reactivar"
        if not self.confirmar(
            f"¿Deseas {accion} el proveedor «{proveedor.nombre}»?"
        ):
            return
        if proveedor.activo:
            operacion = lambda: self.controlador.desactivarProveedor(proveedor.id)
            mensaje = "Proveedor desactivado."
        else:
            operacion = lambda: self.controlador.reactivarProveedor(proveedor.id)
            mensaje = "Proveedor reactivado."
        ok, cambiado = self.ejecutar(operacion, None)
        if ok and not cambiado:
            self.informar("El estado del proveedor no cambió.")
        elif ok:
            self._reportar(mensaje)
        if ok:
            self.cargar()

    def cargar(self) -> None:
        ok, proveedores = self.ejecutar(
            lambda: self.controlador.listarProveedores(
                self.incluir_inactivos.get()
            ),
            "Lista de proveedores actualizada.",
        )
        if not ok:
            return
        self._proveedores = {
            proveedor.id: proveedor for proveedor in proveedores
        }
        self.tabla.delete(*self.tabla.get_children())
        for proveedor in proveedores:
            self.tabla.insert(
                "",
                "end",
                iid=str(proveedor.id),
                values=(
                    proveedor.id,
                    proveedor.nombre,
                    proveedor.correo,
                    proveedor.telefono or "—",
                    proveedor.direccion or "—",
                    proveedor.ciudad or "—",
                    proveedor.pais or "—",
                    "Activo" if proveedor.activo else "Inactivo",
                ),
            )

    def limpiar(self) -> None:
        for variable in self._variables.values():
            variable.set("")

    def _seleccionar(self, _evento=None) -> None:
        _ = _evento
        proveedor = self._proveedor_seleccionado()
        if proveedor is None:
            return
        valores = {
            "id": proveedor.id,
            "nombre": proveedor.nombre,
            "correo": proveedor.correo,
            "telefono": proveedor.telefono,
            "persona_contacto": proveedor.persona_contacto,
            "direccion": proveedor.direccion,
            "ciudad": proveedor.ciudad,
            "pais": proveedor.pais,
        }
        for campo, valor in valores.items():
            self._variables[campo].set("" if valor is None else str(valor))

    def _proveedor_seleccionado(self):
        seleccion = self.tabla.selection()
        return (
            self._proveedores.get(int(seleccion[0]))
            if seleccion
            else None
        )

    def _valor(self, campo: str) -> str:
        return self._variables[campo].get().strip()

    def _opcional(self, campo: str) -> str | None:
        return self._valor(campo) or None