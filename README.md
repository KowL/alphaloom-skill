# AlphaLoom Skill

[中文文档](README.zh-CN.md) | **English**

> **Weave the tape. Find the alpha.** / **织盘成脉，寻觅大道**

**AlphaLoom Skill** is an open-source review workflow package and multi-style trading preset matrix built for the **AlphaLoom (织盘)** remote A-share short-term market data MCP service.

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.8+](https://img.shields.io/badge/Python-3.8%2B-3776ab.svg)](scripts/alphaloom_client.py)
[![skills.sh](https://img.shields.io/badge/skills.sh-kowl%2Falphaloom--skill-black)](https://www.skills.sh/kowl/alphaloom-skill)
[![MCP Endpoint](https://img.shields.io/badge/MCP-Streamable%20HTTP-0f766e.svg)](https://alphaloom.yhspark.cn/api/mcp)

![AlphaLoom Skill social preview](docs/assets/social-preview.png)

- **5 modular atomic skills** under `skills/` (install individually as needed)
- **12 trading presets** (6 general trading roles + 6 famous-trader styles), mirrored 1:1 between general `presets/` and DSH Agent `presets/dsh/` editions
- **Zero-dependency Python 3 client** (`scripts/alphaloom_client.py`) for direct JSON-RPC access without requiring an MCP client
- Website: <https://alphaloom.yhspark.cn/>
- Public MCP Directory: <https://alphaloom.yhspark.cn/mcp>
- Remote Streamable HTTP Endpoint: `https://alphaloom.yhspark.cn/api/mcp`
- Public Manifest: <https://alphaloom.yhspark.cn/api/mcp/manifest> (34 tools across 12 categories; the server catalog and Profiles are not access controls. Each preset uses its public-market least-privilege whitelist, and all packaged workflows exclude `trade_journal_summary` and `trade_journal_add`)

---

## 30-Second Quick Start: No Account or Key

### 1. Install the Skill (optional)

```bash
npx skills add kowl/alphaloom-skill
```

The Skill supplies review instructions and workflows; installing it does not connect the MCP server. Clients with native MCP support can proceed directly to the next step.

### 2. Connect Guest MCP (no account required)

Copy [configs/mcp-guest.json](configs/mcp-guest.json). Use the remote HTTP / Streamable HTTP type supported by your client. **Omit Authorization completely, including empty Bearer headers and placeholders.**

```json
{
  "mcpServers": {
    "alphaloom": {
      "type": "streamable-http",
      "url": "https://alphaloom.yhspark.cn/api/mcp"
    }
  }
}
```

For Codex CLI:

```bash
codex mcp add alphaloom --url https://alphaloom.yhspark.cn/api/mcp
```

### 3. Make your first real call

After connecting, ask your AI:

> Use AlphaLoom to fetch the market overview for the most recent completed trading day. State the date, limit-up count, limit-down count and seal rate only. Report missing data explicitly; do not make predictions.

Or, from the root of a downloaded copy of this repository:

```bash
unset ALPHALOOM_API_KEY
python3 scripts/alphaloom_client.py call market_overview '{}'
```

Verified historical example (2026-12-31, post-close archive): 80 limit-ups, 16 limit-downs and an 81.63% seal rate. Actual results vary by archive date; this example is not a live quote.

Guest includes 13 read-only tools and four lightweight skills, with 20 requests/day/IP, 6/minute and a global daily cap. It uses real archives from the latest 5 completed trading sessions (up to 20 daily K-line bars is the explicit exception), paused on trading days from 09:15–10:30 China time. For 429, wait for the quota or pause to reset. If the live Manifest reports `guest.enabled=false`, try later or register. See scope below.

[Read the reproducible no-key MCP tutorial (Chinese)](docs/guest-quickstart.zh-CN.md), including a direct JSON-RPC request and a verified historical response.

### Registered Mode (optional)

For real-time data, personal plans, advanced research and higher quotas, [register for free](https://alphaloom.yhspark.cn/register), then use a key under your plan's entitlements.

Add the remote MCP server to your trusted client. The following uses a placeholder only; enter the actual key privately through the client secret setting (not into chat, agent commands or files tracked by Git):

```json
{
  "mcpServers": {
    "alphaloom": {
      "type": "http",
      "url": "https://alphaloom.yhspark.cn/api/mcp",
      "headers": {
        "Authorization": "Bearer al_xxx"
      }
    }
  }
}
```

For Claude Code, install the same five skills and MCP configuration as a self-hosted plugin:

```bash
claude plugin marketplace add KowL/alphaloom-skill
claude plugin install alphaloom@alphaloom-skill
```

> [!IMPORTANT]
> The free API tier has technical limits of **50 requests/day** and **30 RPM**, and service is paused on trading days from **09:15–10:30**. For HTTP **401**, verify that `ALPHALOOM_API_KEY` is set, the `Authorization: Bearer` header is passed, and the key is active. For HTTP **429**, check the daily quota, request rate, and morning pause window before retrying.

#### API Key Configuration

The repository root [`.mcp.json`](.mcp.json) reads `Bearer ${ALPHALOOM_API_KEY}` so no key needs to be committed:

```bash
# User sets ALPHALOOM_API_KEY privately in a trusted local secret store or client, not in chat or command text.
```

- **Cursor:** install the plugin and it automatically loads [`.cursor-plugin/mcp.json`](.cursor-plugin/mcp.json), using `Bearer ${env:ALPHALOOM_API_KEY}`. Have the user set the variable privately before launching Cursor. If your Cursor version does not interpolate environment variables in remote HTTP headers (a known Cursor header-interpolation issue), configure the credential privately through a trusted local secret setting, using the header shape in the manual [`configs/mcp.json`](configs/mcp.json) setup; do not commit the edited key.
- **Claude Code:** have the user set the variable privately before starting `claude`, or configure the equivalent environment variable in your MCP client. Restart the client after changing it.
- **Other clients:** copy the MCP JSON above into the client's remote HTTP server settings. Use its secret field where available; do not commit a real key to project JSON.

The bundled CLI sends registered credentials only to the two known official HTTPS `/api/mcp` endpoints; custom endpoints can be used without a key. Do not attach AlphaLoom account secrets to tests or other servers.

## v2.1.0 Guest Mode and Permissions

Guest needs no registration or API key. Inspect the Manifest from the same MCP endpoint; `guest.enabled=true` is required, then inspect live `tools/list` schemas. If the server has not enabled Guest, register at <https://alphaloom.yhspark.cn/register> for a key. The CLI automatically uses Guest when the key is absent. Configured keys retain the existing behavior; a failed credential never falls back.

- Real archived data only, from the latest 5 completed trading sessions. Missing snapshots remain unavailable. No live or synthetic substitute. The quote may include up to 20 archived daily bars, the explicit exception to the 5-session history window; it is a forward-adjusted close, not a live quote. Auction snapshot phase and sector archive notes must be preserved.
- Defaults: 20 requests/day/IP, 6/minute and a shared global daily cap. Paused on trading days 09:15–10:30 China time.
- Guest tools: `market_overview`, `sentiment_radar`, `limit_up_ladder` (max 5 sessions), `limit_pool`, `stock_search`, `stock_quote` (close, max 20 daily bars), `sector_capital_flow` (industry/concept only, top 10, no drilldown), `dragon_tiger_list` (board, rangeDays=1), `auction_monitor` (historical only), `limit_up_calendar` (last 5 dates), `theme_cycle_matrix` (max 5 days/5 themes), `list_tools_catalog`, `describe_tool`.
- Guest scope is the intersection of the live announced tools, local Guest allowlist, and pinned role/mode grants. Mark missing evidence as unavailable or ask the user to register, never escalate a role. No private account access, writes, AI generation, or advanced research.

Guest CLI / manual MCP configuration:

```bash
# Leave ALPHALOOM_API_KEY unset (or run unset ALPHALOOM_API_KEY for this terminal).
python3 scripts/alphaloom_client.py manifest
python3 scripts/alphaloom_client.py list --with-schema
python3 scripts/alphaloom_client.py call market_overview '{}'
```

Manual no-header configuration: [configs/mcp-guest.json](configs/mcp-guest.json). Existing keyed plugin configurations remain unchanged; use the no-header entry instead when intentionally using Guest.

Four lightweight Guest skills: Market Regime, Sector Rotation, Dragon-Tiger, Auction Review. Discipline Guard requires a registered account. All 12 role presets remain freely installable but Guest restricts them to their role/mode and Guest grants intersection. Full workflows continue under the existing Free/Pro/Max entitlements.


## v2.0.0 contract migration (2026-12-30)

The service consolidated 42 tools to 34. **This is a breaking change:** twelve old names were removed. Update callers, parameters and response readers together; see [migration and scope](configs/mcp-migration-v2.md), the [verified schema snapshot](configs/mcp-contract-v2.json), and [per-role tool/mode grants](configs/preset-permissions-v2.json).

Use a smaller discovery profile if needed: `--profile intraday` (10), `review` (13), `lite` (6) or `all` (34). Profiles filter discovery, not invocation authorization; review includes write tools. The public 12 roles prohibit private account reads and all side effects. The CLI supports a fixed `--preset <slug>` to filter lists and constrain execution. Hosts must pin the preset and enforce both tool and mode grants; do not expose a generic unfiltered client in a public group. Personal workflows require user authorization for private reads and explicit approval for writes.

```bash
python3 scripts/alphaloom_client.py --profile lite manifest
python3 scripts/alphaloom_client.py --profile intraday list --with-schema
python3 scripts/alphaloom_client.py --preset short-term-trader list --with-schema
```

The CLI derives the manifest from the configured HTTPS endpoint, refuses redirects, and rejects private reads/writes unless explicitly enabled for a user-approved personal task. A tool can write account data even if its name sounds like analysis (e.g. auction expectation comparison).

## Demo and Review Examples

![Multi-preset debate and conditional scenario demo](docs/assets/demo.gif)

- [Multi-preset debate: core strength or divergence?](examples/multi-preset-debate.md)
- [Auction expectation comparison review](examples/auction-expectation-review.md)
- [Reusable auction review template](examples/auction_review_template.md)

| Group debate card 1 | Group debate card 2 |
| :---: | :---: |
| ![Group debate card 1](docs/assets/group-debate-1.png) | ![Group debate card 2](docs/assets/group-debate-2.png) |

**Maintainer note:** upload [`docs/assets/social-preview.png`](docs/assets/social-preview.png) manually in **GitHub Settings → General → Social preview → Edit → Upload an image**. GitHub does not read this file automatically.

---

## Direct Client and Manual MCP Setup

### Option A: Zero-Dependency Python Script (No MCP Client Required)

```bash
# Guest: no key required; set ALPHALOOM_API_KEY only for registered mode.

# Inspect public manifest metadata (no key required)
python3 scripts/alphaloom_client.py manifest

# Fetch live tools and inputSchema definitions
python3 scripts/alphaloom_client.py list --with-schema

# Call a tool by name with JSON arguments
python3 scripts/alphaloom_client.py call market_overview '{}'
python3 scripts/alphaloom_client.py call auction_monitor '{}'
python3 scripts/alphaloom_client.py call limit_up_ladder '{}'
```

### Option B: Connect via MCP Client (Cursor / Claude Desktop / Cherry Studio)

Guest users copy [`configs/mcp-guest.json`](configs/mcp-guest.json) without Authorization. Registered users use [`configs/mcp.json`](configs/mcp.json) and replace `YOUR_ALPHALOOM_API_KEY` with their own key. See [`presets/README.md`](presets/README.md) for 10-second mount guides across ChatGPT, Claude, Gemini, Cursor, Cherry Studio, and DSH Agent.

### Build a Self-Contained ClawHub Package

```bash
python3 scripts/build_clawhub.py
python3 scripts/build_clawhub.py --out /tmp/clawhub-selftest
```

The builder copies and rewrites the umbrella skill, validates package-relative paths and frontmatter, and scans the output for local absolute paths and API-key-shaped strings. Build output is ignored by Git.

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
| 1 | 通用交易角色 | 短线交易员 | [`presets/short-term-trader.md`](presets/short-term-trader.md) | [`presets/dsh/short-term-trader.md`](presets/dsh/short-term-trader.md) | 11 |
| 2 | 通用交易角色 | 波段交易员 | [`presets/swing-trader.md`](presets/swing-trader.md) | [`presets/dsh/swing-trader.md`](presets/dsh/swing-trader.md) | 10 |
| 3 | 通用交易角色 | 技术分析师 | [`presets/technical-analyst.md`](presets/technical-analyst.md) | [`presets/dsh/technical-analyst.md`](presets/dsh/technical-analyst.md) | 9 |
| 4 | 通用交易角色 | 风险审核官 | [`presets/risk-auditor.md`](presets/risk-auditor.md) | [`presets/dsh/risk-auditor.md`](presets/dsh/risk-auditor.md) | 8 |
| 5 | 通用交易角色 | 逆向潜伏交易员 | [`presets/contrarian-trader.md`](presets/contrarian-trader.md) | [`presets/dsh/contrarian-trader.md`](presets/dsh/contrarian-trader.md) | 10 |
| 6 | 通用交易角色 | 大势策略师 | [`presets/macro-strategist.md`](presets/macro-strategist.md) | [`presets/dsh/macro-strategist.md`](presets/dsh/macro-strategist.md) | 9 |
| 7 | 著名交易员 | 利佛摩尔风格 | [`presets/livermore.md`](presets/livermore.md) | [`presets/dsh/livermore.md`](presets/dsh/livermore.md) | 10 |
| 8 | 著名交易员 | 陈小群风格 | [`presets/chen-xiaoqun.md`](presets/chen-xiaoqun.md) | [`presets/dsh/chen-xiaoqun.md`](presets/dsh/chen-xiaoqun.md) | 9 |
| 9 | 著名交易员 | 赵老哥风格 | [`presets/zhao-laoge.md`](presets/zhao-laoge.md) | [`presets/dsh/zhao-laoge.md`](presets/dsh/zhao-laoge.md) | 11 |
| 10 | 著名交易员 | 欧奈尔风格 | [`presets/oneil.md`](presets/oneil.md) | [`presets/dsh/oneil.md`](presets/dsh/oneil.md) | 9 |
| 11 | 著名交易员 | 米勒维尼风格 | [`presets/minervini.md`](presets/minervini.md) | [`presets/dsh/minervini.md`](presets/dsh/minervini.md) | 10 |
| 12 | 著名交易员 | 达瓦斯风格 | [`presets/darvas.md`](presets/darvas.md) | [`presets/dsh/darvas.md`](presets/dsh/darvas.md) | 9 |

> Note: All 12 presets use concise AI review styles. The 6 famous-trader styles summarize public books, interviews and discussions, not real individuals speaking. Preserve risk explanations, data limitations and necessary refusals in the response; a group announcement is supplementary only (see [`presets/README.md`](presets/README.md)).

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
├── SECURITY.md                        # Security scope and vulnerability reporting
├── SKILL.md                           # Umbrella entry skill
├── .mcp.json                          # Claude Code remote HTTP MCP configuration
├── .claude-plugin/                    # Claude Code plugin and marketplace manifests
├── .cursor-plugin/                    # Cursor manifests and dedicated MCP configuration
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
│   ├── alphaloom_client.py            # Zero-dependency Python 3 JSON-RPC client
│   └── build_clawhub.py               # Self-contained ClawHub package builder
├── configs/
│   └── mcp.json                       # Manual remote MCP config example
├── examples/
│   ├── multi-preset-debate.md         # Multi-style debate with dated market data
│   ├── auction-expectation-review.md  # Dated auction expectation comparison
│   └── auction_review_template.md     # Objective auction review template
├── docs/assets/                       # Social preview, debate cards, and demo GIF
├── server.json                        # Official MCP Registry submission draft
├── .env.example                       # Environment variable template
├── .gitignore                         # Git ignore rules
└── LICENSE                            # MIT License
```

---

## Compliance & Disclaimer

**Objective Statistics & Historical Review Only.** AlphaLoom Skill, all modular workflows, and all 12 presets are strictly for objective market statistics and historical review—never investment advice or stock recommendations. Trade journal tools (`trade_journal_summary`, `trade_journal_add`) are excluded from all workflows and whitelists. See [`SECURITY.md`](SECURITY.md) for the workflow scope and explicit write confirmation rules, client network behavior, key handling, and vulnerability reporting.

## License

Licensed under the [MIT License](LICENSE).
