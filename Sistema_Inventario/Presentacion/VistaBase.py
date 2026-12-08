from collections.abc import Callable
from typing import Any
from tkinter import messagebox, ttk

from .Tema import crear_encabezado


class VistaBase(ttk.Frame):
    def __init__(
        self,
        master: ttk.Frame,
        titulo: str,
        subtitulo: str,
        volver: Callable[[], None],
        reportar: Callable[[str], None],
        texto_volver: str = "Volver al menú",
    ) -> None:
        super().__init__(master, style="Page.TFrame", padding=(38, 28, 38, 24))
        self._reportar = reportar
        encabezado = crear_encabezado(
            self,
            titulo,
            subtitulo,
            volver,
            texto_volver,
        )
        encabezado.pack(fill="x", pady=(0, 24))
        self.contenido = ttk.Frame(self, style="Page.TFrame")
        self.contenido.pack(fill="both", expand=True)

    def ejecutar(
        self,
        operacion: Callable[[], Any],
        mensaje_exito: str | None,
    ) -> tuple[bool, Any]:
        try:
            resultado = operacion()
        except Exception as exc:
            self.mostrar_error(exc)
            return False, None
        if mensaje_exito is not None:
            self._reportar(mensaje_exito)
        return True, resultado

    def mostrar_error(self, error: Exception) -> None:
        self._reportar(f"Error: {error}")
        messagebox.showerror(
            "No se pudo completar la operación",
            str(error),
            parent=self.winfo_toplevel(),
        )

    def informar(self, mensaje: str) -> None:
        messagebox.showinfo(
            "Sistema de inventario",
            mensaje,
            parent=self.winfo_toplevel(),
        )

    def confirmar(self, mensaje: str) -> bool:
        return messagebox.askyesno(
            "Confirmar cambio",
            mensaje,
            parent=self.winfo_toplevel(),
        )

    @staticmethod
    def entero(texto: str, campo: str) -> int:
        try:
            return int(texto.strip())
        except ValueError as exc:
            raise ValueError(f"{campo} debe ser un número entero") from exc

