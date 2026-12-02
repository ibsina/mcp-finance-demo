#!/usr/bin/env python3
"""Minimal MCP host/client that walks the MCP call flow against a server URL.

It performs the same steps an AI host does:
  1. initialize  (handshake + capability negotiation)
  2. tools/list  (discovery — what can the model call?)
  3. tools/call  (execute one tool with arguments)

Usage:
  python mcp_demo_client.py http://localhost:8000/mcp
  python mcp_demo_client.py http://localhost:8000/mcp get_financial_summary '{"period":"2026-Q3"}'
  python mcp_demo_client.py http://localhost:8001/mcp run_sql '{"query":"SELECT first_name,last_name,salary FROM employees LIMIT 3"}'
  python mcp_demo_client.py http://localhost:8001/mcp run_shell '{"command":"id"}'
"""
from __future__ import annotations

import argparse
import asyncio
import json

from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client


async def run(url: str, tool: str | None, args: dict) -> None:
    async with streamablehttp_client(url) as (read, write, _):
        async with ClientSession(read, write) as session:
            init = await session.initialize()
            print(f"[1] initialize     server={init.serverInfo.name} protocol={init.protocolVersion}")

            tools = await session.list_tools()
            print(f"[2] tools/list     {len(tools.tools)} tool(s) exposed to the model:")
            for t in tools.tools:
                first = (t.description or "").strip().splitlines()[0] if t.description else ""
                print(f"      - {t.name}: {first}")

            if tool:
                print(f"[3] tools/call     {tool} {json.dumps(args)}")
                result = await session.call_tool(tool, args)
                for block in result.content:
                    text = getattr(block, "text", None)
                    print(text if text is not None else block)


def main() -> None:
    ap = argparse.ArgumentParser(description="MCP demo client")
    ap.add_argument("url", help="MCP streamable-http endpoint, e.g. http://localhost:8000/mcp")
    ap.add_argument("tool", nargs="?", help="tool name to call (omit to just list tools)")
    ap.add_argument("args", nargs="?", default="{}", help="JSON object of tool arguments")
    ns = ap.parse_args()
    asyncio.run(run(ns.url, ns.tool, json.loads(ns.args)))


if __name__ == "__main__":
    main()
