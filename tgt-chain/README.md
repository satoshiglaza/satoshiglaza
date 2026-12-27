# TGT Chain · local development node

Go application built on Cosmos SDK and CometBFT. This source edition includes the bank and genesis policies, CLI and synthetic localnet harness. The embedded OpenAPI site is omitted. No production genesis, validators or peer configuration are shipped.

## Build and verify

Use Linux with /proc, Go 1.26.11 and Python 3.10+. The first Go build downloads dependencies. Run as an unprivileged user from the repository root.

```sh
sh tgt-chain/build.sh
python3 -B -m unittest discover -s tgt-chain/scripts
python3 -B tgt-chain/scripts/localnet.py test
```

The integration test starts a temporary node, checks loopback listeners and the validator, exercises a synthetic transfer, checks fee rejection and observes supply over ten blocks. The report goes under tgt-chain/reports. Keep it local.

## Explore

```sh
python3 -B tgt-chain/scripts/localnet.py serve
```

Leave this terminal open. Run the [explorer](../tgt-explorer/) or [wallet](../tgt-wallet/) in a second terminal. The harness binds loopback ports 27656–27658 and refuses occupied ports. Press Ctrl+C for cleanup. Use only disposable keys. An abrupt machine shutdown can leave a temporary directory behind.

See [the walkthrough](../tgt-docs/) for units, fixture amounts and transaction checks. Review dependencies and configuration independently before considering any deployment. This release targets local experiments only.
