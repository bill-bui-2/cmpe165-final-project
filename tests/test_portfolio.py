import unittest
from decimal import Decimal as D

from portfolio import PROFILES, Stock, suggest


def stock(ticker, sector, middle, final):
    return Stock(ticker, f"Company {ticker}", sector, tuple(map(D, (100, middle, final))))


FIXTURE = (
    stock("AAA", "Technology", 110, 121),
    stock("BBB", "Technology", 150, 130),
    stock("CCC", "Health Care", 100, 110),
    stock("DDD", "Financial Services", 100, 105),
    stock("EEE", "Energy", 100, 100),
)


class PortfolioTests(unittest.TestCase):
    def test_balanced_example(self):
        result = suggest(FIXTURE, 1000, "Balanced")
        self.assertEqual([h.stock.ticker for h in result.holdings], ["AAA", "BBB", "CCC", "DDD"])
        self.assertEqual([h.allocation for h in result.holdings], [300, 270, 230, 200])
        self.assertEqual(result.historical_return, D("0.177"))
        self.assertEqual(result.final_value, D("1177.00"))
        self.assertEqual(result.equal_return, D("0.165"))
        self.assertEqual(result.equal_final_value, D("1165.00"))
        self.assertEqual(result.decline_loss, 100)
        self.assertEqual(result.decline_remaining, 900)


class RuleTests(unittest.TestCase):
    def test_invalid_amounts(self):
        for value in ("", " ", "ten", "0", "-5", "1.001", None, True,
                      "NaN", "Infinity", "1e100"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                suggest(FIXTURE, value)

    def test_profile_order_and_determinism(self):
        expected = {
            "Conservative": ["AAA", "EEE", "DDD", "CCC"],
            "Balanced": ["AAA", "BBB", "CCC", "DDD"],
            "Growth": ["BBB", "AAA", "CCC", "DDD"],
        }
        for profile, tickers in expected.items():
            with self.subTest(profile=profile):
                result = suggest(FIXTURE, "1000", profile)
                self.assertEqual([h.stock.ticker for h in result.holdings], tickers)
                self.assertEqual(result, suggest(reversed(FIXTURE), 1000, profile))
                self.assertEqual([h.weight * 100 for h in result.holdings],
                                 list(PROFILES[profile].weights))
                self.assertTrue(all(h.reason for h in result.holdings))

    def test_diversification_can_override_a_higher_rank(self):
        universe = FIXTURE + (stock("FFF", "Technology", 120, 140),)
        result = suggest(universe, 1000, "Growth")
        self.assertEqual([h.stock.ticker for h in result.holdings],
                         ["FFF", "BBB", "CCC", "DDD"])
        self.assertEqual(len({h.stock.sector for h in result.holdings}), 3)

    def test_allocation_totals_and_cent_rounding(self):
        for profile in PROFILES:
            for amount in map(D, ("0.01", "0.03", "1000.01", "1000.05")):
                with self.subTest(profile=profile, amount=amount):
                    result = suggest(FIXTURE, amount, profile)
                    self.assertEqual(sum(h.weight for h in result.holdings), 1)
                    self.assertEqual(sum(h.allocation for h in result.holdings), amount)
                    self.assertEqual(len({h.stock.ticker for h in result.holdings}), 4)
                    self.assertGreaterEqual(len({h.stock.sector for h in result.holdings}), 3)
                    for holding in result.holdings:
                        self.assertGreaterEqual(holding.allocation, 0)
                        self.assertLess(abs(holding.allocation - amount * holding.weight),
                                        D("0.01"))
                    self.assertEqual(result.decline_loss + result.decline_remaining, amount)

    def test_invalid_universe_and_profile(self):
        with self.assertRaisesRegex(ValueError, "three sectors"):
            suggest((FIXTURE[0], FIXTURE[1], FIXTURE[2],
                     stock("FFF", "Technology", 101, 102)), 1000)
        with self.assertRaisesRegex(ValueError, "unique"):
            suggest(FIXTURE + (FIXTURE[0],), 1000)
        with self.assertRaisesRegex(ValueError, "positive, finite"):
            suggest(FIXTURE + (stock("FFF", "Energy", 0, 100),), 1000)
        with self.assertRaisesRegex(ValueError, "Choose"):
            suggest(FIXTURE, 1000, "Other")

    def test_negative_historical_return(self):
        universe = tuple(stock(s.ticker, s.sector, 95, 90) for s in FIXTURE)
        result = suggest(universe, 200)
        self.assertEqual(result.historical_return, D("-0.10"))
        self.assertEqual(result.final_value, D("180.00"))
        self.assertEqual(result.equal_return, D("-0.10"))
        self.assertEqual(result.equal_final_value, D("180.00"))
        self.assertEqual(result.decline_loss, D("20.00"))
        self.assertEqual(result.decline_remaining, D("180.00"))


if __name__ == "__main__":
    unittest.main()


