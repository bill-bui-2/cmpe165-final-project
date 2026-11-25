import streamlit as st

from market_data import load_stocks
from portfolio import PROFILES, suggest

st.title("Stock Portfolio Suggestion Engine")
st.caption("Educational illustration based on calendar-year 2025 historical data.")
amount = st.text_input("Investment amount ($)", "1000.00")
profile = st.selectbox("Risk profile", list(PROFILES), index=1)

try:
    result = suggest(load_stocks(), amount, profile)
except FileNotFoundError:
    st.error("Price CSV missing. Run python scripts/fetch_data.py to generate it.")
    st.stop()
except ValueError as exc:
    st.error(str(exc))
    st.stop()

rule = PROFILES[profile]
st.write(
    f"{profile} score = {rule.return_factor} × return rank + "
    f"{rule.volatility_factor} × volatility rank. Lower scores rank first. "
    "The engine covers three sectors before filling the fourth slot."
)
st.table([
    {
        "Ticker": holding.stock.ticker,
        "Company": holding.stock.company,
        "Sector": holding.stock.sector,
        "Stock return": f"{holding.stock.historical_return:.2%}",
        "Weight": f"{holding.weight:.0%}",
        "Allocation": f"${holding.allocation:,.2f}",
        "Selection reason": holding.reason,
    }
    for holding in result.holdings
])

st.subheader("Historical comparison")
st.table([
    {"Portfolio": profile, "Return": f"{result.historical_return:.2%}",
     "Estimated final value": f"${result.final_value:,.2f}"},
    {"Portfolio": "Same stocks at 25% each", "Return": f"{result.equal_return:.2%}",
     "Estimated final value": f"${result.equal_final_value:,.2f}"},
])
st.subheader("Hypothetical 10% decline from the original investment")
loss, remaining = st.columns(2)
loss.metric("Estimated loss", f"${result.decline_loss:,.2f}")
remaining.metric("Remaining value", f"${result.decline_remaining:,.2f}")
