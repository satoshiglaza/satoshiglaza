"""Watch a local account. No keyring or signing."""
from pathlib import Path
import json
import re
import subprocess
import sys
import tempfile
root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "tgt-sdk"))
import tgt

if len(sys.argv) != 2 or not re.fullmatch("tgt1[a-z0-9]{38,64}", sys.argv[1]):
    sys.exit("Pass a synthetic address printed by localnet.py serve")
tgt.height()
with tempfile.TemporaryDirectory() as home:
    raw = subprocess.check_output([
        root / "tgt-chain/build/tgtchaind", "query", "bank", "balances", sys.argv[1],
        "--node", "http://127.0.0.1:27657", "--home", home, "--output", "json"
    ], timeout=15)
    coins = json.loads(raw)["balances"]
    print(tgt.display(sum(int(c["amount"]) for c in coins if c["denom"] == "utgt")), "TGT")
