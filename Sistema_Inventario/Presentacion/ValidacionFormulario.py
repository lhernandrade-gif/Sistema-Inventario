from ..Dominio.TipoMovimiento import TipoMovimiento


def entero_positivo(texto: str, campo: str) -> int:
    try:
        valor = int(texto.strip())
    except ValueError as exc:
        raise ValueError(f"{campo} debe ser un número entero") from exc
    if valor <= 0:
        raise ValueError(f"{campo} debe ser un entero positivo")
    return valor


def entero_no_negativo(texto: str, campo: str) -> int:
    try:
        valor = int(texto.strip())
    except ValueError as exc:
        raise ValueError(f"{campo} debe ser un número entero") from exc
    if valor < 0:
        raise ValueError(f"{campo} no puede ser negativo")
    return valor


def crear_item_movimiento(
    tipo: TipoMovimiento,
    producto_id: str,
    seccion_id: str,
    cantidad: str,
) -> dict[str, int]:
    producto = entero_positivo(producto_id, "El ID del producto")
    seccion = entero_positivo(seccion_id, "El ID de la sección")
    if tipo is TipoMovimiento.CONCILIACION:
        return {
            "producto_id": producto,
            "seccion_bodega_id": seccion,
            "cantidad_real": entero_no_negativo(cantidad, "El conteo real"),
        }
    if tipo not in (TipoMovimiento.ENTRADA, TipoMovimiento.SALIDA):
        raise ValueError("El tipo de movimiento no corresponde a esta ventana")
    return {
        "producto_id": producto,
        "seccion_bodega_id": seccion,
        "cantidad": entero_positivo(cantidad, "La cantidad"),
    }


def crear_item_transferencia(
    producto_id: str,
    seccion_origen_id: str,
    seccion_destino_id: str,
    cantidad: str,
) -> dict[str, int]:
    return {
        "producto_id": entero_positivo(producto_id, "El ID del producto"),
        "seccion_origen_id": entero_positivo(
            seccion_origen_id,
            "El ID de la sección de origen",
        ),
        "seccion_destino_id": entero_positivo(
            seccion_destino_id,
            "El ID de la sección de destino",
        ),
        "cantidad": entero_positivo(cantidad, "La cantidad"),
    }
