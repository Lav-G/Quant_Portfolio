import pandas as pd

from scripts import download_prices


def make_prices():
    dates = pd.bdate_range("2024-01-01", periods=3, name="Date")
    return pd.DataFrame(
        {
            ticker: [100.0 + number, 101.0 + number, 102.0 + number]
            for number, ticker in enumerate(download_prices.TICKERS)
        },
        index=dates,
    )


def test_existing_csv_cache_loads_without_downloading(tmp_path, monkeypatch):
    prices = make_prices()
    cache_path = tmp_path / "cached_prices.csv"
    prices.to_csv(cache_path, index_label="Date")

    def unexpected_download(**kwargs):
        raise AssertionError("The existing cache should prevent a download.")

    monkeypatch.setattr(download_prices, "download_raw_prices", unexpected_download)

    loaded = download_prices.get_prices(cache_path=cache_path)

    pd.testing.assert_frame_equal(loaded, prices, check_freq=False)


def test_fake_download_runs_once_then_second_call_uses_cache(tmp_path, monkeypatch):
    dates = pd.bdate_range("2024-01-01", periods=4, name="Date")
    values = {}
    for ticker_number, ticker in enumerate(download_prices.TICKERS):
        values[("Close", ticker)] = [
            100.0 + ticker_number,
            101.0 + ticker_number,
            102.0 + ticker_number,
            103.0 + ticker_number,
        ]
        values[("Open", ticker)] = [
            99.0 + ticker_number,
            100.0 + ticker_number,
            101.0 + ticker_number,
            102.0 + ticker_number,
        ]
    raw = pd.DataFrame(
        values,
        index=dates,
    )
    raw.columns = pd.MultiIndex.from_tuples(
        raw.columns,
        names=["Price", "Ticker"],
    )
    raw.loc[dates[1], ("Close", download_prices.TICKERS[0])] = float("nan")
    calls = []

    def fake_download(tickers, start, end):
        calls.append((tickers, start, end))
        return raw.copy()

    monkeypatch.setattr(download_prices, "download_raw_prices", fake_download)
    cache_path = tmp_path / "downloaded_prices.csv"

    first = download_prices.get_prices(cache_path=cache_path)
    second = download_prices.get_prices(cache_path=cache_path)

    assert len(calls) == 1
    assert first.shape == (3, 8)
    assert first.index.equals(dates[[0, 2, 3]])
    assert first.columns.tolist() == download_prices.TICKERS
    assert first.notna().all().all()
    pd.testing.assert_frame_equal(second, first, check_freq=False)
