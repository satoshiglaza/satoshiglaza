"""One fixed grant to Bob in a fresh, disposable local chain."""
from pathlib import Path
import json
import os
import sys
import tempfile
root = Path(__file__).resolve().parents[1]
chain = root / "tgt-chain"
sys.path.insert(0, str(chain / "scripts"))
import localnet

os.umask(0o077)
cfg = localnet.validate_config(json.loads((chain/"fixtures/localnet.json").read_text()), synthetic=True)
if cfg["chain_id"] != "tgt-local-synthetic-1":
    sys.exit("Unexpected chain")
localnet.ports_available()
node = localnet.Harness(chain/"build/tgtchaind", cfg, {"commands": [], "checks": []})
with tempfile.TemporaryDirectory() as tmp:
    node.home = Path(tmp)
    try:
        users = node.setup()
        node.start()
        before = node.balance(users["bob"])
        result = node.send(users["alice"], users["bob"], cfg["transfer_fee"]+"utgt")
        if str(result.get("code")) != "0":
            sys.exit("Grant rejected")
        expected = before + int(cfg["transfer_amount"])
        node.wait(lambda: node.balance(users["bob"]) == expected, "confirmed grant")
        print("Confirmed grant to test account Bob:", expected-before, "utgt")
    finally:
        node.cleanup()
