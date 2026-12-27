package app

import (
	"encoding/json"
	"fmt"

	sdk "github.com/cosmos/cosmos-sdk/types"
	authtypes "github.com/cosmos/cosmos-sdk/x/auth/types"
	banktypes "github.com/cosmos/cosmos-sdk/x/bank/types"
	stakingtypes "github.com/cosmos/cosmos-sdk/x/staking/types"
)

// ValidateFixedGenesis rejects accidental emission privileges even when the
// genesis file is hand-edited. It does not choose an amount or token allocation.
func (a *App) ValidateFixedGenesis(raw []byte) error {
	var state GenesisState
	if err := json.Unmarshal(raw, &state); err != nil {
		return fmt.Errorf("invalid genesis state: %w", err)
	}
	if _, ok := state["mint"]; ok {
		return fmt.Errorf("x/mint genesis is not allowed")
	}
	if _, err := GenesisAliases(state[AliasStore]); err != nil {
		return err
	}
	var authState authtypes.GenesisState
	if err := a.appCodec.UnmarshalJSON(state["auth"], &authState); err != nil {
		return fmt.Errorf("auth genesis: %w", err)
	}
	accounts, err := authtypes.UnpackAccounts(authState.Accounts)
	if err != nil {
		return err
	}
	perms := GetMaccPerms()
	for _, account := range accounts {
		m, ok := account.(sdk.ModuleAccountI)
		if !ok {
			continue
		}
		if _, exists := perms[m.GetName()]; !exists {
			return fmt.Errorf("unknown genesis module account")
		}
		if err := a.AuthKeeper.ValidatePermissions(m); err != nil {
			return err
		}
		for _, permission := range m.GetPermissions() {
			if permission == authtypes.Minter {
				return fmt.Errorf("genesis mint authority is forbidden")
			}
		}
	}
	var bankState banktypes.GenesisState
	if err := a.appCodec.UnmarshalJSON(state["bank"], &bankState); err != nil {
		return err
	}
	var total sdk.Coins
	for _, balance := range bankState.Balances {
		for _, coin := range balance.Coins {
			if coin.Denom != BaseDenom {
				return fmt.Errorf("Stage 1 genesis supports only native utgt balances")
			}
		}
		total = total.Add(balance.Coins...)
	}
	if !total.AmountOf(BaseDenom).IsPositive() {
		return fmt.Errorf("explicit positive genesis allocation is required")
	}
	if !bankState.Supply.Empty() && !bankState.Supply.Equal(total) {
		return fmt.Errorf("genesis supply must equal all allocations")
	}
	if len(bankState.DenomMetadata) != 1 || bankState.DenomMetadata[0].Base != BaseDenom || bankState.DenomMetadata[0].Symbol != "TGT" {
		return fmt.Errorf("explicit native TGT denomination metadata/precision is required")
	}
	if err := bankState.DenomMetadata[0].Validate(); err != nil {
		return err
	}
	var stakingState stakingtypes.GenesisState
	if err := a.appCodec.UnmarshalJSON(state["staking"], &stakingState); err != nil {
		return err
	}
	if stakingState.Params.BondDenom != BaseDenom || stakingState.Params.MaxValidators != 1 {
		return fmt.Errorf("Stage 1 requires utgt stake and max_validators=1")
	}
	return nil
}
