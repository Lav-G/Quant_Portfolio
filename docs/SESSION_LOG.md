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
## Session 7: Maximum drawdown

Added `drawdown_series` and `max_drawdown` to `src/portfolio_lab/risk.py`. The drawdown series compares each price with its running peak, so values are zero or negative.

The hand-calculated test uses prices 100 → 120 → 90 → 110. Its maximum drawdown is 90 / 120 − 1 = −25%.

Plotted NIFTYBEES drawdown in `reports/output/niftybees_drawdown.png`. Its maximum drawdown over this sample is −36.34%, during the 2020 decline. The chart suggests it recovered to its previous peak near the end of 2020. At the end of the sample, it was below its previous peak again.

The 2020 recovery timing is estimated visually from the chart.
## Session 8: Covariance shrinkage and stability

Added `sample_cov` and `shrunk_cov` in `src/portfolio_lab/covariance.py`. The sample estimate uses the observed return data directly. The Ledoit-Wolf estimator shrinks the sample covariance toward a structured target and estimates the shrinkage amount from the data.

Tests check that both covariance matrices are symmetric and have positive eigenvalues.

The rolling calendar-year comparison saved every covariance-entry change between adjacent windows to `reports/output/covariance_entry_changes.csv`. The summary was saved to `reports/output/covariance_stability_summary.csv`.

| Window end | Observations | Sample condition number | Ledoit-Wolf condition number |
|---|---:|---:|---:|
| 2016-12-31 | 208 | 1,431.3 | 55.8 |
| 2017-12-31 | 237 | 1,682.4 | 27.8 |
| 2018-12-31 | 246 | 1,203.9 | 134.7 |
| 2019-12-31 | 243 | 1,667.2 | 117.6 |
| 2020-12-31 | 249 | 10,911.2 | 72.6 |
| 2021-12-31 | 248 | 4,988.9 | 133.9 |
| 2022-12-31 | 246 | 1,509.7 | 146.6 |
| 2023-12-31 | 230 | 406.9 | 104.7 |
| 2024-12-31 | 242 | 1,112.2 | 64.0 |

Ledoit-Wolf had a lower condition number in every window, with the clearest difference in 2020. Entry changes were generally a little smaller under shrinkage, though not every entry or transition changed less. The windows had 208–249 retained observations because the complete-row policy removed dates with missing ETF prices; they do not each contain exactly 252 return observations.
## Module 3: Portfolio risk analysis

### Session 6: Value at Risk and Expected Shortfall

Implemented historical Value at Risk (VaR) and Expected Shortfall (ES) for return data. Added tests for known normal-distribution examples, positive loss amounts, and the relationship between ES and VaR.

Ran the metrics on the eight Indian ETFs at the 5% and 1% levels. The results showed higher tail-loss estimates at the 1% level than at 5%. LIQUIDBEES had estimates near zero in this sample; this does not mean it is risk-free. These are historical estimates, and the dataset’s missing-date policy means some adjacent returns may span more than one market session.

### Session 7: Drawdowns

Implemented drawdown and maximum drawdown calculations and added tests using a small hand-checkable price series. Generated a drawdown plot for NIFTYBEES.NS.

The maximum drawdown was **-36.34%**. The plot showed a major decline around 2020 and a later drawdown near the end of the sample. Drawdown measures a fall from a previous peak; it differs from a loss measured only between two adjacent dates.

### Session 8: Covariance estimation and stability

Implemented sample covariance and Ledoit–Wolf shrinkage covariance, with tests for symmetry and positive eigenvalues. Compared estimates across expanding calendar-year windows and saved the results under `reports/output/`.

The sample covariance matrices were often poorly conditioned. For example, the 2020 window had a sample condition number of about **10,911**, compared with about **72.6** after shrinkage. Shrinkage reduced the condition number in every reported window. Entry changes between windows varied, so shrinkage did not make every estimate more stable by every measure.

The windows had **208–249 observations**, rather than a full trading year, because rows with missing prices had been dropped. The window-to-window comparison is an estimate based on this dataset and policy.

### Session 9: Portfolio volatility and risk contributions

Implemented portfolio volatility and component risk contributions, then tested them against a two-asset example with a hand-calculated covariance matrix. The tests check that component contributions sum to portfolio volatility.

For an equal-weight portfolio of the eight ETFs, estimated volatility was **0.84% per return period**. PSUBNKBEES.NS had the largest risk share relative to its 12.5% portfolio weight: it contributed **24.06%** of measured risk. CONSUMBEES.NS contributed 17.39%, and BANKBEES.NS contributed 16.82%.

Risk contributions depend on each ETF’s volatility and its covariance with the rest of the portfolio, so equal portfolio weights do not imply equal risk contributions. The reported volatility uses the project’s observed return intervals; because dates with missing prices were dropped, some intervals may span more than one market session.

### Verification

The Module 3 test suite passed: **42 tests passed** after Sessions 6–8. Record the final full-suite result after running pytest with the Session 9 tests included.
## Module 4: Optimizer

### Session 10: Equal weight and a safe solver

### Work done

Added `src/portfolio_lab/optimize.py` with:

- `equal_weight(n)`, the benchmark portfolio with each asset at 1/n.
- `solve_weights(objective, n, max_weight)`, a shared solver built on SciPy's SLSQP method. It starts from equal weights, keeps each weight between 0 and the cap, forces the weights to sum to 1, and raises an error if the cap is too small or the solver reports failure. It never returns unchecked weights.

Tests are in `tests/test_optimize.py`:

- Equal-weight entries equal 1/n, and the weights sum to 1.
- Equal weight rejects zero assets.
- An impossible cap (8 assets with a 10% cap, which can hold at most 80%) raises `ValueError`.
- Minimizing the sum of squared weights returns equal weights, which has a known answer.
- The solver result sums to 1 and respects the cap, even when the target is not allowed.

### Results

- `tests/test_optimize.py`: 5 passing.
- Full project suite: 49 passing.

### Partner sign-off

Pending. Person A to explain in their own words why equal weight is the benchmark that other optimizers must beat.
## Session 11: Minimum variance

### Work done

- Upgraded `solve_weights` with two optional inputs: `ftol` (solver precision) and `extra_constraints` (extra rules, used later for target returns). Defaults keep Session 10 unchanged.
- Added `min_variance(cov, max_weight)`, which minimizes w' Σ w under the cap.
- Scaling fix: daily variances are about 0.0001, so the raw objective is tiny and the solver stopped early. Dividing by the largest variance brings the numbers close to 1, and a tight tolerance (`ftol=1e-12`) lets the solver converge. The weights are unchanged; only the numerical scale differs.

### Checks

- Two-asset closed-form test: uncorrelated assets with variances 0.0001 and 0.0004 give weights 0.8 and 0.2, as expected by hand.
- Scaling exercise: with `scale = 1.0` the closed-form test failed and the weights stayed near equal. After restoring the fix, the test passed.
- Real data (cleaned prices, Ledoit-Wolf shrunk daily covariance, 50% cap): all weights between 0 and 0.5, sum 1.0. Weights: 
NIFTYBEES.NS: 15.67%
JUNIORBEES.NS: 3.03%
BANKBEES.NS: 0.00%
PSUBNKBEES.NS: 0.00%
CPSEETF.NS: 0.99%
GOLDBEES.NS: 28.61%
LIQUIDBEES.NS: 50.00% (at the cap)
CONSUMBEES.NS: 1.70%

### Results

- `tests/test_optimize.py`: 8 passing.
- Full project suite: 52 passing.

### Partner sign-off

Pending. Person A to explain in their own words why dividing the objective by its largest variance fixes the early stopping.

## Session 12: Maximum Sharpe

### Work done

- Added `portfolio_sharpe(w, mean, cov, risk_free)`, the Sharpe ratio using annual mean and annual covariance together.
- Added `max_sharpe(mean, cov, risk_free, max_weight)`, which minimizes the negative Sharpe ratio using the shared solver. The default tolerance is used, because Sharpe values are already order one.
- Unit rule: annual mean must be paired with annual covariance (daily covariance x 252). Mixing them makes the Sharpe ratio about 16 times too large.

### Checks

- Obvious case: asset 1 with double the return and equal risk receives the largest weight.
- Unit mismatch test: the wrong units give a Sharpe ratio exactly sqrt(252) times the correct value.
- Real data (50% cap, risk-free rate set to 0 for now): weights [paste your output here]. Max Sharpe ratio 1.577. Min-variance Sharpe ratio 1.5608.

### Results

- `tests/test_optimize.py`: 10 passing.
- Full project suite: 54 passing.

### Partner sign-off

Pending. Person A to report whether any weight sits at the 50% cap, and to explain why the max Sharpe and min variance portfolios differ.

## Session 13: The efficient frontier

### Work done

- Added `min_variance_for_return(mean, cov, target_return, max_weight)`, the lowest-risk portfolio that reaches a target return. It uses the same scaling fix as `min_variance` and adds the return as an extra constraint.
- Added `efficient_frontier(mean, cov, max_weight, points)`, which spreads targets evenly between the minimum-variance return and the highest return the cap allows.
- Added `scripts/efficient_frontier.py`, which plots the frontier with equal weight and max Sharpe marked, and saves the chart and CSV to `reports/output/`.

### Checks

- Every frontier point has volatility at least as high as the minimum-variance portfolio.
- Each frontier point reaches its target return.
- Real data (50% cap, annual units, risk-free rate 0): max Sharpe ratio 1.577, equal weight return 0.10490895426375435 and volatility 0.1336154123098051.
- [If you changed the highest-return end to 0.9999, record it here and why.]

### Results

- `tests/test_optimize.py`: 13 passing.
- Full project suite: 57 passing.

## Module 5: Backtesting settings

These settings were chosen before running the backtests and were kept fixed during the main strategy comparison.

- Lookback window: 252 trading days.
- Default rebalance frequency: every 21 trading days.
- Maximum weight per ETF: 50%.
- Base transaction cost: 10 basis points per trade. This is a scenario assumption, not a verified estimate of actual trading costs.
- Cost sensitivity runs: 0, 10, and 50 basis points.
- Rebalance frequency comparison: 5, 21, and 63 trading days.
- Risk-free rate used in the backtest comparison: 0%.
- Price data: `data/raw/indian_etf_prices_after_split_fix.csv`.

## Session 14: Daily simulation loop

### Work done

Implemented the daily portfolio backtesting engine in `src/portfolio_lab/backtest.py`.

The engine simulates a portfolio through historical return observations. It uses a lookback window to estimate portfolio weights, rebalances on the selected schedule, applies transaction costs, and tracks portfolio value and turnover.

The backtest uses historical data available up to the decision point to determine weights. The future-return test checks that changing returns after a decision point does not change that earlier decision, helping guard against look-ahead bias.

### Hand-check

With equal weights, AAA rises 10% and BBB stays flat. The portfolio return is 5%, so its value rises from 1.00 to 1.05.

After AAA rises, its weight drifts to 11/21 (about 52.38%) and BBB's to 10/21 (about 47.62%). On the next scheduled rebalance, returning to equal weights requires turnover of 1/21 (about 4.76%). The portfolio value stays at 1.05 on the flat-return days.

### Verification

The focused backtest tests passed. The tests cover the simulation loop and the effect of future returns on earlier decisions.

## Session 15: Transaction costs and rebalance frequency

### Results

The cost and rebalance-frequency sensitivity script completed successfully. Each scenario produced 2,089 portfolio observations.

| Rebalance schedule | Cost (bps) | Observations | Final value from 1 | Total return | Total turnover |
| --- | ---: | ---: | ---: | ---: | ---: |
| 21 days | 0 | 2089 | 3.178683 | 2.178683 | 4.134851 |
| 21 days | 10 | 2089 | 3.165565 | 2.165565 | 4.134851 |
| 21 days | 50 | 2089 | 3.113597 | 2.113597 | 4.134851 |
| 5 days | 10 | 2089 | 3.119028 | 2.119028 | 6.905177 |
| 63 days | 10 | 2089 | 3.201347 | 2.201347 | 2.815069 |

### Interpretation

At the same 21-day schedule, increasing transaction costs from 0 to 50 basis points reduced the final portfolio value.

At 10 basis points, rebalancing every 5 days produced the highest turnover and a lower final value than the 21-day and 63-day schedules. Rebalancing every 63 days produced the lowest turnover and the highest final value in this experiment.

These results show that trading frequency and transaction costs can materially affect historical backtest performance. They do not establish that a 63-day schedule will perform best in future markets.

Final value is the growth of one unit invested. Total return is final value minus one. Total turnover is the sum of the absolute changes in portfolio weights recorded by the backtest.

## Session 16: Portfolio strategy comparison

### Work done

Added `src/portfolio_lab/backtest_strategies.py` to connect the existing portfolio optimizers to the backtesting engine.

The comparison uses three portfolio-weighting rules:

- Equal weight: assigns the same weight to every ETF.
- Minimum variance: chooses weights intended to minimize estimated portfolio variance.
- Maximum Sharpe: chooses weights intended to maximize the estimated Sharpe ratio.

All three strategies use the same historical price data, 252-day lookback, 21-day rebalance schedule, 50% maximum ETF weight, 10-basis-point transaction-cost assumption, and 0% risk-free rate.

Added `src/portfolio_lab/backtest_metrics.py` to calculate the portfolio-level performance measures. Added `scripts/compare_backtest_strategies.py` to run the comparison and save the results and portfolio-growth chart.

### Strategy comparison results

Each strategy produced 2,089 portfolio observations. The initial portfolio value was 1.

| Metric | Equal Weight | Minimum Variance | Maximum Sharpe |
| --- | ---: | ---: | ---: |
| Final portfolio value | 3.1656 | 2.0652 | 2.1568 |
| Total return | 216.56% | 106.52% | 115.68% |
| CAGR | 14.91% | 9.14% | 9.72% |
| Annualized volatility | 12.68% | 4.75% | 6.65% |
| Sharpe ratio | 1.1606 | 1.8646 | 1.4278 |
| Maximum drawdown | -29.02% | -9.99% | -8.08% |
| Total turnover | 4.1349 | 6.1046 | 22.2823 |

### Interpretation

- Equal Weight achieved the highest final portfolio value and CAGR in this historical comparison.
- Minimum Variance had the lowest annualized volatility and the highest realized Sharpe ratio.
- Maximum Sharpe had the smallest maximum drawdown in this comparison, but also the highest total turnover.
- The Maximum Sharpe strategy's name refers to its optimization objective using estimated inputs. It does not guarantee the highest realized Sharpe ratio over the subsequent backtest.
- The higher turnover of Maximum Sharpe indicates that its portfolio weights changed more over the simulation, making transaction-cost assumptions especially relevant.

These are historical backtest results, not forecasts or guarantees of future performance. The 10-basis-point transaction cost and 0% risk-free rate are modelling assumptions.

## Session 17: Performance metrics and final verification

### Work done

Added `calculate_metrics` in `src/portfolio_lab/backtest_metrics.py` to calculate:

- Compound annual growth rate (CAGR).
- Annualized volatility.
- Sharpe ratio.
- Maximum drawdown, including the initial portfolio value.
- Total turnover.

Added tests for the metric calculations and for the validity of the three strategy-weighting rules.

The covariance implementation was also changed to a NumPy-based Ledoit-Wolf shrinkage calculation, removing the dependency on the scikit-learn compiled component that was blocked by Windows Application Control on this computer.

### Generated outputs

The strategy comparison script saves:

- `reports/output/backtest_strategy_comparison.csv`
- `reports/output/backtest_strategy_growth.png`

The cost-sensitivity script produces the transaction-cost and rebalance-frequency comparison.

### Final verification

The complete project test suite was run using:

```text
python -m pytest -q
```

Result:

```text
68 passed in 1.10s
```

The direct `pytest -q` launcher was blocked by the computer's Windows Application Control policy. Running pytest as a Python module worked successfully.

### Limitations and assumptions

- The backtest uses historical ETF prices. Historical performance does not predict future performance.
- The 10-basis-point transaction cost is a scenario assumption, not a verified estimate of actual execution costs.
- The risk-free rate is set to 0% for this comparison.
- The 252-day lookback and 21-day default rebalance schedule are modelling choices.
- The complete-row price-data policy removes dates with missing prices across the ETF universe. Consequently, some adjacent retained return observations may span more than one exchange session.
- CONSUMBEES has documented thin-trading and noisy-price concerns in the earlier data analysis. Its historical returns and risk estimates should be interpreted cautiously.
- Total turnover is the sum of absolute changes in portfolio weights as calculated by this project. It should not automatically be interpreted as one-way traded notional.

Module 5 implementation and automated tests are complete. The results and assumptions should be retained with the project so that the backtest can be reproduced and reviewed.

## Module 6: Validation

## Session 18: Time-based train and test split

### Split date (logged before results)

- Date written: 2026-12-11
- Split date: 2021-12-31
- Reason: about 70% of the data for training, 30% for testing. The split was chosen before any out-of-sample results were examined.
- Caveat: the Module 2 to 4 results used the full 2015 to 2024 period, so some test-period performance has already been seen. From this point, all out-of-sample judgments use the test period alone.

### Work done

- Added `split_by_date(returns, split_date)` in `src/portfolio_lab/validate.py`. It cuts the returns by time, with training up to and including the split date and test strictly after it. It refuses an empty side.
- Tests in `tests/test_validate.py`: correct side of the split, no overlap, every row kept, and an empty side rejected.

### Checks

- Real data: training 2015-01-02 to 2021-12-31 1623 days, 
test 2022-01-03 to 2024-12-31 718 days , overlap [0].

### Results

- `tests/test_validate.py`: 4 passing.
- Full project suite: 72 passing.

### Partner sign-off

Pending. Person A to write down why the split date was chosen before results were seen, and why a random split would be wrong.

## Session 19: Rolling walk-forward

### Work done

- Added `walk_forward_folds(n_rows, train_days, test_days)` in `src/portfolio_lab/validate.py`. It lists each fold's training and test positions, moving forward by the test length.
- Added `walk_forward_backtest(log_rets, weight_fn, train_days, test_days, cost_bps)`. For each fold it fits weights on the training window, trades the test block with run_backtest, and moves on. It returns out-of-sample results and fitted weights as separate tables.
- The out-of-sample value is chained across folds, because each fold restarts from cash.
- Settings: 504 training days, 126 test days, cost [your COST_BPS] bps. Each fold pays the full entry cost on its first day. This is a small conservative assumption.
- Script: `scripts/walk_forward.py` writes the chart, metrics, daily results, and fitted weights to `reports/output/`.

### Checks

- Each training window ends before its test block starts (tested, and checked on the fitted weights table).
- No out-of-sample day appears twice, and each fold contributes exactly the test length.
- Real data: 14 folds, from 2017-06-12 to 2024-09-11.

### Results

- Out-of-sample metrics by strategy: 
                CAGR  Annualized Volatility  Sharpe Ratio  Maximum Drawdown  Total Turnover
Equal weight  0.1439                 0.1255        1.1345           -0.2820            14.0
Min variance  0.0940                 0.0485        1.8773           -0.0941            14.0
Max Sharpe    0.1001                 0.0594        1.6352           -0.0912            14.0
- `tests/test_validate.py`: 8 passing. Full project suite: 76 passing.

### Note on the Session 18 split

The walk-forward covers all periods. In the final report, the folds that fall in 2022 to 2024 are the Session 18 holdout period, and judgments about out-of-sample performance should rest on those folds.

### Partner sign-off

Pending. Person A to describe, from the chart and the fitted weights, what changes across the periods and whether each strategy's weights are stable.

## Session 20: Sensitivity analysis

### Work done

- Added `src/portfolio_lab/sensitivity.py`, with `make_rule` (strategy with an explicit cap), `sensitivity_grid` (every combination of lookback, cost, cap, and strategy), and `conclusion_table` (whether each conclusion holds in each setting).
- Grid: lookbacks 126, 252, and 504 days; costs 0, 10, and 50 basis points; caps 25%, 50%, and 75%; rebalancing every 21 trading days. That's 81 backtests.
- Conclusions checked: max Sharpe beats equal weight on Sharpe ratio, and min variance has a shallower maximum drawdown than equal weight.

### Checks

- Baseline row (lookback 252, cap 50%, cost 10 bps) matches Person A's Module 5 comparison: Sharpe 1.428 vs 1.428 for max Sharpe, and 1.161 vs 1.161 for equal weight.

### Results

- Max Sharpe beats equal weight in 24 of 27 settings.
- Min variance has a shallower drawdown than equal weight in 27 of 27 settings.
- Fragile settings: 
Fragile settings (conclusion fails):
 lookback  cap  cost_bps
      126 0.50      50.0
      126 0.75      50.0
      252 0.75      50.0

### Interpretation

[Write which conclusions hold everywhere, and what the fragile settings mean.]

### Results

- `tests/test_sensitivity.py`: 5 passing. Full project suite: 82 passing.

### Partner sign-off

Pending. Person A to mark which conclusions hold in every setting and explain what the fragile results mean.

## Session 21: Bootstrap confidence intervals

### Work done

- Added `src/portfolio_lab/bootstrap.py` with `sharpe_ratio`, `block_bootstrap_indices` (consecutive 21-day blocks), `bootstrap_sharpe_difference` (paired resampling of max Sharpe and equal weight on the same days), and `interval` (5th and 95th percentiles).
- Script: `scripts/bootstrap_sharpe.py` uses out-of-sample walk-forward returns (504-day training, 126-day test, 10 bps cost, 50% cap) and 1,000 resamples with seed [SEED].
- Why blocks: daily returns are correlated over time, so resampling single days would understate the uncertainty.

### Checks

- `tests/test_bootstrap.py`: 7 passing. Full project suite: 89 passing.
- Observed difference lies inside the interval: Yes.
- Out-of-sample days used: 1764.

### Results

- Observed Sharpe difference (max Sharpe minus equal weight): [0.501].
- 90% interval (5th to 95th percentile): [-0.068, 1.043].
- Zero inside the interval: [Yes].

### Stability

- Rerun with seed 42: interval [-0.068, 1.043].

## Module 7 — Options and Hedging

Module 7 extends Quant Portfolio Lab with theoretical option pricing and portfolio hedging analysis.

Implemented components:

- Black–Scholes European option pricing.
- Monte Carlo option pricing and convergence analysis.
- Configurable simulation paths and random seed.
- Protective-put portfolio overlay.
- Comparison of hedged and unhedged portfolio strategies.

The Monte Carlo simulation is compared against the Black–Scholes analytical reference price. The protective-put module demonstrates the potential effects of a theoretical hedge on portfolio return, volatility, Sharpe ratio and drawdown.

## Module 8 — Reproducibility, Reporting and Release

Module 8 completes the research workflow through reproducible execution, analysis and reporting.

Implemented components:

- Centralised project configuration through `configs/project.yaml`.
- Configuration-aware analysis scripts.
- Automated execution through `scripts/run_pipeline.py`.
- Run metadata and output checksum generation.
- Repeated pipeline execution with matching output checksums.
- Portfolio growth, drawdown and efficient-frontier visualisations.
- Risk-contribution and sensitivity analysis.
- Walk-forward validation and robustness analysis.
- Final report generation.

The final report is available at:

`reports/Quant_Portfolio_Lab_Final_Report.docx`

Project limitations and modelling assumptions are documented in:

`LIMITATIONS.md`

## Reproducibility

Activate the project's virtual environment and execute:

```powershell
python scripts/run_pipeline.py
```

Run the test suite using:

```powershell
python -m pytest -q
```

The project uses a frozen historical dataset and centralised configuration to support repeatable analysis. See the run metadata and checksum files in `reports/output/` for the recorded execution details.

## Important Notes

Quant Portfolio Lab is an educational and research project. Historical backtests, optimisation outputs and theoretical hedging simulations do not guarantee future performance and should not be treated as investment advice.
# Module 8 — Final Completion Log

## Session 25 — Reproducibility and Configuration

**Status: Completed**

- Audited the project scripts for hardcoded parameters and outdated dataset references.
- Centralised the ETF universe, date range, transaction costs, portfolio constraints and risk-free rate in `configs/project.yaml`.
- Updated the data download, backtesting, sensitivity, walk-forward and analysis scripts to read relevant configuration values.
- Retained the frozen split-fixed ETF dataset for reproducible analysis.
- Created `scripts/run_pipeline.py` to execute the analysis pipeline.
- Created `scripts/save_run_metadata.py` to record configuration, dataset information, output checksums and run metadata.
- Executed the complete pipeline twice.
- Compared the generated output checksums.
- Confirmed that all 30 output files matched across the two runs.
- Ran the test suite successfully: **154 tests passed**.

**Key result:** The pipeline produced identical outputs under the same local environment, frozen dataset and configuration.

## Session 26 — Figures and Final Report

**Status: Completed**

- Audited the generated CSV and PNG analysis outputs.
- Confirmed the availability of portfolio growth, drawdown, efficient frontier, risk contribution, sensitivity and hedging figures.
- Created `scripts/session26_figures.py`.
- Generated and refined the risk-contribution visualisation.
- Generated and refined the sensitivity-analysis heatmap.
- Confirmed the presence of 19 CSV analysis outputs and the required figures.
- Analysed in-sample and walk-forward out-of-sample strategy results.
- Reviewed transaction-cost scenarios, bootstrap Sharpe comparison, covariance stability and Monte Carlo convergence.
- Compared hedged and unhedged portfolio strategies.
- Installed `python-docx`.
- Created `scripts/generate_final_report.py`.
- Generated `reports/Quant_Portfolio_Lab_Final_Report.docx`.
- Validated the generated DOCX archive and opened the report successfully in Microsoft Word.
- Reviewed the report's figures, tables and overall layout.

**Key result:** A final research report was generated from the project's actual analysis outputs.

## Session 27 — Peer Review and Release Preparation

**Status: In progress**

- Reviewed the strength of the project's performance claims.
- Documented the modelling assumptions and limitations in `LIMITATIONS.md`.
- Prepared README updates covering Modules 7 and 8.
- Prepared the consolidated GitHub upload checklist.
- Local Git is unavailable in the current environment; project files are uploaded through the GitHub website.

**Key result:** The project documentation and release files are being prepared for GitHub publication.

## Final Project Validation

- Module 7 options and hedging implementation completed.
- Module 8 reproducibility and reporting implementation completed.
- Full automated test suite: 154 passed.
- Repeated pipeline execution: matching output checksums.
- Final report generated and opened successfully.
- Remaining task: final GitHub upload, repository verification and release tagging.
