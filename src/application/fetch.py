"""Fetch orchestration: concurrent symbol fetching with retries."""
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

from config import TARGET_DATES
from infrastructure.market_data import fetch_binance, fetch_yahoo, fetch_coingecko, get_closest


def _fetch_one(label, source, sym):
    """Fetch a single symbol with 3 retries, return (label, closes_dict)."""
    for attempt in range(3):
        if source == "binance":
            data = fetch_binance(sym)
        elif source == "yahoo":
            data = fetch_yahoo(sym)
        elif source == "coingecko":
            data = fetch_coingecko(sym)
        else:
            data = None

        if data is not None:
            closes = {}
            for dt in TARGET_DATES:
                closes[dt] = get_closest(data, dt)
            return (label, closes)

        if attempt < 2:
            time.sleep((attempt + 1) * 3)

    return (label, {d: None for d in TARGET_DATES})


def fetch_all(symbols):
    n = len(symbols)
    results = {}
    done = 0

    with ThreadPoolExecutor(max_workers=3) as executor:
        futures = {executor.submit(_fetch_one, label, source, sym): label
                   for label, source, sym in symbols}

        for future in as_completed(futures):
            label, closes = future.result()
            results[label] = closes
            done += 1
            v0 = closes[TARGET_DATES[0]]
            status = f"OK (当日收={v0})" if v0 is not None else "FAILED"
            print(f"[{done}/{n}] {label} ... {status}", flush=True)

    return results
