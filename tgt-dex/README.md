# TGT DEX

Calculate an exact-input quote against a sample liquidity pool.

From the repository root with Python 3.10+

```sh
python3 tgt-dex/quote.py buy 25
python3 tgt-dex/quote.py sell 10 --slippage 50
```

The pricing module uses integer arithmetic. Buy spends USDX and sell spends TGT. Synthetic reserves are 10,000 TGT and 25,000 USDX. The sample fee is 30 basis points. Slippage is also in basis points. Quotes expire after 30 seconds. No swap is submitted.
