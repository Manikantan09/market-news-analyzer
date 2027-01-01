"""Real prices, and trade levels computed in code (never by the LLM)."""
import yfinance as yf


def latest_price(ticker: str) -> float | None:
    try:
        history = yf.Ticker(ticker).history(period="5d")
        return float(history["Close"].dropna().iloc[-1])
    except Exception:
        return None  # unknown ticker or network error


def trade_plan(direction: str, price: float, target_pct=0.05, stop_pct=0.03) -> dict:
    sign = {"BULLISH": 1, "BEARISH": -1}.get(direction)
    if sign is None:
        return {"action": "HOLD"}
    return {"action": "BUY" if sign == 1 else "SHORT",
            "entry": round(price, 2),
            "target": round(price * (1 + sign * target_pct), 2),
            "stop": round(price * (1 - sign * stop_pct), 2)}
