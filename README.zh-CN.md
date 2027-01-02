# AlphaLoom Skill（织盘）

**中文文档** | [English](README.md)

> **织盘成脉，寻觅大道** / **Weave the tape. Find the alpha.**

**AlphaLoom Skill** 是面向 **AlphaLoom（织盘）** 远程 A 股短线数据 MCP 服务的开源工作流与多流派复盘预设矩阵。

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.8+](https://img.shields.io/badge/Python-3.8%2B-3776ab.svg)](scripts/alphaloom_client.py)
[![skills.sh](https://img.shields.io/badge/skills.sh-kowl%2Falphaloom--skill-black)](https://www.skills.sh/kowl/alphaloom-skill)
[![MCP Endpoint](https://img.shields.io/badge/MCP-Streamable%20HTTP-0f766e.svg)](https://alphaloom.yhspark.cn/api/mcp)

![AlphaLoom Skill Social Preview 封面](docs/assets/social-preview.png)

- **5 个模块化原子 Skill**（可按需单独挂载）
- **12 套交易角色与著名交易员风格预设**（通用版 `presets/` + DSH Agent 专版 `presets/dsh/` 严格 1:1 对应）
- **零依赖 Python 3 直连客户端**（无需客户端支持 MCP 即可命令行取数）
- 官方网站：<https://alphaloom.yhspark.cn/>
- 公开 MCP 页面：<https://alphaloom.yhspark.cn/mcp>
- 远程 Streamable HTTP MCP 地址：`https://alphaloom.yhspark.cn/api/mcp`
- 公开 Manifest：<https://alphaloom.yhspark.cn/api/mcp/manifest>（共 12 类、34 个工具；服务端目录及 Profile 不是权限控制。各预设使用公开行情最小权限白名单，本仓库全部工作流继续排除 `trade_journal_summary` 与 `trade_journal_add`）

---

## 30 秒快速开始：免注册、免 Key

### 1. 安装 Skill（可选）

```bash
npx skills add kowl/alphaloom-skill
```

Skill 提供复盘指令和工作流；安装 Skill 不等于已连接 MCP。如果你的 AI 客户端原生支持 MCP，也可以直接进行下一步。

### 2. 连接游客 MCP（无需账号）

复制 [configs/mcp-guest.json](configs/mcp-guest.json)，客户端的远程 HTTP / Streamable HTTP 类型名称以该客户端为准。**不要传 Authorization 请求头（包括空 Bearer 或占位符）。**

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

Codex CLI 可直接执行：

```bash
codex mcp add alphaloom --url https://alphaloom.yhspark.cn/api/mcp
```

### 3. 第一次真实调用

接入后对 AI 说：

> 用织盘查询最近一个已收盘交易日的市场概览，标注交易日期，仅列出涨停家数、跌停家数和封板率。缺少数据就说明，不做预测。

或在下载的本仓库根目录直接运行：

```bash
unset ALPHALOOM_API_KEY
python3 scripts/alphaloom_client.py call market_overview '{}'
```

一次实际验收示例（2026-12-31，盘后归档）：涨停 80 家、跌停 16 家、封板率 81.63%。真实返回随归档日期变化；不要把示例当作当前行情。

游客开放 13 个只读工具、4 个轻量 Skill；每天 20 次/IP、每分钟 6 次，另有全局限额。只访问最近 5 个已收盘交易日的真实归档（最多 20 根日K为例外），交易日 09:15–10:30 暂停。若返回 429 请等额度或暂停窗口恢复；若服务端 Manifest 的 `guest.enabled` 为 false，请稍后重试或注册。详见下方权限说明。

[查看完整免 Key MCP 实战教程](docs/guest-quickstart.zh-CN.md)，包含可复现的 JSON-RPC 请求及真实历史响应。

### 注册账户完整模式（可选）

若需要实时行情、个人计划、完整研究及更高额度，可[免费注册](https://alphaloom.yhspark.cn/register)，再按会员权益使用 API Key。

在受信任客户端中添加远程 MCP 配置。以下仅展示占位符；真实 Key 由用户本人通过客户端密钥设置私下填写，禁止写入聊天、Agent 命令或 Git 跟踪文件：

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

Claude Code 也可通过自托管插件一次安装相同的 5 个 Skill 与 MCP 配置：

```bash
claude plugin marketplace add KowL/alphaloom-skill
claude plugin install alphaloom@alphaloom-skill
```

> [!IMPORTANT]
> 免费体验版 API 的技术限流参数为 **50 次/日、30 RPM**，并在**交易日 09:15–10:30 暂停服务**。遇到 HTTP **401**，请检查 `ALPHALOOM_API_KEY` 是否已设置、`Authorization: Bearer` 请求头是否传入，以及密钥是否有效；遇到 HTTP **429**，请检查每日额度、请求频率与早盘暂停窗口，再于额度恢复或暂停结束后重试。

#### API Key 环境变量配置

仓库根目录 [`.mcp.json`](.mcp.json) 使用 `Bearer ${ALPHALOOM_API_KEY}` 占位，无需将密钥提交到 Git：

```bash
# ALPHALOOM_API_KEY 由用户本人通过受信本地秘密设置配置，不在聊天或命令文本中填写真实 Key。
```

- **Cursor**：安装插件后会自动读取 [`.cursor-plugin/mcp.json`](.cursor-plugin/mcp.json)，使用 `Bearer ${env:ALPHALOOM_API_KEY}`；请由用户先通过受信本地秘密设置配置环境变量再启动 Cursor。若当前 Cursor 版本对远程 HTTP headers 的 `${env:ALPHALOOM_API_KEY}` 插值未生效（官方论坛有已知的 header 插值问题），仅在用户自己操作的受信本地秘密设置中配置凭据，请求头结构参照 [`configs/mcp.json`](configs/mcp.json) 手动配置方式一致；修改后的真实密钥不要提交到 Git。
- **Claude Code**：由用户在启动 `claude` 前通过受信本地秘密设置配置该变量，或在 MCP 客户端中配置同名环境变量；修改后重启客户端。
- **其他客户端**：将上述 MCP JSON 填入远程 HTTP 服务配置。客户端提供密钥输入框时优先使用，不要把真实密钥提交到项目 JSON。

内置 CLI 仅向两个已知官方 HTTPS `/api/mcp` 地址发送注册账户凭据；自定义地址只允许无 Key 调用。不要将 AlphaLoom 注册账户凭据用于测试服务或其他服务器。

## v2.1.0 Guest 无 Key 模式与权限

Guest 不用注册、不用 Key；需先读取同一 MCP 端点的 Manifest，确认 `guest.enabled=true`，然后用 `tools/list` 核对实际工具和 Schema。若服务尚未开放，访问 https://alphaloom.yhspark.cn/register 注册后申请 Key；不能用其他来源的公用 Key 替代。未配置 Key 时直连客户端自动进入 Guest，已有 Key 时保持原有模式，鉴权失败不会降级。

- Guest 限最近5个已收盘交易日及真实已归档数据；没有快照就提示不可用，不用实时或模拟数据替代。日K最多20根是5日窗口的明确例外，报价为前复权归档收盘价；竞价快照阶段、板块归档说明必须保留。每日20次/IP、6次/分钟，另有全局每日限额；交易日09:15–10:30暂停。
- 匿名工具：`market_overview`、`sentiment_radar`、`limit_up_ladder`（最多5日）、`limit_pool`、`stock_search`、`stock_quote`（收盘数据、最多20根日K）、`sector_capital_flow`（仅行业/概念前10、不下钻）、`dragon_tiger_list`（board、rangeDays=1）、`auction_monitor`（历史快照）、`limit_up_calendar`（近5日）、`theme_cycle_matrix`（最多5日/5题材）、`list_tools_catalog`、`describe_tool`。
- 游客执行仅限实时清单、本地 Guest 白名单和已固定角色/模式权限三者交集。缺少必要证据时明确标注受限或提示注册；不跨角色扩权，不读写个人账户，不调用 AI 生成或高级研究。

游客 CLI / 手工 MCP 配置：

```bash
# 不设置 ALPHALOOM_API_KEY（本终端可运行 unset ALPHALOOM_API_KEY）。
python3 scripts/alphaloom_client.py manifest
python3 scripts/alphaloom_client.py list --with-schema
python3 scripts/alphaloom_client.py call market_overview '{}'
```

手工无请求头配置：[configs/mcp-guest.json](configs/mcp-guest.json)。原有带 Key 的插件配置保持不变，使用游客模式时改用无请求头配置。

四个 Skill 支持轻量游客模式：大势温度计、板块轮动、龙虎榜、竞价复盘。纪律风控仅注册账户。所有12个交易角色仍可免费安装，但游客只能使用其角色权限和 Guest 白名单/模式交集，不足处需说明。完整功能保留现有 Free/Pro/Max 权益。


## v2.0.0 契约迁移（2026-12-30）

本次服务端将 42 个工具合并为 34 个，**属于破坏性升级**：12 个旧名称已移除。须同步修改工具名、模式参数及返回字段解析；详见[迁移与权限说明](configs/mcp-migration-v2.md)、[实测 Schema 快照](configs/mcp-contract-v2.json)、[各角色工具和模式授权](configs/preset-permissions-v2.json)。

Profile 按需减少发现列表：`intraday` 10、`review` 13、`lite` 6、`all` 34。Profile 不是调用权限控制，review 包含写入工具。12 个公开圆桌角色禁止私人账户读取和所有副作用，直连客户端支持固定 `--preset <slug>` 后筛选列表并校验调用模式；宿主须固定角色并同时强制工具与模式白名单，不可挂载无过滤通用客户端。个人工作流仅在授权的私人会话读取私人数据，明确批准后才可写入。

```bash
python3 scripts/alphaloom_client.py --profile lite manifest
python3 scripts/alphaloom_client.py --profile intraday list --with-schema
python3 scripts/alphaloom_client.py --preset short-term-trader list --with-schema
```

直连客户端由配置的 HTTPS 地址派生 manifest，拒绝重定向，私人读/写默认拒绝；用户对此次任务明确授权后才能用相应参数放行。竞价预期差等名称看似分析的工具也可能写入账户数据，禁止在公开圆桌使用。

## 演示与复盘样例

![多预设群聊与条件剧本演示](docs/assets/demo.gif)

- [多流派同题快答：追核心还是等分歧](examples/multi-preset-debate.md)
- [竞价预期差对照复盘](examples/auction-expectation-review.md)
- [可复用竞价复盘模板](examples/auction_review_template.md)

| 群聊展示卡 1 | 群聊展示卡 2 |
| :---: | :---: |
| ![群聊展示卡 1](docs/assets/group-debate-1.png) | ![群聊展示卡 2](docs/assets/group-debate-2.png) |

**仓库维护提示**：GitHub 不会自动读取 Social Preview 文件。发布前请在 **GitHub Settings → General → Social preview → Edit → Upload an image** 手动上传 [`docs/assets/social-preview.png`](docs/assets/social-preview.png)。

---

## 直连客户端与手动 MCP 配置

### 方式一：纯 Python 脚本直连接口（无需客户端支持 MCP）

```bash
# 游客：无需 Key；完整模式才设置 ALPHALOOM_API_KEY。

# 查看公开 Manifest（免 Key）
python3 scripts/alphaloom_client.py manifest

# 拉取实时工具列表与 inputSchema
python3 scripts/alphaloom_client.py list --with-schema

# 调用指定工具
python3 scripts/alphaloom_client.py call market_overview '{}'
python3 scripts/alphaloom_client.py call auction_monitor '{}'
python3 scripts/alphaloom_client.py call limit_up_ladder '{}'
```

### 方式二：接入 MCP 客户端（Cursor / Claude Desktop / Cherry Studio 等）

游客直接复制 [`configs/mcp-guest.json`](configs/mcp-guest.json)（无 Authorization）。注册账户才使用 [`configs/mcp.json`](configs/mcp.json)，将 `YOUR_ALPHALOOM_API_KEY` 替换为自己的密钥。各类客户端与 DSH Agent 的 10 秒预设挂载方法详见 [`presets/README.md`](presets/README.md)。

### 构建自包含 ClawHub 包

```bash
python3 scripts/build_clawhub.py
python3 scripts/build_clawhub.py --out /tmp/clawhub-selftest
```

构建脚本会复制并改写总入口 Skill，检查包内相对路径与 frontmatter，并扫描本地绝对路径和疑似 API Key。默认构建目录已加入 Git 忽略规则。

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

> 说明：12 套预设均为简洁 AI 复盘风格；6 位著名交易员风格整理自公开著作、访谈与讨论，不代表本人。实际回复保留必要风险说明、数据缺口与越界拒绝；群公告仅作补充（见 [`presets/README.md`](presets/README.md)）。

---

## 额度说明

以下数据核对自线上公开 Manifest（<https://alphaloom.yhspark.cn/api/mcp/manifest>）：

| 版本 | 价格 | 每日额度 | 频率上限 | 交易日 09:15–10:30 |
| :--- | :--- | :--- | :--- | :--- |
| **Free 体验版** | ¥0 / 永久 | 50 次/天 | 30 RPM | **暂停服务** |
| **Pro 专业复盘版** | ¥199 / 年 | 500 次/天 | 40 RPM | 正常可用 |
| **Max 游资增强版** | ¥799 / 年 | 5,000 次/天 | 60 RPM | 正常可用 |

支持**兑换码激活**与**爱发电订阅**，最新权益请以 <https://alphaloom.yhspark.cn/mcp> 页面为准。

---

## 仓库目录结构

```text
alphaloom-skill/
├── README.md                          # 英文说明文档
├── README.zh-CN.md                    # 中文说明文档
├── SECURITY.md                        # 安全范围与漏洞反馈方式
├── SKILL.md                           # 总入口索引 Skill
├── .mcp.json                          # Claude Code 远程 HTTP MCP 配置
├── .claude-plugin/                    # Claude Code 插件与 Marketplace 清单
├── .cursor-plugin/                    # Cursor 清单与独立 MCP 配置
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
│   ├── alphaloom_client.py            # 零依赖 Python 3 直连 JSON-RPC 客户端
│   └── build_clawhub.py               # 自包含 ClawHub 包构建与自检脚本
├── configs/
│   └── mcp.json                       # 手动复制的远程 MCP 客户端配置示例
├── examples/
│   ├── multi-preset-debate.md         # 带日期盘面数据的多流派群聊复盘
│   ├── auction-expectation-review.md  # 带日期口径的竞价预期差对照复盘
│   └── auction_review_template.md     # 竞价对照验证客观输出模板
├── docs/assets/                       # Social Preview、群聊展示卡与演示 GIF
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
- 工作流范围及写入确认规则、客户端网络行为、密钥保存与漏洞反馈方式见 [`SECURITY.md`](SECURITY.md)。

---

## 开源协议

采用 [MIT License](LICENSE)。
