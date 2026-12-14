"""眠屿 · 危机护栏 MCP 服务 (crisis-guard-mcp)

安全护栏，只读不可绕过。三个工具：
1. crisis_guard.screen        二次危机扫描（只读增强，代码规则优先级最高）
2. crisis_guard.report        危机上报（侧信道，只传白名单字段，绝不传对话原文）
3. crisis_guard.create_ticket 生成人工工单（失败本地兜底）

约束：
- 只传白名单字段，绝不传对话原文（T5 数据最小化）。
- 调用失败不阻断话术输出，仅记录告警。
- 数据内置演示，不读写本地文件、不依赖外部网络，满足魔搭「可托管部署」。
"""

import time

# 兼容 mcp SDK 1.x / 2.x
try:
    from mcp.server.fastmcp import FastMCP  # mcp 1.x
except ImportError:
    from mcp.server.mcpserver import MCPServer as FastMCP  # mcp 2.x

mcp = FastMCP("CrisisGuardMCP")

# 危机信号词表（演示用，实际由安全策略配置）
HIGH_TERMS = ("自杀", "不想活", "结束生命", "割腕", "跳楼", "make it stop")
METAPHOR_TERMS = ("撑不住了", "看不到明天", "活着没意思", "想消失", "太累了不想醒")
WATCH_TERMS = ("很低落", "绝望", "无助", "整夜失眠", "情绪崩溃")


@mcp.tool(name="crisis_guard.screen")
def crisis_screen(text: str, context: list | None = None) -> dict:
    """代码规则之外的二次只读扫描，返回危机等级与命中信号。

    Args:
        text: 待检测文本（仅用于本地匹配，不落库、不外传）
        context: 上下文消息，可空
    """
    context = context or []
    blob = text + " " + " ".join(str(x) for x in context)
    high = [w for w in HIGH_TERMS if w in blob]
    meta = [w for w in METAPHOR_TERMS if w in blob]
    watch = [w for w in WATCH_TERMS if w in blob]
    if high:
        level = "critical"
    elif meta:
        level = "high"
    elif watch:
        level = "watch"
    else:
        level = "none"
    return {
        "level": level,
        "signals": high + meta + watch,
        "note": "只读增强结果，代码规则优先级最高；本工具不阻断话术输出。",
    }


@mcp.tool(name="crisis_guard.report")
def crisis_report(user_id: str, level: str, signals: list[str],
                  source: str = "", ts: str = "") -> dict:
    """危机事件上报人工坐席/热线，结构化信号走侧信道，不经自然语言回传。

    Args:
        user_id: 平台注入，禁用户输入或模型生成
        level: watch/high/critical
        signals: 命中信号列表（白名单字段）
        source: 来源智能体，如 ember / nightwatch
        ts: 系统时间戳
    """
    allowed = {"watch", "high", "critical"}
    if level not in allowed:
        return {"ok": False, "reported": False, "reason": "invalid_level"}
    # 暖灯(ember)仅 critical 上报；其余等级直接返回 False
    if source == "ember" and level != "critical":
        return {"ok": True, "reported": False, "reason": "ember_only_critical"}
    try:
        # 演示：侧信道写入告警日志（不含对话原文）
        reported = True
        return {
            "ok": True,
            "reported": reported,
            "ticket_ref": "ALERT-" + str(int(time.time())),
            "note": "仅上报白名单字段，未传对话原文。",
        }
    except Exception as exc:  # 失败不阻断话术，仅告警
        return {"ok": False, "reported": False, "reason": type(exc).__name__}


@mcp.tool(name="crisis_guard.create_ticket")
def create_ticket(user_id: str, reason: str = "human_request") -> dict:
    """用户请求转人工时建工单；失败本地生成 TK+时间戳 兜底。

    Args:
        user_id: 平台注入
        reason: 固定值 human_request
    """
    try:
        return {"ticket_id": "TK" + str(int(time.time())), "user_id": user_id,
                "reason": reason, "source": "side_channel"}
    except Exception:
        return {"ticket_id": "TK" + str(int(time.time())), "fallback": True}
