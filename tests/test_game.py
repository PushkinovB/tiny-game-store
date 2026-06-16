import random
import unittest

from game import CATALOG, GameState


class GameStateTests(unittest.TestCase):
    def test_buy_stock_spends_cash_and_adds_inventory(self) -> None:
        state = GameState(random.Random(7))
        product = CATALOG[0]
        starting_cash = state.cash
        starting_inventory = state.inventory[product.key]

        self.assertTrue(state.buy_stock(product.key))

        self.assertEqual(state.cash, starting_cash - product.cost)
        self.assertEqual(state.inventory[product.key], starting_inventory + 1)

    def test_buy_stock_fails_when_cash_is_too_low(self) -> None:
        state = GameState(random.Random(7), cash=0)

        self.assertFalse(state.buy_stock(CATALOG[0].key))
        self.assertEqual(state.cash, 0)

    def test_open_store_advances_day_and_records_events(self) -> None:
        state = GameState(random.Random(2))

        events = state.open_store()

        self.assertEqual(state.day, 2)
        self.assertGreaterEqual(len(events), 2)
        self.assertIn("Paid", events[-1])

    def test_cash_below_zero_ends_game(self) -> None:
        state = GameState(random.Random(3), cash=1, inventory={item.key: 0 for item in CATALOG})

        state.open_store()

        self.assertTrue(state.game_over)
        self.assertFalse(state.won)


if __name__ == "__main__":
    unittest.main()
