import hashlib
import hmac
import tkinter as tk
from collections.abc import Callable
from tkinter import ttk

from .Tema import FONDO, configurar_tema


_SAL = bytes.fromhex("9c8b87d2f51e3a71c40e56628fa59b0e")
_ITERACIONES = 200_000
_USUARIO_HASH = "8c6976e5b5410415bde908bd4dee15dfb167a9c873fc4bb8a81f6f2ab448a918"
_CONTRASENA_HASH = "320aae159008bc89a09bdcbe617925d6490dbb79fd6a978b8bfad79766913bb4"


def validar_credenciales(usuario: str, contrasena: str) -> bool:
    usuario_hash = hashlib.sha256(usuario.encode("utf-8")).hexdigest()
    contrasena_hash = hashlib.pbkdf2_hmac(
        "sha256",
        contrasena.encode("utf-8"),
        _SAL,
        _ITERACIONES,
    ).hex()
    usuario_valido = hmac.compare_digest(usuario_hash, _USUARIO_HASH)
    contrasena_valida = hmac.compare_digest(
        contrasena_hash,
        _CONTRASENA_HASH,
    )
    return usuario_valido & contrasena_valida


class VistaInicioSesion(ttk.Frame):
    def __init__(
        self,
        ventana: tk.Tk,
        al_autenticar: Callable[[], None],
    ) -> None:
        super().__init__(ventana, style="Page.TFrame", padding=36)
        self._al_autenticar = al_autenticar
        self.usuario = tk.StringVar(master=ventana)
        self.contrasena = tk.StringVar(master=ventana)
        self.mensaje = tk.StringVar(master=ventana)

        configurar_tema(ventana)
        ventana.title("Iniciar sesión - Sistema de Inventario")
        ventana.configure(background=FONDO)
        ancho, alto = 520, 480
        x = max(0, (ventana.winfo_screenwidth() - ancho) // 2)
        y = max(0, (ventana.winfo_screenheight() - alto) // 2)
        ventana.geometry(f"{ancho}x{alto}+{x}+{y}")
        ventana.minsize(480, 440)

        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)
        panel = ttk.Frame(self, style="Page.TFrame")
        panel.grid(row=0, column=0, sticky="ew")
        panel.columnconfigure(0, weight=1)

        ttk.Label(
            panel,
            text="INVENTARIO  /  ACCESO",
            style="Eyebrow.TLabel",
        ).grid(row=0, column=0, sticky="w", pady=(0, 10))
        ttk.Label(
            panel,
            text="Bienvenido",
            style="Title.TLabel",
        ).grid(row=1, column=0, sticky="w")
        ttk.Label(
            panel,
            text="Ingresa tus credenciales para administrar el inventario.",
            style="Subtitle.TLabel",
            wraplength=430,
        ).grid(row=2, column=0, sticky="w", pady=(8, 24))

        formulario = ttk.LabelFrame(
            panel,
            text="Iniciar sesión",
            padding=(20, 16),
        )
        formulario.grid(row=3, column=0, sticky="ew")
        formulario.columnconfigure(0, weight=1)
        ttk.Label(formulario, text="Usuario").grid(
            row=0,
            column=0,
            sticky="w",
            pady=(0, 5),
        )
        self.entrada_usuario = ttk.Entry(
            formulario,
            textvariable=self.usuario,
        )
        self.entrada_usuario.grid(row=1, column=0, sticky="ew", pady=(0, 14))
        ttk.Label(formulario, text="Contraseña").grid(
            row=2,
            column=0,
            sticky="w",
            pady=(0, 5),
        )
        self.entrada_contrasena = ttk.Entry(
            formulario,
            textvariable=self.contrasena,
            show="*",
        )
        self.entrada_contrasena.grid(row=3, column=0, sticky="ew")

        ttk.Label(
            panel,
            textvariable=self.mensaje,
            style="Error.TLabel",
        ).grid(row=4, column=0, sticky="w", pady=(12, 0))
        ttk.Button(
            panel,
            text="Ingresar",
            style="Primary.TButton",
            command=self._intentar_inicio,
        ).grid(row=5, column=0, sticky="ew", pady=(16, 0))
        self.entrada_usuario.focus_set()
        ventana.bind("<Return>", self._al_presionar_enter)
        self.pack(fill="both", expand=True)

    def _al_presionar_enter(self, _evento: tk.Event) -> None:
        self._intentar_inicio()

    def _intentar_inicio(self) -> None:
        if validar_credenciales(self.usuario.get(), self.contrasena.get()):
            self.mensaje.set("")
            self._al_autenticar()
            return
        self.mensaje.set("El usuario o la contraseña son incorrectos.")
        self.contrasena.set("")
        self.entrada_contrasena.focus_set()
