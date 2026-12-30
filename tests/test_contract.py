import contextlib
import io
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import alphaloom_client as client
import build_clawhub as builder


CONTRACT = json.loads((ROOT / "configs/mcp-contract-v2.json").read_text())
POLICIES = json.loads((ROOT / "configs/preset-permissions-v2.json").read_text())["presets"]
CATALOG = {item["name"]: item for item in CONTRACT["tools"]}
REMOVED = {
    "limit_stats", "limit_up_promotion_stats", "multi_day_ladder", "limit_up_pool",
    "broken_limit_pool", "limit_down_pool", "stock_kline", "seal_heatmap", "seal_timeline",
    "sector_constituents", "dragon_tiger_feedback", "hot_money_seat_map",
}
PRIVATE = {"watchlist_list", "next_day_plan_list"}
WRITES = {
    "watchlist_upsert", "daily_replay_upsert", "ai_market_brief", "next_day_plan_upsert",
    "auction_expectation_diff", "alert_rule_upsert",
}


def listed_tools(text):
    return re.findall(r"^- `([a-z_]+)`\s*$", text, re.MULTILINE)


class ContractTest(unittest.TestCase):
    def test_contract_catalog_and_profiles(self):
        self.assertEqual(len(CATALOG), 34)
        self.assertEqual(len({t["category"] for t in CATALOG.values()}), 12)
        self.assertEqual({p: len(v) for p, v in CONTRACT["profiles"].items()},
                         {"all": 34, "intraday": 10, "review": 13, "lite": 6})
        for p, tools in CONTRACT["profiles"].items():
            expected = {t["name"] for t in CATALOG.values() if p == "all" or p in t["profiles"]}
            self.assertEqual(set(tools), expected)
            self.assertEqual(len(tools), len(expected))
        self.assertEqual({t for t, spec in CATALOG.items() if not spec["annotations"]["readOnlyHint"]}, WRITES)
        self.assertFalse(REMOVED & CATALOG.keys())

    def test_presets_exact_policy_and_safe_scope(self):
        self.assertEqual(len(POLICIES), 12)
        for slug, policy in POLICIES.items():
            general = (ROOT / ("presets/" + slug + ".md")).read_text()
            dsh = (ROOT / ("presets/dsh/" + slug + ".md")).read_text()
            names = policy["tools"]
            with self.subTest(slug=slug):
                self.assertEqual(listed_tools(general), names)
                self.assertEqual(listed_tools(dsh), names)
                self.assertEqual(re.findall(r"^  - ([a-z_]+)$", dsh.split("---")[1], re.MULTILINE), names)
                self.assertEqual(len(names), len(set(names)))
                self.assertTrue(set(names) <= CATALOG.keys())
                self.assertFalse(set(names) & (WRITES | PRIVATE | REMOVED))
                self.assertIn("（" + str(len(names)) + " 个", general)
                self.assertIn("数量**：`" + str(len(names)) + "`", dsh)
                for text in [general, dsh]:
                    self.assertIn("Host 必须以真实工具白名单约束", text)
                    self.assertIn("禁止", text)
                    self.assertIn("、自选股、交割单", text)
                    self.assertIn("不在回复中 @", text)
                for tool, rule in policy["modes"].items():
                    self.assertIn(tool, names)
                    self.assertIn(rule["parameter"], CATALOG[tool]["inputSchema"]["properties"])
                    self.assertTrue(rule["allowed"])

    def test_migration_does_not_widen_v1_role_grants(self):
        legacy = json.loads((ROOT / "tests/legacy-presets-v1.json").read_text())["presets"]
        controls = {
            "market_overview": ("section", {"market_overview":"all", "limit_stats":"limit_stats", "limit_up_promotion_stats":"promotion"}),
            "limit_up_ladder": ("days", {"limit_up_ladder":"single", "multi_day_ladder":"multiple"}),
            "limit_pool": ("type", {"limit_up_pool":"zt", "broken_limit_pool":"zb", "limit_down_pool":"dt"}),
            "stock_quote": ("klineLimit", {"stock_quote":"absent", "stock_kline":"present"}),
            "limit_up_seal": ("view", {"seal_heatmap":"heatmap", "seal_timeline":"timeline"}),
            "sector_capital_flow": ("sectorCode", {"sector_capital_flow":"absent", "sector_constituents":"present"}),
            "dragon_tiger_list": ("view", {"dragon_tiger_list":"board", "hot_money_seat_map":"seat_map", "dragon_tiger_feedback":"feedback"}),
        }
        aliases = {old: new for new, (_, options) in controls.items() for old in options}
        self.assertEqual(set(legacy), set(POLICIES))
        for slug, history in legacy.items():
            policy = POLICIES[slug]
            expected = {aliases.get(tool, tool) for tool in history if tool not in PRIVATE | WRITES}
            self.assertEqual(set(policy["tools"]), expected, slug)
            expected_modes = {}
            for tool, (param, opts) in controls.items():
                allowed = [v for old, v in opts.items() if old in history]
                if allowed:
                    expected_modes[tool] = {"parameter":param, "allowed":allowed}
            self.assertEqual(policy["modes"], expected_modes, slug)

    def test_skill_tool_lists_and_old_refs(self):
        files = list((ROOT / "skills").glob("*/SKILL.md"))
        self.assertEqual(len(files), 5)
        for f in files:
            text = f.read_text()
            names = listed_tools(text)
            self.assertTrue(set(names) <= CATALOG.keys())
            self.assertEqual(len(names), len(set(names)))
            self.assertIn(str(len(names)) + " 个", text)
            # Old tool names must not remain as standalone call references.
            self.assertFalse(set(re.findall(r"`([a-z_]+)`", text)) & REMOVED)
        for f in list((ROOT / "presets").glob("*.md")) + list((ROOT / "presets/dsh").glob("*.md")):
            self.assertFalse(set(re.findall(r"`([a-z_]+)`", f.read_text())) & REMOVED)
        allowed_private = {"auction-review", "discipline-guard"}
        for f in files:
            if f.parent.name not in allowed_private:
                self.assertFalse(set(listed_tools(f.read_text())) & (WRITES | PRIVATE))
        self.assertIn("09:25 后", (ROOT / "skills/auction-review/SKILL.md").read_text())

    def test_metadata_versions_and_bilingual_counts(self):
        for name in ("server.json", ".claude-plugin/plugin.json", ".claude-plugin/marketplace.json",
                     ".cursor-plugin/plugin.json", ".cursor-plugin/marketplace.json"):
            obj = json.loads((ROOT / name).read_text())
            self.assertEqual(obj.get("version") or obj["metadata"]["version"], "2.0.0")
        for name in ("README.md", "README.zh-CN.md", "presets/README.md"):
            text = (ROOT / name).read_text()
            for slug, policy in POLICIES.items():
                row = next(line for line in text.splitlines() if "/dsh/" + slug + ".md" in line or "](dsh/" + slug + ".md)" in line)
                self.assertTrue(row.endswith("| " + str(len(policy["tools"])) + " |"), (name, slug, row))

    def test_package_contains_contract_and_modes(self):
        with tempfile.TemporaryDirectory(prefix="alphaloom-v2-test-") as tmp:
            out = builder.build_package(Path(tmp) / "pkg")
            result = builder.validate_package(out)
            self.assertEqual(result["presets"], 24)
            for file in ("mcp-contract-v2.json", "preset-permissions-v2.json", "mcp-migration-v2.md"):
                self.assertTrue((out / "configs" / file).is_file())


class ClientTest(unittest.TestCase):
    def main(self, args):
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            return client.main(args)

    def test_url_preserves_origin_query_and_profile(self):
        base = "https://example.test/api/mcp?extra=yes&profile=all"
        self.assertEqual(client._endpoint_url(base, "lite", manifest=True),
                         "https://example.test/api/mcp/manifest?extra=yes&profile=lite")
        self.assertEqual(client._endpoint_url(base, None), base)
        for bad in ("http://example.test/api/mcp", "https://a:b@example.test/api/mcp",
                    "https://example.test/api/mcp#x", base + "&profile=lite"):
            with self.assertRaises(ValueError):
                client._endpoint_url(bad)

    def test_manifest_derived_and_no_implicit_fallback(self):
        with patch.object(client, "fetch_manifest", return_value={"tools": []}) as fetch:
            self.assertEqual(self.main(["--url", "https://example.test/api/mcp", "--profile", "lite", "manifest"]), 0)
            self.assertEqual(fetch.call_args.args[0], "https://example.test/api/mcp/manifest?profile=lite")
            self.assertEqual(self.main(["manifest", "--manifest-url", "https://example.test/custom.json"]), 0)
            self.assertEqual(fetch.call_args.args[0], "https://example.test/custom.json")

    def test_preset_mode_denials_before_rpc(self):
        cases = [
            ("technical-analyst", "market_overview", {}),
            ("risk-auditor", "limit_up_ladder", {"days": 1}),
            ("contrarian-trader", "stock_quote", {"code":"600519"}),
            ("short-term-trader", "limit_pool", {"type":"zt"}),
            ("short-term-trader", "dragon_tiger_list", {"view":"seat_map"}),
            ("short-term-trader", "sector_capital_flow", {"sectorCode":"BK0447"}),
            ("darvas", "stock_quote", {"code":"600519","klineLimit":4}),
            ("short-term-trader", "stock_search", {"q":"示例"}),
        ]
        with patch.object(client, "mcp_rpc") as rpc:
            for role, tool, args in cases:
                self.assertNotEqual(self.main(["--preset",role,"call",tool,json.dumps(args)]), 0)
            rpc.assert_not_called()

    def test_allowed_preset_modes_and_error_exit(self):
        with patch.object(client, "mcp_rpc", return_value={"result": {"content": []}}) as rpc:
            self.assertEqual(self.main(["--preset","technical-analyst","call","market_overview",'{"section":"limit_stats"}']), 0)
            self.assertEqual(rpc.call_args.args[1]["arguments"], {"section": "limit_stats"})
        with patch.object(client, "mcp_rpc", return_value={"result": {"isError": True}}):
            self.assertEqual(self.main(["call","market_overview"]), 1)

    def test_private_and_write_guards_even_with_preset(self):
        with patch.object(client, "mcp_rpc", return_value={"result":{"content":[]}}) as rpc:
            self.assertEqual(self.main(["call","next_day_plan_list"]), 2)
            self.assertEqual(self.main(["call","auction_expectation_diff","--allow-private"]), 2)
            self.assertEqual(self.main(["call","auction_expectation_diff","--allow-write"]), 2)
            self.assertEqual(self.main(["call","ai_market_brief"]), 2)
            self.assertEqual(self.main(["call","trade_journal_add","--allow-write"]), 2)
            self.assertNotEqual(self.main(["--preset","short-term-trader","call","auction_expectation_diff","--allow-private","--allow-write"]), 0)
            rpc.assert_not_called()
            # Synthetic mock only: no real plan or external write performed.
            self.assertEqual(self.main(["call","auction_expectation_diff","--allow-private","--allow-write"]), 0)
            rpc.assert_called_once()

    def test_list_filters_preset_and_uses_anonymous_discovery(self):
        fake = {"result":{"tools":[{"name":x} for x in CATALOG]}}
        stream = io.StringIO()
        with patch.object(client,"mcp_rpc",return_value=fake) as rpc, contextlib.redirect_stdout(stream):
            self.assertEqual(client.main(["--preset","technical-analyst","list","--json"]),0)
        self.assertEqual({t["name"] for t in json.loads(stream.getvalue())}, set(POLICIES["technical-analyst"]["tools"]))
        self.assertEqual(rpc.call_args.kwargs["api_key"], "")

    def test_no_redirect(self):
        h=client._RejectRedirects()
        self.assertIsNone(h.redirect_request(None, None, 302, "", {}, "https://example.test"))
