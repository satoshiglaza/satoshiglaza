package app

import (
	"bytes"
	"context"
	"errors"
	"testing"

	"cosmossdk.io/log"
	cmtproto "github.com/cometbft/cometbft/proto/tendermint/types"
	dbm "github.com/cosmos/cosmos-db"
	sdk "github.com/cosmos/cosmos-sdk/types"
	authtypes "github.com/cosmos/cosmos-sdk/x/auth/types"
	banktypes "github.com/cosmos/cosmos-sdk/x/bank/types"
	stakingtypes "github.com/cosmos/cosmos-sdk/x/staking/types"
)

func TestNativeMintRestrictionIsUnconditional(t *testing.T) {
	for _, height := range []int64{0, 1, 500} {
		ctx := sdk.NewContext(nil, cmtproto.Header{Height: height}, false, log.NewNopLogger())
		for _, coins := range []sdk.Coins{
			sdk.NewCoins(sdk.NewInt64Coin(BaseDenom, 1)),
			sdk.NewCoins(sdk.NewInt64Coin(BaseDenom, 1000000)),
			sdk.NewCoins(sdk.NewInt64Coin("ibc/TEST", 1), sdk.NewInt64Coin(BaseDenom, 1)),
		} {
			if !errors.Is(RestrictNativeMint(ctx, coins), ErrNativeMintDisabled) {
				t.Fatalf("native mint accepted at height %d", height)
			}
		}
	}
	if err := RestrictNativeMint(context.Background(), sdk.NewCoins(sdk.NewInt64Coin("ibc/TEST", 1))); err != nil {
		t.Fatal("future voucher denominations must remain a separate policy:", err)
	}
}

func TestNoModuleHasMintAuthority(t *testing.T) {
	for name, permissions := range GetMaccPerms() {
		if name == "mint" {
			t.Fatal("mint module account remains")
		}
		for _, permission := range permissions {
			if permission == authtypes.Minter {
				t.Fatalf("module %s has mint authority", name)
			}
		}
	}
}

type testOptions map[string]interface{}

func (o testOptions) Get(key string) interface{} { return o[key] }

func TestActualInjectedBankRejectsNativeMint(t *testing.T) {
	a := New(log.NewNopLogger(), dbm.NewMemDB(), nil, true, testOptions{"home": t.TempDir()})
	if _, ok := a.ModuleManager.Modules["mint"]; ok {
		t.Fatal("x/mint is installed")
	}
	if _, ok := a.ModuleManager.Modules["gov"]; ok {
		t.Fatal("unreviewed governance is installed")
	}
	for _, height := range []int64{0, 1, 100} {
		ctx := sdk.NewContext(a.CommitMultiStore(), cmtproto.Header{Height: height}, false, log.NewNopLogger())
		// Even a name not present in the module permission table must reach the
		// mint restriction first (the unrestricted SDK keeper would panic).
		for _, module := range []string{"mint", authtypes.FeeCollectorName, "staking"} {
			err := a.BankKeeper.MintCoins(ctx, module, sdk.NewCoins(sdk.NewInt64Coin(BaseDenom, 1)))
			if !errors.Is(err, ErrNativeMintDisabled) {
				t.Fatalf("%s height%d: %v", module, height, err)
			}
		}
	}
}

func TestNativeFeePolicy(t *testing.T) {
	for _, coins := range []sdk.Coins{nil, sdk.NewCoins(sdk.NewInt64Coin(BaseDenom, 1))} {
		if err := ValidateFeeDenoms(coins); err != nil {
			t.Fatal(err)
		}
	}
	for _, coins := range []sdk.Coins{
		sdk.NewCoins(sdk.NewInt64Coin("stake", 1)),
		sdk.NewCoins(sdk.NewInt64Coin("ibc/TEST", 1)),
		sdk.NewCoins(sdk.NewInt64Coin(BaseDenom, 10), sdk.NewInt64Coin("stake", 1)),
	} {
		if ValidateFeeDenoms(coins) == nil {
			t.Fatal("non-native fee accepted")
		}
	}
}

func TestGenesisAllocationAndNoRemintAfterBurn(t *testing.T) {
	a := New(log.NewNopLogger(), dbm.NewMemDB(), nil, true, testOptions{"home": t.TempDir()})
	ctx := sdk.NewContext(a.CommitMultiStore(), cmtproto.Header{}, false, log.NewNopLogger())
	a.AuthKeeper.InitGenesis(ctx, *authtypes.DefaultGenesisState())
	addr := sdk.AccAddress(bytes.Repeat([]byte{1}, 20))
	a.AuthKeeper.SetAccount(ctx, a.AuthKeeper.NewAccountWithAddress(ctx, addr))
	coins := sdk.NewCoins(sdk.NewInt64Coin(BaseDenom, 1000))
	genesis := banktypes.DefaultGenesisState()
	genesis.Balances = []banktypes.Balance{{Address: addr.String(), Coins: coins}}
	genesis.Supply = coins
	a.BankKeeper.InitGenesis(ctx, genesis)
	if got := a.BankKeeper.GetSupply(ctx, BaseDenom).Amount.Int64(); got != 1000 {
		t.Fatalf("genesis supply %d", got)
	}
	if err := a.BankKeeper.SendCoinsFromAccountToModule(ctx, addr, stakingtypes.NotBondedPoolName, coins); err != nil {
		t.Fatal(err)
	}
	one := sdk.NewCoins(sdk.NewInt64Coin(BaseDenom, 1))
	if err := a.BankKeeper.BurnCoins(ctx, stakingtypes.NotBondedPoolName, one); err != nil {
		t.Fatal(err)
	}
	if got := a.BankKeeper.GetSupply(ctx, BaseDenom).Amount.Int64(); got != 999 {
		t.Fatalf("post-burn supply %d", got)
	}
	if err := a.BankKeeper.MintCoins(ctx, stakingtypes.NotBondedPoolName, one); !errors.Is(err, ErrNativeMintDisabled) {
		t.Fatalf("remint accepted: %v", err)
	}
	if got := a.BankKeeper.GetSupply(ctx, BaseDenom).Amount.Int64(); got != 999 {
		t.Fatalf("supply increased after denied remint: %d", got)
	}
}
