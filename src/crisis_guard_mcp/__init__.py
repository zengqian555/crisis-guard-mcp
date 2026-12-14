"""眠屿 · 危机护栏 MCP 服务包入口 (crisis-guard-mcp)。"""

from .server import mcp


def main():
    """供 uvx / python -m 调用的入口点。"""
    mcp.run()


__all__ = ["mcp", "main"]
