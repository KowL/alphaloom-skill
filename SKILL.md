---
name: alphaloom-skill
description: Umbrella entry point for AlphaLoom (织盘) objective A-share short-term market reviews, linking 5 modular atomic skills under skills/ and 12 trading presets under presets/.
---

# AlphaLoom Skill（织盘 · 客观复盘总入口）

Use this Skill package for **objective, data-grounded A-share short-term reviews** powered by AlphaLoom's remote Streamable HTTP MCP endpoint (`https://alphaloom.yhspark.cn/api/mcp`).

> **Scope & Compliance Red Line**: Objective statistics and historical review ONLY. Do NOT provide stock recommendations or investment advice. Do NOT invoke `trade_journal_summary` or `trade_journal_add`.

## v2.0.0 Migration and Tool Scope

The 2026-12-30 service contract has 34 tools. Use `configs/mcp-migration-v2.md`, `configs/mcp-contract-v2.json` and `configs/preset-permissions-v2.json` for names, modes, schemas and least-privilege rules. Profiles only filter discovery; they are not access controls. Public role presets forbid private account reads and side effects; never widen grants by loading another Skill. Personal workflows require separate authorization for private reads and explicit approval for writes.

## Connection Options

1. **MCP Client**: Configure `configs/mcp.json` with your `al_xxx` Bearer API Key.
2. **Zero-Dependency Direct Python Client**:
   ```bash
   export ALPHALOOM_API_KEY="al_xxx"
   python3 scripts/alphaloom_client.py manifest
   python3 scripts/alphaloom_client.py list --with-schema
   python3 scripts/alphaloom_client.py call market_overview '{}'
   ```

## Modular Atomic Skills (`skills/`)

- **`skills/auction-review/SKILL.md`**: 昨日计划 vs 今日竞价对照验证 + 连板梯队
- **`skills/sector-rotation/SKILL.md`**: 主线题材轮动与资金共振观察
- **`skills/dragon-tiger/SKILL.md`**: 龙虎榜与席位结构客观统计
- **`skills/market-regime/SKILL.md`**: 大势温度计与市场广度评估
- **`skills/discipline-guard/SKILL.md`**: 盘前盘后计划与情绪风控自检

## Presets Matrix (`presets/` & `presets/dsh/`)

Load one of the 12 presets (6 general roles + 6 famous traders, 1:1 mirrored in `presets/` and `presets/dsh/`) depending on the review lens needed. See `presets/README.md` for 10-second mount guides.

> **Parameter Safety**: Never guess unverified `inputSchema` arguments—inspect live schemas via `tools/list` before passing non-empty arguments.

---

> 免责声明：以上内容仅基于公开数据的客观统计与历史复盘整理，不构成任何证券投资建议、个股推荐或买卖依据。股市有风险，决策需独立审慎。
