import os
import requests


class APIConversorMoneda:
    def __init__(self, base_url=None, timeout=None):
        self.base_url = base_url or os.getenv(
            "CURRENCY_API_URL",
            "https://api.frankfurter.app",
        )
        self.timeout = timeout or min(float(os.getenv("API_TIMEOUT", "5")), 5)

    def convertirMoneda(self, monto, origen, destino):
        monto = float(monto)
        origen = origen.upper()
        destino = destino.upper()
        if origen == destino:
            return monto
        try:
            respuesta = requests.get(
                f"{self.base_url}/latest",
                params={"from": origen, "to": destino},
                timeout=self.timeout,
            )
            respuesta.raise_for_status()
            tasas = respuesta.json().get("rates") or {}
            tasa = tasas.get(destino)
            if tasa is None:
                raise RuntimeError("La API no ofrece la tasa solicitada")
            return round(monto * float(tasa), 2)
        except requests.RequestException as exc:
            raise RuntimeError("No fue posible consultar la API externa de monedas") from exc