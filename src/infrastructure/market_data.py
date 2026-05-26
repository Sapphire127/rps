"""Market data fetchers: Binance, Yahoo Finance, CoinGecko APIs."""
from datetime import datetime, timedelta, timezone

from config import TARGET_DATES
from infrastructure.http_client import fetch_with_retry


def _time_range(multiplier=1):
    """Return (start, end) covering TARGET_DATES with buffer, scaled by multiplier."""
    earliest = datetime.strptime(TARGET_DATES[-1], "%Y-%m-%d") - timedelta(days=5)
    latest = datetime.strptime(TARGET_DATES[0], "%Y-%m-%d") + timedelta(days=2)
    return int(earliest.timestamp() * multiplier), int(latest.timestamp() * multiplier)


def fetch_binance(symbol):
    start_ms, end_ms = _time_range(1000)
    url = f"https://data-api.binance.vision/api/v3/klines?symbol={symbol}&interval=1d&startTime={start_ms}&endTime={end_ms}&limit=200"
    data = fetch_with_retry(url, "binance")
    if not data or not isinstance(data, list):
        return None
    result = {}
    for c in data:
        dt = datetime.fromtimestamp(c[0] / 1000, tz=timezone.utc).strftime("%Y-%m-%d")
        result[dt] = float(c[4])
    return result


def fetch_yahoo(symbol):
    p1, p2 = _time_range()
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}?period1={p1}&period2={p2}&interval=1d"
    data = fetch_with_retry(url, "yahoo")
    if not data:
        return None
    try:
        r = data["chart"]["result"][0]
    except (KeyError, IndexError):
        return None
    ts_list = r.get("timestamp", [])
    closes = r["indicators"]["quote"][0]["close"]
    result = {}
    for ts, c in zip(ts_list, closes):
        if c is None:
            continue
        dt = datetime.fromtimestamp(ts, tz=timezone.utc).strftime("%Y-%m-%d")
        result[dt] = float(c)
    return result


def fetch_coingecko(coin_id):
    url = f"https://api.coingecko.com/api/v3/coins/{coin_id}/market_chart?vs_currency=usd&days=200"
    data = fetch_with_retry(url, "coingecko")
    if not data:
        return None
    prices = data.get("prices", [])
    if not prices:
        return None
    result = {}
    for ts_ms, price in prices:
        dt = datetime.fromtimestamp(ts_ms / 1000, tz=timezone.utc).strftime("%Y-%m-%d")
        result[dt] = float(price)
    return result


def get_closest(data, target_date):
    if target_date in data:
        return data[target_date]
    candidates = [(d, p) for d, p in data.items() if d <= target_date]
    if candidates:
        candidates.sort(key=lambda x: x[0], reverse=True)
        return candidates[0][1]
    return None
