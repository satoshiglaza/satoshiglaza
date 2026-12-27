package app

import (
	"bytes"
	"cosmossdk.io/log"
	"encoding/json"
	dbm "github.com/cosmos/cosmos-db"
	sdk "github.com/cosmos/cosmos-sdk/types"
	authtypes "github.com/cosmos/cosmos-sdk/x/auth/types"
	banktypes "github.com/cosmos/cosmos-sdk/x/bank/types"
	stakingtypes "github.com/cosmos/cosmos-sdk/x/staking/types"
	"testing"
)

func policyFixture(t *testing.T) (*App, GenesisState) {
	t.Helper()
	a := New(log.NewNopLogger(), dbm.NewMemDB(), nil, true, testOptions{"home": t.TempDir()})
	state := GenesisState(a.DefaultGenesis())
	coins := sdk.NewCoins(sdk.NewInt64Coin(BaseDenom, 10000000))
	b := banktypes.DefaultGenesisState()
	b.Balances = []banktypes.Balance{{Address: sdk.AccAddress(bytes.Repeat([]byte{2}, 20)).String(), Coins: coins}}
	b.Supply = coins
	b.DenomMetadata = []banktypes.Metadata{{Description: "test only", Base: BaseDenom, Display: "TGT", Name: "Test TGT", Symbol: "TGT", DenomUnits: []*banktypes.DenomUnit{{Denom: BaseDenom, Exponent: 0}, {Denom: "TGT", Exponent: 6}}}}
	state["bank"] = a.appCodec.MustMarshalJSON(b)
	s := stakingtypes.DefaultGenesisState()
	s.Params.MaxValidators = 1
	s.Params.BondDenom = BaseDenom
	state["staking"] = a.appCodec.MustMarshalJSON(s)
	return a, state
}
func validatePolicy(t *testing.T, a *App, state GenesisState) error {
	t.Helper()
	raw, err := json.Marshal(state)
	if err != nil {
		t.Fatal(err)
	}
	return a.ValidateFixedGenesis(raw)
}
func TestExplicitGenesisPolicy(t *testing.T) {
	a, state := policyFixture(t)
	if err := validatePolicy(t, a, state); err != nil {
		t.Fatal(err)
	}
	state["mint"] = json.RawMessage(`{}`)
	if validatePolicy(t, a, state) == nil {
		t.Fatal("mint genesis accepted")
	}
}
func TestGenesisCannotInjectMintPermission(t *testing.T) {
	a, state := policyFixture(t)
	auth := authtypes.NewGenesisState(authtypes.DefaultParams(), authtypes.GenesisAccounts{authtypes.NewEmptyModuleAccount(authtypes.FeeCollectorName, authtypes.Minter)})
	state["auth"] = a.appCodec.MustMarshalJSON(auth)
	if validatePolicy(t, a, state) == nil {
		t.Fatal("hand-edited mint permission accepted")
	}
}
func TestGenesisSupplyAndValidatorPolicy(t *testing.T) {
	for _, mode := range []string{"supply_mismatch", "empty_supply", "missing_precision", "wrong_denom", "many_validators"} {
		t.Run(mode, func(t *testing.T) {
			a, state := policyFixture(t)
			var b banktypes.GenesisState
			a.appCodec.MustUnmarshalJSON(state["bank"], &b)
			switch mode {
			case "supply_mismatch":
				b.Supply = sdk.NewCoins(sdk.NewInt64Coin(BaseDenom, 1))
			case "empty_supply":
				b.Balances = nil
				b.Supply = nil
			case "missing_precision":
				b.DenomMetadata = nil
			case "wrong_denom":
				b.Balances[0].Coins = sdk.NewCoins(sdk.NewInt64Coin("stake", 10000000))
				b.Supply = b.Balances[0].Coins
			case "many_validators":
				var s stakingtypes.GenesisState
				a.appCodec.MustUnmarshalJSON(state["staking"], &s)
				s.Params.MaxValidators = 2
				state["staking"] = a.appCodec.MustMarshalJSON(&s)
			}
			state["bank"] = a.appCodec.MustMarshalJSON(&b)
			if validatePolicy(t, a, state) == nil {
				t.Fatal("unsafe genesis accepted")
			}
		})
	}
}
