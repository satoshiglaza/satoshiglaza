# Telegram Monitor

Match keywords in a local Telegram Desktop JSON export.

From the repository root with Python 3.10+

```sh
python3 telegram-monitor/watch.py
python3 telegram-monitor/watch.py telegram-monitor/export.json upgrade
```

Use an export from one public channel. The filter handles formatted text fragments and deduplicates message IDs. It prints matches and IDs only. It never logs in to Telegram. Keep exports outside the repository.
