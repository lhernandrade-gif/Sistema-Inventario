import tkinter as tk
from collections.abc import Callable
from tkinter import messagebox, ttk

from ..Aplicacion.ControladorUsuario import ControladorUsuario
from ..Infraestructura.BaseRepositorio import ErrorPersistencia
from .Tema import FONDO, agregar_campo, configurar_tema, crear_encabezado


class VistaInicioSesion(ttk.Frame):
    def __init__(
        self,
        master: tk.Tk,
        controlador: ControladorUsuario,
        al_autenticar: Callable[[], None],
    ) -> None:
        super().__init__(master, style="Page.TFrame", padding=(38, 28, 38, 24))
        self.controlador = controlador
        self._al_autenticar = al_autenticar
        self.usuario = tk.StringVar(master=self)
        self.contrasena = tk.StringVar(master=self)
        ventana = master
        configurar_tema(ventana)
        ventana.title("Iniciar sesión - Sistema de Inventario")
        ventana.configure(background=FONDO)
        ancho, alto = 620, 480
        x = max(0, (ventana.winfo_screenwidth() - ancho) // 2)
        y = max(0, (ventana.winfo_screenheight() - alto) // 2)
        ventana.geometry(f"{ancho}x{alto}+{x}+{y}")
        ventana.minsize(540, 440)

        panel = ttk.Frame(self, style="Page.TFrame", padding=(24, 20))
        panel.place(relx=0.5, rely=0.46, anchor="center", width=520)
        crear_encabezado(
            panel,
            "Iniciar sesión",
            "Ingresa tus credenciales para administrar el inventario.",
        ).pack(fill="x", pady=(0, 24))

        formulario = ttk.Frame(panel, style="Page.TFrame")
        formulario.pack(fill="x")
        self.entrada_usuario = agregar_campo(
            formulario,
            "Nombre de usuario",
            self.usuario,
            0,
        )
        self.entrada_contrasena = agregar_campo(
            formulario,
            "Contraseña",
            self.contrasena,
            1,
        )
        self.entrada_contrasena.configure(show="*")
        self.entrada_contrasena.bind("<Return>", self._al_presionar_enter)

        acciones = ttk.Frame(panel, style="Page.TFrame")
        acciones.pack(fill="x", pady=(18, 0))
        ttk.Button(
            acciones,
            text="Registrar",
            command=self.mostrarRegistro,
        ).pack(side="left")
        ttk.Button(
            acciones,
            text="Iniciar sesión",
            style="Primary.TButton",
            command=self._intentar_inicio,
        ).pack(side="right")
        self.entrada_usuario.focus_set()

    def _al_presionar_enter(self, _evento: tk.Event) -> None:
        self._intentar_inicio()

    def _intentar_inicio(self) -> None:
        try:
            autenticado = self.controlador.iniciarSesion(
                self.usuario.get(),
                self.contrasena.get(),
            )
        except (ErrorPersistencia, TypeError, ValueError) as exc:
            self._mostrar_error(str(exc))
            return
        if not autenticado:
            self.contrasena.set("")
            self.entrada_contrasena.focus_set()
            self._mostrar_error("El usuario o la contraseña son incorrectos.")
            return
        self.contrasena.set("")
        self._al_autenticar()

    def mostrarRegistro(self) -> None:
        ventana = tk.Toplevel(self)
        ventana.title("Registrar usuario")
        ventana.transient(self.winfo_toplevel())
        ventana.resizable(False, False)
        ventana.grab_set()

        formulario = ttk.Frame(ventana, padding=24, style="Page.TFrame")
        formulario.pack(fill="both", expand=True)
        nombre = tk.StringVar(master=ventana, value=self.usuario.get())
        contrasena = tk.StringVar(master=ventana)
        confirmar = tk.StringVar(master=ventana)
        ttk.Label(
            formulario,
            text="Crear cuenta",
            style="Section.TLabel",
        ).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 12))
        agregar_campo(formulario, "Nombre de usuario", nombre, 1)
        entrada_contrasena = agregar_campo(formulario, "Contraseña", contrasena, 2)
        entrada_contrasena.configure(show="*")
        entrada_confirmar = agregar_campo(
            formulario,
            "Confirmar contraseña",
            confirmar,
            3,
        )
        entrada_confirmar.configure(show="*")
        ttk.Label(
            formulario,
            text=(
                "Usuario: máximo 20 caracteres. Contraseña: 8-20 caracteres, "
                "con letra, número y símbolo."
            ),
            style="Muted.TLabel",
            wraplength=340,
        ).grid(row=4, column=1, sticky="w", padx=(0, 12), pady=(0, 8))

        def registrar() -> None:
            if contrasena.get() != confirmar.get():
                messagebox.showerror(
                    "No se pudo registrar",
                    "Las contraseñas no coinciden.",
                    parent=ventana,
                )
                return
            try:
                self.controlador.registrarUsuario(nombre.get(), contrasena.get())
            except (ErrorPersistencia, TypeError, ValueError) as exc:
                messagebox.showerror(
                    "No se pudo registrar",
                    str(exc),
                    parent=ventana,
                )
                return
            self.usuario.set(nombre.get().strip())
            self.contrasena.set("")
            ventana.destroy()
            messagebox.showinfo(
                "Registro completado",
                "Cuenta creada. Ya puedes iniciar sesión.",
                parent=self.winfo_toplevel(),
            )

        ttk.Button(
            formulario,
            text="Cancelar",
            command=ventana.destroy,
        ).grid(row=5, column=0, sticky="w", pady=(12, 0))
        ttk.Button(
            formulario,
            text="Registrar",
            style="Primary.TButton",
            command=registrar,
        ).grid(row=5, column=1, sticky="e", pady=(12, 0))
        ventana.bind("<Return>", lambda _evento: registrar())

    def _mostrar_error(self, mensaje: str) -> None:
        messagebox.showerror(
            "No se pudo iniciar sesión",
            mensaje,
            parent=self.winfo_toplevel(),
        )
