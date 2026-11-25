"""Deterministic portfolio calculations independent of the UI."""
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from statistics import stdev

CENT = Decimal("0.01")
DECLINE = Decimal("0.10")


@dataclass(frozen=True)
class Profile:
    return_factor: int
    volatility_factor: int
    weights: tuple[int, int, int, int]


PROFILES = {
    "Conservative": Profile(0, 1, (28, 26, 24, 22)),
    "Balanced": Profile(1, 1, (30, 27, 23, 20)),
    "Growth": Profile(1, 0, (40, 30, 20, 10)),
}


@dataclass(frozen=True)
class Stock:
    ticker: str
    company: str
    sector: str
    closes: tuple[Decimal, ...]

    @property
    def historical_return(self):
        return (self.closes[-1] - self.closes[0]) / self.closes[0]

    @property
    def volatility(self):
        return stdev(float(end / start - 1) for start, end in
                     zip(self.closes, self.closes[1:]))


@dataclass(frozen=True)
class Holding:
    stock: Stock
    weight: Decimal
    allocation: Decimal
    reason: str


@dataclass(frozen=True)
class Portfolio:
    holdings: tuple[Holding, ...]
    historical_return: Decimal
    final_value: Decimal
    equal_return: Decimal
    equal_final_value: Decimal
    decline_loss: Decimal
    decline_remaining: Decimal


def parse_amount(value):
    try:
        amount = Decimal(str(value))
        if amount.is_finite() and amount > 0 and amount == amount.quantize(CENT):
            return amount.quantize(CENT)
    except InvalidOperation:
        pass
    raise ValueError("Enter a positive dollar amount with at most two decimal places.")


def suggest(stocks, amount, profile="Balanced"):
    amount = parse_amount(amount)
    if profile not in PROFILES:
        raise ValueError("Choose Conservative, Balanced, or Growth.")
    rule = PROFILES[profile]
    stocks = tuple(stocks)
    if any(len(stock.closes) < 3 or any(not price.is_finite() or price <= 0
                                       for price in stock.closes) for stock in stocks):
        raise ValueError("Each stock needs at least three positive, finite closing prices.")
    if len(stocks) < 4 or len({stock.sector for stock in stocks}) < 3:
        raise ValueError("Provide at least four stocks across three sectors.")
    if len({stock.ticker for stock in stocks}) != len(stocks):
        raise ValueError("Tickers must be unique.")

    by_return = sorted(stocks, key=lambda stock: (-stock.historical_return, stock.ticker))
    by_volatility = sorted(stocks, key=lambda stock: (stock.volatility, stock.ticker))
    return_ranks = {stock.ticker: rank for rank, stock in enumerate(by_return, 1)}
    volatility_ranks = {stock.ticker: rank for rank, stock in enumerate(by_volatility, 1)}

    def rank_key(stock):
        score = (rule.return_factor * return_ranks[stock.ticker]
                 + rule.volatility_factor * volatility_ranks[stock.ticker])
        return score, stock.ticker

    ranked = sorted(stocks, key=rank_key)
    selected = []
    sectors = set()
    for stock in ranked:
        if stock.sector not in sectors:
            selected.append(stock)
            sectors.add(stock.sector)
            if len(sectors) == 3:
                break
    selected.append(next(stock for stock in ranked if stock not in selected))
    selected.sort(key=rank_key)

    weights = tuple(Decimal(percent) / 100 for percent in rule.weights)
    exact = [amount * weight for weight in weights]
    allocations = [value.quantize(CENT, rounding="ROUND_DOWN") for value in exact]
    remainder_order = sorted(range(4), key=lambda i: allocations[i] - exact[i])
    for i in remainder_order[:int((amount - sum(allocations)) / CENT)]:
        allocations[i] += CENT

    introduced = set()
    holdings = []
    for stock, weight, allocation in zip(selected, weights, allocations):
        role = ("Highest-ranked stock in its sector" if stock.sector not in introduced
                else "Highest-ranked remaining stock after meeting sector coverage")
        reason = (f"{role}. {profile} score {rank_key(stock)[0]}. Return rank {return_ranks[stock.ticker]}, "
                  f"volatility rank {volatility_ranks[stock.ticker]}.")
        holdings.append(Holding(stock, weight, allocation, reason))
        introduced.add(stock.sector)

    historical = sum(h.stock.historical_return * h.weight for h in holdings)
    equal = sum(h.stock.historical_return for h in holdings) / 4
    loss = (amount * DECLINE).quantize(CENT)
    return Portfolio(tuple(holdings), historical, (amount * (1 + historical)).quantize(CENT),
                     equal, (amount * (1 + equal)).quantize(CENT), loss, amount - loss)

