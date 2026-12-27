# TGT SDK

Read local blocks and convert atomic units without floats.

Start the [local chain](../tgt-chain/) in another terminal first.

From the repository root with Python 3.10+

```sh
python3 tgt-sdk/tgt.py
```

The client checks the synthetic chain ID and requested height. Import tgt from this directory and call height(), block(number) or display(units). The RPC is a trusted local node. This client does not verify consensus proofs.
