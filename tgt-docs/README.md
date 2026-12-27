# From genesis to a confirmed transfer

Start with the [localnet guide](../tgt-chain/). All amounts here belong to the [synthetic fixture](../tgt-chain/fixtures/localnet.json). They describe no public allocation or token sale.

```mermaid
flowchart LR
  A[Fixture] --> B[Genesis validation]
  B --> C[Local Cosmos SDK app]
  C <--> D[CometBFT validator]
  E[Explorer] --> F[Read-only SDK] --> D
  G[Wallet CLI] --> C
```

1. The fixture distributes 1,000,000,000 utgt across the validator, Alice and Bob. Six decimal places make this 1,000 TGT. The genesis policy checks allocation and supply consistency.
2. The bank policy restricts new native issuance. Inspect [the policy](../tgt-chain/app/fixed_supply.go) and [tests](../tgt-chain/app/fixed_supply_test.go).
3. In the integration test Alice sends 12,345 utgt to Bob. The example fee is 1,000 utgt. Alice's debit must equal 13,345 utgt and Bob's credit 12,345 utgt.
4. The harness checks admission, waits for a block, checks the transaction result and compares both balances. Admission alone cannot establish settlement.
5. The separate [faucet demo](../tgt-faucet/) creates a fresh network for each run. Its balances disappear on exit.

## Read the local RPC

While serve runs, query the tip and a block. Use the same terminal session for both requests only if the node is running separately.

```sh
curl -fsS http://127.0.0.1:27657/status
curl -fsS 'http://127.0.0.1:27657/block?height=1'
```

The [Python SDK](../tgt-sdk/) checks for the local chain ID. The [DEX calculator](../tgt-dex/) uses independent synthetic reserves, with no RPC or wallet access.
