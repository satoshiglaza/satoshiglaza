# TGT Explorer

Inspect block height, time, transaction count and hash.

Start the [local chain](../tgt-chain/) in another terminal first.

From the repository root with Python 3.10+

```sh
python3 tgt-explorer/explore.py
```

With the local node running, read the latest ten blocks. Pass a positive height as an argument to inspect a single block. Uses the sibling Python SDK.
