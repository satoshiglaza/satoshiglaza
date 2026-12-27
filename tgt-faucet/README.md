# TGT Faucet

Issue a fixed grant inside a new temporary chain.

Follow the [build instructions](../tgt-chain/). Leave the local ports free.

From the repository root with Python 3.10+

```sh
python3 -B tgt-faucet/drop.py
```

Build the daemon first and stop any running demo. The script starts its own synthetic chain, sends 12,345 utgt from fixture Alice to fixture Bob, checks the balance and destroys the node. It has no public endpoint and accepts no destination or funding keys.
