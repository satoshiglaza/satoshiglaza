"""Pure stdlib tests: no daemon, keys or network required."""
import copy
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock

import localnet


class ConfigTests(unittest.TestCase):
    def setUp(self):
        self.cfg = json.loads((localnet.ROOT / "fixtures/localnet.json").read_text())

    def test_fixture_is_explicit_and_synthetic(self):
        self.assertIs(localnet.validate_config(self.cfg, synthetic=True), self.cfg)

    def test_supply_and_precision_have_no_defaults(self):
        for name in ("total_supply", "decimals", "stake", "allocations"):
            with self.subTest(name=name):
                cfg = copy.deepcopy(self.cfg)
                del cfg[name]
                with self.assertRaisesRegex(ValueError, "missing explicit parameter"):
                    localnet.validate_config(cfg)

    def test_separate_display_unit_requires_supported_precision(self):
        for value in (0, 19):
            cfg = copy.deepcopy(self.cfg)
            cfg["decimals"] = value
            with self.assertRaisesRegex(ValueError, "decimals"):
                localnet.validate_config(cfg)

    def test_allocations_must_equal_supply(self):
        self.cfg["total_supply"] = "1000000001"
        with self.assertRaisesRegex(ValueError, "sum"):
            localnet.validate_config(self.cfg)

    def test_synthetic_label_required_for_running(self):
        self.cfg.pop("synthetic_test_only")
        with self.assertRaisesRegex(ValueError, "synthetic_test_only"):
            localnet.validate_config(self.cfg, synthetic=True)

    def test_no_float_negative_or_boolean_amounts(self):
        for value in (1.1, -1, True, "1e9", "NaN"):
            with self.subTest(value=value):
                self.cfg["total_supply"] = value
                with self.assertRaises(ValueError):
                    localnet.validate_config(self.cfg)

    def test_fees_cover_configured_minimum(self):
        self.cfg["transfer_fee"] = "1"
        with self.assertRaisesRegex(ValueError, "minimum gas price"):
            localnet.validate_config(self.cfg)

    def test_metadata_precision_and_staking_parameters(self):
        original = {"app_state": {"bank": {}, "staking": {"params": {"bond_denom": "stake"}}}}
        result = localnet.patch_genesis(original, self.cfg)["app_state"]
        self.assertEqual(result["bank"]["denom_metadata"][0]["denom_units"][1]["exponent"], 6)
        self.assertEqual(result["staking"]["params"]["bond_denom"], "utgt")
        self.assertEqual(result["staking"]["params"]["max_validators"], 1)

    def test_emission_module_is_not_silently_stripped(self):
        with self.assertRaisesRegex(ValueError, "x/mint"):
            localnet.patch_genesis({"app_state": {"mint": {}}}, self.cfg)

    def test_toml_section_is_respected(self):
        text = 'enable = true\n[api]\nenable = true\n[grpc]\nenable = true\n'
        result = localnet.patch_toml(text, {("api", "enable"): "false"})
        self.assertEqual(result, 'enable = true\n[api]\nenable = false\n[grpc]\nenable = true\n')
        with self.assertRaisesRegex(ValueError, "missing expected"):
            localnet.patch_toml(text, {("unknown", "enable"): "false"})

    def test_missing_binary_never_creates_key_home(self):
        with tempfile.TemporaryDirectory() as tmp:
            report = Path(tmp) / "report.json"
            with mock.patch.object(localnet.tempfile, "TemporaryDirectory", side_effect=AssertionError("must not create keys")):
                code = localnet.test(Path(tmp) / "absent-daemon", self.cfg, report)
            data = json.loads(report.read_text())
            self.assertEqual(code, 1)
            self.assertTrue(data["cleanup_complete"])
            self.assertEqual(data["commands"], [])
            self.assertNotIn("mnemonic", report.read_text())


if __name__ == "__main__":
    unittest.main()
