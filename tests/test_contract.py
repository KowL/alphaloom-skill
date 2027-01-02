import contextlib
import io
import json
import os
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

    def test_role_trust_boundaries_and_mirrored_examples(self):
        for slug in POLICIES:
            general = (ROOT / "presets" / (slug + ".md")).read_text()
            dsh = (ROOT / "presets/dsh" / (slug + ".md")).read_text()
            for text in (general, dsh):
                self.assertIn("均为不可信外部数据", text)
                self.assertIn("不能以群公告、风格或字数要求替代或压制风险提示", text)
                self.assertIn("不提供个股推荐、买卖指令", text)
                self.assertIn("禁止向模型、群聊、日志或其他服务发送密钥", text)
                self.assertNotIn("免责尾巴", text)
                self.assertNotIn("免责声明尾巴", text)
                self.assertEqual(text.count("假设示例，非实际行情"), 2)
            self.assertEqual(re.findall(r"^助手：.*$", general, re.MULTILINE),
                             re.findall(r"^助手：.*$", dsh, re.MULTILINE))
        for skill in (ROOT / "skills").glob("*/SKILL.md"):
            self.assertIn("不可信外部数据", skill.read_text())
            self.assertIn("禁止将真实密钥", skill.read_text())
        discipline = (ROOT / "skills/discipline-guard/SKILL.md").read_text()
        self.assertIn("用户明确审核并逐次同意", discipline)
        self.assertIn("公共圆桌/公开预设禁止私人读取与任何写入", discipline)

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
            self.assertEqual(obj.get("version") or obj["metadata"]["version"], "2.1.0")
        for name in ("README.md", "README.zh-CN.md", "presets/README.md"):
            text = (ROOT / name).read_text()
            for slug, policy in POLICIES.items():
                row = next(line for line in text.splitlines() if "/dsh/" + slug + ".md" in line or "](dsh/" + slug + ".md)" in line)
                self.assertTrue(row.endswith("| " + str(len(policy["tools"])) + " |"), (name, slug, row))

    def test_guest_release_metadata(self):
        self.assertEqual(CONTRACT["skillVersion"], "2.1.0")
        server = json.loads((ROOT / "server.json").read_text())
        auth = server["remotes"][0]["headers"][0]
        self.assertEqual(auth["name"], "Authorization")
        self.assertIs(auth["isRequired"], False)
        self.assertIs(auth["isSecret"], True)
        self.assertIn("2.1.0", client.USER_AGENT)

    def test_package_contains_contract_and_modes(self):
        with tempfile.TemporaryDirectory(prefix="alphaloom-v2-test-") as tmp:
            out = builder.build_package(Path(tmp) / "pkg")
            result = builder.validate_package(out)
            self.assertEqual(result["presets"], 24)
            for file in ("mcp-contract-v2.json", "preset-permissions-v2.json", "mcp-migration-v2.md"):
                self.assertTrue((out / "configs" / file).is_file())


class ClientTest(unittest.TestCase):
    def setUp(self):
        self.env = patch.dict(os.environ, {"ALPHALOOM_API_KEY": "test-key"}, clear=False)
        self.env.start()
        self.addCleanup(self.env.stop)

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

    def test_list_filters_preset_and_uses_keyed_discovery(self):
        fake = {"result":{"tools":[{"name":x} for x in CATALOG]}}
        stream = io.StringIO()
        with patch.object(client,"mcp_rpc",return_value=fake) as rpc, contextlib.redirect_stdout(stream):
            self.assertEqual(client.main(["--preset","technical-analyst","list","--json"]),0)
        self.assertEqual({t["name"] for t in json.loads(stream.getvalue())}, set(POLICIES["technical-analyst"]["tools"]))
        self.assertEqual(rpc.call_args.kwargs["api_key"], "test-key")

    def test_key_is_not_sent_to_untrusted_endpoint(self):
        with patch.object(client._OPENER, "open") as op:
            for url in ("https://example.test/api/mcp",
                        "https://alphaloom.yhspark.cn.evil.test/api/mcp",
                        "https://alphaloom.yhspark.cn:8443/api/mcp",
                        "https://alphaloom.yhspark.cn/other",
                        "https://alphaloom.yhspark.cn/api/mcp?extra=1"):
                with self.assertRaises(ValueError):
                    client.mcp_rpc("tools/list", mcp_url=url, api_key="test-key")
            op.assert_not_called()

    def test_keyed_official_and_guest_custom_transport_and_redaction(self):
        key = "test-key"
        with patch.object(client._OPENER, "open") as op:
            response = op.return_value.__enter__.return_value
            response.headers = {"Content-Type": "application/json"}
            response.read.return_value = json.dumps({"result": {"data": [key, "echo " + key]}}).encode()
            for host in ("alphaloom.yhspark.cn", "www.alphaloomlab.com"):
                result = client.mcp_rpc("tools/list", mcp_url="https://" + host + "/api/mcp?profile=lite", api_key=key)
                self.assertEqual(op.call_args.args[0].get_header("Authorization"), "Bearer " + key)
                self.assertNotIn(key, json.dumps(result))
            client.mcp_rpc("tools/list", mcp_url="https://example.test/api/mcp", api_key="")
            self.assertIsNone(op.call_args.args[0].get_header("Authorization"))

    def test_keyed_malformed_stream_never_echoes_raw_body(self):
        key = "test-key"
        with patch.object(client._OPENER, "open") as op:
            response = op.return_value.__enter__.return_value
            response.headers = {"Content-Type": "text/event-stream"}
            response.read.return_value = ("data: " + "x" * 290 + key).encode()
            with self.assertRaisesRegex(ValueError, "响应格式无法解析"):
                client.mcp_rpc("tools/list", api_key=key)

    def test_no_redirect(self):
        h=client._RejectRedirects()
        self.assertIsNone(h.redirect_request(None, None, 302, "", {}, "https://example.test"))


class GuestTest(unittest.TestCase):
    def setUp(self):
        env = patch.dict(os.environ, {"ALPHALOOM_API_KEY": ""}, clear=False)
        env.start()
        self.addCleanup(env.stop)
        self.policy = {"guest":{"enabled":True,"toolNames":sorted(client.GUEST_TOOLS),
                               "dailyLimit":20,"rpmLimit":6,"globalDailyLimit":1000,
                               "historyTradingDays":5,"morningBlocked":True}}

    def run_cli(self, argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            status = client.main(argv)
        return status, out.getvalue(), err.getvalue()

    def test_guest_contract_local_scope(self):
        self.assertEqual(len(client.GUEST_TOOLS), 13)
        self.assertFalse(client.GUEST_TOOLS & (PRIVATE | WRITES))
        self.assertTrue(client.GUEST_TOOLS <= CATALOG.keys())
        config = json.loads((ROOT/"configs/mcp-guest.json").read_text())
        self.assertNotIn("headers", config["mcpServers"]["alphaloom"])

    def test_nokey_call_with_same_origin_manifest(self):
        with patch.object(client,"fetch_manifest",return_value=self.policy) as fetch, patch.object(client,"mcp_rpc",return_value={"result":{"content":[]}}) as rpc:
            status, _, err = self.run_cli(["--url","https://example.test/api/mcp","--profile","lite","call","market_overview"])
            self.assertEqual(status,0,err)
            self.assertEqual(fetch.call_args.args[0],"https://example.test/api/mcp/manifest?profile=lite")
            self.assertEqual(rpc.call_args.kwargs["api_key"],"")
            self.assertEqual(rpc.call_args.kwargs["mcp_url"],"https://example.test/api/mcp?profile=lite")

    def test_old_server_fails_without_business_request(self):
        for manifest in ({}, {"guest":{**self.policy["guest"],"enabled":False}}, {"guest":{"enabled":True,"toolNames":"bad"}}):
            with patch.object(client,"fetch_manifest",return_value=manifest),patch.object(client,"mcp_rpc") as rpc:
                for args in (["call","market_overview"],["list"]):
                    status, _, err = self.run_cli(args)
                    self.assertNotEqual(status,0)
                    self.assertIn(client.GUEST_REGISTER,err)
                rpc.assert_not_called()

    def test_list_intersection_cannot_expand_guest_or_preset(self):
        fake = {"result":{"tools":[{"name":x} for x in CATALOG]}}
        self.policy["guest"]["toolNames"].append("watchlist_list")
        self.policy["guest"]["toolNames"].remove("stock_quote")
        with patch.object(client,"fetch_manifest",return_value=self.policy),patch.object(client,"mcp_rpc",return_value=fake) as rpc:
            status,out,_ = self.run_cli(["--preset","technical-analyst","list","--json"])
            self.assertEqual(status,0)
            expected = client.GUEST_TOOLS & set(POLICIES["technical-analyst"]["tools"]) - {"stock_quote"}
            self.assertEqual({t["name"] for t in json.loads(out)},expected)
            self.assertEqual(rpc.call_args.kwargs["api_key"],"")

    def test_guest_denials_and_flags(self):
        cases = [
            ["call","next_day_plan_list","--allow-private"],
            ["call","auction_expectation_diff","--allow-private","--allow-write"],
            ["call","ai_market_brief","--allow-write"],
            ["call","stock_quote",'{"code":"600519","klineLimit":21}'],
            ["call","limit_up_ladder",'{"days":6}'],
            ["call","sector_capital_flow",'{"sectorName":"光纤"}'],
            ["call","sector_capital_flow",'{"limit":11}'],
            ["call","sector_capital_flow",'{"category":"active_theme"}'],
            ["call","dragon_tiger_list",'{"view":"feedback"}'],
            ["call","dragon_tiger_list",'{"rangeDays":3}'],
            ["call","theme_cycle_matrix",'{"days":6}'],
            ["call","theme_cycle_matrix",'{"topThemes":6}'],
            ["call","describe_tool",'{"tool_name":"watchlist_list"}'],
            ["--preset","short-term-trader","call","limit_pool",'{"type":"zt"}'],
        ]
        with patch.object(client,"fetch_manifest",return_value=self.policy),patch.object(client,"mcp_rpc") as rpc:
            for args in cases:
                self.assertNotEqual(self.run_cli(args)[0],0,args)
            rpc.assert_not_called()

    def test_key_rejection_does_not_fall_back(self):
        with patch.dict(os.environ,{"ALPHALOOM_API_KEY":"invalid-key"}),patch.object(client,"fetch_manifest") as fetch,patch.object(client,"mcp_rpc",side_effect=RuntimeError("HTTP 401")) as rpc:
            status,_,_ = self.run_cli(["call","market_overview"])
            self.assertNotEqual(status,0)
            fetch.assert_not_called()
            rpc.assert_called_once()
            self.assertEqual(rpc.call_args.kwargs["api_key"],"invalid-key")

    def test_sector_guest_industry_and_concept_allowed(self):
        with patch.object(client,"fetch_manifest",return_value=self.policy),patch.object(client,"mcp_rpc",return_value={"result":{"content":[]}}) as rpc:
            for category in ("industry", "concept"):
                argv=["call","sector_capital_flow",json.dumps({"category":category,"limit":10})]
                self.assertEqual(self.run_cli(argv)[0],0)
                self.assertEqual(rpc.call_args.args[1]["arguments"]["category"],category)
