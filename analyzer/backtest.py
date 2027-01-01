"""Score saved BULLISH/BEARISH signals against later closing prices."""
import json
from datetime import date, datetime
from pathlib import Path

import pandas as pd
import yfinance as yf


def load_signals(folder="outputs") -> list[dict]:
    rows, seen = [], set()
    for path in sorted(Path(folder).glob("market_analysis_*.json")):  # oldest first
        day = datetime.strptime(path.stem[-15:-7], "%Y%m%d").date()
        for a in json.loads(path.read_text(encoding="utf-8"))["analyses"]:
            if a["market_direction"] == "NEUTRAL":
                continue
            for t in a["trades"]:
                key = (a["title"], t["ticker"])
                if key not in seen:  # reruns must not count twice
                    seen.add(key)
                    rows.append({"date": day, "title": a["title"], "ticker": t["ticker"],
                                 "direction": a["market_direction"]})
    return rows


def closes(ticker: str) -> pd.Series:
    s = yf.Ticker(ticker).history(period="1y")["Close"].dropna()
    s.index = s.index.date
    return s[s.index < date.today()]  # skip today's unfinished bar


def backtest(signals, price_fn=closes, horizons=(1, 5)) -> pd.DataFrame:
    rows, cache = [], {}
    for sig in signals:
        if sig["ticker"] not in cache:
            cache[sig["ticker"]] = price_fn(sig["ticker"])
        # enter at the first close AFTER the signal date, to avoid look-ahead
        later = cache[sig["ticker"]][lambda s: s.index > sig["date"]]
        for h in horizons:
            if len(later) > h:
                move = later.iloc[h] / later.iloc[0] - 1
                signed = move if sig["direction"] == "BULLISH" else -move
                rows.append({**sig, "days": h, "return": signed,
                             "hit": signed > 0, "up": move > 0})
    return pd.DataFrame(rows)


def summarize(results: pd.DataFrame) -> pd.DataFrame:
    return results.groupby("days").agg(
        signals=("hit", "size"), hit_rate=("hit", "mean"),
        always_up_rate=("up", "mean"), avg_return=("return", "mean")).reset_index()


if __name__ == "__main__":
    results = backtest(load_signals())
    if results.empty:
        print("Nothing to score yet: needs BULLISH/BEARISH signals several trading days old.")
    else:
        print(summarize(results).to_string(index=False))
