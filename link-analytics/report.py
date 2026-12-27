"""Aggregate deduplicated clicks by campaign, without user identifiers."""
from collections import Counter
import csv
from pathlib import Path
import sys


def totals(events):
    seen = set()
    counts = Counter()
    for event in events:
        key = event["event_id"].strip()
        if not key or key in seen:
            continue
        seen.add(key)
        counts[event["campaign"].strip() or "direct"] += 1
    return counts


if __name__ == "__main__":
    path = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name("demo.csv")
    with path.open() as f:
        for name, clicks in totals(csv.DictReader(f)).most_common():
            print(name, clicks)
