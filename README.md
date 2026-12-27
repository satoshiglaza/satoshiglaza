# Alexander · SGLAZ

I trade crypto and build [TG TRADERS](https://web.tgtraders.pro). Here are the parts you can run locally, from a blockchain node to a trading journal.

[Follow my experiments on X](https://x.com/satoshiglaza) · [Run the chain](tgt-chain/) · [Explore local AI tools](sglaz-library/)

![Obsidian candlestick chart with a moving average on synthetic data](crypto-charts/preview.png)

## Blockchain

- **[TGT Chain](tgt-chain/)** — Run a disposable Cosmos SDK chain and check its supply policy.
- **[TGT Explorer](tgt-explorer/)** — Inspect block height, time, transaction count and hash.
- **[TGT Wallet](tgt-wallet/)** — Read one synthetic account balance without importing keys.
- **[TGT SDK](tgt-sdk/)** — Read local blocks and convert atomic units without floats.
- **[TGT DEX](tgt-dex/)** — Calculate an exact-input quote against a sample liquidity pool.
- **[TGT Docs](tgt-docs/)** — Follow one local transaction from genesis to a balance change.
- **[TGT Faucet](tgt-faucet/)** — Issue a fixed grant inside a new temporary chain.

## Trading and interface experiments

- **[PULSE](pulse/)** — Detect price and volume spikes across five time windows.
- **[Trading Journal](trading-journal/)** — Review closed trades, drawdown and behavior tags.
- **[Token Map](token-map/)** — Explore distribution by holder or clan and change cell size.
- **[Obsidian UI](obsidian-ui/)** — Try account tabs, balance masking and a native details dialog.

## Agents and developer tools

- **[AI Team](ai-team/)** — Run a review and rejection cycle with a SQLite handoff log.
- **[Telegram Monitor](telegram-monitor/)** — Match keywords in a local Telegram Desktop JSON export.
- **[Crypto Charts](crypto-charts/)** — Inspect synthetic candles with a moving average and keyboard controls.
- **[News Agent](news-agent/)** — Deduplicate a saved RSS or Atom feed and prepare review questions.
- **[Link Analytics](link-analytics/)** — Run a loopback redirector and count deduplicated clicks.
- **[SGLAZ Library](sglaz-library/)** — Compare local AI tools and the hardware and licensing tradeoffs.

## Try the examples

Clone this repository and run the offline checks with Python 3.10+.

```sh
git clone https://github.com/satoshiglaza/satoshiglaza.git
cd satoshiglaza
python3 -B checks.py
```

The Python examples use the standard library. The node has its own Go build. Browser demos open directly from disk. Data in examples is synthetic. These public modules and smaller reference implementations omit production infrastructure, private configurations and live trading.
