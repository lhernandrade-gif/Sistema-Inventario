from collections.abc import Mapping
from decimal import Decimal, InvalidOperation
from typing import Any, TypedDict

from ..Dominio.CodigoBarra import normalizarCodigoBarra
from ..Dominio.Producto import Producto
from ..Dominio.Producto_Proveedor import Producto_Proveedor
from ..Infraestructura.APIConsultaCodigoBarra import APIConsultaCodigoBarra
from ..Infraestructura.APIConversorMoneda import (
    APIConversorMoneda,
    ErrorConversionMoneda,
)
from ..Infraestructura.ProductoProveedorRepositorio import (
    ProductoProveedorRepositorio,
)
from ..Infraestructura.ProductoRepositorio import ProductoRepositorio
from ..Infraestructura.ProveedorRepositorio import ProveedorRepositorio


class ResultadoPrecioProveedor(TypedDict):
    proveedor_id: int
    nombre_proveedor: str
    costo_original: Decimal
    moneda_original: str
    costo_convertido: Decimal | None
    moneda_destino: str
    error: str | None


class ControladorProducto:
    def __init__(
        self,
        producto_repositorio: ProductoRepositorio,
        producto_proveedor_repositorio: ProductoProveedorRepositorio,
        proveedor_repositorio: ProveedorRepositorio,
        api_codigo_barra: APIConsultaCodigoBarra,
        api_conversor_moneda: APIConversorMoneda,
    ) -> None:
        self.producto_repositorio = producto_repositorio
        self.producto_proveedor_repositorio = producto_proveedor_repositorio
        self.proveedor_repositorio = proveedor_repositorio
        self.api_codigo_barra = api_codigo_barra
        self.api_conversor_moneda = api_conversor_moneda

    def crearProducto(
        self,
        nombre: str,
        codigo_barra: str,
        precio: int | float | Decimal,
        marca: str | None = None,
        modelo: str | None = None,
        descripcion: str | None = None,
    ) -> int:
        producto = Producto(
            0,
            self._validarTexto(nombre, "nombre", 150),
            self._validarCodigoBarra(codigo_barra),
            self._validarMonto(precio, "precio"),
            self._validarTextoOpcional(marca, "marca", 64),
            self._validarTextoOpcional(modelo, "modelo", 32),
            self._validarTextoOpcional(descripcion, "descripción", 515),
        )
        return self.producto_repositorio.crear(producto)

    def obtenerProducto(
        self,
        producto_id: int,
        incluir_inactivos: bool = False,
    ) -> Producto | None:
        producto_id = self._validarId(producto_id, "producto")
        self._validarBandera(incluir_inactivos, "incluir_inactivos")
        fila = self.producto_repositorio.leer(producto_id)
        if fila is None or (not incluir_inactivos and not fila["activo"]):
            return None
        return self._crearProducto(fila)

    def listarProductos(
        self,
        incluir_inactivos: bool = False,
    ) -> list[Producto]:
        self._validarBandera(incluir_inactivos, "incluir_inactivos")
        estado = None if incluir_inactivos else True
        filas = self.producto_repositorio.listarPorEstado(estado)
        return [self._crearProducto(fila) for fila in filas]

    def actualizarProducto(
        self,
        producto_id: int,
        cambios: Mapping[str, Any],
    ) -> int:
        producto_id = self._validarId(producto_id, "producto")
        if not isinstance(cambios, Mapping):
            raise TypeError("Los cambios de producto deben ser un Mapping")
        if not cambios:
            raise ValueError("Debe proporcionarse al menos un campo para actualizar")
        if any(not isinstance(campo, str) for campo in cambios):
            raise TypeError("Los nombres de campo deben ser texto")

        validadores = {
            "nombre": lambda valor: self._validarTexto(valor, "nombre", 150),
            "codigo_barra": self._validarCodigoBarra,
            "precio": lambda valor: self._validarMonto(valor, "precio"),
            "marca": lambda valor: self._validarTextoOpcional(
                valor,
                "marca",
                64,
            ),
            "modelo": lambda valor: self._validarTextoOpcional(
                valor,
                "modelo",
                32,
            ),
            "descripcion": lambda valor: self._validarTextoOpcional(
                valor,
                "descripción",
                515,
            ),
        }
        campos_desconocidos = set(cambios) - validadores.keys()
        if campos_desconocidos:
            raise ValueError(
                "Campos de producto no permitidos: "
                + ", ".join(sorted(campos_desconocidos))
            )

        datos: dict[str, Any] = {"id": producto_id}
        for campo, valor in cambios.items():
            datos[campo] = validadores[campo](valor)
        return self.producto_repositorio.actualizar(datos)

    def desactivarProducto(self, producto_id: int) -> bool:
        producto_id = self._validarId(producto_id, "producto")
        return self.producto_repositorio.desactivarSiSinStockActivo(producto_id)

    def reactivarProducto(self, producto_id: int) -> bool:
        producto_id = self._validarId(producto_id, "producto")
        return (
            self.producto_repositorio.actualizar(
                {"id": producto_id, "activo": True}
            )
            > 0
        )

    def asociarProveedor(
        self,
        producto_id: int,
        proveedor_id: int,
        costo: int | float | Decimal,
        moneda: str,
    ) -> int:
        producto_id = self._validarId(producto_id, "producto")
        proveedor_id = self._validarId(proveedor_id, "proveedor")
        self._validarEntidadActiva(
            self.producto_repositorio,
            producto_id,
            "producto",
        )
        self._validarEntidadActiva(
            self.proveedor_repositorio,
            proveedor_id,
            "proveedor",
        )
        relacion = Producto_Proveedor(
            0,
            producto_id,
            proveedor_id,
            self._validarMonto(costo, "costo"),
            self._validarTexto(moneda, "moneda", 10).upper(),
        )
        return self.producto_proveedor_repositorio.crear(relacion)

    def buscarYRegistrarPorCodigo(
        self,
        codigo_barra: str,
    ) -> Producto | dict[str, str | None] | None:
        codigo = self._validarCodigoBarra(codigo_barra)
        fila = self.producto_repositorio.buscarPorCodigoBarra(codigo)
        if fila is not None:
            return self._crearProducto(fila)
        return self.api_codigo_barra.consultarCodigo(codigo)

    def calcularPrecios(
        self,
        producto_id: int,
        moneda_destino: str,
    ) -> list[ResultadoPrecioProveedor]:
        producto_id = self._validarId(producto_id, "producto")
        self._validarEntidadActiva(
            self.producto_repositorio,
            producto_id,
            "producto",
        )
        destino = self.api_conversor_moneda.normalizarMoneda(
            moneda_destino,
            "moneda de destino",
        )

        resultados: list[ResultadoPrecioProveedor] = []
        relaciones = self.producto_proveedor_repositorio.listarPorProducto(
            producto_id
        )
        for relacion in relaciones:
            proveedor_id = self._validarId(relacion["proveedor_id"], "proveedor")
            proveedor = self.proveedor_repositorio.leer(proveedor_id)
            if proveedor is None:
                raise ValueError(
                    f"No existe el proveedor asociado {proveedor_id}"
                )
            if not proveedor["activo"]:
                continue

            costo = self._aDecimal(relacion["costo"], "costo")
            if costo < 0:
                raise ValueError("El costo asociado no puede ser negativo")
            moneda_original = self._validarTexto(
                relacion["moneda"],
                "moneda",
                10,
            ).upper()
            resultado: ResultadoPrecioProveedor = {
                "proveedor_id": proveedor_id,
                "nombre_proveedor": proveedor["nombre"],
                "costo_original": costo,
                "moneda_original": moneda_original,
                "costo_convertido": None,
                "moneda_destino": destino,
                "error": None,
            }
            try:
                moneda_origen = self.api_conversor_moneda.normalizarMoneda(
                    moneda_original,
                    "moneda de origen",
                )
                resultado["moneda_original"] = moneda_origen
                resultado["costo_convertido"] = (
                    self.api_conversor_moneda.convertirMoneda(
                        costo,
                        moneda_origen,
                        destino,
                    )
                )
            except ErrorConversionMoneda as exc:
                resultado["error"] = str(exc)
            except ValueError as exc:
                resultado["error"] = str(exc)
            resultados.append(resultado)
        return resultados

    @staticmethod
    def _crearProducto(fila: Mapping[str, Any]) -> Producto:
        return Producto(
            fila["id"],
            fila["nombre"],
            fila["codigo_barra"],
            float(fila["precio"]),
            fila["marca"],
            fila["modelo"],
            fila["descripcion"],
            fila["activo"],
        )

    @staticmethod
    def _validarId(valor: Any, tipo: str) -> int:
        if isinstance(valor, bool) or not isinstance(valor, int):
            raise TypeError(f"El identificador de {tipo} debe ser un entero")
        if valor <= 0:
            raise ValueError(f"El identificador de {tipo} debe ser positivo")
        return valor

    @staticmethod
    def _validarBandera(valor: Any, campo: str) -> None:
        if not isinstance(valor, bool):
            raise TypeError(f"{campo} debe ser booleano")

    @staticmethod
    def _validarTexto(valor: Any, campo: str, longitud_maxima: int) -> str:
        if not isinstance(valor, str):
            raise TypeError(f"El campo {campo} debe ser texto")
        valor = valor.strip()
        if not valor:
            raise ValueError(f"El campo {campo} no puede estar vacío")
        if len(valor) > longitud_maxima:
            raise ValueError(
                f"El campo {campo} no puede exceder {longitud_maxima} caracteres"
            )
        return valor

    @classmethod
    def _validarCodigoBarra(cls, valor: Any) -> str:
        codigo = normalizarCodigoBarra(valor)
        return cls._validarTexto(codigo, "código de barras", 100)

    @classmethod
    def _validarTextoOpcional(
        cls,
        valor: Any,
        campo: str,
        longitud_maxima: int,
    ) -> str | None:
        if valor is None:
            return None
        if not isinstance(valor, str):
            raise TypeError(f"El campo {campo} debe ser texto o None")
        valor = valor.strip()
        if not valor:
            return None
        if len(valor) > longitud_maxima:
            raise ValueError(
                f"El campo {campo} no puede exceder {longitud_maxima} caracteres"
            )
        return valor

    @classmethod
    def _validarMonto(cls, valor: Any, campo: str) -> float:
        monto = cls._aDecimal(valor, campo)
        if monto < 0:
            raise ValueError(f"El campo {campo} no puede ser negativo")
        monto_float = float(monto)
        if not Decimal(str(monto_float)).is_finite():
            raise ValueError(f"El campo {campo} excede el rango numérico")
        return monto_float

    @staticmethod
    def _aDecimal(valor: Any, campo: str) -> Decimal:
        if isinstance(valor, bool) or not isinstance(
            valor,
            (int, float, Decimal, str),
        ):
            raise TypeError(f"El campo {campo} debe ser numérico")
        try:
            monto = Decimal(str(valor))
        except (InvalidOperation, ValueError) as exc:
            raise ValueError(f"El campo {campo} no es un número válido") from exc
        if not monto.is_finite():
            raise ValueError(f"El campo {campo} debe ser finito")
        return monto

    @staticmethod
    def _validarEntidadActiva(
        repositorio: Any,
        entidad_id: int,
        tipo: str,
    ) -> None:
        fila = repositorio.leer(entidad_id)
        if fila is None or not fila["activo"]:
            raise ValueError(f"El {tipo} debe existir y estar activo")