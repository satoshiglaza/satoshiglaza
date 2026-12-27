#!/bin/sh
set -eu
cd "$(dirname "$0")"
export CGO_ENABLED=0
mkdir -p build
go version
nice -n 16 go test -mod=readonly -p 2 ./app ./cmd/tgtchaind/...
nice -n 16 go build -mod=readonly -p 2 -buildvcs=false -ldflags "-X github.com/cosmos/cosmos-sdk/version.Name=TGTChain -X github.com/cosmos/cosmos-sdk/version.AppName=tgtchaind -X github.com/cosmos/cosmos-sdk/version.Version=0.1.0-local" -o build/tgtchaind ./cmd/tgtchaind
