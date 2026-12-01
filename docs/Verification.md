# Verification and submission audit

## Test results

Verified November 25, 2026 against the local 2025 CSV. Run the suite with `python -m unittest discover -s tests -v`.

| Test group | Count | Result |
| --- | ---: | --- |
| Portfolio logic | 7 | Passed |
| CSV validation and CSV-to-portfolio integration | 3 | Passed |
| **Total** | **10** | **Passed** |

The suite covers the hand-worked Balanced fixture, all three deterministic ticker orders, diversification when the highest-ranked candidates cluster in one sector, invalid amounts and invalid stock universes, allocation totals to the cent, negative historical returns, and invalid CSV dates and prices.

Headless Streamlit checks used the repo snapshot and compared the displayed holdings, reasons, weights, allocations, returns, estimated ending values, and 10% decline with the backend for all three profiles. The candidate table showed eight stocks across four sectors, with returns matching the backend. The app rejected a blank, text, zero, a negative amount, excess precision, NaN, and Infinity, then recovered with 250.75.

| Profile | Holdings in rank order | Sectors | Suggested return / ending value | Equal return / ending value |
| --- | --- | ---: | --- | --- |
| Conservative | JNJ, XOM, CVX, MSFT | 3 | 23.39% / $1,233.88 | 22.36% / $1,223.61 |
| Balanced | JNJ, JPM, XOM, MSFT | 4 | 31.46% / $1,314.63 | 29.46% / $1,294.61 |
| Growth | JNJ, JPM, BAC, MSFT | 3 | 37.42% / $1,374.18 | 32.16% / $1,321.61 |

Each row starts at $1,000. The equal-weight portfolio uses the same four stocks in that row. The uniform decline produces a $100 loss and $900 remaining in all three cases. The [hand-worked example](../README.md#hand-worked-1000-balanced-fixture) uses synthetic prices for independent arithmetic verification.