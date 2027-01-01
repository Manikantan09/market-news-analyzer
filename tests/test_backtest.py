from datetime import date

import pandas as pd

from analyzer.backtest import backtest


def test_backtest_enters_after_signal_date():
    prices = pd.Series([50.0, 100.0, 90.0], index=[date(2027, 1, d) for d in (4, 5, 6)])
    signal = {"date": date(2027, 1, 4), "ticker": "X", "direction": "BEARISH", "title": "t"}
    r = backtest([signal], price_fn=lambda _: prices, horizons=(1,))
    assert round(r["return"][0], 2) == 0.10 and r["hit"][0]
