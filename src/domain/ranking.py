"""Return calculation and RPS multi-period ranking (pure domain logic)."""
from config import TARGET_DATES


def calc_returns(results):
    """Calculate returns for 3 periods: 20d, 60d, 180d."""
    d0, d20, d60, d180 = TARGET_DATES
    returns = []
    for label, closes in results.items():
        p0 = closes.get(d0)
        p20 = closes.get(d20)
        p60 = closes.get(d60)
        p180 = closes.get(d180)

        r20 = ((p0 - p20) / p20 * 100) if (p0 is not None and p20 is not None and p20 != 0) else None
        r60 = ((p0 - p60) / p60 * 100) if (p0 is not None and p60 is not None and p60 != 0) else None
        r180 = ((p0 - p180) / p180 * 100) if (p0 is not None and p180 is not None and p180 != 0) else None

        returns.append((label, r20, r60, r180, closes))
    return returns


def compute_top_analysis(returns):
    """Find symbols consistently in top20 or bottom20 across all 3 periods."""
    valid = [(label, r20, r60, r180, closes) for label, r20, r60, r180, closes in returns
             if r20 is not None and r60 is not None and r180 is not None]

    ranked20 = sorted(valid, key=lambda x: x[1], reverse=True)
    ranked60 = sorted(valid, key=lambda x: x[2], reverse=True)
    ranked180 = sorted(valid, key=lambda x: x[3], reverse=True)

    n = len(valid)
    top_n = min(20, n)

    top20_20d = set(x[0] for x in ranked20[:top_n])
    top20_60d = set(x[0] for x in ranked60[:top_n])
    top20_180d = set(x[0] for x in ranked180[:top_n])

    bot20_20d = set(x[0] for x in ranked20[-top_n:])
    bot20_60d = set(x[0] for x in ranked60[-top_n:])
    bot20_180d = set(x[0] for x in ranked180[-top_n:])

    consistent_top = top20_20d & top20_60d & top20_180d
    consistent_bot = bot20_20d & bot20_60d & bot20_180d

    label_to_rank = {}
    for i, x in enumerate(ranked20):
        label_to_rank[(x[0], 'r20')] = i + 1
    for i, x in enumerate(ranked60):
        label_to_rank[(x[0], 'r60')] = i + 1
    for i, x in enumerate(ranked180):
        label_to_rank[(x[0], 'r180')] = i + 1

    def build_detail(label, closes):
        return {
            'label': label,
            'closes': closes,
            'r20': next((r[1] for r in valid if r[0] == label), None),
            'r60': next((r[2] for r in valid if r[0] == label), None),
            'r180': next((r[3] for r in valid if r[0] == label), None),
            'rank20': label_to_rank.get((label, 'r20'), '-'),
            'rank60': label_to_rank.get((label, 'r60'), '-'),
            'rank180': label_to_rank.get((label, 'r180'), '-'),
        }

    top_details = [build_detail(label, next(r[4] for r in valid if r[0] == label)) for label in consistent_top]
    bot_details = [build_detail(label, next(r[4] for r in valid if r[0] == label)) for label in consistent_bot]

    top_details.sort(key=lambda x: x['rank20'] + x['rank60'] + x['rank180'])
    bot_details.sort(key=lambda x: x['rank20'] + x['rank60'] + x['rank180'])

    return {
        'total': n,
        'consistent_top': top_details,
        'consistent_bot': bot_details,
        'ranked20': ranked20,
        'ranked60': ranked60,
        'ranked180': ranked180,
    }
