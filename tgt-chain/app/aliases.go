package app

import (
	"encoding/json"
	"fmt"

	sdk "github.com/cosmos/cosmos-sdk/types"
	authtypes "github.com/cosmos/cosmos-sdk/x/auth/types"
)

const (
	AliasStore    = "tgtaliases"
	TreasuryAlias = "tgt"
)

// GenesisAliases reads the optional, immutable treasury alias.
func GenesisAliases(raw json.RawMessage) (string, error) {
	if len(raw) == 0 {
		return "", nil
	}
	var aliases map[string]string
	if err := json.Unmarshal(raw, &aliases); err != nil {
		return "", fmt.Errorf("%s genesis: %w", AliasStore, err)
	}
	if len(aliases) == 0 {
		return "", nil
	}
	target, ok := aliases[TreasuryAlias]
	if !ok || len(aliases) != 1 {
		return "", fmt.Errorf("%s genesis may only define %q", AliasStore, TreasuryAlias)
	}
	address, err := sdk.AccAddressFromBech32(target)
	if err != nil || len(address) != 20 || address.String() != target {
		return "", fmt.Errorf("%q must point to a canonical TGT account address", TreasuryAlias)
	}
	for moduleName := range GetMaccPerms() {
		if target == sdk.AccAddress(authtypes.NewModuleAddress(moduleName)).String() {
			return "", fmt.Errorf("%q cannot point to a module account", TreasuryAlias)
		}
	}
	return target, nil
}
