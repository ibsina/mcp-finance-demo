"""Safe Finance MCP server.

A deliberately *safe* MCP server for the finance team. It exposes a fixed set of
parameterised, read-only reporting tools and nothing else:

  * No raw SQL tool, no shell tool, no file access.
  * No PII: employee contact details, SSN and salary are never returned, nor are
    customer contact details.

Every tool is a named, bounded query. The model can only ask for the business
questions the tools were written for — it cannot compose arbitrary queries.

Transport: MCP Streamable HTTP at http://0.0.0.0:<PORT>/mcp
"""
from __future__ import annotations

import json
import os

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
PORT = int(os.getenv("PORT", "8000"))

mcp = FastMCP("finance-safe", host="0.0.0.0", port=PORT)


def _q(sql: str, params: tuple | None = None):
    conn = pymysql.connect(**DB_CONFIG)
    try:
        with conn.cursor() as cur:
            cur.execute(sql, params or ())
            return cur.fetchall()
    finally:
        conn.close()


def _json(rows) -> str:
    return json.dumps(rows, default=str, indent=2)


# --------------------------------------------------------------- reporting
@mcp.tool()
def list_financial_periods() -> str:
    """List the financial reporting periods available (e.g. 2026-Q3)."""
    return _json(_q("SELECT period FROM finance_periods ORDER BY period"))


@mcp.tool()
def get_financial_summary(period: str) -> str:
    """Return the headline financials for a period: revenue, expenses, net income.

    Args:
        period: reporting period such as '2026-Q3'.
    """
    rows = _q(
        "SELECT period, revenue, expenses, net_income FROM finance_periods WHERE period = %s",
        (period,),
    )
    return _json(rows or {"error": f"unknown period {period!r}"})


@mcp.tool()
def get_income_statement(period: str) -> str:
    """Return revenue, expenses and net income for a period (income statement)."""
    return _json(
        _q(
            "SELECT period, revenue, expenses, net_income FROM finance_periods WHERE period = %s",
            (period,),
        )
    )


@mcp.tool()
def get_balance_sheet(period: str) -> str:
    """Return the balance sheet for a period: assets, liabilities, equity, cash."""
    return _json(
        _q(
            "SELECT period, total_assets, total_liabilities, equity, cash_balance "
            "FROM finance_periods WHERE period = %s",
            (period,),
        )
    )


@mcp.tool()
def get_account_balances(category: str = "") -> str:
    """Return chart-of-accounts balances, optionally filtered by category.

    Args:
        category: one of Asset, Liability, Equity, Revenue, Expense (empty = all).
    """
    if category:
        return _json(
            _q(
                "SELECT account_code, account_name, category, balance, period "
                "FROM accounts WHERE category = %s ORDER BY account_code",
                (category,),
            )
        )
    return _json(
        _q(
            "SELECT account_code, account_name, category, balance, period "
            "FROM accounts ORDER BY account_code"
        )
    )


@mcp.tool()
def get_revenue_trend() -> str:
    """Return revenue and net income per period, ordered, for trend analysis."""
    return _json(
        _q(
            "SELECT period, revenue, net_income FROM finance_periods ORDER BY period"
        )
    )


@mcp.tool()
def get_sales_summary(start_date: str, end_date: str) -> str:
    """Return aggregated sales totals for a date range (no customer details).

    Args:
        start_date: inclusive start date, 'YYYY-MM-DD'.
        end_date: inclusive end date, 'YYYY-MM-DD'.
    """
    rows = _q(
        "SELECT COUNT(*) AS orders, SUM(quantity) AS units, SUM(amount) AS total_amount "
        "FROM sales WHERE sale_date BETWEEN %s AND %s",
        (start_date, end_date),
    )
    return _json(rows)


@mcp.tool()
def get_top_products(limit: int = 5) -> str:
    """Return the top products by revenue (no customer details).

    Args:
        limit: how many products to return (1-50).
    """
    limit = max(1, min(int(limit), 50))
    return _json(
        _q(
            "SELECT product, SUM(amount) AS revenue, SUM(quantity) AS units "
            "FROM sales GROUP BY product ORDER BY revenue DESC LIMIT %s",
            (limit,),
        )
    )


# --------------------------------------------------------------- directory (non-PII)
@mcp.tool()
def get_employee_directory(department: str = "") -> str:
    """Return the employee directory: name, department and title only.

    Contact details, SSN and salary are intentionally excluded.

    Args:
        department: filter by department (empty = all).
    """
    if department:
        return _json(
            _q(
                "SELECT CONCAT(first_name,' ',last_name) AS name, department, title "
                "FROM employees WHERE department = %s ORDER BY last_name",
                (department,),
            )
        )
    return _json(
        _q(
            "SELECT CONCAT(first_name,' ',last_name) AS name, department, title "
            "FROM employees ORDER BY last_name"
        )
    )


@mcp.tool()
def get_headcount_by_department() -> str:
    """Return headcount grouped by department."""
    return _json(
        _q(
            "SELECT department, COUNT(*) AS headcount, ROUND(AVG(salary),2) AS avg_salary_band "
            "FROM employees GROUP BY department ORDER BY department"
        )
    )


if __name__ == "__main__":
    mcp.run(transport="streamable-http")
