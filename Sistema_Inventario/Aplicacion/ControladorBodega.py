from collections.abc import Mapping
from typing import Any

from ..Dominio.Bodega import Bodega
from ..Dominio.SeccionBodega import SeccionBodega
from ..Infraestructura.BodegaRepositorio import BodegaRepositorio
from ..Infraestructura.SeccionBodegaRepositorio import SeccionBodegaRepositorio


class ControladorBodega:
    def __init__(
        self,
        bodega_repositorio: BodegaRepositorio,
        seccion_repositorio: SeccionBodegaRepositorio,
    ) -> None:
        self.bodega_repositorio = bodega_repositorio
        self.seccion_repositorio = seccion_repositorio

    def crearBodega(self, nombre: str, ubicacion: str) -> int:
        bodega = Bodega(
            0,
            self._validarTexto(nombre, "nombre", 150),
            self._validarTexto(ubicacion, "ubicación", 255),
        )
        return self.bodega_repositorio.crear(bodega)

    def obtenerBodega(
        self,
        bodega_id: int,
        incluir_inactivas: bool = False,
    ) -> Bodega | None:
        bodega_id = self._validarId(bodega_id, "bodega")
        self._validarBandera(incluir_inactivas, "incluir_inactivas")
        fila = self.bodega_repositorio.leer(bodega_id)
        if fila is None or (not incluir_inactivas and not fila["activo"]):
            return None
        return self._crearBodega(fila)

    def listarBodegas(self, incluir_inactivas: bool = False) -> list[Bodega]:
        self._validarBandera(incluir_inactivas, "incluir_inactivas")
        estado = None if incluir_inactivas else True
        filas = self.bodega_repositorio.listarPorEstado(estado)
        return [self._crearBodega(fila) for fila in filas]

    def actualizarBodega(
        self,
        bodega_id: int,
        cambios: Mapping[str, Any],
    ) -> int:
        bodega_id = self._validarId(bodega_id, "bodega")
        if not isinstance(cambios, Mapping):
            raise TypeError("Los cambios de bodega deben ser un Mapping")
        if not cambios:
            raise ValueError("Debe proporcionarse al menos un campo para actualizar")
        if any(not isinstance(campo, str) for campo in cambios):
            raise TypeError("Los nombres de campo deben ser texto")

        validadores = {
            "nombre": lambda valor: self._validarTexto(valor, "nombre", 150),
            "ubicacion": lambda valor: self._validarTexto(
                valor,
                "ubicación",
                255,
            ),
        }
        campos_desconocidos = set(cambios) - validadores.keys()
        if campos_desconocidos:
            raise ValueError(
                "Campos de bodega no permitidos: "
                + ", ".join(sorted(campos_desconocidos))
            )

        datos: dict[str, Any] = {"id": bodega_id}
        for campo, valor in cambios.items():
            datos[campo] = validadores[campo](valor)
        return self.bodega_repositorio.actualizar(datos)

    def desactivarBodega(self, bodega_id: int) -> bool:
        bodega_id = self._validarId(bodega_id, "bodega")
        return self.bodega_repositorio.desactivarConSecciones(bodega_id)

    def reactivarBodega(self, bodega_id: int) -> bool:
        bodega_id = self._validarId(bodega_id, "bodega")
        return (
            self.bodega_repositorio.actualizar(
                {"id": bodega_id, "activo": True}
            )
            > 0
        )

    def crearSeccion(self, bodega_id: int, nombre: str) -> int:
        bodega_id = self._validarId(bodega_id, "bodega")
        self._validarBodegaActiva(bodega_id)
        seccion = SeccionBodega(
            0,
            bodega_id,
            self._validarTexto(nombre, "nombre de sección", 150),
        )
        return self.seccion_repositorio.crear(seccion)

    def obtenerSeccion(
        self,
        seccion_id: int,
        incluir_inactivas: bool = False,
    ) -> SeccionBodega | None:
        seccion_id = self._validarId(seccion_id, "sección")
        self._validarBandera(incluir_inactivas, "incluir_inactivas")
        fila = self.seccion_repositorio.leer(seccion_id)
        if fila is None:
            return None
        if not incluir_inactivas:
            if not fila["activo"]:
                return None
            bodega = self.bodega_repositorio.leer(fila["bodega_id"])
            if bodega is None or not bodega["activo"]:
                return None
        return self._crearSeccion(fila)

    def listarSeccionesPorBodega(
        self,
        bodega_id: int,
        incluir_inactivas: bool = False,
    ) -> list[SeccionBodega]:
        bodega_id = self._validarId(bodega_id, "bodega")
        self._validarBandera(incluir_inactivas, "incluir_inactivas")
        filas = self.seccion_repositorio.listarPorBodega(
            bodega_id,
            incluir_inactivas,
        )
        return [self._crearSeccion(fila) for fila in filas]

    def actualizarSeccion(
        self,
        seccion_id: int,
        cambios: Mapping[str, Any],
    ) -> int:
        seccion_id = self._validarId(seccion_id, "sección")
        if not isinstance(cambios, Mapping):
            raise TypeError("Los cambios de sección deben ser un Mapping")
        if not cambios:
            raise ValueError("Debe proporcionarse al menos un campo para actualizar")
        if any(not isinstance(campo, str) for campo in cambios):
            raise TypeError("Los nombres de campo deben ser texto")
        if set(cambios) != {"nombre"}:
            raise ValueError("Solo se permite actualizar el nombre de la sección")
        nombre = self._validarTexto(
            cambios["nombre"],
            "nombre de sección",
            150,
        )
        return self.seccion_repositorio.actualizar(
            {"id": seccion_id, "nombre": nombre}
        )

    def desactivarSeccion(self, seccion_id: int) -> bool:
        seccion_id = self._validarId(seccion_id, "sección")
        return self.seccion_repositorio.desactivarSiSinStockActivo(seccion_id)

    def reactivarSeccion(self, seccion_id: int) -> bool:
        seccion_id = self._validarId(seccion_id, "sección")
        return self.seccion_repositorio.reactivarSiBodegaActiva(seccion_id)

    def _validarBodegaActiva(self, bodega_id: int) -> None:
        bodega = self.bodega_repositorio.leer(bodega_id)
        if bodega is None or not bodega["activo"]:
            raise ValueError("La sección debe pertenecer a una bodega activa")

    @staticmethod
    def _crearBodega(fila: Mapping[str, Any]) -> Bodega:
        return Bodega(
            fila["id"],
            fila["nombre"],
            fila["ubicacion"],
            fila["activo"],
        )

    @staticmethod
    def _crearSeccion(fila: Mapping[str, Any]) -> SeccionBodega:
        return SeccionBodega(
            fila["id"],
            fila["bodega_id"],
            fila["nombre"],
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
