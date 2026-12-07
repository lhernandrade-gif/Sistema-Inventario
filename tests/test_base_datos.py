import unittest
from unittest.mock import patch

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


if __name__ == "__main__":
    unittest.main()
