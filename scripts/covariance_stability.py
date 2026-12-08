"""Compare sample and Ledoit-Wolf covariance estimates across year windows."""

from pathlib import Path

import numpy as np
import pandas as pd

from portfolio_lab.covariance import sample_cov, shrunk_cov
from portfolio_lab.data import load_prices_csv
from portfolio_lab.returns import log_returns


PROJECT_ROOT = Path(__file__).resolve().parents[1]
PRICE_FILE = PROJECT_ROOT / "data" / "raw" / "indian_etf_prices.csv"
OUTPUT_DIR = PROJECT_ROOT / "reports" / "output"


def main() -> None:
    prices = load_prices_csv(PRICE_FILE)
    returns = log_returns(prices)

    previous_covariances = None
    summary_rows = []
    change_rows = []

    for year in range(2016, 2025):
        window_end = pd.Timestamp(f"{year}-12-31")
        window_start = window_end - pd.DateOffset(years=1)

        # Calendar-year window. The number of retained observations can vary
        # because dates with missing ETF prices were dropped earlier.
        in_window = (returns.index > window_start) & (
            returns.index <= window_end
        )
        window_returns = returns.loc[in_window]

        if len(window_returns) < 2:
            continue

        sample = sample_cov(window_returns)
        shrunk = shrunk_cov(window_returns)

        sample_condition = np.linalg.cond(sample.to_numpy())
        shrunk_condition = np.linalg.cond(shrunk.to_numpy())

        row = {
            "window_end": window_end.date(),
            "observations": len(window_returns),
            "sample_condition_number": sample_condition,
            "shrunk_condition_number": shrunk_condition,
            "sample_mean_abs_entry_change": np.nan,
            "sample_max_abs_entry_change": np.nan,
            "shrunk_mean_abs_entry_change": np.nan,
            "shrunk_max_abs_entry_change": np.nan,
        }

        if previous_covariances is not None:
            previous_end, previous_sample, previous_shrunk = (
                previous_covariances
            )

            sample_changes = (sample - previous_sample).abs()
            shrunk_changes = (shrunk - previous_shrunk).abs()

            row["sample_mean_abs_entry_change"] = (
                sample_changes.to_numpy().mean()
            )
            row["sample_max_abs_entry_change"] = (
                sample_changes.to_numpy().max()
            )
            row["shrunk_mean_abs_entry_change"] = (
                shrunk_changes.to_numpy().mean()
            )
            row["shrunk_max_abs_entry_change"] = (
                shrunk_changes.to_numpy().max()
            )

            for method, old_cov, new_cov in [
                ("sample", previous_sample, sample),
                ("ledoit_wolf", previous_shrunk, shrunk),
            ]:
                for asset_row in new_cov.index:
                    for asset_column in new_cov.columns:
                        old_value = old_cov.loc[asset_row, asset_column]
                        new_value = new_cov.loc[asset_row, asset_column]

                        change_rows.append(
                            {
                                "method": method,
                                "previous_window_end": previous_end.date(),
                                "window_end": window_end.date(),
                                "asset_row": asset_row,
                                "asset_column": asset_column,
                                "previous_covariance": old_value,
                                "current_covariance": new_value,
                                "absolute_change": abs(
                                    new_value - old_value
                                ),
                            }
                        )

        summary_rows.append(row)
        previous_covariances = (window_end, sample, shrunk)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    summary = pd.DataFrame(summary_rows)
    changes = pd.DataFrame(change_rows)

    summary_path = OUTPUT_DIR / "covariance_stability_summary.csv"
    changes_path = OUTPUT_DIR / "covariance_entry_changes.csv"

    summary.to_csv(summary_path, index=False)
    changes.to_csv(changes_path, index=False)

    print("Year-window summary:")
    print(summary.round(6).to_string(index=False))
    print(f"\nSaved summary to {summary_path}")
    print(f"Saved every entry change to {changes_path}")


if __name__ == "__main__":
    main()