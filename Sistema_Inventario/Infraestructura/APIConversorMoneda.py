import json
import socket
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class ErrorConversionMoneda(Exception):
    """Error controlado al consultar una tasa o convertir un monto."""


class APIConversorMoneda:
    _URL_BASE = "https://api.frankfurter.dev/v2/rate"
    _TIMEOUT_SEGUNDOS = 5
    _MONEDAS_ORIGEN = frozenset({"USD", "EUR", "CNY", "GBP", "BRL", "ARS"})
    _MONEDAS_ADMITIDAS = _MONEDAS_ORIGEN | {"CLP"}

    def convertirMoneda(
        self,
        monto: Decimal,
        origen: str,
        destino: str,
    ) -> Decimal:
        if not isinstance(monto, Decimal):
            raise TypeError("El monto debe ser de tipo Decimal")
        if not monto.is_finite():
            raise ValueError("El monto debe ser un Decimal finito")
        codigo_origen = self.normalizarMoneda(origen, "moneda de origen")
        codigo_destino = self.normalizarMoneda(destino, "moneda de destino")

        if codigo_origen == codigo_destino:
            return monto
        if codigo_origen not in self._MONEDAS_ORIGEN or codigo_destino != "CLP":
            raise ValueError(
                "Solo se admiten conversiones desde USD, EUR, CNY, GBP, BRL "
                "o ARS hacia CLP"
            )

        tasa = self._consultarTasa(codigo_origen, codigo_destino)
        try:
            return (monto * tasa).quantize(
                Decimal("1"),
                rounding=ROUND_HALF_UP,
            )
        except InvalidOperation as exc:
            raise ValueError("El monto convertido excede la precisión disponible") from exc

    @classmethod
    def normalizarMoneda(cls, codigo: str, campo: str = "moneda") -> str:
        if not isinstance(codigo, str):
            raise TypeError("Los códigos de moneda deben ser texto")
        codigo_normalizado = codigo.strip().upper()
        if codigo_normalizado not in cls._MONEDAS_ADMITIDAS:
            raise ValueError(
                f"{campo.capitalize()} no admitida: {codigo_normalizado}"
            )
        return codigo_normalizado

    def _consultarTasa(self, origen: str, destino: str) -> Decimal:
        url = f"{self._URL_BASE}/{origen.lower()}/{destino.lower()}"
        request = Request(url, headers={"Accept": "application/json"})

        try:
            with urlopen(request, timeout=self._TIMEOUT_SEGUNDOS) as response:
                payload = json.loads(response.read(), parse_float=Decimal)
        except HTTPError as exc:
            raise ErrorConversionMoneda(
                f"Frankfurter respondió con el estado HTTP {exc.code}"
            ) from exc
        except (socket.timeout, TimeoutError) as exc:
            raise ErrorConversionMoneda(
                "La consulta de tasa excedió el timeout de 5 segundos"
            ) from exc
        except URLError as exc:
            raise ErrorConversionMoneda(
                "No fue posible conectar con Frankfurter"
            ) from exc
        except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise ErrorConversionMoneda(
                "No fue posible leer una respuesta válida de Frankfurter"
            ) from exc

        if not isinstance(payload, dict):
            raise ErrorConversionMoneda("Frankfurter devolvió una respuesta inválida")

        tasa_recibida: Any = payload.get("rate")
        if payload.get("base") != origen or payload.get("quote") != destino:
            raise ErrorConversionMoneda(
                "La respuesta de Frankfurter no corresponde al par solicitado"
            )
        if isinstance(tasa_recibida, bool) or not isinstance(
            tasa_recibida,
            (int, Decimal),
        ):
            raise ErrorConversionMoneda("Frankfurter no devolvió una tasa numérica")

        try:
            tasa = Decimal(tasa_recibida)
        except (InvalidOperation, TypeError, ValueError) as exc:
            raise ErrorConversionMoneda("La tasa recibida no es válida") from exc
        if not tasa.is_finite() or tasa <= 0:
            raise ErrorConversionMoneda("Frankfurter devolvió una tasa no válida")

        return tasa