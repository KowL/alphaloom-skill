---
name: alphaloom-skill
description: Run objective A-share short-term market reviews using AlphaLoom (织盘) remote Streamable HTTP MCP data—focused on prior post-market plan vs. call auction verification (昨日计划 vs 今日竞价对照验证) and market sentiment / consecutive-board ladder reviews. Works via MCP client tools or the zero-dependency scripts/alphaloom_client.py script.
---

# AlphaLoom Skill（织盘 · 客观复盘工作流）

Use this Skill to conduct **objective, data-grounded A-share short-term reviews** powered by the AlphaLoom remote Streamable HTTP MCP service (`https://www.alphaloomlab.com/api/mcp`).

> **Scope & Compliance Red Line**: Objective statistics and historical review ONLY. Do NOT provide stock recommendations, price targets, position sizing instructions, or buy/sell advice. Do NOT invoke or reference trade-journal tools (`trade_journal_summary`, `trade_journal_add`) in this workflow.

## Prerequisites & Connection

Choose whichever transport is available in the current environment:

1. **MCP Client Already Connected**: Call AlphaLoom MCP tools directly (configured via `configs/mcp.json`).
2. **No MCP Client (Direct Python Script)**: Use `scripts/alphaloom_client.py` (Python 3 stdlib only, requires `ALPHALOOM_API_KEY` env var):
   ```bash
   python3 scripts/alphaloom_client.py list
   python3 scripts/alphaloom_client.py call <tool_name> '<json_args>'
   ```

**Schema Verification Rule**: Never guess unverified tool parameters. Before passing non-empty arguments to a tool for the first time in a session, inspect its live `inputSchema` via `tools/list` (or `python3 scripts/alphaloom_client.py list`).

**Quota Awareness**: Free tier is capped at 50 requests/day (30 RPM) and is **paused on trading days from 09:15 to 10:30 (Asia/Shanghai)**. Pro (¥199/year, 500/day, 40 RPM) and Max (¥799/year, 5,000/day, 60 RPM) are available during morning sessions. Batch only the tools needed for the requested review.

---

## Core Workflow 1: 昨日计划 vs 今日竞价对照验证

Use when the user asks to verify prior post-market plans against today's call auction, check expectation gaps (`预期差`), or run a pre-open/post-auction review (`09:25–09:30` or post-market replay).

### Step-by-Step Execution

1. **Check Data Readiness & Date Context**
   - Call `data_source_status` (optional when diagnosing missing data) and `market_overview` to confirm the active trading date and readiness status.
2. **Fetch Prior Post-Market Plan**
   - Call `next_day_plan_list` to retrieve the user's saved observation targets, expected opening ranges, turnover/unmatched-volume thresholds, and trigger/abandon conditions.
3. **Run Objective Expectation Diff**
   - Call `auction_expectation_diff` to compare the saved plan against live/09:25 call auction prints and get objective classifications (`超预期` / `符合` / `不及预期` / `核按钮`) and sector resonance metrics.
4. **Supplement Market-Wide Auction Context**
   - Call `auction_monitor` for yesterday's limit-up opening premium, high-open leaders, deep-gap-down (`核按钮`) counts, and weak-to-strong statistical signals.
5. **Confirm Sector Resonance & Capital Direction**
   - Call `sector_capital_flow` (and optionally `sector_rotation_matrix` when checking high/low rotation context) to verify whether a single stock's auction print has sector backing.
6. **Optional Deep-Dive (Only When Requested)**
   - For specific symbols mentioned in the plan: `stock_anomaly_check` (regulatory deviation threshold check) or `stock_limit_up_gene` (historical limit-up premium statistics).
   - For news catalysts tied to auction anomalies: `financial_telegraph`.

### Output Format

Follow `examples/auction_review_template.md`:
1. **数据口径与时间锚点**: Active trading date, data readiness/status, and explicit note on whether live `09:25` snapshot or post-market fallback data is used.
2. **市场竞价温度总览**: Yesterday limit-up opening premium, high-open vs. nuclear-button count, and sector resonance summary.
3. **计划标的对照验证表**: Columns — `代码/简称 | 关联题材 | 昨日预期条件 | 实际竞价表现 | 客观判定 | 板块共振 | 触发/放弃核对`.
4. **预期差事实归纳**: Bullet summary separating factual `超预期` / `不及预期` observations without turning them into buy/sell instructions.
5. **合规声明**: Fixed one-line disclaimer at the bottom.

---

## Core Workflow 2: 盘面情绪与连板梯队客观复盘

Use when the user asks for a post-market recap, market sentiment cycle assessment, consecutive-board ladder review, or dragon-tiger feedback check.

### Step-by-Step Execution

1. **Market Overview & Sentiment Stats**
   - Call `market_overview`, `limit_stats`, `limit_up_promotion_stats`, and `sentiment_radar`.
2. **Consecutive-Board Ladder & Weak/Strong Pools**
   - Call `limit_up_ladder` (current ladder), `broken_limit_pool` (broken limits), and `limit_down_pool` (loss-effect check).
   - Add `multi_day_ladder` and `theme_cycle_matrix` when comparing multi-day progression and main-theme cycles.
   - Add `seal_heatmap`, `seal_timeline`, or `trend_streak_ladder` when the user asks for seal strength, intraday timing lanes, or trend-streak stocks.
3. **Capital Flow & Dragon-Tiger Verification**
   - Call `sector_capital_flow` and `sector_rotation_matrix`.
   - When dragon-tiger context is relevant, call `dragon_tiger_list`, `dragon_tiger_feedback` (yesterday's list vs. today's performance), `hot_money_seat_map`, or `get_hot_money_profile`.
4. **Optional Plan Archiving (Write Operations — Confirm With User First)**
   - Only call `next_day_plan_upsert`, `daily_replay_upsert`, `watchlist_upsert`, or `alert_rule_upsert` after the user explicitly approves the content to save.

### Output Format

1. **交易日与六大指数/广度概况**
2. **情绪周期与涨跌停核心指标表** (涨停/炸板/跌停/封板率/最高板/1进2与高位晋级率/六维雷达)
3. **连板梯队与主线题材分布** (高标 → 首板，标注首次/最终封板时间、炸板次数与板块)
4. **资金轮动与龙虎榜昨榜今验** (客观列示净买入、溢价与淘汰情况)
5. **合规声明**

---

## Available Objective Tools Reference (39 Tools, Excluding Trade Journal)

- **市场与情绪 (10)**: `market_overview`, `limit_stats`, `limit_up_promotion_stats`, `theme_cycle_matrix`, `stock_hot_rank`, `sentiment_radar`, `auction_monitor`, `limit_up_calendar`, `auction_expectation_diff`, `sector_rotation_matrix`
- **涨停生态 (8)**: `limit_up_ladder`, `limit_up_pool`, `broken_limit_pool`, `limit_down_pool`, `multi_day_ladder`, `seal_heatmap`, `trend_streak_ladder`, `seal_timeline`
- **个股行情 (3)**: `stock_quote`, `stock_kline`, `stock_search`
- **个股分析 (2)**: `stock_limit_up_gene`, `board_pattern_research`
- **资金与龙虎榜 (6)**: `dragon_tiger_list`, `sector_capital_flow`, `sector_constituents`, `hot_money_seat_map`, `get_hot_money_profile`, `dragon_tiger_feedback`
- **自选股管理 (2)**: `watchlist_list`, `watchlist_upsert`
- **复盘管理 (3 — 排除交割单工具)**: `daily_replay_upsert`, `next_day_plan_list`, `next_day_plan_upsert`
- **风控预警 (2)**: `stock_anomaly_check`, `alert_rule_upsert`
- **财经资讯 (1)**: `financial_telegraph`
- **AI 研究 (1)**: `ai_market_brief`
- **系统观测 (1)**: `data_source_status`

---

## Strict Compliance Red Lines

- **Never fabricate data**: If a tool returns an error, empty result, or `429` morning pause, report the exact status and stop—do NOT invent prices, percentages, limit-up counts, or stock names.
- **Objective language only**: Use descriptive terms (`超预期高开`, `封板率上升`, `断板淘汰`, `偏离值接近触发线`). Avoid directive or predictive terms (`必买`, `稳赚`, `主升浪启动满仓`, `强烈推荐`, `抄底`).
- **Mandatory disclaimer**: Every review report MUST include: *“免责声明：以上内容仅基于公开数据的客观统计与历史复盘整理，不构成任何证券投资建议或买卖依据。股市有风险，决策需独立审慎。”*
