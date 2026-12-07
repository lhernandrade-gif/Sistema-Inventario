from collections.abc import Mapping
from datetime import date
from typing import Any

from pymysql.cursors import Cursor

from ..Dominio.Detalle_MovimientoStock import Detalle_MovimientoStock
from ..Dominio.MovimientoStock import MovimientoStock
from ..Dominio.Stock import Stock
from ..Dominio.TipoMovimiento import TipoMovimiento
from ..Infraestructura.BodegaRepositorio import BodegaRepositorio
from ..Infraestructura.DetalleMovimientoRepositorio import (
    DetalleMovimientoRepositorio,
)
from ..Infraestructura.MovimientoStockRepositorio import (
    MovimientoStockRepositorio,
)
from ..Infraestructura.ProductoRepositorio import ProductoRepositorio
from ..Infraestructura.SeccionBodegaRepositorio import (
    SeccionBodegaRepositorio,
)
from ..Infraestructura.StockRepositorio import StockRepositorio


class ControladorInventario:
    _CAMPOS_ITEMS = {
        TipoMovimiento.ENTRADA: frozenset(
            {"producto_id", "seccion_bodega_id", "cantidad"}
        ),
        TipoMovimiento.SALIDA: frozenset(
            {"producto_id", "seccion_bodega_id", "cantidad"}
        ),
        TipoMovimiento.CONCILIACION: frozenset(
            {"producto_id", "seccion_bodega_id", "cantidad_real"}
        ),
        TipoMovimiento.TRANSFERENCIA: frozenset(
            {
                "producto_id",
                "seccion_origen_id",
                "seccion_destino_id",
                "cantidad",
            }
        ),
    }

    def __init__(
        self,
        bodega_repositorio: BodegaRepositorio,
        seccion_repositorio: SeccionBodegaRepositorio,
        producto_repositorio: ProductoRepositorio,
        stock_repositorio: StockRepositorio,
        movimiento_repositorio: MovimientoStockRepositorio,
        detalle_repositorio: DetalleMovimientoRepositorio,
    ) -> None:
        self.bodega_repositorio = bodega_repositorio
        self.seccion_repositorio = seccion_repositorio
        self.producto_repositorio = producto_repositorio
        self.stock_repositorio = stock_repositorio
        self.movimiento_repositorio = movimiento_repositorio
        self.detalle_repositorio = detalle_repositorio

    def registrarEntrada(
        self,
        bodega_id: int,
        lista_items: list[Mapping[str, Any]],
    ) -> int:
        bodega_id = self._validarId(bodega_id, "bodega")
        items = self._validarItems(lista_items, TipoMovimiento.ENTRADA)
        return self._registrarMovimiento(
            TipoMovimiento.ENTRADA,
            items,
            (bodega_id,),
        )

    def registrarSalida(
        self,
        bodega_id: int,
        lista_items: list[Mapping[str, Any]],
    ) -> int:
        bodega_id = self._validarId(bodega_id, "bodega")
        items = self._validarItems(lista_items, TipoMovimiento.SALIDA)
        return self._registrarMovimiento(
            TipoMovimiento.SALIDA,
            items,
            (bodega_id,),
        )

    def registrarTransferencia(
        self,
        bodega_origen_id: int,
        bodega_destino_id: int,
        lista_items: list[Mapping[str, Any]],
    ) -> int:
        bodega_origen_id = self._validarId(bodega_origen_id, "bodega de origen")
        bodega_destino_id = self._validarId(
            bodega_destino_id,
            "bodega de destino",
        )
        if bodega_origen_id == bodega_destino_id:
            raise ValueError("Las bodegas de origen y destino deben ser distintas")
        items = self._validarItems(lista_items, TipoMovimiento.TRANSFERENCIA)
        return self._registrarMovimiento(
            TipoMovimiento.TRANSFERENCIA,
            items,
            (bodega_origen_id, bodega_destino_id),
        )

    def registrarConciliacion(
        self,
        bodega_id: int,
        lista_items: list[Mapping[str, Any]],
    ) -> int:
        bodega_id = self._validarId(bodega_id, "bodega")
        items = self._validarItems(lista_items, TipoMovimiento.CONCILIACION)
        return self._registrarMovimiento(
            TipoMovimiento.CONCILIACION,
            items,
            (bodega_id,),
        )

    def consultarStock(
        self,
        filtros: Mapping[str, Any] | None = None,
    ) -> list[dict[str, Any]]:
        if filtros is None:
            filtros = {}
        if not isinstance(filtros, Mapping):
            raise TypeError("Los filtros deben ser un Mapping")
        if any(not isinstance(campo, str) for campo in filtros):
            raise TypeError("Los nombres de filtro deben ser texto")

        campos_permitidos = {
            "producto_id",
            "bodega_id",
            "seccion_bodega_id",
            "incluir_inactivos",
        }
        campos_desconocidos = set(filtros) - campos_permitidos
        if campos_desconocidos:
            raise ValueError(
                "Filtros de stock no permitidos: "
                + ", ".join(sorted(campos_desconocidos))
            )

        incluir_inactivos = filtros.get("incluir_inactivos", False)
        if not isinstance(incluir_inactivos, bool):
            raise TypeError("incluir_inactivos debe ser booleano")
        filtros_ids = {
            campo: self._validarId(filtros[campo], campo)
            for campo in ("producto_id", "bodega_id", "seccion_bodega_id")
            if campo in filtros
        }
        return self.stock_repositorio.consultarStock(
            filtros_ids,
            incluir_inactivos,
        )

    def _registrarMovimiento(
        self,
        tipo: TipoMovimiento,
        items: list[dict[str, int]],
        bodega_ids: tuple[int, ...],
    ) -> int:
        return self.movimiento_repositorio.ejecutarTransaccion(
            lambda cursor: self._registrarEnTransaccion(
                cursor,
                tipo,
                items,
                bodega_ids,
            )
        )

    def _registrarEnTransaccion(
        self,
        cursor: Cursor,
        tipo: TipoMovimiento,
        items: list[dict[str, int]],
        bodega_ids: tuple[int, ...],
    ) -> int:
        for bodega_id in sorted(set(bodega_ids)):
            bodega = self.bodega_repositorio.leerEnTransaccion(
                bodega_id,
                cursor,
                bloquear=True,
            )
            if bodega is None or not bodega["activo"]:
                raise ValueError(f"La bodega {bodega_id} debe existir y estar activa")

        secciones_esperadas = self._mapearSeccionesEsperadas(
            tipo,
            items,
            bodega_ids,
        )
        for seccion_id, bodega_id in sorted(secciones_esperadas.items()):
            seccion = self.seccion_repositorio.leerEnTransaccion(
                seccion_id,
                cursor,
                bloquear=True,
            )
            if (
                seccion is None
                or not seccion["activo"]
                or seccion["bodega_id"] != bodega_id
            ):
                raise ValueError(
                    f"La sección {seccion_id} debe estar activa y pertenecer "
                    f"a la bodega {bodega_id}"
                )

        producto_ids = sorted({item["producto_id"] for item in items})
        for producto_id in producto_ids:
            producto = self.producto_repositorio.leerEnTransaccion(
                producto_id,
                cursor,
                bloquear=True,
            )
            if producto is None or not producto["activo"]:
                raise ValueError(
                    f"El producto {producto_id} debe existir y estar activo"
                )

        operaciones_stock = self._mapearOperacionesStock(tipo, items)
        filas_stock: dict[tuple[int, int], dict[str, Any] | None] = {}
        for producto_id, seccion_id in sorted(operaciones_stock):
            filas_stock[(producto_id, seccion_id)] = (
                self.stock_repositorio.buscarPorProductoYSeccionEnTransaccion(
                    producto_id,
                    seccion_id,
                    cursor,
                    bloquear=True,
                )
            )

        cantidades_nuevas: dict[tuple[int, int], int] = {}
        for clave, (operacion, cantidad) in operaciones_stock.items():
            fila = filas_stock[clave]
            producto_id, seccion_id = clave
            cantidad_actual = 0 if fila is None else self._validarCantidadStock(
                fila["cantidad"]
            )
            stock = Stock(
                0 if fila is None else fila["id"],
                producto_id,
                seccion_id,
                cantidad_actual,
            )
            if operacion == "aumentar":
                stock.aumentar(cantidad)
            elif operacion == "disminuir":
                if fila is None:
                    raise ValueError(
                        f"No existe stock para el producto {producto_id} "
                        f"en la sección {seccion_id}"
                    )
                stock.disminuir(cantidad)
            else:
                stock.conciliar(cantidad)
            cantidades_nuevas[clave] = stock.cantidad

        origen_id, destino_id = self._bodegasMovimiento(tipo, bodega_ids)
        movimiento = MovimientoStock(
            0,
            tipo,
            date.today(),
            origen_id,
            destino_id,
        )
        movimiento_id = self.movimiento_repositorio.crearEnTransaccion(
            movimiento,
            cursor,
        )
        movimiento = MovimientoStock(
            movimiento_id,
            tipo,
            movimiento.fecha,
            origen_id,
            destino_id,
        )

        ids_stock: dict[tuple[int, int], int] = {}
        for clave in sorted(operaciones_stock):
            producto_id, seccion_id = clave
            fila = filas_stock[clave]
            cantidad_nueva = cantidades_nuevas[clave]
            if fila is None:
                stock = Stock(0, producto_id, seccion_id, cantidad_nueva)
                stock_id = self.stock_repositorio.crearEnTransaccion(
                    stock,
                    cursor,
                )
            else:
                stock_id = fila["id"]
                self.stock_repositorio.actualizarEnTransaccion(
                    {"id": stock_id, "cantidad": cantidad_nueva},
                    cursor,
                )
            ids_stock[clave] = stock_id

        for clave, (_, cantidad_detalle) in operaciones_stock.items():
            detalle = Detalle_MovimientoStock(
                0,
                movimiento_id,
                ids_stock[clave],
                cantidad_detalle,
            )
            movimiento.agregarDetalle(detalle)
            self.detalle_repositorio.crearEnTransaccion(detalle, cursor)

        return movimiento_id

    @classmethod
    def _validarItems(
        cls,
        lista_items: list[Mapping[str, Any]],
        tipo: TipoMovimiento,
    ) -> list[dict[str, int]]:
        if not isinstance(lista_items, list):
            raise TypeError("lista_items debe ser una lista")
        if not lista_items:
            raise ValueError("El movimiento debe incluir al menos un detalle")

        campos_requeridos = cls._CAMPOS_ITEMS[tipo]
        items: list[dict[str, int]] = []
        claves_origen: set[tuple[int, int]] = set()
        claves_destino: set[tuple[int, int]] = set()

        for item in lista_items:
            if not isinstance(item, Mapping):
                raise TypeError("Cada item debe ser un Mapping")
            if any(not isinstance(campo, str) for campo in item):
                raise TypeError("Los nombres de campo de cada item deben ser texto")
            campos_item = set(item)
            if campos_item != campos_requeridos:
                faltantes = campos_requeridos - campos_item
                desconocidos = campos_item - campos_requeridos
                if faltantes:
                    raise ValueError(
                        "Faltan campos en el item: " + ", ".join(sorted(faltantes))
                    )
                raise ValueError(
                    "Campos no permitidos en el item: "
                    + ", ".join(sorted(desconocidos))
                )

            normalizado = {
                campo: cls._validarId(item[campo], campo)
                for campo in ("producto_id",)
            }
            if tipo is TipoMovimiento.TRANSFERENCIA:
                normalizado["seccion_origen_id"] = cls._validarId(
                    item["seccion_origen_id"],
                    "sección de origen",
                )
                normalizado["seccion_destino_id"] = cls._validarId(
                    item["seccion_destino_id"],
                    "sección de destino",
                )
                clave_origen = (
                    normalizado["producto_id"],
                    normalizado["seccion_origen_id"],
                )
                clave_destino = (
                    normalizado["producto_id"],
                    normalizado["seccion_destino_id"],
                )
                if (
                    clave_origen in claves_origen
                    or clave_destino in claves_destino
                ):
                    raise ValueError(
                        "No se puede repetir un producto en la misma sección "
                        "de origen o destino"
                    )
                claves_origen.add(clave_origen)
                claves_destino.add(clave_destino)
            else:
                normalizado["seccion_bodega_id"] = cls._validarId(
                    item["seccion_bodega_id"],
                    "sección",
                )
                clave = (
                    normalizado["producto_id"],
                    normalizado["seccion_bodega_id"],
                )
                if clave in claves_origen:
                    raise ValueError(
                        "No se puede repetir un producto en la misma sección"
                    )
                claves_origen.add(clave)

            campo_cantidad = (
                "cantidad_real"
                if tipo is TipoMovimiento.CONCILIACION
                else "cantidad"
            )
            normalizado[campo_cantidad] = cls._validarCantidad(
                item[campo_cantidad],
                permitir_cero=tipo is TipoMovimiento.CONCILIACION,
            )
            items.append(normalizado)
        return items

    @staticmethod
    def _mapearSeccionesEsperadas(
        tipo: TipoMovimiento,
        items: list[dict[str, int]],
        bodega_ids: tuple[int, ...],
    ) -> dict[int, int]:
        if tipo is TipoMovimiento.TRANSFERENCIA:
            origen_id, destino_id = bodega_ids
            return {
                **{
                    item["seccion_origen_id"]: origen_id
                    for item in items
                },
                **{
                    item["seccion_destino_id"]: destino_id
                    for item in items
                },
            }
        return {
            item["seccion_bodega_id"]: bodega_ids[0]
            for item in items
        }

    @staticmethod
    def _mapearOperacionesStock(
        tipo: TipoMovimiento,
        items: list[dict[str, int]],
    ) -> dict[tuple[int, int], tuple[str, int]]:
        operaciones: dict[tuple[int, int], tuple[str, int]] = {}
        for item in items:
            producto_id = item["producto_id"]
            if tipo is TipoMovimiento.TRANSFERENCIA:
                cantidad = item["cantidad"]
                operaciones[
                    (producto_id, item["seccion_origen_id"])
                ] = ("disminuir", cantidad)
                operaciones[
                    (producto_id, item["seccion_destino_id"])
                ] = ("aumentar", cantidad)
            elif tipo is TipoMovimiento.ENTRADA:
                operaciones[
                    (producto_id, item["seccion_bodega_id"])
                ] = ("aumentar", item["cantidad"])
            elif tipo is TipoMovimiento.SALIDA:
                operaciones[
                    (producto_id, item["seccion_bodega_id"])
                ] = ("disminuir", item["cantidad"])
            else:
                operaciones[
                    (producto_id, item["seccion_bodega_id"])
                ] = ("conciliar", item["cantidad_real"])
        return operaciones

    @staticmethod
    def _bodegasMovimiento(
        tipo: TipoMovimiento,
        bodega_ids: tuple[int, ...],
    ) -> tuple[int | None, int | None]:
        if tipo is TipoMovimiento.ENTRADA:
            return None, bodega_ids[0]
        if tipo is TipoMovimiento.SALIDA:
            return bodega_ids[0], None
        if tipo is TipoMovimiento.TRANSFERENCIA:
            return bodega_ids[0], bodega_ids[1]
        return None, None

    @staticmethod
    def _validarId(valor: Any, tipo: str) -> int:
        if isinstance(valor, bool) or not isinstance(valor, int):
            raise TypeError(f"El identificador de {tipo} debe ser un entero")
        if valor <= 0:
            raise ValueError(f"El identificador de {tipo} debe ser positivo")
        return valor

    @classmethod
    def _validarCantidad(cls, valor: Any, permitir_cero: bool = False) -> int:
        if isinstance(valor, bool) or not isinstance(valor, int):
            raise TypeError("La cantidad debe ser un entero")
        if valor < 0 or (valor == 0 and not permitir_cero):
            if permitir_cero:
                raise ValueError("La cantidad real no puede ser negativa")
            raise ValueError("La cantidad debe ser positiva")
        return valor

    @classmethod
    def _validarCantidadStock(cls, valor: Any) -> int:
        cantidad = cls._validarCantidad(valor, permitir_cero=True)
        return cantidad