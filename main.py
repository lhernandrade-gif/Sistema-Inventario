import tkinter as tk

from Sistema_Inventario.Presentacion.AppInventario import (
    AppInventario,
    crear_controladores,
)


def main() -> None:
    ventana = tk.Tk()
    AppInventario(ventana, crear_controladores())
    ventana.mainloop()


if __name__ == "__main__":
    main()
