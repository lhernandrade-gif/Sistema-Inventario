import tkinter as tk

from Sistema_Inventario.Presentacion.AppInventario import (
    AppInventario,
    crear_controladores,
)
from Sistema_Inventario.Presentacion.VistaInicioSesion import VistaInicioSesion


def main() -> None:
    ventana = tk.Tk()

    def iniciar_aplicacion() -> None:
        for widget in ventana.winfo_children():
            widget.destroy()
        AppInventario(ventana, crear_controladores())

    VistaInicioSesion(ventana, iniciar_aplicacion)
    ventana.mainloop()


if __name__ == "__main__":
    main()
