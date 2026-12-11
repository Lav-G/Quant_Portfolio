
"""Download, clean, validate, and cache Indian ETF closing prices."""

from pathlib import Path

import pandas as pd

from portfolio_lab.config import load_config
from portfolio_lab.data import (
    check_prices,
    correct_known_split_anomalies,
    load_prices_csv,
)


PROJECT_ROOT = Path(__file__).resolve().parents[1]
CONFIG = load_config()

DATA_CONFIG = CONFIG["data"]

TICKERS = list(DATA_CONFIG["universe"])
START_DATE = str(DATA_CONFIG["start_date"])
END_DATE = str(DATA_CONFIG["end_date"])

CACHE_PATH = PROJECT_ROOT / "data" / "raw" / "indian_etf_prices.csv"


def download_raw_prices(
    tickers: list[str] | None = None,
    start: str | None = None,
    end: str | None = None,
) -> pd.DataFrame:
    """Download adjusted daily prices using the configured date range."""

    import yfinance as yf

    selected_tickers = TICKERS if tickers is None else tickers
    selected_start = START_DATE if start is None else start
    selected_end = END_DATE if end is None else end

    # Yahoo Finance treats its end date as exclusive.
    # The project configuration uses an inclusive end date.
    exclusive_end = (
        pd.Timestamp(selected_end) + pd.Timedelta(days=1)
    ).strftime("%Y-%m-%d")

    return yf.download(
        tickers=selected_tickers,
        start=selected_start,
        end=exclusive_end,
        auto_adjust=True,
        group_by="column",
        progress=False,
    )


def select_close_prices(
    raw: pd.DataFrame,
    tickers: list[str] | None = None,
) -> pd.DataFrame:
    """Select Close prices regardless of MultiIndex level order."""

    selected_tickers = TICKERS if tickers is None else tickers

    if not isinstance(raw.columns, pd.MultiIndex):
        if "Close" not in raw.columns:
            raise ValueError(
                "Downloaded data does not contain a Close field."
            )

        if len(selected_tickers) != 1:
            raise ValueError(
                "Expected separate columns for each requested ticker."
            )

        return raw.loc[:, ["Close"]].rename(
            columns={"Close": selected_tickers[0]}
        )

    close_level = None

    for level in range(raw.columns.nlevels):
        if "Close" in raw.columns.get_level_values(level):
            close_level = level
            break

    if close_level is None:
        raise ValueError(
            "Downloaded data does not contain a Close field."
        )

    prices = raw.xs("Close", axis=1, level=close_level)

    missing_tickers = [
        ticker
        for ticker in selected_tickers
        if ticker not in prices.columns
    ]

    if missing_tickers:
        raise ValueError(
            f"Downloaded data is missing tickers: {missing_tickers}"
        )

    return prices.loc[:, selected_tickers]


def get_prices(
    cache_path: str | Path = CACHE_PATH,
    tickers: list[str] | None = None,
    start: str | None = None,
    end: str | None = None,
    force_download: bool = False,
) -> pd.DataFrame:
    """Load or download, clean, validate, and save ETF prices."""

    selected_tickers = TICKERS if tickers is None else tickers
    selected_start = START_DATE if start is None else start
    selected_end = END_DATE if end is None else end

    cache_path = Path(cache_path)

    if cache_path.exists() and not force_download:
        print(f"Loading cached prices from {cache_path}")
        return load_prices_csv(cache_path)

    raw = download_raw_prices(
        tickers=selected_tickers,
        start=selected_start,
        end=selected_end,
    )

    if raw.empty:
        raise ValueError("The price download returned no rows.")

    prices = select_close_prices(
        raw,
        tickers=selected_tickers,
    ).sort_index()

    missing_by_ticker = prices.isna().sum()
    rows_to_drop = int(prices.isna().any(axis=1).sum())

    forward_filled = prices.ffill()
    cells_forward_fill_would_fill = int(
        (prices.isna() & forward_filled.notna()).sum().sum()
    )

    print("Missing values by ticker:")
    print(missing_by_ticker.to_string())

    print(
        "Rows dropped by the complete-row policy:",
        rows_to_drop,
    )

    print(
        "Missing cells forward-fill could fill:",
        cells_forward_fill_would_fill,
    )

    # Preserve the project's complete-row cleaning policy.
    prices = prices.dropna(how="any")

    # Correct the verified Yahoo scaling anomaly.
    prices = correct_known_split_anomalies(prices)

    prices.index.name = "Date"
    prices.columns.name = None

    check_prices(prices)

    cache_path.parent.mkdir(parents=True, exist_ok=True)

    prices.to_csv(cache_path, index_label="Date")

    print("Cleaned price shape:", prices.shape)
    print("Configured universe:", selected_tickers)
    print("Configured start date:", selected_start)
    print("Configured end date:", selected_end)
    print("Saved validated prices to:", cache_path)

    return prices


if __name__ == "__main__":
    result = get_prices()

    print("\nFirst five rows:")
    print(result.head())

    print("\nFinal shape:", result.shape)
