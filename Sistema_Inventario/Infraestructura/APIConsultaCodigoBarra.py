import json
import socket
import time
from http.client import HTTPException
from threading import Lock
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


class ErrorConsultaCodigoBarra(Exception):
    """Error controlado al consultar UPCitemDB."""


class APIConsultaCodigoBarra:
    _URL_BASE = "https://api.upcitemdb.com/prod/trial/lookup"
    _TIMEOUT_SEGUNDOS = 5
    _INTERVALO_MINIMO_SEGUNDOS = 10
    _lock_solicitud = Lock()
    _ultima_solicitud: float | None = None

    def consultarCodigo(
        self,
        codigo_barra: str,
    ) -> dict[str, str | None] | None:
        if not isinstance(codigo_barra, str):
            raise TypeError("El código de barras debe ser texto")

        codigo = codigo_barra.strip()
        if not codigo:
            raise ValueError("El código de barras no puede estar vacío")

        self._validarLimiteSolicitudes()
        url = f"{self._URL_BASE}?{urlencode({'upc': codigo})}"
        request = Request(url, headers={"Accept": "application/json"})

        try:
            with urlopen(request, timeout=self._TIMEOUT_SEGUNDOS) as response:
                payload = json.loads(response.read())
        except HTTPError as exc:
            if exc.code == 429:
                mensaje = "UPCitemDB aplicó el límite de solicitudes (HTTP 429)"
            else:
                mensaje = f"UPCitemDB respondió con el estado HTTP {exc.code}"
            raise ErrorConsultaCodigoBarra(mensaje) from exc
        except (socket.timeout, TimeoutError) as exc:
            raise ErrorConsultaCodigoBarra(
                "La consulta del código de barras excedió el timeout de 5 segundos"
            ) from exc
        except URLError as exc:
            raise ErrorConsultaCodigoBarra(
                "No fue posible conectar con UPCitemDB"
            ) from exc
        except (
            HTTPException,
            OSError,
            UnicodeDecodeError,
            json.JSONDecodeError,
        ) as exc:
            raise ErrorConsultaCodigoBarra(
                "No fue posible leer una respuesta válida de UPCitemDB"
            ) from exc

        return self._mapearProducto(payload, codigo)

    @classmethod
    def _validarLimiteSolicitudes(cls) -> None:
        with cls._lock_solicitud:
            ahora = time.monotonic()
            if cls._ultima_solicitud is not None:
                transcurrido = ahora - cls._ultima_solicitud
                restante = cls._INTERVALO_MINIMO_SEGUNDOS - transcurrido
                if restante > 0:
                    raise ErrorConsultaCodigoBarra(
                        "Debe esperar "
                        f"{restante:.1f} segundos antes de consultar UPCitemDB"
                    )

            cls._ultima_solicitud = ahora

    @classmethod
    def _mapearProducto(
        cls,
        payload: Any,
        codigo_consultado: str,
    ) -> dict[str, str | None] | None:
        if not isinstance(payload, dict):
            raise ErrorConsultaCodigoBarra(
                "UPCitemDB devolvió una respuesta con formato inválido"
            )

        items = payload.get("items")
        if not isinstance(items, list):
            raise ErrorConsultaCodigoBarra(
                "UPCitemDB no devolvió una lista de productos válida"
            )
        if not items:
            return None
        if len(items) != 1 or not isinstance(items[0], dict):
            raise ErrorConsultaCodigoBarra(
                "UPCitemDB devolvió un resultado ambiguo"
            )

        item = items[0]
        nombre = cls._textoRequerido(item, "title")
        if codigo_consultado.isdigit() and len(codigo_consultado) == 12:
            codigo_normalizado = f"0{codigo_consultado}"
        elif codigo_consultado.isdigit() and len(codigo_consultado) in (13, 14):
            codigo_normalizado = codigo_consultado
        else:
            codigo_normalizado = cls._textoRequerido(item, "ean")
            if not codigo_normalizado.isdigit() or len(codigo_normalizado) != 13:
                raise ErrorConsultaCodigoBarra(
                    "UPCitemDB no devolvió un EAN-13 válido"
                )

        return {
            "nombre": nombre,
            "codigo_barra": codigo_normalizado,
            "marca": cls._textoOpcional(item, "brand"),
            "modelo": cls._textoOpcional(item, "model"),
            "descripcion": cls._textoOpcional(item, "description"),
        }

    @staticmethod
    def _textoRequerido(item: dict[str, Any], campo: str) -> str:
        valor = item.get(campo)
        if not isinstance(valor, str) or not valor.strip():
            raise ErrorConsultaCodigoBarra(
                f"UPCitemDB no devolvió el campo requerido `{campo}`"
            )
        return valor.strip()

    @staticmethod
    def _textoOpcional(item: dict[str, Any], campo: str) -> str | None:
        valor = item.get(campo)
        if valor is None:
            return None
        if not isinstance(valor, str):
            raise ErrorConsultaCodigoBarra(
                f"UPCitemDB devolvió un valor inválido para `{campo}`"
            )
        return valor.strip() or None
