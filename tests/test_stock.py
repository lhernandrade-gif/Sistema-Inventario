import unittest

from Sistema_Inventario.Dominio.Stock import Stock


class StockTests(unittest.TestCase):
    def test_aumentar_y_disminuir_actualizan_cantidad(self) -> None:
        stock = Stock(1, 2, 3, 8)

        stock.aumentar(3)
        self.assertEqual(stock.cantidad, 11)

        stock.disminuir(4)
        self.assertEqual(stock.cantidad, 7)

    def test_disminuir_rechaza_cantidad_mayor_al_stock(self) -> None:
        stock = Stock(1, 2, 3, 5)

        with self.assertRaises(ValueError):
            stock.disminuir(6)

        self.assertEqual(stock.cantidad, 5)

    def test_aumentar_y_disminuir_rechazan_cantidades_invalidas(self) -> None:
        stock = Stock(1, 2, 3, 5)

        for cantidad in (0, -1):
            with self.subTest(cantidad=cantidad):
                with self.assertRaises(ValueError):
                    stock.aumentar(cantidad)
                with self.assertRaises(ValueError):
                    stock.disminuir(cantidad)

        with self.assertRaises(TypeError):
            stock.aumentar(True)
        self.assertEqual(stock.cantidad, 5)

    def test_conciliar_reemplaza_cantidad_y_acepta_cero(self) -> None:
        stock = Stock(1, 2, 3, 5)

        stock.conciliar(0)
        self.assertEqual(stock.cantidad, 0)

        stock.conciliar(7)
        self.assertEqual(stock.cantidad, 7)

    def test_conciliar_rechaza_cantidad_negativa(self) -> None:
        stock = Stock(1, 2, 3, 5)

        with self.assertRaises(ValueError):
            stock.conciliar(-1)

        self.assertEqual(stock.cantidad, 5)


if __name__ == "__main__":
    unittest.main()
