# Session 1: Price Data Validation

## What I built
- Set up the project folders, virtual environment, package configuration, and Git ignore rules.
- Added price-data validation in `src/portfolio_lab/data.py`.
- Added a CSV loader that reads a price file, sorts dates, and validates the data.
- Wrote tests for valid prices, invalid prices, date ordering, CSV loading, and synthetic price generation.

## What I checked
- The CSV with a missing price was rejected with: `Prices must not contain missing values.`
- The CSV with a zero price was rejected with: `All prices must be positive.`
- The CSV with dates out of order loaded successfully and printed rows in date order.
- The CSV with text in a price field was rejected with: `All prices must be numeric.`
- The covariance helper test checks the off-diagonal value against `0.00006`. I temporarily changed the calculation to confirm the test fails when the correlation is omitted, then restored the correct calculation.

## Test result
- `python -m pytest`: 16 passed.
