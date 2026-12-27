"""Filter a local Telegram Desktop JSON export. Output message IDs only."""
from pathlib import Path
import sys
import json


def matches(messages, keywords):
    seen = set()
    for msg in messages:
        if msg.get("type") != "message" or msg["id"] in seen:
            continue
        text = msg.get("text", "")
        if isinstance(text, list):
            text = "".join(t if isinstance(t, str) else t.get("text","") for t in text)
        hits = [k for k in keywords if k.casefold() in text.casefold()]
        if hits:
            seen.add(msg["id"])
            yield {"id": msg["id"], "matches": hits}


if __name__ == "__main__":
    file = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name("export.json")
    for item in matches(json.loads(file.read_text())["messages"], sys.argv[2:] or ["upgrade"]):
        print(json.dumps(item))
