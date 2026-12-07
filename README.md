# Sistema de Control de Inventario

Aplicación de escritorio en Python/Tkinter para administrar proveedores, productos,
bodegas, secciones, stock y movimientos de inventario.

## Requisitos

- Python 3.10 o superior
- Tkinter
- `requests`
- MySQL opcional

## Ejecutar

```bash
python3 main.py
```

Por defecto usa SQLite y crea `inventario.db` automáticamente. Para MySQL:

1. Instale las dependencias: `pip install -r requirements.txt`
2. Cree la base de datos y configure las variables de entorno según `.env.example`.
3. Cree las tablas MySQL usando el modelo descrito en `Diagramas_y_Documentacion/clase_plantUML_v1.0.txt`.

Las vistas se comunican únicamente con controladores. Los controladores usan entidades y repositorios,
y todas las consultas SQL usan parámetros enlazados.
