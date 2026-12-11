# Quant Portfolio Lab — Limitations

## 1. Purpose and scope

Quant Portfolio Lab is an educational quantitative-finance research project. Its outputs are historical experiments and model demonstrations, not investment advice or recommendations to buy or sell financial instruments.

## 2. Historical data limitations

- The analysis uses a selected universe of eight Indian ETFs over the 2015–2024 period.
- Results depend on the selected instruments, available historical observations and the prepared dataset.
- Historical performance does not guarantee future performance.
- The analysis period may not represent all possible market regimes or future market conditions.

## 3. Risk-free rate assumption

The project uses a fixed annual risk-free rate of 8.31%, based on the cut-off yield of a 91-day Government of India Treasury Bill auction dated 31 December 2014.

This is a starting-date proxy applied consistently throughout the sample. It is not a time-varying daily risk-free return series. Sharpe ratios should therefore be interpreted in light of this simplifying assumption.

## 4. Portfolio optimisation limitations

- Optimisation results depend on estimated returns, covariance matrices and configured constraints.
- Small changes in inputs or assumptions can produce materially different portfolio weights.
- A maximum-Sharpe portfolio may concentrate its allocation in a small number of ETFs.
- The Maximum Sharpe strategy displayed substantially higher historical turnover than the other strategies.
- Historical optimisation results do not establish that the resulting weights will remain optimal.

## 5. Backtesting and transaction costs

- Backtests are simulations based on historical data and configured execution assumptions.
- Transaction costs are represented using simplified basis-point assumptions.
- Actual brokerage, taxes, bid-ask spreads, market impact, slippage and liquidity constraints may differ.
- The results should not be interpreted as guaranteed executable portfolio performance.

## 6. Out-of-sample validation

The walk-forward evaluation uses five complete 126-trading-day test blocks, covering 3 January 2022 to 20 August 2024. The final 88 observations in the dataset are not included in those five complete blocks.

The walk-forward results and bootstrap comparison use different out-of-sample return samples. They are related robustness analyses, but they should not be treated as identical tests.

The bootstrap Sharpe-difference interval includes zero. Therefore, the analysis does not establish a statistically significant difference in Sharpe performance under that test.

## 7. Sensitivity and covariance analysis

The sensitivity analysis evaluates a finite set of lookback periods, transaction costs and maximum-weight caps. Its findings apply to the tested configurations and do not prove that a strategy will outperform under all possible settings.

Covariance shrinkage reduced the condition number in the yearly windows examined. Improved numerical conditioning does not, by itself, prove improved forecasting accuracy or future portfolio performance.

## 8. Option pricing and hedging

The Black–Scholes and Monte Carlo modules demonstrate theoretical option pricing concepts.

The protective-put comparison uses a theoretical portfolio-NAV proxy. It does not fully model:

- Actual exchange-traded option contract sizing.
- Real-world option availability and liquidity.
- Bid-ask spreads and market impact.
- Brokerage, taxes and all execution costs.
- All practical constraints involved in maintaining and rolling a hedge.

The hedging results should not be interpreted as evidence of executable real-world hedge returns.

## 9. Reproducibility

The project pipeline was executed twice using the same frozen dataset, configuration and local environment. The generated output checksums matched across the two runs.

This demonstrates repeatability under the tested environment and inputs. It does not independently validate the source data, assumptions, methodology or future performance.

## 10. Intended use

This project is intended for educational purposes, quantitative-finance experimentation and research workflow demonstration. It is not financial advice, a live trading system or a guarantee of investment performance.