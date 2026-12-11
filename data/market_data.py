import pandas as pd
import yfinance as yf

DEMO_SYMBOLS = ["RELIANCE.NS", "TCS.NS", "INFY.NS", "AAPL", "MSFT"]


def get_market_data(symbol: str, period: str = "1y", interval: str = "1d") -> dict:
    """Fetch historical prices. Clearly labels deterministic demo fallback data."""
    if interval not in {"1d", "1wk", "1mo"}:
        raise ValueError("interval must be one of: 1d, 1wk, 1mo")

    try:
        hist = yf.Ticker(symbol).history(
            period=period, interval=interval, auto_adjust=True
        )
        if not hist.empty and "Close" in hist.columns:
            df = hist.reset_index()
            date_col = "Datetime" if "Datetime" in df.columns else "Date"
            df = df.rename(columns={date_col: "Date"})
            df = df[["Date", "Close", "Volume"]].copy()
            df["Date"] = pd.to_datetime(df["Date"], utc=True).dt.tz_convert(None)
            df = df.dropna(subset=["Close"]).reset_index(drop=True)
            if not df.empty:
                first, last = float(df["Close"].iloc[0]), float(df["Close"].iloc[-1])
                change = ((last - first) / first * 100) if first else None
                return {
                    "data": df,
                    "latest_close": last,
                    "change_pct": change,
                    "summary": (
                        f"{symbol}: latest available close {last:.2f}; "
                        f"change over selected period {change:+.2f}%; "
                        f"frequency {interval}."
                    ),
                    "source": "Yahoo Finance historical data",
                    "is_demo": False,
                }
    except Exception as exc:
        error_note = f"{type(exc).__name__}: {exc}"
    else:
        error_note = "No data returned for this symbol/period/interval."

    # Deterministic sample data is for testing only, never a market quote.
    periods = {"1mo": 22, "3mo": 65, "6mo": 130, "1y": 252, "2y": 504, "5y": 1260}
    count = periods.get(period, 252)
    seed = sum(ord(ch) for ch in symbol) % 37
    if interval == "1wk":
        dates = pd.date_range(end=pd.Timestamp.today().normalize(), periods=min(count // 5, 260), freq="W-FRI")
    elif interval == "1mo":
        dates = pd.date_range(end=pd.Timestamp.today().normalize(), periods=min(count // 21, 60), freq="M")
    else:
        dates = pd.bdate_range(end=pd.Timestamp.today().normalize(), periods=count)
    if len(dates) == 0:
        dates = pd.DatetimeIndex([pd.Timestamp.today().normalize()])
    values = [100.0 + seed]
    for i in range(1, len(dates)):
        movement = (((i * 7 + seed) % 13) - 6) / 1000
        values.append(values[-1] * (1 + movement))
    df = pd.DataFrame({"Date": dates, "Close": values, "Volume": [0] * len(dates)})
    first, last = float(df["Close"].iloc[0]), float(df["Close"].iloc[-1])
    change = ((last - first) / first * 100) if first else None
    return {
        "data": df,
        "latest_close": last,
        "change_pct": change,
        "summary": (
            f"{symbol}: DEMO DATA only; simulated close {last:.2f}; "
            f"simulated period change {change:+.2f}%; frequency {interval}."
        ),
        "source": "Simulated demo data (not market prices)",
        "is_demo": True,
        "fallback_reason": error_note,
    }
