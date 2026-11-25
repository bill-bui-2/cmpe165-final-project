"""Load the local adjusted-close snapshot used by the app."""
import csv
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path

from portfolio import Stock

PRICE_FILE = Path(__file__).resolve().parent / "data" / "adjusted_close_2025.csv"
UNIVERSE = {
    "AAPL": ("Apple", "Technology"),
    "MSFT": ("Microsoft", "Technology"),
    "JNJ": ("Johnson & Johnson", "Healthcare"),
    "UNH": ("UnitedHealth Group", "Healthcare"),
    "JPM": ("JPMorgan Chase", "Financial Services"),
    "BAC": ("Bank of America", "Financial Services"),
    "XOM": ("Exxon Mobil", "Energy"),
    "CVX": ("Chevron", "Energy"),
}


def load_stocks(path=PRICE_FILE):
    prices = {ticker: [] for ticker in UNIVERSE}
    previous_date = None
    with open(path, newline="", encoding="utf-8-sig") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames != ["Date", *UNIVERSE]:
            raise ValueError("Unexpected price CSV columns.")
        for row in reader:
            day = date.fromisoformat(row["Date"] or "")
            if previous_date is not None and day <= previous_date:
                raise ValueError("Price CSV dates must be unique and ascending.")
            previous_date = day
            for ticker, series in prices.items():
                try:
                    price = Decimal(row[ticker] or "")
                except InvalidOperation as exc:
                    raise ValueError(f"Invalid adjusted close for {ticker} on {day}.") from exc
                if not price.is_finite() or price <= 0:
                    raise ValueError(f"Invalid adjusted close for {ticker} on {day}.")
                series.append(price)
    if len(prices["AAPL"]) < 3:
        raise ValueError("Price CSV needs at least three trading dates.")
    return tuple(Stock(ticker, company, sector, tuple(prices[ticker]))
                 for ticker, (company, sector) in UNIVERSE.items())
