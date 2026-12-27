"""Closed one-minute candles. UTC timestamps in milliseconds."""
import math
import csv
import json
import sys
from pathlib import Path

windows = (1, 5, 15, 30, 60)


def scan(s,rows,now):
    bars={int(x['time'])//1000:x for x in rows if int(x['time'])//1000<now}
    out=[]
    for m in windows:
        times=range(now-360*m,now,60)
        if not all(t in bars for t in times):continue
        start=now-60*m
        op=float(bars[start]['open']);price=float(bars[now-60]['close'])
        base=sum(float(bars[t]['volume']) for t in times if t<start)
        vol=sum(float(bars[t]['volume']) for t in times if t>=start)
        if min(op,price,base)<=0 or not all(map(math.isfinite,(op,price,vol,base))):continue
        out.append((m,now,s,(price/op-1)*100,vol*5/base,price))
    return out


def alerts(rows, symbol, move=2, multiple=3):
    now = max(int(r["time"]) for r in rows) // 1000 + 60
    for minutes, _, _, change, volume, price in scan(symbol, rows, now):
        if abs(change) >= move and volume >= multiple:
            yield dict(symbol=symbol, minutes=minutes, price=price,
                       change_pct=round(change, 3), relative_volume=round(volume, 2))


if __name__ == "__main__":
    path = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name("bars.csv")
    with path.open() as f:
        print(json.dumps(list(alerts(list(csv.DictReader(f)), sys.argv[2] if len(sys.argv)>2 else "DEMO"))))
