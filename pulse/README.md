# PULSE

Detect price and volume spikes across five time windows.

From the repository root with Python 3.10+

```sh
python3 pulse/pulse.py
python3 pulse/notify.py
```

Supply a CSV path and symbol to pulse.py. Use closed, unique, consecutive one-minute candles with UTC opening timestamps in milliseconds. Each volume ratio compares the latest window to the mean of the previous five windows of the same size. Incomplete windows are skipped. The example fires at a 2% absolute move and 3× volume. The sample produces +4% and 5.1×.

The optional Telegram adapter previews text. Only use --send with an intended recipient and TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID configured privately. Each invocation can send once. There is no cross-run deduplication.
