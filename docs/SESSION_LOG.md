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
### Session 3: Data quality follow-up

**2019 ETF splits and Yahoo price correction**

NSE’s split notice lists a 10-for-1 split effective December 19, 2019 for NIFTYBEES, BANKBEES, and PSUBNKBEES, and a 100-for-1 split for GOLDBEES. The NSE archive CSVs I downloaded confirmed the following closing prices for BANKBEES, PSUBNKBEES, and GOLDBEES:

| ETF | Dec 18 | Dec 19 | Dec 20 | Dec 23 |
|---|---:|---:|---:|---:|
| BANKBEES | 3,286.95 | 329.51 | 330.91 | 330.71 |
| PSUBNKBEES | 276.32 | 27.72 | 28.30 | 27.82 |
| GOLDBEES | 3,359.60 | 33.55 | 33.65 | 33.65 |

NIFTYBEES was checked against a secondary transcription of NSE historical rows: 1,292.54, 130.20, 130.34, and 129.93 on those dates. I did not download a direct NSE CSV for NIFTYBEES.

Yahoo’s split history records the split ratios. Its downloaded prices were under-scaled on Dec 19 and Dec 20, then returned to the normal scale by Dec 23. I added `correct_known_split_anomalies` to multiply only those two dates by the documented split factors. I did not rescale the earlier history.

**Audit results**

After the correction, `python -m scripts.audit_prices` reported no daily log returns above the 0.20 threshold.

The complete-row policy dropped 126 dates because of missing CONSUMBEES prices, leaving 2,342 rows and eight ETF columns. CONSUMBEES gaps are scattered from Feb 2015 through Nov 2024, rather than one continuous outage. GOLDBEES and LIQUIDBEES each had one missing cell; those dates were already removed by the complete-row policy.

Yahoo’s split history showed no split records from 2015 through 2024 for JUNIORBEES, CPSEETF, LIQUIDBEES, or CONSUMBEES.

The cleaned cache contains Jan 1 data for 2015, 2018, 2019, 2020, 2021, and 2024. NSE holiday calendars do not list those dates as trading holidays. Jan 1, 2016 appeared in the raw download but was dropped because at least one ETF price was missing.

Prices are in INR. The data is from Yahoo Finance through yfinance and is for learning and analysis; check the applicable data terms before redistributing it or using it commercially.
