import csv
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from market_data import UNIVERSE, load_stocks
from portfolio import suggest


class LocalDataTests(unittest.TestCase):
    def write_prices(self, dates, final_price="110"):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        path = Path(directory.name) / "prices.csv"
        with path.open("w", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(["Date", *UNIVERSE])
            for day, price in zip(dates, ("100", "104", final_price)):
                writer.writerow([day, *([price] * len(UNIVERSE))])
        return path

    def test_csv_to_portfolio(self):
        path = self.write_prices(("2025-01-02", "2025-01-03", "2025-01-06"))
        stocks = load_stocks(path)
        self.assertEqual(len(stocks), 8)
        self.assertEqual(len({stock.sector for stock in stocks}), 4)
        self.assertEqual(suggest(stocks, 1000).final_value, 1100)

    def test_rejects_duplicate_dates(self):
        path = self.write_prices(("2025-01-02", "2025-01-03", "2025-01-03"))
        with self.assertRaisesRegex(ValueError, "unique and ascending"):
            load_stocks(path)

    def test_rejects_missing_or_invalid_prices(self):
        for price in ("", "NaN", "0", "-5"):
            with self.subTest(price=price):
                path = self.write_prices(("2025-01-02", "2025-01-03", "2025-01-06"), price)
                with self.assertRaisesRegex(ValueError, "Invalid adjusted close"):
                    load_stocks(path)
