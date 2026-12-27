# TGT Wallet

Read one synthetic account balance without importing keys.

Start the [local chain](../tgt-chain/) in another terminal first.

From the repository root with Python 3.10+

```sh
python3 tgt-wallet/balance.py YOUR_LOCAL_ADDRESS
```

Replace YOUR_LOCAL_ADDRESS with the temporary Bob address printed by the local node. This watch-only client uses the built daemon to query bank balances. It cannot sign or send.
