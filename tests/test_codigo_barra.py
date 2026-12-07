import json
import unittest
from unittest.mock import patch
from urllib.parse import parse_qs, urlparse

from Sistema_Inventario.Dominio.CodigoBarra import (
    normalizarCodigoBarra,
    obtenerCodigosEquivalentes,
)
from Sistema_Inventario.Infraestructura.APIConsultaCodigoBarra import (
    APIConsultaCodigoBarra,
)
from Sistema_Inventario.Infraestructura.BaseRepositorio import ErrorPersistencia
from Sistema_Inventario.Infraestructura.ProductoRepositorio import (
    ProductoRepositorio,
)


class RespuestaHTTP:
    def __init__(self, contenido: dict[str, object]) -> None:
        self.contenido = contenido

    def __enter__(self) -> "RespuestaHTTP":
        return self

    def __exit__(self, *args: object) -> bool:
        return False

    def read(self) -> bytes:
        return json.dumps(self.contenido).encode()


class CodigoBarraTests(unittest.TestCase):
    def test_normaliza_upc_y_preserva_ean_y_gtin(self) -> None:
        self.assertEqual(normalizarCodigoBarra(" 012345678905 "), "0012345678905")
        self.assertEqual(normalizarCodigoBarra("5901234123457"), "5901234123457")
        self.assertEqual(normalizarCodigoBarra("00012345678905"), "00012345678905")
        self.assertEqual(
            obtenerCodigosEquivalentes("012345678905"),
            ("0012345678905", "012345678905"),
        )

    def test_api_envia_codigo_canonico(self) -> None:
        anterior = APIConsultaCodigoBarra._ultima_solicitud
        APIConsultaCodigoBarra._ultima_solicitud = None
        try:
            respuesta = RespuestaHTTP({"items": [{"title": "Teclado"}]})
            with patch(
                "Sistema_Inventario.Infraestructura.APIConsultaCodigoBarra.urlopen",
                return_value=respuesta,
            ) as urlopen_falso:
                resultado = APIConsultaCodigoBarra().consultarCodigo(
                    "012345678905"
                )

            request = urlopen_falso.call_args.args[0]
            self.assertEqual(
                parse_qs(urlparse(request.full_url).query)["upc"],
                ["0012345678905"],
            )
            self.assertEqual(resultado["codigo_barra"], "0012345678905")
        finally:
            APIConsultaCodigoBarra._ultima_solicitud = anterior

    def test_repositorio_normaliza_escrituras_y_busca_alias_legacy(self) -> None:
        repositorio = ProductoRepositorio(None)
        datos = repositorio._obtenerDatos({"codigo_barra": "012345678905"})
        self.assertEqual(datos["codigo_barra"], "0012345678905")

        with patch.object(
            repositorio,
            "_ejecutarConsultaTraducida",
            return_value=[{"id": 1}],
        ) as consulta:
            self.assertEqual(
                repositorio.buscarPorCodigoBarra("012345678905"),
                {"id": 1},
            )
        self.assertEqual(
            consulta.call_args.args[1],
            ("0012345678905", "012345678905"),
        )

    def test_repositorio_reporta_colision_entre_aliases(self) -> None:
        repositorio = ProductoRepositorio(None)
        with patch.object(
            repositorio,
            "_ejecutarConsultaTraducida",
            return_value=[{"id": 1}, {"id": 2}],
        ):
            with self.assertRaises(ErrorPersistencia):
                repositorio.buscarPorCodigoBarra("012345678905")


if __name__ == "__main__":
    unittest.main()
