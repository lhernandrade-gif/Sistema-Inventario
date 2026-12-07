def normalizarCodigoBarra(codigo_barra: str) -> str:
    if not isinstance(codigo_barra, str):
        raise TypeError("El código de barras debe ser texto")

    codigo = codigo_barra.strip()
    if not codigo:
        raise ValueError("El código de barras no puede estar vacío")
    if codigo.isdigit() and len(codigo) == 12:
        return f"0{codigo}"
    return codigo


def obtenerCodigosEquivalentes(codigo_barra: str) -> tuple[str, ...]:
    codigo_normalizado = normalizarCodigoBarra(codigo_barra)
    if codigo_normalizado.isdigit() and codigo_normalizado.startswith("0"):
        if len(codigo_normalizado) == 13:
            return (codigo_normalizado, codigo_normalizado[1:])
    return (codigo_normalizado,)
