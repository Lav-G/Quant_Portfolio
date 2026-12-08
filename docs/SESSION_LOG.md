# Portfolio Lab Session Log

## Project overview

This project builds a small portfolio analysis toolkit using India-listed ETFs. The work is organized into Python code under `src/portfolio_lab`, automated checks under `tests`, scripts under `scripts`, and downloaded price files under `data/raw`.

The project is educational. Prices are in Indian rupees (INR). Check the data provider’s terms before redistributing price data or using it commercially.

## Session 1: Project setup and price-data validation

### Project setup

Created the `Quant Portfolio` project with a `src` layout:

- `src/portfolio_lab/` contains the importable Python package.
- `tests/` contains pytest checks.
- `data/raw/` is for downloaded source data.
- `docs/` contains project notes.
- `configs/`, `scripts/`, `notebooks/`, and `reports/output/` are reserved for project configuration, scripts, exploration, and results.

Created a virtual environment in `.venv` so this project's Python packages are separate from other projects. Installed the VS Code Python, Pylance, and Ruff extensions and selected the project interpreter.

Created `pyproject.toml` to describe the package, its build system, runtime libraries, optional development tools, and pytest settings. Installed the package in editable mode so changes in `src/portfolio_lab` are available without reinstalling it.

Created a root `.gitignore` for the virtual environment, Python cache files, pytest cache, downloaded raw data, and generated report output.

On this Windows computer, direct `pip` and `pytest` commands were blocked by an Application Control policy. Running them through Python worked, for example:

```text
python -m pip install -e ".[dev]"
python -m pytest
```

Created a GitHub repository and used GitHub in the browser to upload and commit files because Git was not installed locally.

### Price validation and CSV loading

Created `src/portfolio_lab/data.py` with:

- `check_prices(prices)`, which checks that prices are in a DataFrame with a date index, dates are sorted, the table is not empty, values are numeric and present, and prices are positive.
- `load_prices_csv(path)`, which reads a CSV, parses the first column as dates, sorts the rows, and validates the result.

Created tests in `tests/test_data.py` using a small, known-valid table with two price columns and three dates. The tests cover valid prices and rejection of unsorted dates, missing prices, non-positive prices, and a non-date index. A CSV round-trip test checks that prices survive writing and reading. It ignores pandas' index-frequency metadata because that metadata is not stored in CSV.

Also used sample CSV variations to check missing, zero, out-of-order, and text price values. These checks helped confirm what the loader accepts and which error it gives for invalid data.

The test suite passed after the implementation was completed. The latest complete project test count is recorded under Session 3.

## Session 2: Reproducible synthetic prices

### Practice work

Practiced the NumPy and pandas pieces used by the generator:

- Two random generators initialized with the same seed produced the same draws. A fixed seed makes a random run repeatable, so teammates can reproduce the same test case and compare code changes fairly.
- A 10,000-sample correlated draw produced a sample correlation of about `0.4984` for a target of `0.5`. It is close, but not exactly equal, because the sample is random.
- For volatilities `0.01` and `0.02` and correlation `0.3`, the covariance matrix is:

```text
[[0.0001, 0.00006],
 [0.00006, 0.0004]]
```

- Converted log returns to prices using cumulative sums and exponentiation.
- Checked that a business-day index skips weekends.

### Synthetic data and covariance

Added `build_covariance(volatilities, correlation)`. It builds a covariance matrix whose diagonal contains each asset's variance and whose off-diagonal entries contain the products of the two volatilities and their correlation.

Added `make_synthetic_prices(...)`. It uses a seeded NumPy random generator to create correlated daily log returns, compounds those returns into positive prices, and returns them in a DataFrame with business-day dates and asset columns.

Tests cover repeatability for the same seed, different outputs for different seeds, shape, date index, positive prices, validation through `check_prices`, and sample correlation within a chosen tolerance.

Added a direct covariance test to check the off-diagonal calculation. Temporarily changing that calculation to omit the correlation caused test failures; the original formula was restored. The failure output was not saved.

Session 2 finished with 16 passing tests.

## Session 3: India ETF data download and quality checks

### Universe and date range

Selected these eight NSE-listed ETFs:

- `NIFTYBEES.NS`
- `JUNIORBEES.NS`
- `BANKBEES.NS`
- `PSUBNKBEES.NS`
- `CPSEETF.NS`
- `GOLDBEES.NS`
- `LIQUIDBEES.NS`
- `CONSUMBEES.NS`

Used the period January 1, 2015 through December 31, 2024. The downloader passes `end="2025-01-01"` because yfinance treats the end date as exclusive.

Added yfinance as an optional project dependency. The download script selects the `Close` field from the returned data, checks its column layout, and saves the cleaned prices to `data/raw/indian_etf_prices.csv`. The raw data folder is ignored by Git.

### Missing-price policy

The download reported:

- 126 missing CONSUMBEES prices
- 1 missing GOLDBEES price
- 1 missing LIQUIDBEES price

The CONSUMBEES gaps are scattered between February 2015 and November 2024 rather than forming one continuous block. The complete-row policy drops any date with one or more missing prices, avoiding carrying an old price forward as if it were a new trade. This removed 126 dates and left a cache with 2,342 rows and eight ETF columns.

### December 2019 split investigation and correction

NSE Clearing's [corporate-action circular](https://nsearchives.nseindia.com/content/circulars/CMPT42889.pdf) states that these splits were effective December 19, 2019:

- NIFTYBEES: 10-for-1
- BANKBEES: 10-for-1
- PSUBNKBEES: 10-for-1
- GOLDBEES: 100-for-1

Downloaded NSE archive CSVs confirmed these closing prices:

| ETF | Dec 18, 2019 | Dec 19, 2019 | Dec 20, 2019 | Dec 23, 2019 |
|---|---:|---:|---:|---:|
| BANKBEES | 3,286.95 | 329.51 | 330.91 | 330.71 |
| PSUBNKBEES | 276.32 | 27.72 | 28.30 | 27.82 |
| GOLDBEES | 3,359.60 | 33.55 | 33.65 | 33.65 |

NIFTYBEES was checked against a [secondary transcription of NSE historical rows](https://www.scribd.com/document/820627669/Nifty-Bees-Historical-Data): 1,292.54, 130.20, 130.34, and 129.93 for those four dates. A direct NSE archive CSV for NIFTYBEES was not downloaded.

Yahoo's split history records the split ratios. Yahoo's prices for December 19 and 20 were an additional 10 times or 100 times too small compared with the NSE closes; December 18 and 23 were already on the comparable scale. Added `correct_known_split_anomalies` to multiply only the affected ETFs' December 19 and 20 values by the documented factors. It returns a corrected copy and leaves other dates and the input table unchanged. The downloader drops incomplete rows before applying this correction.

### Remaining movement and corporate-action checks

After the correction, `python -m scripts.audit_prices` reported no daily log returns above the `0.20` threshold.

Yahoo's split history returned no split entries from 2015 through 2024 for JUNIORBEES, CPSEETF, LIQUIDBEES, or CONSUMBEES. This records Yahoo's action history; it is not an independent guarantee that no other corporate action exists.

### January 1 dates

The cleaned cache contains prices for all eight ETFs on January 1 in 2015, 2018, 2019, 2020, 2021, and 2024. The NSE holiday calendars for those years do not list January 1 as a trading holiday:

- [2015 calendar](https://nsearchives.nseindia.com/content/circulars/CMTR28337.pdf)
- [2018 calendar](https://nsearchives.nseindia.com/content/circulars/CMTR36475.pdf)
- [2019 calendar](https://nsearchives.nseindia.com/content/circulars/CMTR39612.pdf)
- [2020 calendar](https://nsearchives.nseindia.com/content/circulars/CMTR42877.pdf)
- [2021 calendar](https://nsearchives.nseindia.com/content/circulars/CMTR46623.pdf)
- [2024 calendar](https://nsearchives.nseindia.com/content/circulars/CMTR59722.pdf)

January 1, 2016 appeared in the raw download but not the cleaned cache because CONSUMBEES had missing prices across December 30, 2015 through January 1, 2016.

### Final test result

The latest test run completed successfully:

```text
20 passed
```

The split correction, downloader, price validation, and tests are ready to upload to GitHub. Do not upload `data/raw/indian_etf_prices.csv`; it contains downloaded market data and is ignored by Git.
## Session 4: Log returns and annual numbers

### Work done

Added `src/portfolio_lab/returns.py` with:

- `log_returns(prices)`, which computes daily log returns as `ln(P_t / P_t-1)`. It reuses `check_prices` from `data.py`, so zero and negative prices are rejected, and it drops the first row because it has no previous day.
- `simple_returns(log_rets)`, which converts log returns to simple returns with `exp(x) - 1`.
- `annualized_mean(log_rets)`, the daily mean multiplied by 252 trading days.
- `annualized_vol(log_rets)`, the daily sample standard deviation multiplied by √252.
- `growth_index(log_rets)`, the growth of one unit invested, from cumulative log returns.
- `summary_table(log_rets)`, one row per asset with annualized mean and volatility.

Tests are in `tests/test_returns.py`. They were written before the functions, starting from a hand-calculated three-price series, 100 → 110 → 99:

- Log returns are ln(1.1) ≈ 0.0953 and ln(0.9) ≈ −0.1054.
- The sum of the log returns equals ln(0.99) ≈ −0.0101.
- A zero price raises `ValueError`.
- Simple returns are +0.10 and −0.10.
- Compounding the simple returns from 100 gives 99.
- A constant daily log return of 0.001 over 10 days annualizes to 0.252.
- Two alternating daily returns of ±0.01 annualize to the expected volatility, 0.01 × √2 × √252.
- The growth index ends at 0.99.
- The summary table has one row per asset.

Result: 10 passing in `test_returns.py`. Full project suite: 30 passing.

### Partner sign-off

Pending. Partner (Person A) to explain in their own words why volatility scales with the square root of time.

## Session 5: First look at the universe

### Work done

Added `scripts/universe_overview.py`. It loads the canonical cleaned cache `data/raw/indian_etf_prices.csv`, computes log returns, and writes:

- `reports/output/summary_table.csv`, the annualized mean and volatility for each ETF
- `reports/output/growth.png`, cumulative growth of one unit for all eight ETFs, with a legend and labeled axes

The chart uses matplotlib's `Agg` backend, which saves to file without opening a window. The local Tk installation was broken, so the default window-based backend failed.

Added correlation tests to `tests/test_returns.py`: the diagonal of the correlation matrix equals 1, and the matrix is symmetric.

### Results (annualized, 2015 to 2024)

| ETF | Annual mean | Annual volatility |
|---|---:|---:|
| NIFTYBEES.NS | 0.1237 | 0.1552 |
| JUNIORBEES.NS | 0.1450 | 0.1773 |
| BANKBEES.NS | 0.1092 | 0.2207 |
| PSUBNKBEES.NS | 0.0470 | 0.3311 |
| CPSEETF.NS | 0.1317 | 0.2244 |
| GOLDBEES.NS | 0.1032 | 0.1292 |
| LIQUIDBEES.NS | 0.0413 | 0.0117 |
| CONSUMBEES.NS | 0.1381 | 0.3407 |

Most correlated pair (daily log returns): NIFTYBEES.NS and BANKBEES.NS, 0.86.

Most correlated pair in the full matrix: NIFTYBEES.NS and BANKBEES.NS, 0.86. Least correlated pair in the full matrix: PSUBNKBEES.NS and GOLDBEES.NS, −0.10. The least-correlated pair previously recorded from the truncated printout was incorrect.

### One sentence per asset

NIFTYBEES.NS: A broad large-cap index with moderate risk (15.5% a year) and a steady return (12.4%), and it moves closely with BANKBEES.NS and JUNIORBEES.NS.
JUNIORBEES.NS: The highest average return in the universe (14.5% a year), with somewhat more volatility than NIFTYBEES.NS (17.7%) and a strong link to it (correlation 0.78).
BANKBEES.NS: A banking-sector fund with high volatility (22.1%) and a return of 10.9%, and it is the most closely linked to NIFTYBEES.NS (correlation 0.86).
PSUBNKBEES.NS: A public-sector bank fund with the second-highest volatility (33.1%) and the lowest return of the equity funds (4.7%), and it moves only loosely with NIFTYBEES.NS (correlation 0.58).
CPSEETF.NS: A public-sector enterprise fund with a return of 13.2% and volatility of 22.4%, and it moves moderately with NIFTYBEES.NS (correlation 0.63).
GOLDBEES.NS: A gold fund with the lowest volatility among the equity-linked funds (12.9%) and a return of 10.3%, and its slightly negative correlation with the equity funds makes it the most useful diversifier in this set.
LIQUIDBEES.NS: A cash-like fund with almost no volatility (1.2%), a return of 4.1%, and near-zero correlation with every other ETF, so it behaves like cash.
CONSUMBEES.NS: A consumption fund with the highest measured volatility in this sample (34.1%), a sample annualized mean of 13.8%, and a modest link to NIFTYBEES.NS (correlation 0.29). These values need the data-quality and liquidity caveat recorded below.

### CONSUMBEES move investigation before Module 3

I screened simple price changes between consecutive retained rows for absolute moves above 10%, then counted opposite moves above 10% within two subsequent retained rows. Because the complete-row policy drops dates with a missing value in any ETF, consecutive retained rows are not always consecutive exchange sessions. This is a first-pass flag count, not proof of an erroneous price or a count of strictly one-session returns.

| ETF | Daily moves above 10% | Opposite-move pairs within two rows |
|---|---:|---:|
| NIFTYBEES.NS | 1 | 0 |
| JUNIORBEES.NS | 0 | 0 |
| BANKBEES.NS | 1 | 0 |
| PSUBNKBEES.NS | 6 | 1 |
| CPSEETF.NS | 3 | 0 |
| GOLDBEES.NS | 0 | 0 |
| LIQUIDBEES.NS | 0 | 0 |
| CONSUMBEES.NS | 20 | 5 |

I compared the five CONSUMBEES pairs and the one PSUBNKBEES pair against NSE's official [Security-wise Archives](https://www.nseindia.in/report-detail/eq_security), using the Equity segment and EQ series. NSE closes matched the Yahoo cache on the event dates present in the cleaned file. Where a preceding date was absent from the complete-row cache, NSE's reported previous close supplied the comparison baseline:

| ETF and dates | NSE close sequence (₹) | Notes |
|---|---|---|
| CONSUMBEES, Feb 16, 18, 19 2015 | 39.30 → 33.90 → 39.95 | Feb 19 volume: 324 units |
| CONSUMBEES, Mar 25–27 2015 | 37.00 → 32.00 → 35.99 | Mar 25 was absent from the complete-row cache; NSE reported 37.00 as Mar 26's previous close; Mar 27 volume: 14 units |
| CONSUMBEES, Jun 22–24 2015 | 33.84 → 30.02 → 33.84 | Jun 23–24 volumes: 225 and 465 units |
| CONSUMBEES, May 18, 19, 22 2017 | 43.60 → 52.83 → 43.43 | May 18 volume: 441 units |
| CONSUMBEES, May 25, 26, 29 2017 | 45.88 → 50.50 → 45.06 | The NSE closes confirm both moves |
| PSUBNKBEES, Mar 11–13 2020 | 17.86 → 16.07 → 17.90 | The moves occurred during the March 2020 market fall |

The matching NSE records show these were not Yahoo-only transcription errors. Several CONSUMBEES closes had very low trading volume, so they may reflect illiquidity and noisy closing prices. I chose to keep the reported prices and retain all dates for all eight ETFs, while documenting this limitation; I did not hand-edit prices or remove aligned observations. The 2015–2017 annualized volatility is 58.7%, compared with 17.6% for 2018–2024 and 34.1% for the full sample. Log-return observations with absolute size above ln(1.1) account for about 35.3% of CONSUMBEES' sum of squared log returns. Its 34.1% volatility and 13.8% annualized mean are therefore sample statistics that are sensitive to thinly traded observations, not clean estimates of typical future risk or return.

### Canonical cache and split-correction guard

`data/raw/indian_etf_prices.csv` and `data/raw/indian_etf_prices_after_split_fix.csv` were byte-for-byte identical. I kept `indian_etf_prices.csv` as the one canonical local cache, updated `scripts/universe_overview.py` to use it, and removed the duplicate. Both are excluded from Git by the raw-data ignore rule.

I added a guard to `correct_known_split_anomalies`: it compares Dec 19–20 values with a reference formed from the Dec 18 and Dec 23 prices. It multiplies only values still at the known under-scaled level, leaves already corrected values alone, and raises an error for an ambiguous scale. A test calls the correction twice and checks the second call does not change the result.

I added `*.egg-info/` to `.gitignore` so generated package metadata is not uploaded.

### Partner sign-off

Pending. Person A should name the most and least correlated pairs and explain why they matter in their own words.

Result: 31 passing across the full project suite after adding the split-correction repeat-call test.
## Session 6: Value at Risk and Expected Shortfall

### Work done

Added `historical_var` and `expected_shortfall` in `src/portfolio_lab/risk.py`. Both accept a confidence level and return a positive loss amount for each ETF. A 95% confidence level measures the 5% tail; 99% confidence measures the 1% tail.

The tests use seeded normal returns with a known volatility. The 5% VaR is checked against the normal-theory estimate of about 1.645 times volatility. The tests also check that Expected Shortfall is at least as large as VaR and that invalid confidence levels are rejected.

### Historical estimates

| ETF | VaR 5% | ES 5% | VaR 1% | ES 1% |
|---|---:|---:|---:|---:|
| NIFTYBEES.NS | 1.44% | 2.32% | 2.66% | 4.10% |
| JUNIORBEES.NS | 1.70% | 2.70% | 3.18% | 4.64% |
| BANKBEES.NS | 2.07% | 3.30% | 3.76% | 5.83% |
| PSUBNKBEES.NS | 3.28% | 4.70% | 5.63% | 7.07% |
| CPSEETF.NS | 2.03% | 3.26% | 3.57% | 5.82% |
| GOLDBEES.NS | 1.17% | 1.77% | 2.24% | 2.85% |
| LIQUIDBEES.NS | 0.00% | 0.00% | 0.00% | 0.01% |
| CONSUMBEES.NS | 2.46% | 5.50% | 7.68% | 10.57% |

The output values are in log-return loss units, converted to percentages for display. The 1% tail focuses on rarer and more severe losses, so its VaR and Expected Shortfall are generally larger. LIQUIDBEES VaR is floored at zero when the estimated quantile is nonpositive; this does not mean the fund is risk-free.

CONSUMBEES has the largest 1% tail estimates. These historical measures are sensitive to the documented large moves and thinly traded observations, so they should not be treated as forecasts.

The complete-row policy drops dates with missing prices across the ETF universe. As a result, adjacent retained return observations may span more than one exchange session. These estimates describe losses between retained observations and are not necessarily strict one-session risk estimates.

Full test suite: **38 passed**.
