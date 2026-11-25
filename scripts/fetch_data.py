"""Regenerate the 2025 adjusted-close CSV from Yahoo Finance."""
import argparse
from pathlib import Path
import sys
from tempfile import NamedTemporaryFile

# Support running this script directly from any working directory.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import yfinance as yf

from market_data import PRICE_FILE, UNIVERSE, load_stocks


def fetch_data(output):
    frame = yf.download(
        list(UNIVERSE), start="2025-01-01", end="2026-01-01",
        interval="1d", auto_adjust=True, progress=False, threads=False,
    )
    if frame is None or frame.empty or "Close" not in frame:
        raise ValueError("Yahoo Finance returned no adjusted closes.")
    prices = frame["Close"].reindex(columns=list(UNIVERSE)).sort_index()
    if (len(prices) < 240 or prices.index.has_duplicates or prices.isna().any().any()
            or prices.index[0].strftime("%Y-%m-%d") != "2025-01-02"
            or prices.index[-1].strftime("%Y-%m-%d") != "2025-12-31"):
        raise ValueError("Incomplete 2025 data. Retry the download.")

    output.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=output.parent, suffix=".csv", delete=False) as temp:
        temporary_path = Path(temp.name)
    try:
        prices.to_csv(temporary_path, index_label="Date", date_format="%Y-%m-%d")
        load_stocks(temporary_path)
        temporary_path.replace(output)
    finally:
        temporary_path.unlink(missing_ok=True)
    print(f"Saved {len(prices)} sessions for {len(UNIVERSE)} stocks to {output}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=PRICE_FILE)
    fetch_data(parser.parse_args().output)

