"""One-shot Telegram adapter. Preview only unless --send is explicit."""
import argparse
import csv
import http.client
import json
import os
from pathlib import Path
import re
from pulse import alerts


def deliver(text):
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "")
    chat = os.environ.get("TELEGRAM_CHAT_ID", "")
    if not re.fullmatch(r"[0-9]+:[A-Za-z0-9_-]+", token) or not re.fullmatch("-?[0-9]+", chat):
        raise SystemExit("Set the bot token and numeric chat ID in your environment")
    conn = http.client.HTTPSConnection("api.telegram.org", timeout=10)
    try:
        conn.request("POST", "/bot"+token+"/sendMessage",
                     json.dumps({"chat_id":chat, "text":text}),
                     {"Content-Type":"application/json"})
        response = conn.getresponse()
        if response.status != 200 or not json.load(response).get("ok"):
            raise SystemExit("Delivery not confirmed. Inspect the chat before retrying.")
    except (OSError,ValueError,http.client.HTTPException):
        raise SystemExit("Delivery unknown. Inspect the chat before retrying.") from None
    finally:
        conn.close()


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("file", nargs="?", type=Path, default=Path(__file__).with_name("bars.csv"))
    cli.add_argument("--symbol", default="DEMO")
    cli.add_argument("--send", action="store_true")
    args = cli.parse_args()
    with args.file.open() as f:
        hits = list(alerts(list(csv.DictReader(f)),args.symbol))
    if hits:
        text = "\n".join("{symbol} · {minutes}m · {change_pct:+}% · {relative_volume}x volume".format(**hit) for hit in hits)
        if args.send:
            deliver(text)
        else:
            print(text)
