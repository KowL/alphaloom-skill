# AlphaLoom Skill

[![GitHub License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![MCP Remote](https://img.shields.io/badge/MCP-Streamable%20HTTP-0f766e.svg)](https://www.alphaloomlab.com/mcp)
[![Python 3.8+](https://img.shields.io/badge/python-3.8%2B-3776ab.svg)](scripts/alphaloom_client.py)
[![GitHub Stars](https://img.shields.io/github/stars/KowL/alphaloom-skill?style=social)](https://github.com/KowL/alphaloom-skill)

[中文文档](README.zh-CN.md) | **English**

> **Weave the tape. Find the alpha.** / **织盘成脉，寻觅大道**

**AlphaLoom Skill** is an open-source review workflow package and multi-style trading preset matrix built for the **AlphaLoom (织盘)** remote A-share short-term market data MCP service:
- **5 modular atomic skills** under `skills/` (install individually as needed)
- **12 trading presets** (6 general trading roles + 6 famous traders), mirrored 1:1 between general `presets/` and DSH Agent `presets/dsh/` editions
- **Zero-dependency Python 3 client** (`scripts/alphaloom_client.py`) for direct JSON-RPC access without requiring an MCP client

- Website: <https://www.alphaloomlab.com/>
- Public MCP Directory: <https://www.alphaloomlab.com/mcp>
- Remote Streamable HTTP Endpoint: `https://www.alphaloomlab.com/api/mcp`
- Public Manifest: <https://www.alphaloomlab.com/api/mcp/manifest> (39 tools across 11 categories; all workflows and whitelists in this repository cover these **39 objective review tools** and exclude `trade_journal_summary` and `trade_journal_add`).

---

## Quick Start

### Option A: Zero-Dependency Python Script (No MCP Client Required)

```bash
export ALPHALOOM_API_KEY="al_your_api_key_here"

# Inspect public manifest metadata (no key required)
python3 scripts/alphaloom_client.py manifest

# Fetch live tools and inputSchema definitions
python3 scripts/alphaloom_client.py list --with-schema

# Call a tool by name with JSON arguments
python3 scripts/alphaloom_client.py call market_overview '{}'
python3 scripts/alphaloom_client.py call auction_expectation_diff '{}'
python3 scripts/alphaloom_client.py call limit_up_ladder '{}'
```

### Option B: Connect via MCP Client (Cursor / Claude Desktop / Cherry Studio)

Copy [`configs/mcp.json`](configs/mcp.json) into your client's MCP configuration and replace `YOUR_ALPHALOOM_API_KEY` with your real `al_...` key. See [`presets/README.md`](presets/README.md) for 10-second mount guides across ChatGPT, Claude, Gemini, Cursor, Cherry Studio, and DSH Agent.

---

## Modular Atomic Skills (`skills/`)

| Skill | Focus |
| :--- | :--- |
| [`skills/auction-review/SKILL.md`](skills/auction-review/SKILL.md) | 昨日计划 vs 今日竞价对照验证 + 连板梯队 |
| [`skills/sector-rotation/SKILL.md`](skills/sector-rotation/SKILL.md) | 主线题材轮动与资金共振观察 |
| [`skills/dragon-tiger/SKILL.md`](skills/dragon-tiger/SKILL.md) | 龙虎榜与席位结构客观统计 |
| [`skills/market-regime/SKILL.md`](skills/market-regime/SKILL.md) | 大势温度计与市场广度评估 |
| [`skills/discipline-guard/SKILL.md`](skills/discipline-guard/SKILL.md) | 盘前盘后计划与情绪风控自检 |

---

## 12 Trading Presets Matrix (General & DSH 1:1)

| # | Group | Name | General | DSH Edition | Whitelisted Tools |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | 通用交易角色 | 短线交易员 | [`presets/short-term-trader.md`](presets/short-term-trader.md) | [`presets/dsh/short-term-trader.md`](presets/dsh/short-term-trader.md) | 18 |
| 2 | 通用交易角色 | 波段交易员 | [`presets/swing-trader.md`](presets/swing-trader.md) | [`presets/dsh/swing-trader.md`](presets/dsh/swing-trader.md) | 13 |
| 3 | 通用交易角色 | 技术分析师 | [`presets/technical-analyst.md`](presets/technical-analyst.md) | [`presets/dsh/technical-analyst.md`](presets/dsh/technical-analyst.md) | 12 |
| 4 | 通用交易角色 | 风险审核官 | [`presets/risk-auditor.md`](presets/risk-auditor.md) | [`presets/dsh/risk-auditor.md`](presets/dsh/risk-auditor.md) | 13 |
| 5 | 通用交易角色 | 逆向潜伏交易员 | [`presets/contrarian-trader.md`](presets/contrarian-trader.md) | [`presets/dsh/contrarian-trader.md`](presets/dsh/contrarian-trader.md) | 13 |
| 6 | 通用交易角色 | 大势策略师 | [`presets/macro-strategist.md`](presets/macro-strategist.md) | [`presets/dsh/macro-strategist.md`](presets/dsh/macro-strategist.md) | 12 |
| 7 | 著名交易员 | 利佛摩尔 | [`presets/livermore.md`](presets/livermore.md) | [`presets/dsh/livermore.md`](presets/dsh/livermore.md) | 14 |
| 8 | 著名交易员 | 陈小群 | [`presets/chen-xiaoqun.md`](presets/chen-xiaoqun.md) | [`presets/dsh/chen-xiaoqun.md`](presets/dsh/chen-xiaoqun.md) | 18 |
| 9 | 著名交易员 | 赵老哥 | [`presets/zhao-laoge.md`](presets/zhao-laoge.md) | [`presets/dsh/zhao-laoge.md`](presets/dsh/zhao-laoge.md) | 17 |
| 10 | 著名交易员 | 欧奈尔 | [`presets/oneil.md`](presets/oneil.md) | [`presets/dsh/oneil.md`](presets/dsh/oneil.md) | 12 |
| 11 | 著名交易员 | 米勒维尼 | [`presets/minervini.md`](presets/minervini.md) | [`presets/dsh/minervini.md`](presets/dsh/minervini.md) | 12 |
| 12 | 著名交易员 | 达瓦斯 | [`presets/darvas.md`](presets/darvas.md) | [`presets/dsh/darvas.md`](presets/dsh/darvas.md) | 11 |

> Note: All 12 presets use crisp, human-like review voices without repetitive per-message disclaimers or robotic opening refusals. The 6 famous trader presets summarize public books, interviews, and widely circulated discussions only—never impersonating real individuals. **For group chats, pin the compliance notice once in your group announcement** (ready-to-copy text in [`presets/README.md`](presets/README.md)).

---

## Plans & Quota

| Plan | Price | Daily Limit | Rate Limit | Trading Day 09:15–10:30 |
| :--- | :--- | :--- | :--- | :--- |
| **Free** | ¥0 / permanent | 50 requests/day | 30 RPM | **Paused** |
| **Pro** | ¥199 / year | 500 requests/day | 40 RPM | Available |
| **Max** | ¥799 / year | 5,000 requests/day | 60 RPM | Available |

Redemption code activation and Aifadian (爱发电) subscription are supported.

---

## Repository Structure

```text
alphaloom-skill/
├── README.md                          # English documentation
├── README.zh-CN.md                    # Chinese documentation
├── SKILL.md                           # Umbrella entry skill
├── skills/                            # 5 modular atomic skills
│   ├── auction-review/SKILL.md
│   ├── sector-rotation/SKILL.md
│   ├── dragon-tiger/SKILL.md
│   ├── market-regime/SKILL.md
│   └── discipline-guard/SKILL.md
├── presets/                           # 12 general presets
│   ├── README.md                      # 10-second mount guide
│   ├── short-term-trader.md
│   ├── swing-trader.md
│   ├── technical-analyst.md
│   ├── risk-auditor.md
│   ├── contrarian-trader.md
│   ├── macro-strategist.md
│   ├── livermore.md
│   ├── chen-xiaoqun.md
│   ├── zhao-laoge.md
│   ├── oneil.md
│   ├── minervini.md
│   ├── darvas.md
│   └── dsh/                           # 12 DSH Agent presets (1:1 parity + verified whitelists)
│       ├── short-term-trader.md
│       ├── swing-trader.md
│       ├── technical-analyst.md
│       ├── risk-auditor.md
│       ├── contrarian-trader.md
│       ├── macro-strategist.md
│       ├── livermore.md
│       ├── chen-xiaoqun.md
│       ├── zhao-laoge.md
│       ├── oneil.md
│       ├── minervini.md
│       └── darvas.md
├── scripts/
│   └── alphaloom_client.py            # Zero-dependency Python 3 JSON-RPC client
├── configs/
│   └── mcp.json                       # Remote Streamable HTTP MCP config example
├── examples/
│   └── auction_review_template.md     # Objective auction review template (placeholder data)
├── server.json                        # Official MCP Registry submission draft
├── .env.example                       # Environment variable template
├── .gitignore                         # Git ignore rules
└── LICENSE                            # MIT License
```

---

## Compliance & Disclaimer

**Objective Statistics & Historical Review Only.** AlphaLoom Skill, all modular workflows, and all 12 presets are strictly for objective market statistics and historical review—never investment advice or stock recommendations. Trade journal tools (`trade_journal_summary`, `trade_journal_add`) are excluded from all workflows and whitelists.

## License

Licensed under the [MIT License](LICENSE). Replace `KowL` placeholders before publishing to GitHub or submitting `server.json`.
