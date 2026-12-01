# Stock Portfolio Suggestion Engine

An educational Streamlit app that uses historical adjusted closing prices to show how stock selection and weights affect a four-stock portfolio.

**Team members:** Bill Bui, Minh Tri Doan

- [Project report](docs/Final-Project-Report.pdf)
- [Class presentation](docs/Final-Project-Presentation.pdf)
- [Test results and submission checklist](docs/Verification.md)
- [Loom Recording](https://drive.google.com/drive/folders/1UUHyulR9sBB7XL3QIR6V1VRvuzy_u8YE?usp=sharing)

## Features

- Enter an investment and choose Conservative, Balanced, or Growth.
- See four distinct picks across at least three sectors, with historical returns, selection reasons, weights, and dollar allocations.
- Open the candidate table to see all eight companies, sectors, and historical returns.
- Compare estimated ending values for the selected profile and the same stocks weighted equally.
- See the dollar loss and remaining value from a 10% decline on the original investment.

## Run locally

Use Python 3.12. From the project folder, install the pinned Streamlit and yfinance dependencies and start the app.

```powershell
python -m pip install -r requirements.txt
python -m streamlit run app.py
python -m unittest discover -s tests -v
```

Run the test command separately from Streamlit. The Python engine and its unit tests use only the standard library. Streamlit reads `data/adjusted_close_2025.csv` from disk.

## AI-use disclosure

OpenAI Codex assisted with assignment analysis, implementation and debugging, synthetic fixtures and verification, and frontend revisions. The running app uses deterministic Python rules and a local price snapshot. It makes no AI calls.

## Data

Regenerate the snapshot with an internet connection:

```powershell
python scripts/fetch_data.py
```

The script uses [yfinance.download](https://ranaroussi.github.io/yfinance/reference/api/yfinance.download.html) to request Yahoo Finance daily prices with `auto_adjust=True`. It requests January 1, 2025 through January 1, 2026 (exclusive). The first and last trading dates are January 2 and December 31, 2025. Yahoo Finance sector labels are stored with company names in `market_data.py`.

| Sector | Yahoo Finance company profiles |
| --- | --- |
| Technology | [AAPL](https://finance.yahoo.com/quote/AAPL/profile/), [MSFT](https://finance.yahoo.com/quote/MSFT/profile/) |
| Healthcare | [JNJ](https://finance.yahoo.com/quote/JNJ/profile/), [UNH](https://finance.yahoo.com/quote/UNH/profile/) |
| Financial Services | [JPM](https://finance.yahoo.com/quote/JPM/profile/), [BAC](https://finance.yahoo.com/quote/BAC/profile/) |
| Energy | [XOM](https://finance.yahoo.com/quote/XOM/profile/), [CVX](https://finance.yahoo.com/quote/CVX/profile/) |

The downloader keeps the adjusted Close columns, aligns them on trading date, and sorts the dates. It rejects incomplete downloads, missing prices, duplicates, and nonpositive or nonfinite prices. It leaves gaps unfilled and replaces the local CSV only after validation. Yahoo may revise past adjusted prices, so keep the same CSV when reproducing results.

## Ranking and weights

For each stock, calculate historical return as (last adjusted close − first adjusted close) ÷ first adjusted close. Measure volatility as the sample standard deviation of the daily percentage changes. Rank return from highest to lowest and volatility from lowest to highest. Rank 1 is best for either measure. Break ties alphabetically by ticker at each stage.

| Profile | Score, lower is better | Weights in score order | Rationale |
| --- | --- | --- | --- |
| Conservative | Volatility rank | 28%, 26%, 24%, 22% | Favors steadier historical prices and spreads the allocation more evenly. |
| Balanced | Return rank + volatility rank | 30%, 27%, 23%, 20% | A one-place improvement in either rank has the same effect on the score. |
| Growth | Return rank | 40%, 30%, 20%, 10% | Favors the strongest historical returns and gives the first two picks 70% combined. |

Scan the score order and take the highest-ranked stock from each of the first three distinct sectors. Then add the best-ranked unused stock and put all four back in score order before assigning weights. This can skip a higher-ranked candidate to meet the three-sector minimum. The fourth pick can come from an existing sector or a fourth sector. Ranks are easy to audit, though they discard the size of the difference between stocks. The weights are fixed design choices. Historical volatility measures daily price variability. A stock can have low volatility and still lose money.

The historical portfolio return is the sum of each stock's return times its target weight. Estimated final value is the original investment times (1 + portfolio return). The equal-weight comparison uses the same stocks to isolate the effect of weights. Dollar allocations are rounded down to cents, then leftover cents go to the largest fractional remainders, with ties resolved in score order. Historical calculations use target weights even when cent rounding changes a displayed allocation. The decline scenario applies 10% to the original investment, rounds the loss to cents, and subtracts it from the original amount.

This is an in-sample historical illustration. Selecting stocks and measuring their returns over the same period can overstate how well the rules would work in a future period. Calculations assume fractional exposure and omit fees and taxes.

## Hand-worked $1,000 Balanced fixture

These invented prices are also in the unit tests. Sample volatility is calculated from the two price changes in each row.

| Ticker | Sector | Adjusted closes | Historical return | Return rank | Volatility rank | Balanced score |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| AAA | Technology | 100, 110, 121 | 21% | 2 | 1 | 3 |
| BBB | Technology | 100, 150, 130 | 30% | 1 | 5 | 6 |
| CCC | Health Care | 100, 100, 110 | 10% | 3 | 4 | 7 |
| DDD | Financial Services | 100, 100, 105 | 5% | 4 | 3 | 7 |
| EEE | Energy | 100, 100, 100 | 0% | 5 | 2 | 7 |

AAA, CCC, and DDD establish the three sectors. BBB takes the fourth slot. The final order is AAA, BBB, CCC, DDD, with $300, $270, $230, and $200 allocated.

- **Balanced** gives 0.30 × 21% + 0.27 × 30% + 0.23 × 10% + 0.20 × 5% = **17.70%**. Estimated final value is $1,000 × 1.177 = **$1,177.00**.
- **Equal weight** gives (21% + 30% + 10% + 5%) ÷ 4 = **16.50%**. Estimated final value is **$1,165.00**.
- **Hypothetical decline** gives a loss of $1,000 × 10% = **$100.00** and a remaining value of **$900.00**.
