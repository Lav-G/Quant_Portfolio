# Quant Portfolio Lab
### An End-to-End Quantitative Portfolio Research, Optimisation & Risk Analysis Framework

**Quant Portfolio Lab** is a Python-based quantitative finance research project focused on the construction, optimisation, evaluation and risk analysis of portfolios using Indian Exchange-Traded Funds (ETFs).

The project brings together portfolio theory, historical market data analysis, statistical validation, walk-forward backtesting, options pricing, Monte Carlo simulation and protective put hedging in one reproducible research framework.

Rather than evaluating portfolios solely on historical returns, Quant Portfolio Lab investigates the relationship between return, risk, portfolio composition, transaction costs, market conditions and out-of-sample performance.

The objective is to build a transparent research environment in which portfolio strategies can be implemented, compared, stress-tested and critically evaluated.

---

## Table of Contents

1. [Project Overview](#1-project-overview)
2. [Research Objectives](#2-research-objectives)
3. [Key Features](#3-key-features)
4. [Portfolio Strategies](#4-portfolio-strategies)
5. [System Architecture](#5-system-architecture)
6. [Research Methodology](#6-research-methodology)
7. [Options Pricing and Monte Carlo Simulation](#7-options-pricing-and-monte-carlo-simulation)
8. [Protective Put Hedging](#8-protective-put-hedging)
9. [Validation and Reproducibility](#9-validation-and-reproducibility)
10. [Key Research Findings](#10-key-research-findings)
11. [Technology Stack](#11-technology-stack)
12. [Project Structure](#12-project-structure)
13. [Installation and Setup](#13-installation-and-setup)
14. [Running the Project](#14-running-the-project)
15. [Outputs and Visualisations](#15-outputs-and-visualisations)
16. [Limitations and Assumptions](#16-limitations-and-assumptions)
17. [Future Improvements](#17-future-improvements)
18. [Disclaimer](#18-disclaimer)

---

## 1. Project Overview

Portfolio construction is not simply about selecting assets with high historical returns. A strategy that performs well in one market environment may behave very differently when volatility, correlations, transaction costs or market conditions change.

Quant Portfolio Lab addresses this problem through a structured quantitative research workflow.

The framework uses a universe of eight Indian ETFs and historical price data spanning 2015–2024. It implements three portfolio construction strategies:

- Equal Weight Portfolio
- Minimum Variance Portfolio
- Maximum Sharpe Ratio Portfolio

The strategies are evaluated using portfolio performance metrics, risk measures, transaction-cost scenarios, sensitivity analysis and out-of-sample validation.

The project also extends traditional portfolio analysis through options pricing, Monte Carlo simulation and a theoretical protective put hedging framework.

**Core research question:**

*How do different portfolio construction strategies compare in terms of return, risk, robustness and out-of-sample performance, and can options-based protection improve their risk characteristics?*

---

## 2. Research Objectives

The project is designed around the following objectives:

1. Develop a structured historical ETF data processing and validation pipeline.
2. Implement multiple quantitative portfolio construction strategies.
3. Evaluate portfolio performance using return and risk-adjusted measures.
4. Incorporate transaction costs and portfolio rebalancing into backtesting.
5. Examine the stability of covariance estimates and portfolio weights.
6. Evaluate strategies using walk-forward out-of-sample validation.
7. Use bootstrap analysis to examine uncertainty in Sharpe ratio differences.
8. Conduct sensitivity analysis across different portfolio assumptions.
9. Implement Black–Scholes option pricing and Monte Carlo simulation.
10. Investigate the effect of protective put hedging on portfolio performance and downside risk.
11. Build a reproducible research pipeline that records its configuration and output checksums.

---

## 3. Key Features

| Feature | Description |
|---|---|
| ETF Data Pipeline | Historical price loading, cleaning and validation |
| Portfolio Construction | Equal weight, minimum variance and maximum Sharpe strategies |
| Portfolio Optimisation | Constrained optimisation with maximum asset-weight limits |
| Performance Evaluation | CAGR, volatility, Sharpe ratio, drawdown and turnover |
| Backtesting | Historical portfolio simulation with periodic rebalancing |
| Transaction Costs | Evaluation of trading-cost assumptions |
| Efficient Frontier | Risk-return analysis of feasible portfolio allocations |
| Risk Contributions | Measurement of individual ETF contributions to portfolio volatility |
| Covariance Stability | Examination of covariance estimation across historical windows |
| Walk-Forward Validation | Repeated training and testing across chronological market periods |
| Bootstrap Analysis | Statistical examination of differences in out-of-sample Sharpe ratios |
| Sensitivity Analysis | Comparison across lookback periods, transaction costs and weight constraints |
| Black–Scholes Pricing | Analytical European option pricing |
| Monte Carlo Simulation | Simulation-based option valuation and convergence analysis |
| Protective Put Hedging | Comparison of hedged and unhedged portfolio performance |
| Reproducible Pipeline | Centralised configuration, metadata and output checksums |
| Automated Testing | Unit tests covering core functionality and analytical components |

---

## 4. Portfolio Strategies

The framework compares three portfolio construction approaches.

### 4.1 Equal Weight Portfolio

The equal-weight strategy assigns the same initial allocation to every ETF in the selected universe.

For \(N\) assets, each asset receives a weight of:

\[
w_i = \frac{1}{N}
\]

This strategy acts as a simple benchmark against which the optimisation-based portfolios can be evaluated.

### 4.2 Minimum Variance Portfolio

The minimum variance strategy attempts to minimise total portfolio variance.

\[
\min_w \quad w^T \Sigma w
\]

Subject to portfolio allocation constraints.

Where:

- \(w\) represents the vector of portfolio weights.
- \(\Sigma\) represents the covariance matrix of asset returns.

The objective is to construct a portfolio with lower estimated volatility, rather than to maximise expected returns.

### 4.3 Maximum Sharpe Ratio Portfolio

The maximum Sharpe strategy seeks to maximise risk-adjusted expected return.

\[
\max_w \quad
\frac{w^T\mu-r_f}{\sqrt{w^T\Sigma w}}
\]

Where:

- \(\mu\) represents expected asset returns.
- \(r_f\) represents the configured risk-free rate.
- \(\Sigma\) represents the covariance matrix.

The implementation uses constrained portfolio weights, including a maximum individual asset allocation of 50% in the principal configuration.

---

## 5. System Architecture

The project follows a modular Python architecture.

```text
Historical ETF Prices
        |
        v
Data Loading and Validation
        |
        v
Returns and Covariance Estimation
        |
        v
Portfolio Construction and Optimisation
        |
        v
Backtesting and Rebalancing
        |
        v
Performance and Risk Evaluation
        |
        +----------------------+
        |                      |
        v                      v
Sensitivity Analysis    Walk-Forward Validation
        |                      |
        +----------+-----------+
                   |
                   v
          Statistical Evaluation
                   |
                   v
          Options and Monte Carlo
                   |
                   v
            Put-Hedge Analysis
                   |
                   v
          Reports and Visualisations
```

The architecture separates data processing, financial calculations, optimisation, validation and reporting into independent modules.

This makes the project easier to test, extend and maintain.

---

## 6. Research Methodology

### 6.1 Dataset and ETF Universe

The primary research universe consists of eight Indian ETFs:

| ETF Symbol | Broad Exposure |
|---|---|
| NIFTYBEES.NS | Nifty 50 |
| JUNIORBEES.NS | Nifty Next 50 |
| BANKBEES.NS | Banking |
| PSUBNKBEES.NS | Public Sector Banks |
| CPSEETF.NS | Central Public Sector Enterprises |
| GOLDBEES.NS | Gold |
| LIQUIDBEES.NS | Liquid / Money Market |
| CONSUMBEES.NS | Consumption |

The configured historical research period is:

- Start date: 1 January 2015
- End date: 31 December 2024
- Trading-day convention: 252 days per year

The project uses a split-adjusted historical price dataset. The raw data and its validation procedures are maintained separately from the analytical modules.

### 6.2 Return and Risk Estimation

Historical ETF prices are converted into returns for portfolio analysis.

The framework uses:

- Historical return estimates.
- Covariance matrices.
- Annualised volatility.
- Portfolio-level return and risk calculations.
- Risk contribution analysis.

Covariance estimation is important because portfolio risk depends not only on individual asset volatility but also on how assets move relative to one another.

### 6.3 Backtesting

The backtesting framework evaluates portfolio performance over historical observations.

Principal configuration:

| Parameter | Value |
|---|---:|
| Trading days per year | 252 |
| Lookback period | 252 trading days |
| Rebalancing interval | 21 trading days |
| Maximum asset weight | 50% |
| Transaction cost | 10 basis points |

Portfolio weights are estimated using the available historical information and applied according to the backtesting process.

Transaction costs are incorporated to examine the impact of portfolio turnover on realised strategy performance.

### 6.4 Performance Metrics

The project evaluates strategies using:

- **CAGR:** Compound Annual Growth Rate.
- **Annualised Volatility:** Annualised standard deviation of returns.
- **Sharpe Ratio:** Excess return relative to portfolio volatility.
- **Maximum Drawdown:** Largest observed peak-to-trough decline.
- **Turnover:** Measure of portfolio trading activity.

No single metric is treated as sufficient to judge a strategy.

### 6.5 Efficient Frontier

The efficient frontier analysis examines the relationship between expected portfolio return and estimated portfolio risk.

It provides a visual representation of feasible portfolio combinations and helps examine the trade-off between risk and return.

### 6.6 Risk Contribution Analysis

The project examines how individual ETF holdings contribute to total portfolio volatility.

This is important because equal capital allocation does not necessarily result in equal risk allocation.

### 6.7 Covariance Stability

Covariance estimates can change across different historical periods.

The project compares covariance behaviour across historical windows and evaluates the numerical conditioning of covariance estimates.

The analysis also examines covariance shrinkage as a way to improve numerical stability.

### 6.8 Sensitivity Analysis

The framework tests how portfolio results change under different assumptions.

The principal sensitivity dimensions are:

| Parameter | Tested Values |
|---|---|
| Lookback period | 126, 252, 504 trading days |
| Transaction costs | 0, 10, 50 basis points |
| Maximum asset weight | 25%, 50%, 75% |

This produces 27 parameter configurations.

The purpose is to determine whether strategy conclusions remain consistent when important assumptions change.

---

## 7. Options Pricing and Monte Carlo Simulation

The project extends portfolio research into derivatives valuation.

### 7.1 Black–Scholes Model

The Black–Scholes model is implemented for European option pricing.

For a European call option:

\[
C = S_0N(d_1)-Ke^{-rT}N(d_2)
\]

For a European put option:

\[
P = Ke^{-rT}N(-d_2)-S_0N(-d_1)
\]

Where:

- \(S_0\): Current underlying asset price.
- \(K\): Strike price.
- \(r\): Risk-free interest rate.
- \(T\): Time to maturity.
- \(N(\cdot)\): Standard normal cumulative distribution function.

The implementation provides an analytical pricing benchmark.

### 7.2 Monte Carlo Option Pricing

Monte Carlo simulation estimates option values by generating multiple possible future underlying asset prices under a specified stochastic model.

The simulated terminal prices are used to calculate option payoffs, which are discounted to estimate present value.

The project evaluates pricing convergence using different simulation sizes:

- 10,000 paths
- 100,000 paths
- 1,000,000 paths

The simulated estimates are compared with the analytical Black–Scholes result.

### 7.3 Convergence Analysis

The convergence experiment examines how the Monte Carlo pricing estimate changes as the number of simulation paths increases.

It also records the standard error and absolute pricing difference relative to the analytical benchmark.

---

## 8. Protective Put Hedging

A protective put is a risk-management strategy that combines an underlying asset exposure with a put option.

The put option provides a theoretical downside payoff below its strike price, while the underlying exposure retains potential upside.

The project compares three portfolio strategies in both unhedged and protective-put configurations:

- Equal Weight
- Minimum Variance
- Maximum Sharpe

The comparison examines:

- CAGR.
- Annualised volatility.
- Sharpe ratio.
- Maximum drawdown.

The purpose is to investigate whether the addition of theoretical downside protection changes portfolio risk characteristics.

The hedge implementation is a simplified portfolio-NAV put proxy. It is a research model, not a complete exchange-traded options execution simulator.

---

## 9. Validation and Reproducibility

A central objective of Quant Portfolio Lab is to make its research process repeatable and inspectable.

### 9.1 Walk-Forward Validation

The project uses chronological walk-forward validation rather than relying exclusively on performance measured over the same data used for portfolio estimation.

The configured validation design includes:

- A training history of 504 trading days.
- A testing period of 126 trading days.
- A configured split date of 31 December 2021.

The principal out-of-sample evaluation begins in January 2022.

The reported walk-forward results use five complete 126-trading-day test blocks, covering 630 test observations through 20 August 2024. The remaining 88 observations in the configured holdout period are not included in those five complete blocks.

### 9.2 Bootstrap Sharpe Comparison

The project uses block bootstrap resampling to examine uncertainty in the difference between out-of-sample Sharpe ratios.

The configured bootstrap uses:

- Block length: 21 trading days.
- Resamples: 1,000.
- Random seed: 42.

This helps assess whether an observed Sharpe ratio difference is supported by the resampled distribution.

### 9.3 Automated Tests

The project includes automated tests for data processing, portfolio construction, optimisation, backtesting, risk calculations, options pricing, Monte Carlo simulation, hedging and validation.

The recorded project test result is:

**154 tests passed.**

Run the test suite using:

```powershell
python -m pytest -q
```

### 9.4 Reproducible Pipeline

The project includes a central execution script:

```powershell
python scripts/run_pipeline.py
```

The pipeline runs the configured analysis scripts and generates run metadata.

The metadata process records:

- A copy of the project configuration.
- Dataset and configuration hashes.
- Output checksums.
- A Git commit identifier when supplied.

Two consecutive pipeline runs produced identical checksums across 30 output files under the same local data, configuration and environment.

This demonstrates repeatability under those conditions, rather than independent replication across different environments or proof of predictive validity.

---

## 10. Key Research Findings

The following results are from the recorded project runs. They are historical research findings, not forecasts.

### 10.1 Full-Sample Backtest

| Strategy | CAGR | Volatility | Sharpe Ratio | Maximum Drawdown |
|---|---:|---:|---:|---:|
| Equal Weight | 14.91% | 12.68% | 0.531 | -29.02% |
| Minimum Variance | 9.14% | 4.75% | 0.185 | -9.99% |
| Maximum Sharpe | 16.26% | 12.78% | 0.618 | -15.77% |

The maximum Sharpe portfolio produced the highest full-sample CAGR and Sharpe ratio among the three strategies in this run.

The minimum variance portfolio had substantially lower volatility and a shallower maximum drawdown, but also lower returns.

### 10.2 Walk-Forward Out-of-Sample Results

| Strategy | CAGR | Volatility | Sharpe Ratio | Maximum Drawdown |
|---|---:|---:|---:|---:|
| Equal Weight | 27.75% | 11.44% | 1.502 | -11.46% |
| Minimum Variance | 12.57% | 4.61% | 0.861 | -4.08% |
| Maximum Sharpe | 35.58% | 16.10% | 1.477 | -12.82% |

The maximum Sharpe strategy produced the highest out-of-sample CAGR in this evaluation, while the equal-weight strategy produced a slightly higher Sharpe ratio.

The minimum variance strategy had the lowest volatility and shallowest drawdown.

These results illustrate why return, volatility and drawdown should be evaluated together rather than using CAGR alone.

### 10.3 Sensitivity Analysis

Across the 27 tested parameter configurations:

- Maximum Sharpe outperformed equal weight in 24 configurations under the recorded comparison.
- Minimum variance had a shallower maximum drawdown in all 27 configurations.

The results indicate that strategy rankings are sensitive to the assumptions used and should not be treated as universal.

### 10.4 Bootstrap Analysis

The recorded bootstrap Sharpe difference was approximately:

- Estimated difference: -0.198
- 90% confidence interval: [-0.768, 0.335]

Because the interval includes zero, the analysis does not establish a statistically significant difference at that interval level.

The bootstrap comparison uses its own out-of-sample return sample and should not be confused with the five-block walk-forward results.

### 10.5 Monte Carlo Convergence

The analytical Black–Scholes call price in the recorded experiment was approximately 12.2832.

| Monte Carlo Paths | Estimated Price | Standard Error | Absolute Difference |
|---:|---:|---:|---:|
| 10,000 | 12.1754 | 0.1570 | 0.1078 |
| 100,000 | 12.2484 | 0.0497 | 0.0348 |
| 1,000,000 | 12.2854 | 0.0157 | 0.0022 |

The estimates approached the analytical benchmark as the simulation size increased in this experiment.

### 10.6 Protective Put Comparison

| Strategy | Unhedged CAGR | Hedged CAGR | Unhedged Volatility | Hedged Volatility |
|---|---:|---:|---:|---:|
| Equal Weight | 14.91% | 15.24% | 12.68% | 10.36% |
| Minimum Variance | 9.14% | 9.12% | 4.75% | 4.68% |
| Maximum Sharpe | 16.26% | 15.88% | 12.78% | 11.24% |

In the recorded experiment, the protective put proxy reduced volatility and maximum drawdown for all three strategies.

The effect on CAGR differed by strategy. These results are specific to the assumptions and simplified hedge implementation used.

---

## 11. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core implementation |
| NumPy | Numerical calculations |
| pandas | Historical financial data processing |
| SciPy | Statistical and optimisation routines |
| Matplotlib | Charts and visualisations |
| PyYAML | Centralised configuration |
| yfinance | Historical market data retrieval |
| pytest | Automated testing |
| python-docx | Automated report generation |
| VS Code | Development environment |

---

## 12. Project Structure

```text
Quant-Portfolio-Lab/
│
├── configs/
│   └── project.yaml
│
├── data/
│   └── raw/
│       ├── indian_etf_prices.csv
│       └── indian_etf_prices_after_split_fix.csv
│
├── docs/
│   ├── LIMITATIONS.md
│   └── SESSION_LOG.md
│
├── notebooks/
│
├── reports/
│   ├── Quant_Portfolio_Lab_Final_Report.docx
│   └── output/
│       ├── CSV analysis results
│       ├── PNG figures
│       ├── run_config.yaml
│       ├── run_metadata.json
│       └── output_checksums.json
│
├── scripts/
│   ├── run_pipeline.py
│   ├── save_run_metadata.py
│   ├── generate_final_report.py
│   ├── session26_figures.py
│   └── analysis and validation scripts
│
├── src/
│   └── portfolio_lab/
│       ├── backtest.py
│       ├── backtest_metrics.py
│       ├── backtest_strategies.py
│       ├── bootstrap.py
│       ├── config.py
│       ├── covariance.py
│       ├── data.py
│       ├── hedging.py
│       ├── monte_carlo.py
│       ├── optimize.py
│       ├── options.py
│       ├── portfolio.py
│       ├── returns.py
│       ├── risk.py
│       ├── sensitivity.py
│       └── validate.py
│
├── tests/
│   └── automated test suite
│
├── .gitignore
├── pyproject.toml
└── README.md
```

---

## 13. Installation and Setup

### Prerequisites

- Python 3.13 recommended for the recorded development environment.
- pip.
- Git, if cloning the repository through the command line.
- A code editor such as Visual Studio Code.

### Clone the repository

### Create a virtual environment

**Windows PowerShell:**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### Install the project

```powershell
python -m pip install --upgrade pip
pip install -e .
```

If you intend to run the automated tests:

```powershell
pip install pytest
```

The package configuration is maintained in `pyproject.toml`.

---

## 14. Running the Project

Run commands from the project root with the virtual environment activated.

### Run the complete analysis pipeline

```powershell
python scripts/run_pipeline.py
```

### Run automated tests

```powershell
python -m pytest -q
```

### Run individual analysis scripts

Examples:

```powershell
python scripts/compare_backtest_strategies.py
python scripts/efficient_frontier.py
python scripts/bootstrap_sharpe.py
python scripts/walk_forward.py
python scripts/sensitivity.py
python scripts/covariance_stability.py
```

### Run options and hedging experiments

```powershell
python scripts/monte_carlo_convergence.py
python scripts/compare_hedged_strategies.py
```

### Generate the final report

```powershell
python scripts/generate_final_report.py
```

### Record run metadata

```powershell
python scripts/save_run_metadata.py
```

The central configuration file is:

```text
configs/project.yaml
```

Important parameters such as the ETF universe, research dates, transaction costs, rebalancing interval, portfolio weight cap, risk-free rate and validation settings are maintained there.

---

## 15. Outputs and Visualisations

The project generates analytical CSV files and visualisations under:

```text
reports/output/
```

### Performance and Portfolio Analysis

- Portfolio growth comparisons.
- Strategy performance tables.
- Efficient frontier.
- Drawdown analysis.
- Walk-forward growth comparison.
- Risk contribution analysis.
- Covariance stability results.

### Sensitivity and Statistical Analysis

- Sensitivity grid.
- Sensitivity conclusions.
- Transaction-cost scenarios.
- Bootstrap Sharpe differences.
- Walk-forward performance metrics.

### Options and Hedging

- Monte Carlo convergence results.
- Hedged versus unhedged strategy comparison.
- Hedged strategy growth.
- Hedged strategy drawdowns.

### Reproducibility Records

- `run_config.yaml`
- `run_metadata.json`
- `output_checksums.json`

The final research report is generated at:

```text
reports/Quant_Portfolio_Lab_Final_Report.docx
```

---

## 16. Limitations and Assumptions

Quant Portfolio Lab is an educational quantitative research framework. Its outputs depend on historical data, modelling assumptions and implementation choices.

Important limitations include:

1. **Historical data:** Historical performance does not guarantee future results. Data quality, adjustments and missing observations can affect findings.
2. **ETF universe:** The research uses a limited universe of eight Indian ETFs and does not represent the entire Indian financial market.
3. **Risk-free rate:** A fixed 8.31% annual risk-free rate is used as a starting-date proxy based on a 91-day Government of India Treasury Bill auction dated 31 December 2014. It is not a time-varying risk-free series.
4. **Expected returns and covariance:** Optimisation depends on estimates that can be unstable and sensitive to the selected historical window.
5. **Transaction costs:** The configured transaction-cost model is simplified and does not capture every real-world trading expense.
6. **Walk-forward coverage:** The reported five complete test blocks cover 630 observations through 20 August 2024. The remaining 88 observations in the holdout period are not included in those complete blocks.
7. **Bootstrap inference:** Bootstrap results depend on the resampling design and the return sample used.
8. **Options modelling:** Black–Scholes and Monte Carlo experiments rely on simplifying assumptions about the underlying price process and market conditions.
9. **Protective put proxy:** The hedge is modelled using a theoretical portfolio-NAV put approximation, not a fully executable exchange-traded options strategy. Contract sizing, bid–ask spreads, liquidity, taxes and all option transaction costs are not fully modelled.
10. **Reproducibility:** Identical checksums across repeated local runs establish repeatability under the recorded environment and inputs, not independent replication or predictive validity.

For a more detailed discussion, see [`docs/LIMITATIONS.md`](docs/LIMITATIONS.md).

---

## 17. Future Improvements

Potential extensions include:

- Expanding the ETF universe across additional Indian market segments.
- Incorporating a time-varying risk-free rate series.
- Adding alternative portfolio optimisation objectives.
- Evaluating additional covariance estimation techniques.
- Extending walk-forward validation to use all remaining holdout observations.
- Modelling more realistic execution costs and market frictions.
- Incorporating realistic exchange-traded option contract specifications.
- Testing alternative hedge frequencies and strike-selection rules.
- Adding regime-based portfolio analysis.
- Comparing performance across different market environments.
- Developing an interactive portfolio research dashboard.

These are potential future research directions, not features claimed as currently implemented.

---

## 18. Disclaimer

Quant Portfolio Lab is an academic and educational quantitative finance research project.

It is intended to demonstrate financial modelling, portfolio optimisation, backtesting, statistical analysis, derivatives pricing and risk-management techniques.

It is **not** an investment advisory service, trading system, brokerage platform or recommendation to buy or sell any financial instrument.

All reported results are based on historical data and specified model assumptions. Actual investment outcomes may differ materially due to market movements, execution costs, liquidity, taxes and other factors.

Users should independently verify data, assumptions and results before applying any methodology to real financial decisions.

---

## Project Status

**Research implementation:** Modules 1–8  
**Portfolio strategies:** Implemented  
**Options and Monte Carlo:** Implemented  
**Protective put analysis:** Implemented  
**Walk-forward and sensitivity analysis:** Implemented  
**Automated tests:** 154 passed in the recorded run  
**Final research report:** Generated  
**Reproducibility pipeline:** Implemented and locally checked  

**Quant Portfolio Lab — From Portfolio Construction to Risk-Aware Quantitative Research.**
