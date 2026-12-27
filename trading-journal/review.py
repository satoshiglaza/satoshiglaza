"""Review a chronological CSV of net realized PnL in one currency."""
from decimal import Decimal
from collections import defaultdict
from pathlib import Path
import csv
import sys


def review(rows):
    equity = peak = drawdown = Decimal(0)
    count = wins = 0
    by_tag = defaultdict(Decimal)
    for row in rows:
        pnl = Decimal(row["net"])
        if not pnl.is_finite():
            raise ValueError("Invalid PnL")
        count += 1
        wins += pnl > 0
        equity += pnl
        peak = max(peak, equity)
        drawdown = max(drawdown, peak-equity)
        by_tag[row["tag"]] += pnl
    return dict(closed=count, wins=wins, net=equity, max_drawdown=drawdown, tags=dict(by_tag))


if __name__ == "__main__":
    file = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name("demo.csv")
    with file.open() as f:
        result = review(csv.DictReader(f))
    for k in ("closed","wins","net","max_drawdown"):
        print(k, result[k])
    for tag, pnl in sorted(result["tags"].items(), key=lambda x:x[1]):
        print(tag, pnl)
