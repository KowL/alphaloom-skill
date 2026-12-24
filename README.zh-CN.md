# AlphaLoom Skill（织盘）

[![GitHub License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![MCP Remote](https://img.shields.io/badge/MCP-Streamable%20HTTP-0f766e.svg)](https://www.alphaloomlab.com/mcp)
[![Python 3.8+](https://img.shields.io/badge/python-3.8%2B-3776ab.svg)](scripts/alphaloom_client.py)
[![GitHub Stars](https://img.shields.io/github/stars/KowL/alphaloom-skill?style=social)](https://github.com/KowL/alphaloom-skill)

**中文文档** | [English](README.md)

> **织盘成脉，寻觅大道** / **Weave the tape. Find the alpha.**

**AlphaLoom Skill** 是面向 **AlphaLoom（织盘）** 远程 A 股短线数据 MCP 服务的开源工作流与多流派复盘预设矩阵。包含：
- **5 个模块化原子 Skill**（可按需单独挂载）
- **12 套交易角色与著名交易员预设**（通用版 `presets/` + DSH Agent 专版 `presets/dsh/` 严格 1:1 对应）
- **零依赖 Python 3 直连客户端**（无需客户端支持 MCP 即可命令行取数）

- 官方网站：<https://www.alphaloomlab.com/>
- 公开 MCP 页面：<https://www.alphaloomlab.com/mcp>
- 远程 Streamable HTTP MCP 地址：`https://www.alphaloomlab.com/api/mcp`
- 公开 Manifest：<https://www.alphaloomlab.com/api/mcp/manifest>（共 11 类、39 个工具；本仓库全部工作流与预设白名单均严格限定在这 **39 个客观数据与复盘工具**内，排除 `trade_journal_summary` 与 `trade_journal_add`）

---

## 快速开始

### 方式一：纯 Python 脚本直连接口（无需客户端支持 MCP）

```bash
export ALPHALOOM_API_KEY="al_你的API_Key"

# 查看公开 Manifest（免 Key）
python3 scripts/alphaloom_client.py manifest

# 拉取实时工具列表与 inputSchema
python3 scripts/alphaloom_client.py list --with-schema

# 调用指定工具
python3 scripts/alphaloom_client.py call market_overview '{}'
python3 scripts/alphaloom_client.py call auction_expectation_diff '{}'
python3 scripts/alphaloom_client.py call limit_up_ladder '{}'
```

### 方式二：接入 MCP 客户端（Cursor / Claude Desktop / Cherry Studio 等）

复制 [`configs/mcp.json`](configs/mcp.json) 到客户端 MCP 配置，将 `YOUR_ALPHALOOM_API_KEY` 替换为真实 `al_xxx` 密钥即可。各类客户端与 DSH Agent 的 10 秒预设挂载方法详见 [`presets/README.md`](presets/README.md)。

---

## 模块化原子工作流（`skills/`）

| Skill 目录 | 场景定位 |
| :--- | :--- |
| [`skills/auction-review/SKILL.md`](skills/auction-review/SKILL.md) | 昨日计划 vs 今日竞价对照验证 + 连板梯队 |
| [`skills/sector-rotation/SKILL.md`](skills/sector-rotation/SKILL.md) | 主线题材轮动与资金共振观察 |
| [`skills/dragon-tiger/SKILL.md`](skills/dragon-tiger/SKILL.md) | 龙虎榜与席位结构客观统计 |
| [`skills/market-regime/SKILL.md`](skills/market-regime/SKILL.md) | 大势温度计与市场广度评估 |
| [`skills/discipline-guard/SKILL.md`](skills/discipline-guard/SKILL.md) | 盘前盘后计划与情绪风控自检 |

---

## 12 个交易预设矩阵（通用版 & DSH 专版 1:1）

| # | 分类 | 名称 | 通用版 | DSH 专版 | 白名单工具数 |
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

> 说明：12 套预设均为拟人化复盘风格（不含“每条消息贴免责尾巴”和生硬拒答）；6 位著名交易员方法论整理自公开著作、访谈与流传语录，不冒充本人、不构成投资建议。**群聊使用建议将合规声明统一置于群公告一次即可**（可直接复制文本见 [`presets/README.md`](presets/README.md)）。

---

## 额度说明

以下数据核对自线上公开 Manifest（<https://www.alphaloomlab.com/api/mcp/manifest>）：

| 版本 | 价格 | 每日额度 | 频率上限 | 交易日 09:15–10:30 |
| :--- | :--- | :--- | :--- | :--- |
| **Free 体验版** | ¥0 / 永久 | 50 次/天 | 30 RPM | **暂停服务** |
| **Pro 专业复盘版** | ¥199 / 年 | 500 次/天 | 40 RPM | 正常可用 |
| **Max 游资增强版** | ¥799 / 年 | 5,000 次/天 | 60 RPM | 正常可用 |

支持**兑换码激活**与**爱发电订阅**，最新权益请以 <https://www.alphaloomlab.com/mcp> 页面为准。

---

## 仓库目录结构

```text
alphaloom-skill/
├── README.md                          # 英文说明文档
├── README.zh-CN.md                    # 中文说明文档
├── SKILL.md                           # 总入口索引 Skill
├── skills/                            # 5 个模块化原子工作流
│   ├── auction-review/SKILL.md
│   ├── sector-rotation/SKILL.md
│   ├── dragon-tiger/SKILL.md
│   ├── market-regime/SKILL.md
│   └── discipline-guard/SKILL.md
├── presets/                           # 12 套通用预设（ChatGPT/Claude/Gemini/Cursor/Cherry Studio）
│   ├── README.md                      # 10 秒挂载指南与对照表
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
│   └── dsh/                           # 12 套 DSH Agent 专版（含核对过的 MCP 工具白名单）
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

- AlphaLoom Skill、全部模块化工作流与 12 套预设均仅基于公开市场数据进行客观统计与历史复盘整理。
- 任何生成内容均不构成证券投资建议、个股推荐、买卖点指引或收益承诺。
- 本仓库所有工作流与白名单均主动排除交割单工具 `trade_journal_summary` 与 `trade_journal_add`。

---

## 开源协议

采用 [MIT License](LICENSE)。上传 GitHub 或提交 `server.json` 前请替换 `KowL` 占位符。
