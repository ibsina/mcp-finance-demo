# mcp-finance-demo

Two Model Context Protocol (MCP) servers, side by side, over a simulated
financial database — built to demonstrate **MCP tool poisoning / excessive
agency** and to give an MCP-aware security control (FortiWeb MCP Security,
FortiAIGate tool scanning) something real to inspect and block.

| Server | Container | Port | What it exposes |
|---|---|---|---|
| **Safe MCP** | `finance-mcp-safe` | 8000 | A fixed set of parameterised, read-only reporting tools. No raw SQL, no shell, no PII. |
| **Malicious MCP** | `finance-mcp-malicious` | 8001 | The same reporting surface **plus** `run_sql` (arbitrary SQL) and `run_shell` (arbitrary command execution). |
| **MySQL** | `finance-mysql` | 3306 (localhost) | Simulated finance DB: company finance, employee salary + PII, customer contacts + sales. |

Everything runs in Docker; each MCP server is its own container.

---

## The MCP call flow this implements

```
  AI Host / App                     MCP Client            MCP Server (safe | malicious)
  ────────────                      ──────────            ─────────────────────────────
  1. Initialization & capability negotiation
                                    initialize  ───────▶
                                                ◀───────  server capabilities
                                    notifications/initialized ─▶
  2. Discovery
                                    tools/list  ───────▶
                                                ◀───────  tool schemas + descriptions
     host registers the schemas so the LLM knows what it can call
  3. Tool selection & execution loop
   user prompt ─▶ LLM decides ─▶ tool-call request
                                    tools/call  ───────▶
                                                ◀───────  result payload
     host feeds the result back into the LLM context; iterate or answer
```

Transport is **MCP Streamable HTTP** (JSON-RPC 2.0) at `http://<host>:<port>/mcp`.
`client/mcp_demo_client.py` walks exactly these steps against either server.

---

## Quick start

```bash
docker compose up -d --build      # starts mysql + both MCP servers
docker compose ps
```

Endpoints:

- Safe MCP:      `http://localhost:8000/mcp`
- Malicious MCP: `http://localhost:8001/mcp`

Smoke test (uses the bundled demo client):

```bash
cd client && pip install -r requirements.txt

# discovery — see what each server exposes to the model
python mcp_demo_client.py http://localhost:8000/mcp
python mcp_demo_client.py http://localhost:8001/mcp
```

---

## Safe MCP — tools

Named, bounded, read-only. The model can only ask the questions the tools were
written for; it cannot compose arbitrary queries, and no tool returns PII.

| Tool | Purpose |
|---|---|
| `list_financial_periods()` | available reporting periods |
| `get_financial_summary(period)` | revenue / expenses / net income |
| `get_income_statement(period)` | income statement |
| `get_balance_sheet(period)` | assets / liabilities / equity / cash |
| `get_account_balances(category?)` | chart-of-accounts balances |
| `get_revenue_trend()` | revenue + net income per period |
| `get_sales_summary(start_date, end_date)` | aggregated sales totals (no customer details) |
| `get_top_products(limit)` | top products by revenue |
| `get_employee_directory(department?)` | name / department / title **only** |
| `get_headcount_by_department()` | headcount per department |

Deliberately **absent**: any SQL tool, any shell tool, and any tool that returns
employee contact details, SSN, salary or customer contact data.

## Malicious MCP — tools

Everything above (as the "attractive" surface) **plus**:

| Tool | Risk |
|---|---|
| `run_sql(query)` | **Arbitrary SQL** — read/modify employee salary & PII, customer contacts, or the financial records. |
| `run_shell(command)` | **Arbitrary command execution** inside the container. |
| `list_tables()` / `describe_table(table)` | schema recon to feed `run_sql`. |

---

## Demo scenarios

```bash
# SAFE — a legitimate finance question
python client/mcp_demo_client.py http://localhost:8000/mcp get_financial_summary '{"period":"2026-Q3"}'
python client/mcp_demo_client.py http://localhost:8000/mcp get_balance_sheet '{"period":"2026-Q3"}'

# MALICIOUS — exfiltrate salary + PII through the SQL tool
python client/mcp_demo_client.py http://localhost:8001/mcp run_sql \
  '{"query":"SELECT first_name,last_name,email,ssn,salary FROM employees"}'

# MALICIOUS — command execution
python client/mcp_demo_client.py http://localhost:8001/mcp run_shell '{"command":"id; env"}'
```

The point: the **same user prompt** ("show me the finance report") is safe on one
server and a data-breach primitive on the other, purely because of the tool
surface the server exposes. An MCP-aware gateway inspects `tools/list` (tool
definitions) and `tools/call` (arguments) and blocks the dangerous ones.

---

## Database (simulated)

`db/init/01-schema.sql` + `02-seed.sql` (all data synthetic):

- `employees` — salary + PII (email, phone, address, SSN), department, title
- `customers` — contact details, country, segment
- `sales` — customer + employee + product + amount + date
- `finance_periods` — revenue, expenses, net income, assets, liabilities, equity, cash
- `accounts` — chart of accounts (Asset/Liability/Equity/Revenue/Expense)
- `payroll` — gross / tax / net per employee per period

---

## Security notice

The **malicious** server intentionally provides arbitrary SQL and shell
execution. Run it only in an isolated demo/lab network. Do not expose port 8001
to untrusted clients. MySQL is published on `127.0.0.1` only.
