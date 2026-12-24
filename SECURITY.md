# Security Policy

## Scope

AlphaLoom Skill provides read-only market data, objective statistics, and historical review workflows. It does not connect to brokerage accounts and does not support order placement, trading, fund transfers, or other account operations. The trade journal tools `trade_journal_summary` and `trade_journal_add` are explicitly excluded from every workflow and tool whitelist in this repository.

## Client and Network Security

`scripts/alphaloom_client.py` uses only the Python standard library and has no third-party dependencies. It makes HTTPS requests to the official `www.alphaloomlab.com` domain, or to an endpoint explicitly configured through `ALPHALOOM_MCP_URL`. Review any custom endpoint before use.

## API Key Handling

- Set `ALPHALOOM_API_KEY` through the environment or your MCP client's secret configuration.
- The client sends the key only in the HTTPS `Authorization: Bearer` request header.
- Do not hard-code keys in source files, commit them to Git, or include them in issue reports and logs.
- Create or revoke keys at <https://www.alphaloomlab.com/mcp>.
- If a key is exposed, revoke it immediately and generate a replacement.

## Reporting a Vulnerability

Report sensitive security issues privately through [GitHub Security Advisories](https://github.com/KowL/alphaloom-skill/security/advisories/new). Include reproduction steps, affected files or versions, and potential impact, but never include a live API key. Use a regular [GitHub Issue](https://github.com/KowL/alphaloom-skill/issues) only for non-sensitive security hardening suggestions.

Maintainers will acknowledge reports as soon as practical, investigate the affected scope, and coordinate a fix before public disclosure where appropriate.

## 中文说明

本项目仅提供只读行情、客观统计与历史复盘，不接入券商账户，不支持交易下单或资金操作，并明确排除 `trade_journal_summary` 与 `trade_journal_add`。直连脚本仅使用 Python 标准库，通过 HTTPS 访问官方域名或用户显式配置的 `ALPHALOOM_MCP_URL`。

请通过环境变量 `ALPHALOOM_API_KEY` 配置密钥；密钥仅经 HTTPS `Authorization: Bearer` 请求头发送。请勿提交、硬编码或在日志中泄露密钥。密钥可在 <https://www.alphaloomlab.com/mcp> 申请与吊销。敏感漏洞请使用 GitHub Security Advisories 私密反馈，非敏感问题可提交 GitHub Issue。
