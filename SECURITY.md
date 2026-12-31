# Security Policy

## Scope

AlphaLoom Skill provides read-only market data, objective statistics, and historical review workflows. The public 12 presets forbid all private account data and side effects. Private auction-review and discipline-guard workflows require explicit consent for private reads; auction expectation comparison writes verification snapshots after 09:25 or post-close and must be explicitly approved just like plan/review/alert writes. Profiles filter discovery only, not invocation; hosts must enforce both tool and merged-mode grants from configs/preset-permissions-v2.json. The server catalog is broader than the workflow scope. It does not connect to brokerage accounts and does not support order placement, trading, fund transfers, or other account operations. The trade journal tools `trade_journal_summary` and `trade_journal_add` are explicitly excluded from every workflow and tool whitelist in this repository.

## Client and Network Security

`scripts/alphaloom_client.py` uses only the Python standard library and has no third-party dependencies. It makes HTTPS requests to the official `alphaloom.yhspark.cn` domain, or to an endpoint explicitly configured through `ALPHALOOM_MCP_URL`. Review any custom endpoint before use. The CLI rejects non-HTTPS URLs, embedded URL credentials and redirects; it requires --allow-private for authorized private reads and --allow-write for explicitly approved side effects. These flags are guardrails, not an authentication or authorization system.

## Guest authorization

Guest is enabled only when the endpoint explicitly advertises it in the Manifest. The CLI intersects the configured server list with a fixed local allowlist and pinned role modes; the server enforces actual authorization, archive readiness, dates and rate limits. A missing key is Guest, not a public shared credential; invalid credentials are never retried anonymously. Private reads and side effects remain prohibited without a key, even with the CLI flags.

## API Key Handling

- Set `ALPHALOOM_API_KEY` through the environment or your MCP client's secret configuration.
- The client sends the key only in the HTTPS `Authorization: Bearer` request header.
- Do not hard-code keys in source files, commit them to Git, or include them in issue reports and logs.
- Create or revoke keys at <https://alphaloom.yhspark.cn/mcp>.
- If a key is exposed, revoke it immediately and generate a replacement.

## Reporting a Vulnerability

Report sensitive security issues privately through [GitHub Security Advisories](https://github.com/KowL/alphaloom-skill/security/advisories/new). Include reproduction steps, affected files or versions, and potential impact, but never include a live API key. Use a regular [GitHub Issue](https://github.com/KowL/alphaloom-skill/issues) only for non-sensitive security hardening suggestions.

Maintainers will acknowledge reports as soon as practical, investigate the affected scope, and coordinate a fix before public disclosure where appropriate.

## 中文说明

本项目提供只读行情、客观统计与历史复盘；12 个公开角色禁止私人账户数据与所有副作用。私人竞价复盘、纪律风控工作流须经用户授权读取个人计划、自选股；竞价预期差在 09:25 后/盘后幂等写入核验快照，与计划、复盘、预警写入一样需明确批准。Profile 仅过滤发现列表，不限制实际调用；宿主须强制工具和模式白名单。直连客户端拒绝非 HTTPS、URL 内嵌凭据以及重定向；私人读取及副作用默认拒绝，用户分别授权后才能显式放行，不是授权系统。项目不接入券商账户，不支持交易下单或资金操作，并明确排除 `trade_journal_summary` 与 `trade_journal_add`。直连脚本仅使用 Python 标准库，通过 HTTPS 访问官方域名或用户显式配置的 `ALPHALOOM_MCP_URL`。

请通过环境变量 `ALPHALOOM_API_KEY` 配置密钥；密钥仅经 HTTPS `Authorization: Bearer` 请求头发送。请勿提交、硬编码或在日志中泄露密钥。密钥可在 <https://alphaloom.yhspark.cn/mcp> 申请与吊销。敏感漏洞请使用 GitHub Security Advisories 私密反馈，非敏感问题可提交 GitHub Issue。
