# AlphaLoom Skill

[![GitHub License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![MCP Remote](https://img.shields.io/badge/MCP-Streamable%20HTTP-0f766e.svg)](https://www.alphaloomlab.com/mcp)
[![Python 3.8+](https://img.shields.io/badge/python-3.8%2B-3776ab.svg)](scripts/alphaloom_client.py)
[![GitHub Stars](https://img.shields.io/github/stars/YOUR_GITHUB_OWNER/alphaloom-skill?style=social)](https://github.com/YOUR_GITHUB_OWNER/alphaloom-skill)

[中文文档](README.zh-CN.md) | **English**

> **Weave the tape. Find the alpha.** / **织盘成脉，寻觅大道**

**AlphaLoom Skill** is an open-source review workflow and lightweight client package for the **AlphaLoom (织盘)** remote A-share short-term market data MCP service. It packages reusable agent instructions (`SKILL.md`), a zero-dependency Python 3 direct-call client, and structured review templates focused on **objective post-market plan vs. call auction verification** and **market sentiment / consecutive-board ladder reviews**.

- Website: <https://www.alphaloomlab.com/>
- Public MCP Directory: <https://www.alphaloomlab.com/mcp>
- Remote Streamable HTTP Endpoint: `https://www.alphaloomlab.com/api/mcp`
- Public Manifest: <https://www.alphaloomlab.com/api/mcp/manifest> (41 tools across 11 categories; this Skill workflow strictly focuses on **39 objective data/review tools** and excludes trade-journal tools `trade_journal_summary` and `trade_journal_add`).

---

## Quick Start

### 1. Get an API Key

1. Sign in at <https://www.alphaloomlab.com/>.
2. Open <https://www.alphaloomlab.com/mcp> to generate your Bearer API Key (prefix `al_`).
3. Keep your key secret—never commit `.env` or real keys to Git.

### Option A: Zero-Dependency Python Script (No MCP Client Required)

Works in any terminal, CI workflow, or AI agent environment that can run Python 3—no MCP client installation or `pip install` needed.

```bash
export ALPHALOOM_API_KEY="al_your_api_key_here"

# Inspect public manifest metadata (works even without an API key)
python3 scripts/alphaloom_client.py manifest

# List tools and parameter schemas returned by the remote MCP server
python3 scripts/alphaloom_client.py list

# Call a tool by name with JSON arguments
python3 scripts/alphaloom_client.py call market_overview '{}'
python3 scripts/alphaloom_client.py call auction_expectation_diff '{}'
python3 scripts/alphaloom_client.py call limit_up_ladder '{}'
```

### Option B: Connect via MCP Client (Cursor / Claude Desktop / Cherry Studio)

Copy [`configs/mcp.json`](configs/mcp.json) into your client's MCP configuration file and replace `YOUR_ALPHALOOM_API_KEY` with your real `al_...` key:

```json
{
  "mcpServers": {
    "alphaloom": {
      "type": "streamable-http",
      "url": "https://www.alphaloomlab.com/api/mcp",
      "headers": {
        "Authorization": "Bearer YOUR_ALPHALOOM_API_KEY"
      }
    }
  }
}
```

### Option C: Install as an Agent Skill

Copy `SKILL.md`, `scripts/`, and `examples/` into your agent's skills directory (for example `.claude/skills/alphaloom-skill/` or your platform's custom skill folder), set `ALPHALOOM_API_KEY`, and invoke the review workflow.

---

## Core Workflows Covered

1. **Plan vs. Call Auction Verification (`昨日计划 vs 今日竞价对照验证`)**
   - Uses `next_day_plan_list`, `auction_expectation_diff`, `auction_monitor`, and `sector_capital_flow` to compare prior post-market expectations against `09:15–09:25` call auction prints objectively.
   - See [`examples/auction_review_template.md`](examples/auction_review_template.md) for the output layout (sample placeholder data only).
2. **Market Sentiment & Consecutive-Board Ladder Review**
   - Uses `market_overview`, `limit_stats`, `limit_up_promotion_stats`, `sentiment_radar`, `limit_up_ladder`, `multi_day_ladder`, `broken_limit_pool`, `limit_down_pool`, and `theme_cycle_matrix`.
3. **Capital Flow & Post-Market Archive**
   - Uses `sector_rotation_matrix`, `dragon_tiger_list`, `dragon_tiger_feedback`, `hot_money_seat_map`, `stock_anomaly_check`, and `data_source_status`.

---

## Plans & Quota

Quota details are sourced from the live public manifest (<https://www.alphaloomlab.com/api/mcp/manifest>):

| Plan | Price | Daily Limit | Rate Limit | Trading Day 09:15–10:30 |
| :--- | :--- | :--- | :--- | :--- |
| **Free** | ¥0 / permanent | 50 requests/day | 30 RPM | **Paused** |
| **Pro** | ¥199 / year | 500 requests/day | 40 RPM | Available |
| **Max** | ¥799 / year | 5,000 requests/day | 60 RPM | Available |

Redemption code activation and Aifadian (爱发电) subscription are supported. Visit <https://www.alphaloomlab.com/mcp> for the latest plan details.

---

## Repository Structure

```text
alphaloom-skill/
├── README.md                          # English documentation
├── README.zh-CN.md                    # Chinese documentation
├── SKILL.md                           # Standard Agent Skill workflow specification
├── scripts/
│   └── alphaloom_client.py            # Zero-dependency Python 3 JSON-RPC client
├── configs/
│   └── mcp.json                       # Remote Streamable HTTP MCP client config example
├── examples/
│   └── auction_review_template.md     # Objective auction verification output template
├── server.json                        # Official MCP Registry submission draft
├── .env.example                       # Environment variable template
├── .gitignore                         # Git ignore rules
└── LICENSE                            # MIT License
```

---

## Compliance & Disclaimer

**Objective Statistics & Historical Review Only.**

- AlphaLoom Skill and the remote AlphaLoom MCP service are designed strictly for **objective market statistics, data aggregation, and historical/post-market review**.
- Nothing generated by this repository, its templates, or connected AI models constitutes **investment advice, stock recommendations, buy/sell signals, or profit guarantees**.
- Market data may be delayed, incomplete, or affected by upstream source fluctuations; always cross-check with official exchange disclosures and licensed brokerage terminals before making any independent decision.
- Trade journal tools (`trade_journal_summary` and `trade_journal_add`) are intentionally excluded from this Skill workflow to preserve its objective review positioning.

---

## License

This repository is licensed under the [MIT License](LICENSE). Replace `YOUR_GITHUB_OWNER` and `<YOUR_CONTACT_OR_ORG>` placeholders before publishing to GitHub or submitting `server.json` to the Official MCP Registry.
