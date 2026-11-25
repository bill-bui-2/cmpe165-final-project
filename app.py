import streamlit as st

from market_data import load_stocks
from portfolio import PROFILES, parse_amount, suggest

PROFILE_GUIDANCE = {
    "Conservative": "Favors stocks with smaller day-to-day price swings and spreads the money more evenly.",
    "Balanced": "Gives equal importance to higher historical returns and smaller price swings.",
    "Growth": "Favors higher historical returns and puts more money into the top-ranked picks.",
}

st.set_page_config(page_title="Stock Portfolio Suggestion Engine", page_icon=":material/monitoring:")
st.title("Stock Portfolio Suggestion Engine")
st.caption("Educational illustration using 2025 adjusted closing prices. Historical results cannot predict future returns.")

with st.container(border=True):
    st.subheader("Build a portfolio")
    amount_text = st.text_input(
        "Investment amount in dollars",
        value="1000.00",
        placeholder="e.g. 1000.00",
        help="Enter a positive amount with up to two decimal places. Leave out the dollar sign and commas.",
        key="investment_amount",
    )
    profile = st.segmented_control(
        "Risk profile", list(PROFILES), default="Balanced", key="risk_profile"
    )
    if profile is not None:
        st.caption(PROFILE_GUIDANCE[profile])

try:
    amount = parse_amount(amount_text)
except ValueError:
    st.error("Enter a positive dollar amount such as 1000 or 1000.50.", icon=":material/error:")
    st.stop()

if profile is None:
    st.info("Choose a risk profile to see your portfolio.")
    st.stop()

try:
    stocks = load_stocks()
    result = suggest(stocks, amount, profile)
except FileNotFoundError:
    st.error("Price data is missing. Run `python scripts/fetch_data.py` to download it.")
    st.stop()
except ValueError as exc:
    st.error(str(exc), title="Unable to build the portfolio")
    st.stop()

st.header(f"Your {profile.lower()} portfolio")
sector_count = len({holding.stock.sector for holding in result.holdings})
st.caption(f"Four stocks across {sector_count} sectors · ${amount:,.2f} allocated")

holdings = [
    {
        "Stock": f"{holding.stock.company} ({holding.stock.ticker})",
        "Sector": holding.stock.sector,
        "2025 return": f"{holding.stock.historical_return:.2%}",
        "Target weight": f"{holding.weight:.0%}",
        "Allocation": f"${holding.allocation:,.2f}",
    }
    for holding in result.holdings
]
holdings.append({"Stock": "Total", "Sector": "", "2025 return": "",
                 "Target weight": "100%", "Allocation": f"${amount:,.2f}"})
st.table(holdings, alt="Portfolio holdings and total allocation")

st.subheader("Why these stocks?")
st.markdown(
    "The engine takes the top-ranked stock from each of three sectors, "
    "then adds the highest-ranked stock still available. "
    "The profile assigns weights in rank order."
)
for holding in result.holdings:
    st.markdown(f"- **{holding.stock.ticker}** · {holding.reason}")

with st.expander("How to read the ranks"):
    st.markdown(
        "Return rank 1 means the highest 2025 return. Volatility rank 1 means "
        "the smallest variation in daily returns. Lower scores rank first. "
        "Ticker order breaks ties."
    )
    rule = PROFILES[profile]
    weights = ", ".join(f"{weight}%" for weight in rule.weights)
    st.markdown(
        f"**{profile} score** = {rule.return_factor} × return rank + "
        f"{rule.volatility_factor} × volatility rank. "
        f"**Weights from first to fourth** are {weights}."
    )

with st.expander("View all eight candidate stocks"):
    st.table(
        [
            {"Ticker": stock.ticker, "Company": stock.company, "Sector": stock.sector,
             "2025 return": f"{stock.historical_return:.2%}"}
            for stock in stocks
        ],
        alt="Company, sector, and historical return for all eight candidate stocks",
    )

st.header("Compare historical results")
st.caption("Both portfolios use your starting amount and the same four stocks. Only the weights differ.")
st.table(
    [
        {"Portfolio": f"{profile} weights", "2025 return": f"{result.historical_return:.2%}",
         "Estimated ending value": f"${result.final_value:,.2f}"},
        {"Portfolio": "Equal weight (25% per stock)", "2025 return": f"{result.equal_return:.2%}",
         "Estimated ending value": f"${result.equal_final_value:,.2f}"},
    ],
    alt="Historical return and ending value for profile weights and equal weights",
)

with st.container(border=True):
    st.header("What if all four stocks fall 10%?")
    st.caption(
        f"Start again from the original ${amount:,.2f}. "
        "A 10% drop in every stock has the same effect under either set of weights."
    )
    loss, remaining = st.columns(2)
    loss.metric("Estimated loss", f"${result.decline_loss:,.2f}")
    remaining.metric("Remaining value", f"${result.decline_remaining:,.2f}")
