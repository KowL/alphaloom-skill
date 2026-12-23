# AlphaLoom Skill（织盘）

[![GitHub License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![MCP Remote](https://img.shields.io/badge/MCP-Streamable%20HTTP-0f766e.svg)](https://www.alphaloomlab.com/mcp)
[![Python 3.8+](https://img.shields.io/badge/python-3.8%2B-3776ab.svg)](scripts/alphaloom_client.py)
[![GitHub Stars](https://img.shields.io/github/stars/YOUR_GITHUB_OWNER/alphaloom-skill?style=social)](https://github.com/YOUR_GITHUB_OWNER/alphaloom-skill)

**中文文档** | [English](README.md)

> **织盘成脉，寻觅大道** / **Weave the tape. Find the alpha.**

**AlphaLoom Skill** 是面向 **AlphaLoom（织盘）** 远程 A 股短线数据 MCP 服务的开源工作流与轻量客户端工具包。它通过「**开源 Skill 工作流 + 远程数据底座**」的组合，帮助你在终端或各类 AI Agent 中高效完成 **「昨日计划 vs 今日竞价对照验证」** 与 **盘面情绪 / 连板梯队客观复盘**。

- 官方网站：<https://www.alphaloomlab.com/>
- 公开 MCP 页面：<https://www.alphaloomlab.com/mcp>
- 远程 Streamable HTTP MCP 地址：`https://www.alphaloomlab.com/api/mcp`
- 公开 Manifest：<https://www.alphaloomlab.com/api/mcp/manifest>（服务端共提供 11 类、41 个工具；本 Skill 工作流仅覆盖 **39 个客观数据与复盘工具**，主动排除 `trade_journal_summary` 与 `trade_journal_add` 两个交割单工具，保持纯粹客观的复盘定位）

---

## 快速开始

### 前置步骤：获取 API Key

1. 访问 <https://www.alphaloomlab.com/> 登录账号。
2. 前往 <https://www.alphaloomlab.com/mcp> 生成 Bearer API Key（格式为 `al_xxx`）。
3. 请妥善保管密钥，切勿将真实 API Key 或 `.env` 文件提交到 Git 仓库。

### 方式一：纯 Python 脚本直连接口（无需客户端支持 MCP）

[`scripts/alphaloom_client.py`](scripts/alphaloom_client.py) **零第三方依赖**，仅使用 Python 3 标准库 `urllib.request` 通过 HTTP POST 调用远程 JSON-RPC 接口。任何支持运行 Python 3 的命令行或 Agent 环境都可直接取数，无需安装 `pip` 包或配置 MCP 客户端。

```bash
export ALPHALOOM_API_KEY="al_你的API_Key"

# 1. 查看公开 Manifest 信息（无需 API Key）
python3 scripts/alphaloom_client.py manifest

# 2. 拉取服务端实时工具列表与参数定义（tools/list）
python3 scripts/alphaloom_client.py list

# 3. 按工具名与 JSON 参数调用（tools/call）
python3 scripts/alphaloom_client.py call market_overview '{}'
python3 scripts/alphaloom_client.py call auction_expectation_diff '{}'
python3 scripts/alphaloom_client.py call limit_up_ladder '{}'
```

> 提示：脚本内置了清晰的中文错误提示，涵盖 `401`（缺少或无效 Key）、`429` / 交易日 `09:15–10:30` Free 版早盘限流、网络超时以及 JSON-RPC 错误。

### 方式二：接入 MCP 客户端（Cursor / Claude Desktop / Cherry Studio 等）

直接复制 [`configs/mcp.json`](configs/mcp.json) 的内容到你的 MCP 客户端配置文件中，并将 `YOUR_ALPHALOOM_API_KEY` 替换为真实的 `al_xxx` 密钥：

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

### 方式三：挂载为 Agent Skill

将 `SKILL.md`、`scripts/` 与 `examples/` 复制到支持 Skill 规范的 Agent 目录（例如 `.claude/skills/alphaloom-skill/`），配置好环境变量 `ALPHALOOM_API_KEY` 后，即可直接触发复盘流程。

---

## 核心复盘场景

1. **昨日计划 vs 今日竞价对照验证**
   - 联动 `next_day_plan_list`、`auction_expectation_diff`、`auction_monitor`、`sector_capital_flow`，对 `09:15–09:25` 集合竞价结果与前一日盘后计划进行客观差值核对。
   - 输出模板见 [`examples/auction_review_template.md`](examples/auction_review_template.md)（内含明确标注的示例占位数据）。
2. **盘面情绪与连板梯队客观复盘**
   - 联动 `market_overview`、`limit_stats`、`limit_up_promotion_stats`、`sentiment_radar`、`limit_up_ladder`、`multi_day_ladder`、`broken_limit_pool`、`limit_down_pool`、`theme_cycle_matrix`。
3. **资金轮动与风控偏离度观测**
   - 联动 `sector_rotation_matrix`、`dragon_tiger_list`、`dragon_tiger_feedback`、`hot_money_seat_map`、`stock_anomaly_check`、`data_source_status`。

---

## 额度说明

以下数据核对自线上公开 Manifest（<https://www.alphaloomlab.com/api/mcp/manifest>）：

| 版本 | 价格 | 每日额度 | 频率上限 | 交易日 09:15–10:30 |
| :--- | :--- | :--- | :--- | :--- |
| **Free 体验版** | ¥0 / 永久 | 50 次/天 | 30 RPM | **暂停服务** |
| **Pro 专业复盘版** | ¥199 / 年 | 500 次/天 | 40 RPM | 正常可用 |
| **Max 游资增强版** | ¥799 / 年 | 5,000 次/天 | 60 RPM | 正常可用 |

支持**兑换码激活**与**爱发电订阅**，最新规则与权益请以 <https://www.alphaloomlab.com/mcp> 页面为准。

---

## 仓库目录结构

```text
alphaloom-skill/
├── README.md                          # 英文说明文档
├── README.zh-CN.md                    # 中文说明文档
├── SKILL.md                           # 标准 Agent Skill 规范与复盘工作流
├── scripts/
│   └── alphaloom_client.py            # 零依赖 Python 3 直连 JSON-RPC 客户端
├── configs/
│   └── mcp.json                       # 远程 Streamable HTTP MCP 客户端配置示例
├── examples/
│   └── auction_review_template.md     # 竞价对照验证客观输出模板（占位示例）
├── server.json                        # Official MCP Registry 提交草稿
├── .env.example                       # 环境变量示例
├── .gitignore                         # Git 忽略规则
└── LICENSE                            # MIT 开源协议
```

---

## 合规声明

**本工具仅用于客观统计与历史复盘，不荐股，不构成任何投资建议。**

- AlphaLoom Skill 及远程数据接口仅提供 A 股公开市场数据的客观统计、结构化聚合与历史/盘后复盘辅助。
- 任何由本仓库脚本、模板或下游 AI 模型生成的内容均**不构成证券投资建议、个股推荐、买卖点指引或收益承诺**。
- 市场行情可能存在延迟、缺失或上游波动，请在独立判断前结合交易所官方公告与持牌券商终端核实。
- 为保持纯粹的客观复盘定位，本 Skill 工作流主动不包含 `trade_journal_summary` 与 `trade_journal_add` 两个交割单工具。

---

## 开源协议

采用 [MIT License](LICENSE)。在推送到 GitHub 或向 Official MCP Registry 提交 `server.json` 前，请替换其中的 `YOUR_GITHUB_OWNER` 等占位信息。
