# Stock Portfolio Suggestion Engine

CMPE 165 Final Project

**Team members:** [Add names before submission]

## Problem and project objective

A first-time investor can see that two stocks had different returns without understanding how those stocks would affect a portfolio. The allocation matters because a stock with a larger weight contributes more to the outcome. Sector exposure also matters because companies in the same line of business can be affected by the same events. A financial-literacy organization could use this app to demonstrate both ideas with four holdings that fit on one screen.

The user enters a dollar amount and chooses Conservative, Balanced, or Growth. The app displays four distinct stocks across at least three sectors, with an explanation for each pick and allocations that add up to the investment. It then compares the suggested weights with 25% per stock, holding the stock choices fixed. A separate exercise shows the effect of all four stocks falling 10%. Together these outputs let a beginner ask which stocks were chosen, what the weights changed, and how much a common decline would cost in dollars.

## Scope, assumptions, and dataset

The app models a single starting investment with fractional exposure. Its estimates omit fees, taxes, cash balances, trading constraints, and rebalancing. The profiles express different priorities within the same four-stock design. Conservative still allocates the full amount to equities. The app runs as an educational illustration without accounts or trade execution.

The snapshot contains 250 daily observations per stock from January 2 through December 31, 2025. The four sectors each contribute two candidates. Technology contains Apple (AAPL) and Microsoft (MSFT). Healthcare contains Johnson & Johnson (JNJ) and UnitedHealth Group (UNH). Financial Services contains JPMorgan Chase (JPM) and Bank of America (BAC). Energy contains Exxon Mobil (XOM) and Chevron (CVX). The company and sector labels are stored in the project, with Yahoo Finance company profile references in the README. The app displays the company, ticker, sector, and historical return for each holding and exposes the entire candidate universe in an expandable table.

The downloader requests daily data from Yahoo Finance through yfinance. It uses January 1, 2025 as the inclusive start, January 1, 2026 as the exclusive end, and enables automatic adjustment. Only the adjusted Close columns are retained. The downloader aligns prices by trading date and sorts the rows. It checks for missing values, duplicate dates, expected endpoints, and a minimum row count. The CSV loader checks column names, strictly increasing dates, and positive finite prices. Missing entries are left unfilled, and validation occurs before replacing the local file. A fixed historical window makes comparisons reproducible with the checked-in snapshot. A freshly regenerated snapshot can differ if the provider revises past adjustments. [yfinance download reference](https://ranaroussi.github.io/yfinance/reference/api/yfinance.download.html)

## Stock analysis and portfolio calculations

For a stock, historical return equals (final adjusted close − initial adjusted close) ÷ initial adjusted close. For example, JNJ went from approximately 136.8479 to 202.6634 in the snapshot, for a return of about 48.09%. The volatility measure is the sample standard deviation of the daily returns, with each daily return calculated as the current adjusted close divided by the previous adjusted close, minus one. It measures the size of day-to-day variation. It does not measure the probability of losing a particular amount.

The portfolio return is the sum of each stock's return multiplied by its target weight. The estimated ending value is the starting investment multiplied by one plus that portfolio return. The equal-weight calculation uses the same four returns with weights of 0.25. Because only the weights vary in this comparison, the difference is attributable to how the starting dollars are divided among these holdings. For display, the engine rounds each allocation down to cents, then distributes any remaining cents in order of largest fractional remainder. Score order breaks ties in that step. As a result, displayed dollar allocations add up to the original amount even when individual target weights imply fractions of a cent. The historical calculation uses target weights. The scenario rounds 10% of the original investment to cents and subtracts the loss from that original amount.

## Selection and weighting strategy

The engine ranks the full candidate list twice. Return rank one goes to the highest historical return. Volatility rank one goes to the lowest daily volatility. Alphabetical ticker order breaks ties in either ranking. Conservative uses volatility rank as its score and gives the selected stocks weights of 28%, 26%, 24%, and 22%. Balanced adds the two ranks and assigns 30%, 27%, 23%, and 20%. Growth uses return rank and assigns 40%, 30%, 20%, and 10%. In every profile, a smaller score comes first, with alphabetical ticker order breaking a score tie.

The engine scans the score order and picks the best available representative of each of the first three sectors it encounters. It then adds the highest-ranked unused stock, which can belong to a fourth sector or a sector already represented. The four holdings are sorted back into score order before assigning weights. This rule can skip a higher-ranked stock to meet the sector minimum. Balanced assigns the same importance to a one-position change in each ranking. Growth emphasizes the leading selections, giving the first two holdings 70% combined. Rank-based scores are straightforward to explain and compare even though the two underlying measures have different units. They discard information about how far apart two candidates are. The fixed weights are design choices that make the profiles easy to compare. They are not estimated from market data.

## Architecture and module interfaces

```mermaid
flowchart LR
    Yahoo["Yahoo Finance / yfinance"] --> Fetch["scripts/fetch_data.py"]
    Fetch --> CSV["2025 adjusted-close CSV"]
    CSV --> Data["market_data.py"]
    User["Learner"] --> App["app.py · Streamlit"]
    App -->|load_stocks| Data
    Data -->|Stock records| App
    App -->|suggest with stocks, amount, profile| Engine["portfolio.py"]
    Engine -->|Portfolio result| App
    App -->|Allocations, comparison, scenario| User
```

Figure 1. Offline data refresh and local portfolio calculation.

The architecture separates presentation, domain logic, file loading, and data acquisition in one Python project. The browser collects input and displays results through Streamlit. The domain layer receives the same Python objects from the app or from a test, so changes to layout and wording do not affect calculation tests. The offline download path creates the input artifact. A normal app run needs only the local CSV and Python dependencies.

| Module | Public entry point and responsibility |
| --- | --- |
| `app.py` | Run with `python -m streamlit run app.py`. Collect amount and profile, call the loader and engine, and format the results and errors. |
| `market_data.py` | `load_stocks(path=PRICE_FILE)` reads and validates the CSV and returns a tuple of `Stock` records with sector metadata. |
| `portfolio.py` | `parse_amount(value)` returns a validated `Decimal`. `suggest(stocks, amount, profile="Balanced")` returns a `Portfolio` containing holdings, reasons, returns, ending values, and scenario values. |
| `scripts/fetch_data.py` | `fetch_data(output)` requests, validates, and saves the snapshot. The CLI accepts an optional `--output` path. |

The implementation uses a table-driven variation of the Strategy pattern. Each profile is a frozen configuration with two ranking coefficients and four weights. One shared algorithm applies those settings. This keeps diversification, rounding, and result construction consistent across profiles and lets tests exercise the same interface. Separate strategy classes would support profiles with fundamentally different selection algorithms, at the cost of more code and more places for shared rules to drift. The current table fits because these profiles differ in how they rank and weight the same candidates.

## Acceptance criteria and verification

| Criterion | Evidence |
| --- | --- |
| Load the documented 2025 snapshot locally with eight stocks across four sectors and show their historical results. | CSV loader tests and the Streamlit candidate table check. |
| Accept a positive dollar amount and any of the three profiles. Reject blank, nonnumeric, zero, negative, and invalid decimal inputs. | Amount tests and Streamlit invalid-input and recovery checks. |
| Select exactly four unique stocks across at least three sectors and explain the picks. | Diversity tests and the holdings and reasons checked for all three profiles. |
| Produce deterministic selections and profile-specific weights. | Expected fixture ticker orders and identical results when the input order is reversed. |
| Allocate 100% of the starting investment to the cent. | Tests include penny-sized amounts and amounts with fractional-cent allocations. |
| Calculate stock and portfolio historical return and estimated ending value. | Hand-worked fixture, negative-return test, and outputs checked against the backend. |
| Compare the same stocks with four 25% weights. | Fixture verifies both return and ending value. Streamlit comparison was checked for every profile. |
| Show the loss and remaining value when all holdings decline 10% from the starting amount. | Unit tests and the $100 loss and $900 remaining on a $1,000 Streamlit run. |

The standard-library suite passed all 10 tests. Headless Streamlit checks also exercised all three profiles, seven invalid inputs, recovery with a valid amount, and presentation of the candidate data. A synthetic Balanced fixture verifies the arithmetic independently. Four selected stocks begin at 100 and finish at 121, 130, 110, and 105. With weights of 30%, 27%, 23%, and 20%, the weighted return is 6.30% + 8.10% + 2.30% + 1.00% = 17.70%. A $1,000 starting amount therefore ends at $1,177.00. Equal weights yield 16.50% and $1,165.00. A 10% decline from the original investment means a $100.00 loss and $900.00 remaining.

## Risks, ethics, and limitations

| Risk | Response |
| --- | --- |
| The price feed fails or supplies a partial series. | Keep a local snapshot, validate aligned closes and date coverage, and replace the file only after validation. |
| A few top-ranked names cluster in the same sector. | Require three distinct sectors before filling the final slot and show the sectors beside the holdings. |
| Rounding causes allocations to miss the input total. | Use decimal arithmetic and distribute remaining cents by fractional remainder. Verify edge cases with tests. |
| Learners interpret attractive historical results as an expected gain or treat Conservative as safe. | Label the results historical and educational, explain volatility and the fixed weights, and show a separate loss scenario. |

The app uses the same 2025 data to select stocks and calculate historical performance. That in-sample design can make attractive past performers look more persuasive than they would in a later period. The eight-stock universe is small, and sector coverage alone cannot account for correlations or broader market risk. The 10% example is a uniform shock chosen for teaching. It has no probability attached and does not represent a worst-case loss.

## AI-assisted development and reflection

OpenAI Codex assisted with assignment interpretation, implementation, debugging, synthetic fixtures, tests, frontend revisions, and drafting the report, slides, README, and Loom script. This disclosure describes assistance visible in the project work. The team should add any other tools or AI assistance it used. At runtime the application uses stored prices and deterministic Python rules. No AI service selects stocks, sets weights, or generates portfolio explanations.

Starting with a tiny fixture made the return, weighting, and scenario formulas possible to verify by hand before connecting the real dataset. Keeping the equal-weight comparison tied to the same holdings made the effect of weighting easier to explain. The strongest remaining limitation is the single historical window. A natural extension would select holdings using one period and evaluate them on a later, separate period while preserving the simple explanation for every pick.
