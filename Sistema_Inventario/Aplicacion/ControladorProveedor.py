from collections.abc import Mapping
from typing import Any

from ..Dominio.Proveedor import Proveedor
from ..Infraestructura.ProveedorRepositorio import ProveedorRepositorio


class ControladorProveedor:
    def __init__(self, repositorio: ProveedorRepositorio) -> None:
        self.repositorio = repositorio

    def crearProveedor(
        self,
        nombre: str,
        correo: str,
        telefono: str | None = None,
        persona_contacto: str | None = None,
        direccion: str | None = None,
        ciudad: str | None = None,
        pais: str | None = None,
    ) -> int:
        proveedor = Proveedor(
            0,
            self._validarTexto(nombre, "nombre", 150),
            self._validarTexto(correo, "correo", 255),
            self._validarTextoOpcional(telefono, "teléfono", 32),
            self._validarTextoOpcional(
                persona_contacto,
                "persona de contacto",
                150,
            ),
            direccion=self._validarTextoOpcional(
                direccion,
                "dirección",
                255,
            ),
            ciudad=self._validarTextoOpcional(ciudad, "ciudad", 150),
            pais=self._validarTextoOpcional(pais, "país", 100),
        )
        return self.repositorio.crear(proveedor)

    def obtenerProveedor(
        self,
        proveedor_id: int,
        incluir_inactivos: bool = False,
    ) -> Proveedor | None:
        proveedor_id = self._validarId(proveedor_id)
        self._validarBandera(incluir_inactivos, "incluir_inactivos")
        fila = self.repositorio.leer(proveedor_id)
        if fila is None or (not incluir_inactivos and not fila["activo"]):
            return None
        return self._crearEntidad(fila)

    def listarProveedores(
        self,
        incluir_inactivos: bool = False,
    ) -> list[Proveedor]:
        self._validarBandera(incluir_inactivos, "incluir_inactivos")
        estado = None if incluir_inactivos else True
        filas = self.repositorio.listarPorEstado(estado)
        return [self._crearEntidad(fila) for fila in filas]

    def actualizarProveedor(
        self,
        proveedor_id: int,
        cambios: Mapping[str, Any],
    ) -> int:
        proveedor_id = self._validarId(proveedor_id)
        if not isinstance(cambios, Mapping):
            raise TypeError("Los cambios deben ser un Mapping")
        if not cambios:
            raise ValueError("Debe proporcionarse al menos un campo para actualizar")
        if any(not isinstance(campo, str) for campo in cambios):
            raise TypeError("Los nombres de campo deben ser texto")

        validadores = {
            "nombre": lambda valor: self._validarTexto(valor, "nombre", 150),
            "correo": lambda valor: self._validarTexto(valor, "correo", 255),
            "telefono": lambda valor: self._validarTextoOpcional(
                valor,
                "teléfono",
                32,
            ),
            "persona_contacto": lambda valor: self._validarTextoOpcional(
                valor,
                "persona de contacto",
                150,
            ),
            "direccion": lambda valor: self._validarTextoOpcional(
                valor,
                "dirección",
                255,
            ),
            "ciudad": lambda valor: self._validarTextoOpcional(
                valor,
                "ciudad",
                150,
            ),
            "pais": lambda valor: self._validarTextoOpcional(
                valor,
                "país",
                100,
            ),
        }
        campos_desconocidos = set(cambios) - validadores.keys()
        if campos_desconocidos:
            raise ValueError(
                "Campos no permitidos: "
                + ", ".join(sorted(campos_desconocidos))
            )

        datos: dict[str, Any] = {"id": proveedor_id}
        for campo, valor in cambios.items():
            datos[campo] = validadores[campo](valor)
        return self.repositorio.actualizar(datos)

    def desactivarProveedor(self, proveedor_id: int) -> bool:
        proveedor_id = self._validarId(proveedor_id)
        return (
            self.repositorio.actualizar({"id": proveedor_id, "activo": False})
            > 0
        )

    def reactivarProveedor(self, proveedor_id: int) -> bool:
        proveedor_id = self._validarId(proveedor_id)
        return (
            self.repositorio.actualizar({"id": proveedor_id, "activo": True})
            > 0
        )

    @staticmethod
    def _crearEntidad(fila: Mapping[str, Any]) -> Proveedor:
        return Proveedor(
            fila["id"],
            fila["nombre"],
            fila["correo"],
            fila["telefono"],
            fila["persona_contacto"],
            fila["activo"],
            fila["direccion"],
            fila.get("ciudad"),
            fila.get("pais"),
        )

    @staticmethod
    def _validarId(valor: Any) -> int:
        if isinstance(valor, bool) or not isinstance(valor, int):
            raise TypeError("El identificador del proveedor debe ser un entero")
        if valor <= 0:
            raise ValueError("El identificador del proveedor debe ser positivo")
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
