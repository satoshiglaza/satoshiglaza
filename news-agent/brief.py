"""Prepare a deduplicated editorial queue from a saved RSS or Atom file."""
import sys
from pathlib import Path
from urllib.parse import urlsplit, parse_qsl, urlencode
import xml.etree.ElementTree as ET


def queue(xml):
    if len(xml)>2000000 or "<!"+"DOCTYPE" in xml.upper():
        raise ValueError("Use a small feed without DTDs")
    seen = set()
    for item in ET.fromstring(xml).iter():
        if item.tag.split("}")[-1] not in ("item","entry"):
            continue
        title = " ".join(item.findtext("{*}title", "").split())
        link = item.find("{*}link")
        if link is None or not title:
            continue
        url = urlsplit(link.get("href") or link.text or "")
        if url.scheme != "https" or not url.hostname or url.username:
            continue
        query = urlencode([(k,v) for k,v in parse_qsl(url.query) if not k.startswith("utm_")])
        clean = url._replace(fragment="", query=query).geturl()
        if clean not in seen:
            seen.add(clean)
            yield title, clean


if __name__ == "__main__":
    path = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name("feed.xml")
    for title, source in queue(path.read_text()):
        print(title, source, "Review: confirm the date, primary source and affected users.", sep="\n")
