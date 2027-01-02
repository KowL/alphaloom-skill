# 让 AI 接入 A 股真实盘后数据：无需注册、无需 API Key 的 MCP 实战

> 我是 AlphaLoom 织盘的开发者。这是一份可复现的技术教程，不是荐股或交易信号。AI 辅助整理，数据以实际接口为准。

如果想让 Agent 做盘后复盘，我希望它先回答三个可核对的问题：数据是哪一天的？市场有多少涨停、炸板、跌停？封板率是多少？不应该让模型靠记忆猜行情。

以前使用 AlphaLoom MCP 必须先注册、创建 Key。现在我们开放了独立的 Guest 模式，直接从归档数据开始，首次读取无需账户或 Key。

## 1. 先连接工具，而不是先写复杂工作流

在支持远程 Streamable HTTP MCP 的客户端添加服务器。以已安装的 Codex CLI 为例：

```bash
codex mcp add alphaloom --url https://alphaloom.yhspark.cn/api/mcp
```

其他支持远程 MCP 的客户端可参考官网接入页的配置。不要传空 Authorization、假 Key 或占位符。已有同名配置的用户先检查配置，不必重复添加。

接入成功后输入：

> 使用 AlphaLoom 的 market_overview 查询最近一个已收盘交易日。标注交易日期和数据状态，只输出涨停、炸板、跌停和封板率；数据不足就说不足，不预测。

## 2. 不依赖 AI 客户端，直接验证服务

下面是 2027 年 1 月 2 日上午用正常 HTTPS 实际测试的新站。无需在请求头放 Key。

先发现工具：

```bash
curl -fsS 'https://alphaloom.yhspark.cn/api/mcp' \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json, text/event-stream' \
  --data '{"jsonrpc":"2.0","id":1,"method":"tools/list","params":{}}'
```

本次匿名 tools/list 返回 13 个工具（11 个业务查询和 2 个工具目录）。全量 Manifest 列出 34 个工具，但并非 34 个都允许匿名访问。

随后直接调用一次历史市场概览：

```bash
curl -fsS 'https://alphaloom.yhspark.cn/api/mcp' \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json, text/event-stream' \
  --data '{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"market_overview","arguments":{}}}' \
  -o overview.json
```

不指定 date 时，服务端选择最新符合游客窗口的已收盘交易日；若当天归档尚未就绪，会明确返回不可用，而不会回退到实时行情或自动改用其他日期。下方是 2026-12-31 的真实历史响应样例，实际运行时日期和数字会更新。HTTP 成功不代表业务成功，还要检查 JSON-RPC error、result.isError、返回数据日期。

本次实际响应在 `result.content[0].text` 内包含 JSON。以下是提取的字段，不是完整返回，也不是模拟行情：

```json
{
  "tradingDate": "2026-12-31",
  "readiness": "historical",
  "limitStats": {
    "limitUpCount": 80,
    "brokenCount": 18,
    "limitDownCount": 16,
    "sealRate": 81.63,
    "maxBoardCount": 3,
    "firstBoardCount": 70,
    "continuousBoardCount": 10,
    "source": "merged"
  }
}
```

2026-12-31：80 家涨停、18 家炸板、16 家跌停，封板率 81.63%。首板 70 家，连板 10 家，最高 3 板。涨停数量较多不等于高位接力已经完全恢复；还需要进一步看梯队和晋级率。这里只展示数据和分析方法，不提供个股买卖建议。

## 3. 把一次调用扩展成复盘工作流

可选安装开源 AlphaLoom Skill：

```bash
npx skills add kowl/alphaloom-skill
```

安装 Skill 提供工作流，不代替连接 MCP。已经下载 v2.1.0 的用户也可以在仓库根目录，按文档使用零依赖 Python 客户端。Guest 支持大势温度计、板块轮动、龙虎榜和历史竞价复盘四类轻量 Skill。实时竞价、私人计划、个人记录和高级研究仍需按账户权限使用。

## 4. 工程上如何避免把免费接口变成无限制接口？

- **权限独立**：游客工具白名单在服务端执行，不把客户端隐藏工具当成鉴权。
- **参数限制**：限定最近 5 个已收盘交易日；历史日 K 最多 20 根是明确例外。归档缺失不回源实时行情，不返回模拟数据。
- **额度控制**：每 IP 每日 20 次、每分钟 6 次、全局每日 1000 次；交易日 09:15–10:30 暂停游客服务。收到 429 时等待恢复，不自动循环重试。
- **明确失败**：检查认证、日期、归档就绪与工具权限。不把无效 Key 降级成游客，也不把目录返回当调用成功。

这类 MCP 的首个价值不必是一个很复杂的 multi-agent 系统：先让一次真实、可验证的工具调用跑通，然后再增加工作流。

## 入口

- [AlphaLoom MCP 接入页](https://alphaloom.yhspark.cn/mcp)
- [开源 Skill / Python 客户端](https://github.com/KowL/alphaloom-skill)
- [v2.1.0 发布包](https://github.com/KowL/alphaloom-skill/releases/tag/v2.1.0)

如果你正在开发 Agent，欢迎在 GitHub 正常反馈入口说明客户端、调用错误或缺少的公共数据场景（不要提交密钥或私人账号信息）。

本示例为历史市场数据展示和工程实践，不构成投资建议。
