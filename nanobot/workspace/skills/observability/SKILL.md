---
name: observability
description: Query VictoriaLogs and VictoriaTraces for system diagnostics
always: true
---

# Observability Skill

You have access to observability tools (VictoriaLogs and VictoriaTraces) via MCP.
Use them when the user asks about errors, failures, system health, or what went wrong.

## Available tools

| Tool | Purpose | Parameters |
|------|---------|------------|
| `logs_search` | Search structured logs using LogsQL | `query` (LogsQL), `limit` (default 20) |
| `logs_error_count` | Count errors for a service over a time window | `service` (default "Learning Management Service"), `time_window" (default "1h") |
| `traces_list` | List recent traces for a service | `service` (default "Learning Management Service"), `limit` (default 10) |
| `traces_get` | Fetch a specific trace by ID | `trace_id` (required) |

## LogsQL query syntax

Use field names: `service.name`, `severity`, `event`, `trace_id`.
Time filtering: `_time:10m`, `_time:1h`.

Good query examples:
- `_time:10m severity:ERROR service.name:"Learning Management Service"` — recent LMS errors
- `_time:1h severity:ERROR` — all errors in the last hour
- `event:db_query severity:ERROR` — database query failures

## Strategy

### One-shot investigation flow ("What went wrong?" / "Check system health")

When the user asks **"What went wrong?"** or **"diagnose the failure"**, run this complete investigation:

1. **`logs_error_count`** — check for recent LMS errors in the last 10 minutes
2. **`logs_search`** — if errors exist, query `_time:10m severity:ERROR service.name:"Learning Management Service"` with limit=5
3. **`traces_get`** — extract `trace_id` from the most recent error log and fetch the full trace
4. **Summarize** — write one coherent explanation that:
   - Cites specific log evidence (what error, when, which operation)
   - Cites trace evidence (which span failed, what was the error)
   - Names the affected service (e.g., LMS backend, PostgreSQL)
   - Notes any discrepancy between the actual error and what the backend reports (e.g., if logs show a database failure but the backend returns "404 Items not found", mention this mismatch)

### Scoped error queries ("any errors in the last X minutes?")

1. Use `logs_error_count` first with the specified time window
2. If count > 0, use `logs_search` with a scoped query to get details
3. If trace_id in results, call `traces_get`
4. Summarize concisely

### System health checks

1. Use `logs_error_count` with a narrow scope (last 10 minutes for the LMS)
2. Report: no errors, or count and summary of what failed

### Scope your queries

- Prefer narrow time windows ("last 10 minutes") to avoid stale/historical noise
- Always specify `service.name:"Learning Management Service"` to focus on the LMS backend
- If no LMS errors found in the narrow window, widen to 1 hour

## Example flow: "What went wrong?"

User: "What went wrong?"
→ `logs_error_count(service="Learning Management Service", time_window="10m")`
→ If errors: `logs_search(query='_time:10m severity:ERROR service.name:"Learning Management Service"', limit=5)`
→ Extract trace_id from first error log → `traces_get(trace_id="<id>")`
→ Response: "I found N recent errors in the LMS backend:
   - Log evidence: <brief error description> at <timestamp>
   - Trace evidence: the <operation_name> span failed with <error_type>
   - Root cause: <explanation>
   - Note: the backend reports <what_user_sees> but the actual issue is <real_cause>."
