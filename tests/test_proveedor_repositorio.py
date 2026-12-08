import unittest
from unittest.mock import Mock

from Sistema_Inventario.Dominio.Proveedor import Proveedor
from Sistema_Inventario.Infraestructura.ProveedorRepositorio import (
    ProveedorRepositorio,
)


class ProveedorRepositorioTests(unittest.TestCase):
    def test_crear_persiste_ubicacion_opcional(self) -> None:
        db = Mock()
        db.ejecutarConsulta.return_value = {"lastrowid": 3, "rowcount": 1}
        repositorio = ProveedorRepositorio(db)

        resultado = repositorio.crear(
            Proveedor(
                0,
                "Proveedor Uno",
                "correo@ejemplo.test",
                direccion="Av. Siempre Viva 123",
                ciudad="Santiago",
                pais="Chile",
            )
        )

        self.assertEqual(resultado, 3)
        db.ejecutarConsulta.assert_called_once_with(
            "INSERT INTO `proveedor` "
            "(`nombre`, `correo`, `telefono`, `persona_contacto`, "
            "`direccion`, `ciudad`, `pais`, `activo`) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
            (
                "Proveedor Uno",
                "correo@ejemplo.test",
                None,
                None,
                "Av. Siempre Viva 123",
                "Santiago",
                "Chile",
                True,
            ),
        )

    def test_listar_por_estado_consulta_solo_activos(self) -> None:
        db = Mock()
        db.ejecutarConsulta.return_value = []
        repositorio = ProveedorRepositorio(db)

        resultado = repositorio.listarPorEstado(True)

        self.assertEqual(resultado, [])
        db.ejecutarConsulta.assert_called_once_with(
            "SELECT * FROM `proveedor` WHERE `activo` = %s",
            (True,),
        )

    def test_listar_por_estado_sin_filtro_incluye_inactivos(self) -> None:
        db = Mock()
        db.ejecutarConsulta.return_value = []
        repositorio = ProveedorRepositorio(db)

        resultado = repositorio.listarPorEstado(None)

        self.assertEqual(resultado, [])
        db.ejecutarConsulta.assert_called_once_with(
            "SELECT * FROM `proveedor`",
            (),
        )

    def test_listar_por_estado_rechaza_valores_no_booleanos(self) -> None:
        repositorio = ProveedorRepositorio(Mock())

        with self.assertRaises(TypeError):
            repositorio.listarPorEstado(1)


if __name__ == "__main__":
    unittest.main()
