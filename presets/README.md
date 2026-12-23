# AlphaLoom 预设矩阵（12 套通用版 + DSH 专版 1:1 对应）

本目录提供 **6 个通用交易角色 + 6 个著名交易员** 共 **12 套**客观复盘预设：
- 顶层 `presets/*.md`：通用版，适合 ChatGPT / Claude / Gemini / Cursor / Cherry Studio / LobeChat。
- 子目录 `presets/dsh/*.md`：DSH Agent 专版，包含标准 YAML frontmatter、`System Prompt` 与**按线上真实 39 个客观工具核对过的 MCP 工具白名单**（严格排除 `trade_journal_summary` 与 `trade_journal_add`）。

## 10 秒挂载指南

### 1. ChatGPT / Claude / Gemini（网页或桌面端）

1. 打开任意一个 `presets/<slug>.md` 文件（例如 `presets/short-term-trader.md`）。
2. 复制 `System Prompt` 代码块中的全部文字。
3. 粘贴到自定义指令 / Project Instructions / Gem 指令中即可开始对话。
4. 如需实时取数，配合本地运行 `python3 scripts/alphaloom_client.py call <tool> '<json>'` 后把 JSON 结果贴入对话。

### 2. Cursor / Windsurf / Claude Code

1. 按 `configs/mcp.json` 配好 AlphaLoom 远程 Streamable HTTP MCP 并填入你的 `al_xxx` API Key。
2. 将需要的 `presets/<slug>.md` 中 `System Prompt` 写入 `.cursor/rules/`、`CLAUDE.md` 或当前会话上下文。
3. 若需要按模块复用流程，可同时加载 `skills/<skill-name>/SKILL.md`。

### 3. Cherry Studio / LobeChat

1. 在设置 → MCP 服务中添加 `https://www.alphaloomlab.com/api/mcp`（类型 Streamable HTTP，请求头 `Authorization: Bearer al_xxx`）。
2. 新建助手，将 `presets/<slug>.md` 的 `System Prompt` 粘贴到助手系统提示词栏，保存即可使用。

### 4. DSH Agent 预设模式

1. 直接导入或读取 `presets/dsh/<slug>.md`。
2. 宿主 Agent 可直接解析 YAML frontmatter 中的 `tool_whitelist` 字段绑定最小权限工具集合，并加载正文 `System Prompt`。

## 12 个预设一览表

| # | 分类 | 名称 | 通用版 | DSH 专版 | 白名单工具数 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | 通用交易角色 | **短线交易员** | [`short-term-trader.md`](short-term-trader.md) | [`dsh/short-term-trader.md`](dsh/short-term-trader.md) | 18 |
| 2 | 通用交易角色 | **波段交易员** | [`swing-trader.md`](swing-trader.md) | [`dsh/swing-trader.md`](dsh/swing-trader.md) | 13 |
| 3 | 通用交易角色 | **技术分析师** | [`technical-analyst.md`](technical-analyst.md) | [`dsh/technical-analyst.md`](dsh/technical-analyst.md) | 12 |
| 4 | 通用交易角色 | **风险审核官** | [`risk-auditor.md`](risk-auditor.md) | [`dsh/risk-auditor.md`](dsh/risk-auditor.md) | 13 |
| 5 | 通用交易角色 | **逆向潜伏交易员** | [`contrarian-trader.md`](contrarian-trader.md) | [`dsh/contrarian-trader.md`](dsh/contrarian-trader.md) | 13 |
| 6 | 通用交易角色 | **大势策略师** | [`macro-strategist.md`](macro-strategist.md) | [`dsh/macro-strategist.md`](dsh/macro-strategist.md) | 12 |
| 7 | 著名交易员 | **利佛摩尔** | [`livermore.md`](livermore.md) | [`dsh/livermore.md`](dsh/livermore.md) | 14 |
| 8 | 著名交易员 | **陈小群** | [`chen-xiaoqun.md`](chen-xiaoqun.md) | [`dsh/chen-xiaoqun.md`](dsh/chen-xiaoqun.md) | 18 |
| 9 | 著名交易员 | **赵老哥** | [`zhao-laoge.md`](zhao-laoge.md) | [`dsh/zhao-laoge.md`](dsh/zhao-laoge.md) | 17 |
| 10 | 著名交易员 | **欧奈尔** | [`oneil.md`](oneil.md) | [`dsh/oneil.md`](dsh/oneil.md) | 12 |
| 11 | 著名交易员 | **米勒维尼** | [`minervini.md`](minervini.md) | [`dsh/minervini.md`](dsh/minervini.md) | 12 |
| 12 | 著名交易员 | **达瓦斯** | [`darvas.md`](darvas.md) | [`dsh/darvas.md`](dsh/darvas.md) | 11 |

## 合规说明

- 全部 12 套预设均定位为**客观统计与历史复盘框架**，不包含交割单工具，不构成投资建议，不荐股。
- 6 位著名交易员预设仅整理自公开著作与市场公开讨论的方法论框架，**不冒充本人**。
- 所有预设均未硬编码未核实的 `inputSchema` 参数，调用前请通过 `tools/list` 或 `scripts/alphaloom_client.py list --with-schema` 校验线上实时参数定义。
