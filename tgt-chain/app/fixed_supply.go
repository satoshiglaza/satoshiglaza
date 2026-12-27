package app

import (
	"context"
	"errors"

	bankmodulev1 "cosmossdk.io/api/cosmos/bank/module/v1"
	"cosmossdk.io/core/appmodule"
	sdk "github.com/cosmos/cosmos-sdk/types"
	sdkerrors "github.com/cosmos/cosmos-sdk/types/errors"
	"github.com/cosmos/cosmos-sdk/x/bank"
)

// BaseDenom identifies native TGT. Genesis display precision and allocations
// are explicit network inputs; this constant does not choose a supply.
const BaseDenom = "utgt"

var ErrNativeMintDisabled = errors.New("native TGT issuance is disabled; allocate the complete supply in genesis")

// RestrictNativeMint is unconditional, including height zero and after burns.
// Bank InitGenesis writes the initial balances/supply directly. Non-native
// vouchers may be supported by a future IBC integration, not by Stage 1.
func RestrictNativeMint(_ context.Context, coins sdk.Coins) error {
	if !coins.AmountOf(BaseDenom).IsZero() {
		return ErrNativeMintDisabled
	}
	return nil
}

// ProvideFixedBank replaces the SDK provider before dependency injection.
// Both the injected keeper and x/bank itself get the restricted keeper: merely
// changing app.BankKeeper afterwards would leave other keeper copies unrestricted.
func ProvideFixedBank(in bank.ModuleInputs) bank.ModuleOutputs {
	output := bank.ProvideModule(in)
	restricted := output.BankKeeper.WithMintCoinsRestriction(RestrictNativeMint)
	output.BankKeeper = restricted
	output.Module = bank.NewAppModule(in.Cdc, restricted, in.AccountKeeper, in.LegacySubspace)
	return output
}

func init() {
	// This re-registration is an explicitly supported SDK app-wiring extension.
	// appConfig must be composed lazily, after package init has registered this
	// provider; composing in a global initializer would capture the SDK provider.
	appmodule.Register(&bankmodulev1.Module{},
		appmodule.Provide(ProvideFixedBank),
		appmodule.Invoke(bank.InvokeSetSendRestrictions),
	)
}

// ValidateFeeDenoms leaves amount/gas checks to the original SDK ante handler,
// but prevents another denomination from being used to pay TGT-chain fees.
func ValidateFeeDenoms(coins sdk.Coins) error {
	for _, coin := range coins {
		if coin.Denom != BaseDenom {
			return sdkerrors.ErrInvalidCoins.Wrap("transaction fees must be paid in utgt (TGT)")
		}
	}
	return nil
}

func NativeFeeAnte(next sdk.AnteHandler) sdk.AnteHandler {
	return func(ctx sdk.Context, tx sdk.Tx, simulate bool) (sdk.Context, error) {
		if feeTx, ok := tx.(sdk.FeeTx); ok {
			if err := ValidateFeeDenoms(feeTx.GetFee()); err != nil {
				return ctx, err
			}
		}
		return next(ctx, tx, simulate)
	}
}
