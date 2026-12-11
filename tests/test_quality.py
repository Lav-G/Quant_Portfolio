import numpy as np
import pandas as pd

from portfolio_lab.data import flag_large_moves


def test_flags_tenfold_drop_and_reversal():
    dates = pd.bdate_range("2019-12-18", periods=4, name="Date")
    prices = pd.DataFrame(
        {"TEST": [100.0, 10.0, 100.0, 101.0]},
        index=dates,
    )

    flagged = flag_large_moves(prices, threshold=0.20)

    assert flagged["Date"].tolist() == [dates[1], dates[2]]
    assert flagged["Ticker"].tolist() == ["TEST", "TEST"]
    np.testing.assert_allclose(
        flagged["Log_Return"].to_numpy(),
        [-np.log(10.0), np.log(10.0)],
    )