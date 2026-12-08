from collections.abc import Callable
import tkinter as tk
from tkinter import ttk


FONDO = "#F2F4F0"
SUPERFICIE = "#FFFFFF"
PRIMARIO = "#457373"
PRIMARIO_ACTIVO = "#355E5E"
SECUNDARIO = "#1D324D"
TEXTO = "#253443"
TEXTO_SUAVE = "#71808A"
BORDE = "#D5DDD8"


def configurar_tema(ventana: tk.Tk) -> None:
    estilo = ttk.Style(ventana)
    if "clam" in estilo.theme_names():
        estilo.theme_use("clam")

    ventana.configure(background=FONDO)
    estilo.configure(".", font=("Arial", 11))
    estilo.configure("TFrame", background=FONDO)
    estilo.configure("Page.TFrame", background=FONDO)
    estilo.configure("TLabel", background=FONDO, foreground=TEXTO)
    estilo.configure("Eyebrow.TLabel", font=("Arial", 10, "bold"), foreground=PRIMARIO)
    estilo.configure(
        "Title.TLabel",
        font=("Arial", 26, "bold"),
        foreground=SECUNDARIO,
    )
    estilo.configure("Subtitle.TLabel", font=("Arial", 12), foreground=TEXTO_SUAVE)
    estilo.configure("Section.TLabel", font=("Arial", 13, "bold"), foreground=SECUNDARIO)
    estilo.configure("Muted.TLabel", foreground=TEXTO_SUAVE)
    estilo.configure("Error.TLabel", foreground="#B42318")
    estilo.configure(
        "Status.TLabel",
        background="#E1E9E2",
        foreground=TEXTO,
        bordercolor=BORDE,
        borderwidth=1,
        relief="solid",
    )
    estilo.configure(
        "TLabelframe",
        background=FONDO,
        bordercolor=BORDE,
        relief="solid",
    )
    estilo.configure(
        "TLabelframe.Label",
        background=FONDO,
        foreground=SECUNDARIO,
        font=("Arial", 12, "bold"),
    )
    estilo.configure("TEntry", padding=(8, 7), fieldbackground=SUPERFICIE)
    estilo.configure("TCombobox", padding=(7, 6), fieldbackground=SUPERFICIE)
    estilo.configure(
        "TButton",
        padding=(14, 9),
        background="#E2E8E3",
        foreground=SECUNDARIO,
        bordercolor=BORDE,
    )
    estilo.map(
        "TButton",
        background=[("active", "#D5DEDA"), ("disabled", "#E9EDEA")],
        foreground=[("disabled", TEXTO_SUAVE)],
    )
    estilo.configure(
        "Primary.TButton",
        padding=(16, 11),
        background=PRIMARIO,
        foreground=SUPERFICIE,
        bordercolor=PRIMARIO,
        font=("Arial", 11, "bold"),
    )
    estilo.map(
        "Primary.TButton",
        background=[("active", PRIMARIO_ACTIVO), ("disabled", "#A9BCB7")],
        foreground=[("disabled", SUPERFICIE)],
    )
    estilo.configure(
        "Card.TButton",
        padding=(22, 30),
        background=PRIMARIO,
        foreground=SUPERFICIE,
        bordercolor=PRIMARIO,
        font=("Arial", 14, "bold"),
        anchor="center",
    )
    estilo.map(
        "Card.TButton",
        background=[("active", PRIMARIO_ACTIVO)],
        foreground=[("active", SUPERFICIE)],
    )
    estilo.configure(
        "Treeview",
        rowheight=29,
        background=SUPERFICIE,
        fieldbackground=SUPERFICIE,
        foreground=TEXTO,
        bordercolor=BORDE,
        font=("Arial", 10),
    )
    estilo.configure(
        "Treeview.Heading",
        background="#E5EBE7",
        foreground=SECUNDARIO,
        font=("Arial", 10, "bold"),
        padding=(7, 8),
    )
    estilo.map(
        "Treeview",
        background=[("selected", "#D6E4E0")],
        foreground=[("selected", SECUNDARIO)],
    )


def crear_encabezado(
    parent: ttk.Frame,
    titulo: str,
    subtitulo: str,
    volver: Callable[[], None] | None = None,
    texto_volver: str = "Volver al menú",
) -> ttk.Frame:
    encabezado = ttk.Frame(parent, style="Page.TFrame")
    encabezado.columnconfigure(0, weight=1)
    ttk.Label(
        encabezado,
        text="INVENTARIO  /  OPERACIONES",
        style="Eyebrow.TLabel",
    ).grid(row=0, column=0, sticky="w", pady=(0, 10))
    ttk.Label(encabezado, text=titulo, style="Title.TLabel").grid(
        row=1,
        column=0,
        sticky="w",
    )
    if volver is not None:
        ttk.Button(
            encabezado,
            text=texto_volver,
            command=volver,
        ).grid(row=1, column=1, sticky="e", padx=(16, 0))
    ttk.Label(
        encabezado,
        text=subtitulo,
        style="Subtitle.TLabel",
        wraplength=900,
    ).grid(row=2, column=0, sticky="w", pady=(8, 0))
    return encabezado


def agregar_campo(
    parent: ttk.Frame,
    texto: str,
    variable: tk.StringVar,
    fila: int,
    *,
    ancho: int = 32,
) -> ttk.Entry:
    ttk.Label(parent, text=texto).grid(
        row=fila,
        column=0,
        sticky="w",
        padx=(12, 16),
        pady=7,
    )
    entrada = ttk.Entry(parent, textvariable=variable, width=ancho)
    entrada.grid(row=fila, column=1, sticky="ew", padx=(0, 12), pady=7)
    parent.columnconfigure(1, weight=1)
    return entrada


def crear_tabla(
    parent: ttk.Frame,
    columnas: tuple[tuple[str, str, int], ...],
    *,
    alto: int = 11,
) -> tuple[ttk.Frame, ttk.Treeview]:
    marco = ttk.Frame(parent)
    ids = tuple(columna[0] for columna in columnas)
    tabla = ttk.Treeview(
        marco,
        columns=ids,
        show="headings",
        height=alto,
        selectmode="browse",
    )
    for identificador, encabezado, ancho in columnas:
        tabla.heading(identificador, text=encabezado)
        tabla.column(identificador, width=ancho, minwidth=70, anchor="w")
    barra = ttk.Scrollbar(marco, orient="vertical", command=tabla.yview)
    barra_horizontal = ttk.Scrollbar(
        marco,
        orient="horizontal",
        command=tabla.xview,
    )
    tabla.configure(
        yscrollcommand=barra.set,
        xscrollcommand=barra_horizontal.set,
    )
    tabla.grid(row=0, column=0, sticky="nsew")
    barra.grid(row=0, column=1, sticky="ns")
    barra_horizontal.grid(row=1, column=0, sticky="ew")
    marco.rowconfigure(0, weight=1)
    marco.columnconfigure(0, weight=1)
    return marco, tabla
