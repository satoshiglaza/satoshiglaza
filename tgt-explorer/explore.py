"""Show the most recent local blocks, or inspect a height."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tgt-sdk"))
import tgt

tip = tgt.height()
for number in ([int(sys.argv[1])] if len(sys.argv) > 1 else range(tip, max(tip-10, 0), -1)):
    item = tgt.block(number)
    print("{height:>8}  {time}  {transactions:>4} tx  {hash}".format(**item))
