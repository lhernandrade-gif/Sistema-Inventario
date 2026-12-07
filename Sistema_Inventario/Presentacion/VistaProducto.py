import tkinter as tk
from collections.abc import Callable
from decimal import Decimal, InvalidOperation
from tkinter import messagebox, ttk

from ..Aplicacion.ControladorProducto import ControladorProducto
from ..Aplicacion.ControladorProveedor import ControladorProveedor
from ..Dominio.Producto import Producto
from .Tema import agregar_campo, crear_tabla
from .VistaBase import VistaBase


class VistaProducto(VistaBase):
    def __init__(
        self,
        master: ttk.Frame,
        controlador: ControladorProducto,
        controlador_proveedor: ControladorProveedor,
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
        self.controlador_proveedor = controlador_proveedor
        self.incluir_inactivos = tk.BooleanVar(master=self, value=False)
        self._productos = {}
        self._productos_activos = {}
        self._proveedores_activos = {}
        self.producto_relacion = tk.StringVar(master=self)
        self.proveedor_relacion = tk.StringVar(master=self)
        self.costo_relacion = tk.StringVar(master=self)
        self.moneda_relacion = tk.StringVar(master=self, value="USD")
        self.moneda_destino = tk.StringVar(master=self, value="CLP")
        self.codigo_busqueda = tk.StringVar(master=self)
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
        self.pestanas = ttk.Notebook(self.contenido)
        self.pestanas.pack(fill="both", expand=True)
        self.tab_catalogo = ttk.Frame(self.pestanas, style="Page.TFrame", padding=8)
        self.tab_herramientas = ttk.Frame(
            self.pestanas,
            style="Page.TFrame",
            padding=12,
        )
        self.pestanas.add(self.tab_catalogo, text="Catálogo")
        self.pestanas.add(self.tab_herramientas, text="Proveedores y búsqueda")
        self._construir_catalogo()
        self._construir_herramientas()

    def _construir_catalogo(self) -> None:
        self.tab_catalogo.columnconfigure(0, weight=1, minsize=360)
        self.tab_catalogo.columnconfigure(1, weight=2)
        self.tab_catalogo.rowconfigure(0, weight=1)
        formulario = ttk.LabelFrame(
            self.tab_catalogo,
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
            self.tab_catalogo,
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

    def _construir_herramientas(self) -> None:
        self.tab_herramientas.columnconfigure(0, weight=1)
        self.tab_herramientas.columnconfigure(1, weight=1)
        self.tab_herramientas.rowconfigure(1, weight=1)

        busqueda = ttk.LabelFrame(
            self.tab_herramientas,
            text="Búsqueda por código de barras",
            padding=(10, 12),
        )
        busqueda.grid(
            row=0,
            column=0,
            columnspan=2,
            sticky="ew",
            pady=(0, 14),
        )
        busqueda.columnconfigure(0, weight=1)
        ttk.Label(busqueda, text="Código de barras").grid(
            row=0,
            column=0,
            sticky="w",
            padx=(8, 12),
            pady=6,
        )
        ttk.Entry(busqueda, textvariable=self.codigo_busqueda).grid(
            row=0,
            column=1,
            sticky="ew",
            pady=6,
        )
        ttk.Button(
            busqueda,
            text="Buscar",
            style="Primary.TButton",
            command=self.buscar_codigo,
        ).grid(row=0, column=2, padx=(12, 8), pady=6)
        self.resultado_busqueda = ttk.Label(
            busqueda,
            text="La búsqueda externa solo propone datos; no guarda productos.",
            style="Muted.TLabel",
            wraplength=780,
        )
        self.resultado_busqueda.grid(
            row=1,
            column=0,
            columnspan=3,
            sticky="w",
            padx=8,
            pady=(6, 2),
        )

        asociar = ttk.LabelFrame(
            self.tab_herramientas,
            text="Asociar proveedor",
            padding=(8, 12),
        )
        asociar.grid(row=1, column=0, sticky="nsew", padx=(0, 8))
        asociar.columnconfigure(1, weight=1)
        ttk.Label(asociar, text="Producto").grid(
            row=0,
            column=0,
            sticky="w",
            padx=(12, 16),
            pady=7,
        )
        self.selector_producto = ttk.Combobox(
            asociar,
            textvariable=self.producto_relacion,
            state="readonly",
        )
        self.selector_producto.grid(
            row=0,
            column=1,
            sticky="ew",
            padx=(0, 12),
            pady=7,
        )
        ttk.Label(asociar, text="Proveedor").grid(
            row=1,
            column=0,
            sticky="w",
            padx=(12, 16),
            pady=7,
        )
        self.selector_proveedor = ttk.Combobox(
            asociar,
            textvariable=self.proveedor_relacion,
            state="readonly",
        )
        self.selector_proveedor.grid(
            row=1,
            column=1,
            sticky="ew",
            padx=(0, 12),
            pady=7,
        )
        agregar_campo(asociar, "Costo", self.costo_relacion, 2)
        ttk.Label(asociar, text="Moneda del proveedor").grid(
            row=3,
            column=0,
            sticky="w",
            padx=(12, 16),
            pady=7,
        )
        ttk.Combobox(
            asociar,
            textvariable=self.moneda_relacion,
            values=("USD", "EUR", "CNY", "GBP", "BRL", "ARS", "CLP"),
            state="readonly",
        ).grid(row=3, column=1, sticky="ew", padx=(0, 12), pady=7)
        ttk.Button(
            asociar,
            text="Guardar asociación",
            style="Primary.TButton",
            command=self.asociar_proveedor,
        ).grid(row=4, column=0, columnspan=2, sticky="e", padx=12, pady=(12, 4))

        comparacion = ttk.LabelFrame(
            self.tab_herramientas,
            text="Comparar costos de proveedores",
            padding=(10, 10),
        )
        comparacion.grid(row=1, column=1, sticky="nsew", padx=(8, 0))
        comparacion.columnconfigure(0, weight=1)
        comparacion.rowconfigure(1, weight=1)
        ttk.Label(
            comparacion,
            text="Moneda de comparación: CLP",
            style="Muted.TLabel",
        ).grid(row=0, column=0, sticky="w", pady=(0, 9))
        marco_tabla, self.tabla_precios = crear_tabla(
            comparacion,
            (
                ("proveedor", "Proveedor", 125),
                ("original", "Costo", 85),
                ("moneda", "Moneda", 65),
                ("convertido", "Equiv. CLP", 85),
                ("estado", "Resultado", 150),
            ),
            alto=10,
        )
        marco_tabla.grid(row=1, column=0, sticky="nsew")
        ttk.Button(
            comparacion,
            text="Consultar precios",
            command=self.calcular_precios,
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

    def buscar_codigo(self) -> None:
        ok, resultado = self.ejecutar(
            lambda: self.controlador.buscarYRegistrarPorCodigo(
                self.codigo_busqueda.get().strip()
            ),
            None,
        )
        if not ok:
            return
        if resultado is None:
            self.resultado_busqueda.configure(
                text="No se encontró información para ese código."
            )
            self._reportar("Búsqueda finalizada; sin coincidencias.")
            return
        if isinstance(resultado, Producto):
            self.resultado_busqueda.configure(
                text=(
                    f"Producto existente: {resultado.nombre} "
                    f"(ID {resultado.id})."
                )
            )
            self._reportar("Código encontrado en el catálogo.")
            self._variables["id"].set(str(resultado.id))
            self._variables["nombre"].set(resultado.nombre)
            self._variables["codigo_barra"].set(resultado.codigo_barra)
            self._variables["precio"].set(str(resultado.precio))
            self._variables["marca"].set(resultado.marca or "")
            self._variables["modelo"].set(resultado.modelo or "")
            self._variables["descripcion"].set(resultado.descripcion or "")
            if resultado.activo:
                self._seleccionar_producto_relacion(resultado.id)
            self.pestanas.select(self.tab_catalogo)
            return

        texto = (
            f"Sugerencia externa: {resultado['nombre']}"
            f" ({resultado['codigo_barra']})."
        )
        self.resultado_busqueda.configure(text=texto)
        self._reportar("Sugerencia recibida; pendiente de revisión.")
        if messagebox.askyesno(
            "Cargar sugerencia",
            "¿Deseas copiar estos datos al formulario para revisarlos? "
            "No se guardará el producto automáticamente.",
            parent=self.winfo_toplevel(),
        ):
            for campo in (
                "nombre",
                "codigo_barra",
                "marca",
                "modelo",
                "descripcion",
            ):
                valor = resultado.get(campo)
                self._variables[campo].set("" if valor is None else str(valor))
            self._variables["id"].set("")
            self._variables["precio"].set("")
            self.pestanas.select(self.tab_catalogo)

    def asociar_proveedor(self) -> None:
        try:
            producto_id = self._id_seleccionado(
                self.producto_relacion.get(),
                self._productos_activos,
                "producto",
            )
            proveedor_id = self._id_seleccionado(
                self.proveedor_relacion.get(),
                self._proveedores_activos,
                "proveedor",
            )
            costo = Decimal(self.costo_relacion.get().strip())
        except (InvalidOperation, ValueError) as exc:
            if isinstance(exc, InvalidOperation):
                exc = ValueError("El costo debe ser un monto numérico válido")
            self.mostrar_error(exc)
            return

        ok, relacion_id = self.ejecutar(
            lambda: self.controlador.asociarProveedor(
                producto_id,
                proveedor_id,
                costo,
                self.moneda_relacion.get(),
            ),
            "Proveedor asociado al producto.",
        )
        if ok:
            self.costo_relacion.set("")
            self._reportar(f"Asociación creada (ID {relacion_id}).")
            self.calcular_precios()

    def calcular_precios(self) -> None:
        try:
            producto_id = self._id_seleccionado(
                self.producto_relacion.get(),
                self._productos_activos,
                "producto",
            )
        except ValueError as exc:
            self.mostrar_error(exc)
            return
        ok, resultados = self.ejecutar(
            lambda: self.controlador.calcularPrecios(
                producto_id,
                self.moneda_destino.get(),
            ),
            None,
        )
        if not ok:
            return
        self.tabla_precios.delete(*self.tabla_precios.get_children())
        if not resultados:
            self._reportar("No hay cotizaciones de proveedores activos.")
            return
        for resultado in resultados:
            convertido = resultado["costo_convertido"]
            error = resultado["error"]
            self.tabla_precios.insert(
                "",
                "end",
                values=(
                    resultado["nombre_proveedor"],
                    f"{resultado['costo_original']:.2f}",
                    resultado["moneda_original"],
                    "—" if convertido is None else f"{convertido:,.0f}",
                    error or "Disponible",
                ),
            )
        errores = sum(resultado["error"] is not None for resultado in resultados)
        self._reportar(
            f"Consulta completada: {len(resultados)} proveedor(es), "
            f"{errores} conversión(es) con error."
        )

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
        self._actualizar_productos_activos(
            [producto for producto in productos if producto.activo]
        )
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
        self._cargar_proveedores_activos()

    def _actualizar_productos_activos(
        self,
        productos: list[Producto],
    ) -> None:
        seleccion_actual = self.producto_relacion.get()
        self._productos_activos = {
            self._etiqueta_entidad(producto.id, producto.nombre): producto.id
            for producto in productos
        }
        valores = tuple(self._productos_activos)
        self.selector_producto.configure(values=valores)
        if seleccion_actual in self._productos_activos:
            self.producto_relacion.set(seleccion_actual)
        elif valores:
            self.producto_relacion.set(valores[0])
        else:
            self.producto_relacion.set("")

    def _cargar_proveedores_activos(self) -> None:
        ok, proveedores = self.ejecutar(
            self.controlador_proveedor.listarProveedores,
            None,
        )
        if not ok:
            return
        seleccion_actual = self.proveedor_relacion.get()
        self._proveedores_activos = {
            self._etiqueta_entidad(proveedor.id, proveedor.nombre): proveedor.id
            for proveedor in proveedores
        }
        valores = tuple(self._proveedores_activos)
        self.selector_proveedor.configure(values=valores)
        if seleccion_actual in self._proveedores_activos:
            self.proveedor_relacion.set(seleccion_actual)
        elif valores:
            self.proveedor_relacion.set(valores[0])
        else:
            self.proveedor_relacion.set("")

    def _seleccionar_producto_relacion(self, producto_id: int) -> None:
        for etiqueta, identificador in self._productos_activos.items():
            if identificador == producto_id:
                self.producto_relacion.set(etiqueta)
                return

    @staticmethod
    def _etiqueta_entidad(identificador: int, nombre: str) -> str:
        return f"{identificador} · {nombre}"

    @staticmethod
    def _id_seleccionado(
        etiqueta: str,
        opciones: dict[str, int],
        tipo: str,
    ) -> int:
        try:
            return opciones[etiqueta]
        except KeyError as exc:
            raise ValueError(f"Selecciona un {tipo} activo de la lista") from exc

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
        if producto.activo:
            self._seleccionar_producto_relacion(producto.id)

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
