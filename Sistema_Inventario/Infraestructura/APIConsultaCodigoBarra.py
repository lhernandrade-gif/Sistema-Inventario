import os
import requests


class APIConsultaCodigoBarra:
    def __init__(self, base_url=None, timeout=None):
        self.base_url = base_url or os.getenv(
            "BARCODE_API_URL",
            "https://world.openfoodfacts.org/api/v2/product",
        )
        self.timeout = timeout or min(float(os.getenv("API_TIMEOUT", "5")), 5)

    def consultarCodigo(self, codigo_barra):
        try:
            respuesta = requests.get(
                f"{self.base_url}/{codigo_barra}.json",
                timeout=self.timeout,
                headers={"User-Agent": "Sistema-Inventario/1.0"},
            )
            respuesta.raise_for_status()
            datos = respuesta.json()
            producto = datos.get("product") or {}
            nombre = producto.get("product_name") or producto.get("generic_name")
            if not nombre:
                raise RuntimeError("La API no encontró datos para ese código")
            return {
                "nombre": nombre,
                "codigo_barra": codigo_barra,
                "precio": 0.0,
            }
        except requests.RequestException as exc:
            raise RuntimeError("No fue posible consultar la API externa de códigos de barras") from exc