# News Agent

Deduplicate a saved RSS or Atom feed and prepare review questions.

From the repository root with Python 3.10+

```sh
python3 news-agent/brief.py
```

Supply a small local XML file with HTTPS links. The queue strips tracking parameters. Optional draft.py takes a feed path and an installed local Ollama model name. Use only public feeds and a local model. Treat drafts as unverified. No publishing is built in.
