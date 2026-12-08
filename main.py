import tkinter as tk

from Sistema_Inventario.Aplicacion.ControladorUsuario import ControladorUsuario
from Sistema_Inventario.Infraestructura.BaseDatos import BaseDatos
from Sistema_Inventario.Infraestructura.UsuarioRepositorio import UsuarioRepositorio
from Sistema_Inventario.Presentacion.AppInventario import (
    AppInventario,
    crear_controladores,
)
from Sistema_Inventario.Presentacion.VistaInicioSesion import VistaInicioSesion


def main() -> None:
    ventana = tk.Tk()
    base_datos = BaseDatos()
    controlador_usuario = ControladorUsuario(UsuarioRepositorio(base_datos))

    def iniciar_aplicacion() -> None:
        for widget in ventana.winfo_children():
            widget.destroy()
        AppInventario(ventana, crear_controladores(base_datos))

    VistaInicioSesion(
        ventana,
        controlador_usuario,
        iniciar_aplicacion,
    ).pack(fill="both", expand=True)
    ventana.mainloop()


if __name__ == "__main__":
    main()
