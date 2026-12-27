"""Offline demo with synthetic reserves."""
from amm import Market, Pool, TGT, USDX, quote_exact_in
import time
import json
import argparse

parser = argparse.ArgumentParser()
parser.add_argument("side", choices=["buy", "sell"])
parser.add_argument("amount", help="USDX to spend on buy, TGT to spend on sell")
parser.add_argument("--slippage", type=int, default=50, help="basis points")
args = parser.parse_args()
pool = Pool(Market(TGT, USDX), TGT.parse("10000"), USDX.parse("25000"))
print(json.dumps(quote_exact_in(pool, args.side, args.amount, args.slippage, int(time.time())), indent=2))
