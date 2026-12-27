# Trading Journal

Review closed trades, drawdown and behavior tags.

From the repository root with Python 3.10+

```sh
python3 trading-journal/review.py
```

Pass a chronological CSV with net and tag columns. Use one currency and subtract fees first. Drawdown is the largest decline from a running peak in cumulative closed PnL, including the initial zero. See [the review exercise](reflection.md).
