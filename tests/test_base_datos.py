import unittest
from unittest.mock import MagicMock, Mock, patch

import pymysql

from Sistema_Inventario.Infraestructura.BaseDatos import BaseDatos, RollbackError


class CursorPerdido:
    def __init__(self) -> None:
        self.ejecuciones = 0

    def __enter__(self) -> "CursorPerdido":
        return self

    def __exit__(self, *args: object) -> bool:
        return False

    def execute(self, sql: str, params: object) -> None:
        self.ejecuciones += 1
        raise pymysql.err.OperationalError(2013, "Lost connection")


class ConexionPerdida:
    def __init__(
        self,
        cursor: CursorPerdido,
        falla_rollback: bool = True,
    ) -> None:
        self.cursor_falso = cursor
        self.falla_rollback = falla_rollback

    def cursor(self) -> CursorPerdido:
        return self.cursor_falso

    def rollback(self) -> None:
        if self.falla_rollback:
            raise pymysql.err.OperationalError(2013, "Lost connection")


class CursorCorrecto:
    def __enter__(self) -> "CursorCorrecto":
        return self

    def __exit__(self, *args: object) -> bool:
        return False

    def execute(self, sql: str, params: object) -> None:
        return None

    def fetchall(self) -> list[dict[str, object]]:
        return []


class ConexionCorrecta:
    def cursor(self) -> CursorCorrecto:
        return CursorCorrecto()

    def commit(self) -> None:
        return None

    def rollback(self) -> None:
        return None


class ReconexionTests(unittest.TestCase):
    def test_invalida_conexion_perdida_y_reconecta_en_siguiente_operacion(self) -> None:
        cursor = CursorPerdido()
        conexion_perdida = ConexionPerdida(cursor)
        base_datos = BaseDatos(
            host="localhost",
            port=3306,
            user="test",
            password="test",
            database="test",
        )
        base_datos.conexion = conexion_perdida

        with self.assertRaises(RollbackError):
            base_datos.ejecutarConsulta("INSERT INTO `t` (`id`) VALUES (%s)", (1,))

        self.assertIsNone(base_datos.conexion)
        self.assertEqual(cursor.ejecuciones, 1)

        conexion_nueva = ConexionCorrecta()
        with patch(
            "Sistema_Inventario.Infraestructura.BaseDatos.pymysql.connect",
            return_value=conexion_nueva,
        ) as conectar_falso:
            self.assertEqual(base_datos.ejecutarConsulta("SELECT 1"), [])
            self.assertIs(base_datos.conexion, conexion_nueva)
        conectar_falso.assert_called_once()

    def test_invalida_conexion_aunque_rollback_no_falle(self) -> None:
        cursor = CursorPerdido()
        conexion = ConexionPerdida(cursor, falla_rollback=False)
        base_datos = BaseDatos(
            host="localhost",
            port=3306,
            user="test",
            password="test",
            database="test",
        )
        base_datos.conexion = conexion

        with self.assertRaises(pymysql.err.OperationalError):
            base_datos.ejecutarConsulta("SELECT 1")

        self.assertIsNone(base_datos.conexion)
        self.assertEqual(cursor.ejecuciones, 1)


class BusquedaTablaTests(unittest.TestCase):
    def setUp(self) -> None:
        self.base_datos = BaseDatos(
            host="localhost",
            port=3306,
            user="test",
            password="test",
            database="test",
        )

    def test_rechaza_tabla_fuera_de_la_lista_permitida(self) -> None:
        with self.assertRaisesRegex(ValueError, "no está disponible"):
            self.base_datos.listarAtributosTabla("usuario")

    def test_lista_atributos_reales_de_una_tabla(self) -> None:
        self.base_datos.ejecutarConsulta = MagicMock(
            return_value=[
                {"Field": "id"},
                {"Field": "nombre"},
                {"Field": "activo"},
            ]
        )

        atributos = self.base_datos.listarAtributosTabla("bodega")

        self.assertEqual(atributos, ("id", "nombre", "activo"))

    def test_busqueda_usa_parametros_y_valida_el_atributo(self) -> None:
        self.base_datos.ejecutarConsulta = MagicMock(
            side_effect=[
                [{"Field": "id"}, {"Field": "nombre"}],
                [{"id": 3, "nombre": "Central"}],
            ]
        )

        filas = self.base_datos.buscarEnTabla(
            "bodega",
            "nombre",
            "central",
        )

        self.assertEqual(filas, [{"id": 3, "nombre": "Central"}])
        self.base_datos.ejecutarConsulta.assert_any_call(
            "DESCRIBE `bodega`"
        )
        self.base_datos.ejecutarConsulta.assert_called_with(
            "SELECT * FROM `bodega` "
            "WHERE CAST(`nombre` AS CHAR) LIKE %s "
            "LIMIT %s",
            ("%central%", 500),
        )

    def test_busqueda_rechaza_atributo_ajeno_a_la_tabla(self) -> None:
        self.base_datos.ejecutarConsulta = MagicMock(
            return_value=[{"Field": "id"}, {"Field": "nombre"}]
        )

        with self.assertRaisesRegex(ValueError, "no pertenece"):
            self.base_datos.buscarEnTabla("bodega", "ubicacion", "norte")


class TransaccionTests(unittest.TestCase):
    def setUp(self) -> None:
        self.cursor = MagicMock()
        self.cursor.__enter__.return_value = self.cursor
        self.cursor.__exit__.return_value = False
        self.conexion = Mock()
        self.conexion.cursor.return_value = self.cursor
        self.base_datos = BaseDatos(
            host="localhost",
            port=3306,
            user="test",
            password="test",
            database="test",
        )
        self.base_datos.conexion = self.conexion

    def test_cierra_la_transaccion_despues_de_consultar(self) -> None:
        self.cursor.fetchall.return_value = [{"id": 1}]

        resultado = self.base_datos.ejecutarConsulta("SELECT * FROM `t`")

        self.assertEqual(resultado, [{"id": 1}])
        self.conexion.commit.assert_called_once_with()
        self.conexion.rollback.assert_not_called()

    def test_confirma_solo_despues_de_completar_la_operacion(self) -> None:
        def completar(cursor: Mock) -> str:
            cursor.execute("UPDATE t SET valor = 1")
            return "hecho"

        resultado = self.base_datos.ejecutarTransaccion(completar)

        self.assertEqual(resultado, "hecho")
        self.cursor.execute.assert_called_once_with(
            "UPDATE t SET valor = 1"
        )
        self.conexion.commit.assert_called_once_with()
        self.conexion.rollback.assert_not_called()

    def test_revierte_si_falla_una_operacion(self) -> None:
        def fallar(cursor: Mock) -> None:
            cursor.execute("UPDATE t SET valor = 1")
            raise ValueError("fallo simulado")

        with self.assertRaisesRegex(ValueError, "fallo simulado"):
            self.base_datos.ejecutarTransaccion(fallar)

        self.conexion.rollback.assert_called_once_with()
        self.conexion.commit.assert_not_called()


if __name__ == "__main__":
    unittest.main()
