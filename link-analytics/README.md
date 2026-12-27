# Link Analytics

Run a loopback redirector and count deduplicated clicks.

From the repository root with Python 3.10+

```sh
python3 link-analytics/report.py
python3 link-analytics/short.py
```

The second command starts a local demo on port 8765. Visit /code or /updates on 127.0.0.1 to follow a preset link. Press Ctrl+C and run python3 link-analytics/report.py clicks.csv from the same directory. The CSV stores an event ID and a campaign per request. Counts include repeat visits and bots. No unique-user claim is possible.
