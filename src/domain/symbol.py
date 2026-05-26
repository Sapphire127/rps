"""Symbol definitions and data-source routing (pure domain logic)."""
import os

_SYMBOL_FILE = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
    "input", "_Crypto_c8f4d.txt",
)


def parse_symbols():
    symbols = []
    with open(_SYMBOL_FILE) as f:
        raw = f.read()

    yahoo_map = {
        "OKX:OKBUSDT": "OKB-USD",
        "BYBIT:MNTUSDT": "MNT27075-USD",
        "BYBIT:HYPEUSDT": "HYPE32196-USD",
        "BINANCE:XMRUSDT.P": "XMR-USD",
    }

    coingecko_map = {
        "BYBIT:MONUSDT": "monad",
        "BYBIT:EDGEUSDT": "edgex",
    }

    for line in raw.strip().split("\n"):
        level, *items = line.strip().rstrip(",").split(",")
        for item in items:
            item = item.strip()
            if not item:
                continue

            if item in yahoo_map:
                symbols.append((item, "yahoo", yahoo_map[item]))
            elif item in coingecko_map:
                symbols.append((item, "coingecko", coingecko_map[item]))
            elif item.startswith("BINANCE:"):
                sym = item.split(":")[1].replace(".P", "")
                symbols.append((item, "binance", sym))
            elif item.startswith("BYBIT:"):
                sym = item.split(":")[1].replace("USDT", "")
                symbols.append((item, "yahoo", f"{sym}-USD"))
            elif item.startswith("OKX:"):
                sym = item.split(":")[1].replace("USDT", "")
                symbols.append((item, "yahoo", f"{sym}-USD"))
    return symbols
