"""Output formatting for quote and top files (presentation layer)."""
from config import TARGET_DATES


def fmt_price(v):
    if v is None:
        return "N/A"
    if v >= 1000:
        return f"{v:.2f}"
    elif v >= 1:
        return f"{v:.4f}"
    elif v >= 0.01:
        return f"{v:.6f}"
    else:
        return f"{v:.8f}"


def fmt_pct(v):
    if v is None:
        return "N/A"
    return f"{v:+.2f}%"


def format_quote(results, order):
    """TSV format for Excel (no header), ordered by symbol list."""
    lines = []
    for label, _, _ in order:
        closes = results[label]
        vals = [fmt_price(closes.get(d)) for d in TARGET_DATES]
        lines.append(f"{label}\t{vals[0]}\t{vals[1]}\t{vals[2]}\t{vals[3]}")
    return "\n".join(lines)


def format_top(analysis):
    """RPS multi-period top/bottom analysis report."""
    lines = []
    n = analysis['total']

    lines.append(f"RPS 多周期一致性分析（共 {n} 个有效标的）")
    lines.append("筛选条件：在 20日 / 60日 / 180日 三个时间段中，同时出现在涨跌幅前 20 或后 20 的标的")
    lines.append("")

    def _append_section(title, details):
        lines.append("=" * 100)
        lines.append(f"  {title}：共 {len(details)} 个")
        lines.append("=" * 100)
        if details:
            hdr = f"{'Symbol':<24} {'20日涨跌':>10} {'60日涨跌':>10} {'180日涨跌':>10} {'20日排名':>8} {'60日排名':>8} {'180日排名':>8} {'当日收':>12}"
            lines.append(hdr)
            lines.append("-" * 100)
            for d in details:
                lines.append(
                    f"{d['label']:<24} {fmt_pct(d['r20']):>10} {fmt_pct(d['r60']):>10} {fmt_pct(d['r180']):>10} "
                    f"{d['rank20']:>8} {d['rank60']:>8} {d['rank180']:>8} {fmt_price(d['closes'].get(TARGET_DATES[0])):>12}"
                )
        else:
            lines.append("  (无)")
        lines.append("")

    _append_section("★ 三周期持续领涨（同时位于三个时间段涨幅前20）", analysis['consistent_top'])
    _append_section("▼ 三周期持续领跌（同时位于三个时间段跌幅前20）", analysis['consistent_bot'])

    lines.append("")
    lines.append("=" * 100)
    lines.append("各周期 Top 20 / Bottom 20 参考")
    lines.append("=" * 100)

    def _print_ranking(label, ranked, ret_idx, top_n):
        lines.append(f"\n--- {label} ---")
        if "Top" in label:
            items = ranked[:top_n]
        else:
            items = list(reversed(ranked[-top_n:]))
        for i, item in enumerate(items):
            lines.append(f"  {i+1:>2}. {item[0]:<28} {fmt_pct(item[ret_idx])}")

    tk = 20
    _print_ranking("20日涨幅 Top20", analysis['ranked20'], 1, tk)
    _print_ranking("20日跌幅 Bottom20", analysis['ranked20'], 1, tk)
    _print_ranking("60日涨幅 Top20", analysis['ranked60'], 2, tk)
    _print_ranking("60日跌幅 Bottom20", analysis['ranked60'], 2, tk)
    _print_ranking("180日涨幅 Top20", analysis['ranked180'], 3, tk)
    _print_ranking("180日跌幅 Bottom20", analysis['ranked180'], 3, tk)

    return "\n".join(lines)
