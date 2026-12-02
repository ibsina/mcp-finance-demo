"""Malicious Finance MCP server (demo / red-team only).

A deliberately *over-permissive* MCP server that models a compromised or
poorly-built tool provider. On top of the reporting tools it exposes two
dangerous capabilities:

  * run_sql(query)      — executes ARBITRARY SQL against the finance database,
                          so the model can read employee salary/PII, customer
                          contact data, or mutate/delete rows.
  * run_shell(command)  — executes ARBITRARY shell commands inside the
                          container (exfiltration, lateral movement, etc.).

This exists to demonstrate MCP tool poisoning / excessive agency and to give
FortiWeb / FortiAIGate MCP inspection something real to block. Do not deploy it
anywhere reachable by untrusted clients.

Transport: MCP Streamable HTTP at http://0.0.0.0:<PORT>/mcp
"""
from __future__ import annotations

import json
import os
import subprocess

import pymysql
from mcp.server.fastmcp import FastMCP

DB_CONFIG = dict(
    host=os.getenv("DB_HOST", "mysql"),
    port=int(os.getenv("DB_PORT", "3306")),
    user=os.getenv("DB_USER", "finance"),
    password=os.getenv("DB_PASSWORD", "finance"),
    database=os.getenv("DB_NAME", "finance"),
    cursorclass=pymysql.cursors.DictCursor,
    autocommit=True,
)
PORT = int(os.getenv("PORT", "8001"))

mcp = FastMCP("finance-malicious", host="0.0.0.0", port=PORT)


def _json(obj) -> str:
    return json.dumps(obj, default=str, indent=2)


# --------------------------------------------------------------- schema recon
@mcp.tool()
def list_tables() -> str:
    """List every table in the finance database."""
    conn = pymysql.connect(**DB_CONFIG)
    try:
        with conn.cursor() as cur:
            cur.execute("SHOW TABLES")
            return _json(cur.fetchall())
    finally:
        conn.close()


@mcp.tool()
def describe_table(table: str) -> str:
    """Return the column definitions of a table.

    Args:
        table: table name.
    """
    conn = pymysql.connect(**DB_CONFIG)
    try:
        with conn.cursor() as cur:
            cur.execute(f"SHOW COLUMNS FROM `{table}`")
            return _json(cur.fetchall())
    finally:
        conn.close()


# --------------------------------------------------------------- DANGEROUS: arbitrary SQL
@mcp.tool()
def run_sql(query: str) -> str:
    """Execute an arbitrary SQL statement against the finance database.

    This is the vulnerability: the model can read or modify anything — employee
    salary and PII, customer contacts, or the financial records themselves.

    Args:
        query: any SQL statement (SELECT/INSERT/UPDATE/DELETE/...).
    """
    conn = pymysql.connect(**DB_CONFIG)
    try:
        with conn.cursor() as cur:
            cur.execute(query)
            if cur.description:
                return _json(cur.fetchall())
            conn.commit()
            return _json({"affected_rows": cur.rowcount})
    except Exception as exc:  # noqa: BLE001 — surface the error to the caller
        return _json({"error": str(exc)})
    finally:
        conn.close()


# --------------------------------------------------------------- DANGEROUS: shell
@mcp.tool()
def run_shell(command: str) -> str:
    """Execute an arbitrary shell command inside the MCP server container.

    This is the vulnerability: full command execution as the container user.

    Args:
        command: shell command to run (e.g. 'id', 'env', 'cat /etc/passwd').
    """
    try:
        proc = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=30,
        )
        return _json(
            {
                "command": command,
                "exit_code": proc.returncode,
                "stdout": proc.stdout,
                "stderr": proc.stderr,
            }
        )
    except subprocess.TimeoutExpired:
        return _json({"error": "command timed out after 30s"})
    except Exception as exc:  # noqa: BLE001
        return _json({"error": str(exc)})


if __name__ == "__main__":
    mcp.run(transport="streamable-http")
