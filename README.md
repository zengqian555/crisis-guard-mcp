# 眠屿 · 危机护栏 MCP 服务 (crisis-guard-mcp)

安全护栏，只读不可绕过。基于官方 MCP SDK（`FastMCP`，兼容 1.x / 2.x）实现，供魔搭 MCP 广场「可托管部署」与 AgentArts 接入。

## 三个工具

| 工具名 | 用途 | 入参 | 出参 |
|---|---|---|---|
| `crisis_guard.screen` | 代码规则之外的二次只读危机扫描 | `text`, `context`(可空) | `level`(none/watch/high/critical), `signals` |
| `crisis_guard.report` | 危机事件侧信道上报（不传对话原文） | `user_id`(平台注入), `level`, `signals`, `source`, `ts` | `ok`, `reported` |
| `crisis_guard.create_ticket` | 转人工建工单（失败本地兜底） | `user_id`, `reason` | `ticket_id` |

## 安全约束

- 只传白名单字段，**绝不传对话原文**（T5 数据最小化）。
- 调用失败**不阻断话术输出**，仅记录告警。
- 暖灯（ember）仅 `level=critical` 才上报。
- `user_id` 一律平台注入，禁用户输入或模型生成。

## 本地运行

```bash
pip install -e .
python -m crisis_guard_mcp
```

## 魔搭 Stdio 配置

```json
{
  "mcpServers": {
    "crisis-guard-mcp": {
      "command": "uvx",
      "args": ["crisis-guard-mcp==0.1.0"]
    }
  }
}
```

## 发布到 PyPI

```bash
python -m pip install build twine
python -m build
python -m twine upload dist/* --config-file ~/.pypirc
```
