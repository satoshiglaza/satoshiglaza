package cmd

import (
	"fmt"

	abci "github.com/cometbft/cometbft/abci/types"
	"github.com/cosmos/cosmos-sdk/client"
	"github.com/cosmos/cosmos-sdk/client/flags"
	"github.com/spf13/cobra"

	"tgtchain/app"
)

func lookupAlias(cmd *cobra.Command) (string, error) {
	ctx, err := client.GetClientQueryContext(cmd)
	if err != nil {
		return "", err
	}
	response, err := ctx.QueryABCI(abci.RequestQuery{
		Path: "/store/" + app.AliasStore + "/key",
		Data: []byte(app.TreasuryAlias),
	})
	if err != nil {
		return "", fmt.Errorf("query %q on the configured node: %w", app.TreasuryAlias, err)
	}
	if len(response.Value) == 0 {
		return "", fmt.Errorf("alias %q is not configured on this chain", app.TreasuryAlias)
	}
	return string(response.Value), nil
}

func addAliasCommands(root *cobra.Command) {
	query, _, err := root.Find([]string{"query"})
	if err != nil {
		panic(err)
	}
	resolve := &cobra.Command{
		Use:   "resolve [tgt]",
		Short: "Resolve the treasury alias on the configured node",
		Args:  cobra.ExactArgs(1),
		RunE: func(cmd *cobra.Command, args []string) error {
			if args[0] != app.TreasuryAlias {
				return fmt.Errorf("unknown alias %q", args[0])
			}
			address, err := lookupAlias(cmd)
			if err != nil {
				return err
			}
			cmd.Println(address)
			return nil
		},
	}
	flags.AddQueryFlagsToCmd(resolve)
	query.AddCommand(resolve)

	send, remaining, err := root.Find([]string{"tx", "bank", "send"})
	if err != nil || len(remaining) != 0 || send.RunE == nil {
		panic("bank send command unavailable")
	}
	send.Long += "\nThe recipient may also be the treasury alias 'tgt'; the configured node resolves it before signing."
	original := send.RunE
	send.RunE = func(cmd *cobra.Command, args []string) error {
		if len(args) == 3 && args[1] == app.TreasuryAlias {
			address, err := lookupAlias(cmd)
			if err != nil {
				return err
			}
			args = []string{args[0], address, args[2]}
		}
		return original(cmd, args)
	}
}
