import unittest
from decimal import Decimal
from typing import cast

from Sistema_Inventario.Infraestructura.APIConversorMoneda import (
    APIConversorMoneda,
)


class APIConversorMonedaTests(unittest.TestCase):
    def test_normalizar_moneda_admitida(self) -> None:
        self.assertEqual(APIConversorMoneda.normalizarMoneda(" clp "), "CLP")

    def test_convertir_a_la_misma_moneda_no_consulta_tasa(self) -> None:
        resultado = APIConversorMoneda().convertirMoneda(
            Decimal("12.50"),
            " usd ",
            "USD",
        )

        self.assertEqual(resultado, Decimal("12.50"))

    def test_normalizar_moneda_rechaza_codigo_no_admitido(self) -> None:
        with self.assertRaises(ValueError):
            APIConversorMoneda.normalizarMoneda("XXX")

    def test_normalizar_moneda_rechaza_tipo_invalido(self) -> None:
        with self.assertRaises(TypeError):
            APIConversorMoneda.normalizarMoneda(cast(str, None))


if __name__ == "__main__":
    unittest.main()
