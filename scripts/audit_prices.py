"""Report suspicious moves, missing-date blocks, and January 1 rows."""

import numpy as np
import pandas as pd

from portfolio_lab.data import flag_large_moves, load_prices_csv
from scripts.download_prices import (
    CACHE_PATH,
    TICKERS,
    download_raw_prices,
    select_close_prices,
)


def print_missing_blocks(raw_prices: pd.DataFrame) -> None:
    """Print each ticker's missing cells and consecutive blocks of missing rows."""
    print("\nMissing values in the newly downloaded Close data:")
    for ticker in TICKERS:
        missing_positions = np.flatnonzero(
            raw_prices[ticker].isna().to_numpy()
        )
        print(f"\n{ticker}: {len(missing_positions)} missing cells")

        if len(missing_positions) == 0:
            continue

        blocks = np.split(
            missing_positions,
            np.flatnonzero(np.diff(missing_positions) > 1) + 1,
        )
        for block in blocks:
            first_date = raw_prices.index[block[0]].date()
            last_date = raw_prices.index[block[-1]].date()
            print(
                f"  {first_date} through {last_date} "
                f"({len(block)} consecutive downloaded rows)"
            )


def main() -> None:
    """Print audit findings without changing the cache."""
    cached_prices = load_prices_csv(CACHE_PATH)
    flagged = flag_large_moves(cached_prices, threshold=0.20)

    print("Large daily log returns in the cleaned cache:")
    if flagged.empty:
        print("None")
    else:
        for row in flagged.itertuples(index=False):
            position = cached_prices.index.get_loc(row.Date)
            previous_date = cached_prices.index[position - 1]
            previous_price = cached_prices.loc[previous_date, row.Ticker]
            current_price = cached_prices.loc[row.Date, row.Ticker]
            print(
                f"{row.Date.date()} {row.Ticker}: "
                f"{previous_date.date()} {previous_price:.6f} -> "
                f"{row.Date.date()} {current_price:.6f}; "
                f"log return {row.Log_Return:.6f}"
            )

    raw = download_raw_prices()
    raw_close = select_close_prices(raw).sort_index()
    print_missing_blocks(raw_close)

    january_first = raw_close.index[
        (raw_close.index.month == 1) & (raw_close.index.day == 1)
    ]
    print("\nJanuary 1 dates present in Yahoo's downloaded index:")
    print([date.date() for date in january_first])


if __name__ == "__main__":
    main()