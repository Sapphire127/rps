#!/usr/bin/env python3
"""Entry point: fetch crypto close prices and compute RPS rankings."""
import os
import time

from config import TARGET_DATES, filename_date
from domain.symbol import parse_symbols
from domain.ranking import calc_returns, compute_top_analysis
from application.fetch import fetch_all
from interfaces.output import format_quote, format_top


def main():
    t0 = time.time()
    symbols = parse_symbols()
    print(f"Fetching {len(symbols)} symbols...\n")
    results = fetch_all(symbols)

    ok_count = sum(1 for v in results.values() if v[TARGET_DATES[0]] is not None)
    elapsed = time.time() - t0
    print(f"\nDone: {ok_count}/{len(symbols)} symbols fetched successfully. ({elapsed:.1f}s)")

    fdate = filename_date()
    script_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

    # 1. Write quote
    quote_dir = os.path.join(script_dir, "output", "quote")
    os.makedirs(quote_dir, exist_ok=True)
    quote_path = os.path.join(quote_dir, f"quote{fdate}.txt")
    quote_output = format_quote(results, symbols)
    with open(quote_path, "w") as f:
        f.write(quote_output + "\n")
    print(f"Quote data written to {quote_path}")

    # 2. Compute RPS and write top
    returns = calc_returns(results)
    analysis = compute_top_analysis(returns)
    top_dir = os.path.join(script_dir, "output", "top")
    os.makedirs(top_dir, exist_ok=True)
    top_path = os.path.join(top_dir, f"top{fdate}.txt")
    top_output = format_top(analysis)
    with open(top_path, "w") as f:
        f.write(top_output + "\n")
    print(f"Top analysis written to {top_path}")


if __name__ == "__main__":
    main()
