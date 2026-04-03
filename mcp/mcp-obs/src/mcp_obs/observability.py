"""HTTP clients for VictoriaLogs and VictoriaTraces APIs."""
from __future__ import annotations

import urllib.parse

import httpx


async def search_logs(
    logs_url: str,
    query: str,
    limit: int = 20,
) -> list[dict] | str:
    """Search structured logs in VictoriaLogs."""
    params = {"query": query, "limit": str(limit)}
    url = f"{logs_url}/select/logsql/query?{urllib.parse.urlencode(params)}"
    async with httpx.AsyncClient() as client:
        resp = await client.get(url, timeout=10.0)
    if resp.status_code != 200:
        return f"Error querying VictoriaLogs: {resp.status_code} {resp.text}"
    lines = resp.text.strip().split("\n")
    results = []
    for line in lines:
        if line.strip():
            try:
                import json
                results.append(json.loads(line))
            except json.JSONDecodeError:
                results.append({"_raw": line})
    return results if results else "No logs found matching query."


async def count_errors(
    logs_url: str,
    service: str = "Learning Management Service",
    time_window: str = "1h",
) -> str:
    """Count error logs per service over a time window."""
    query = f'_time:{time_window} service.name:"{service}" severity:ERROR'
    params = {"query": query, "limit": "1000"}
    url = f"{logs_url}/select/logsql/query?{urllib.parse.urlencode(params)}"
    async with httpx.AsyncClient() as client:
        resp = await client.get(url, timeout=10.0)
    if resp.status_code != 200:
        return f"Error querying VictoriaLogs: {resp.status_code} {resp.text}"
    lines = [l for l in resp.text.strip().split("\n") if l.strip()]
    count = len(lines)
    if count == 0:
        return f"No errors found for service '{service}' in the last {time_window}."
    return f"Found {count} error(s) for service '{service}' in the last {time_window}."


async def list_traces(
    traces_url: str,
    service: str = "Learning Management Service",
    limit: int = 10,
) -> list[dict] | str:
    """List recent traces from VictoriaTraces (Jaeger-compatible API)."""
    url = f"{traces_url}/select/jaeger/api/traces"
    params = {"service": service, "limit": str(limit)}
    async with httpx.AsyncClient() as client:
        resp = await client.get(url, params=params, timeout=10.0)
    if resp.status_code != 200:
        return f"Error querying VictoriaTraces: {resp.status_code} {resp.text}"
    data = resp.json()
    traces = data.get("data", [])
    if not traces:
        return f"No traces found for service '{service}'."
    return [
        {
            "traceID": t["traceID"],
            "spans": len(t.get("spans", [])),
            "startTime": t.get("startTime"),
            "duration": t.get("duration"),
        }
        for t in traces[:limit]
    ]


async def get_trace(
    traces_url: str,
    trace_id: str,
) -> dict | str:
    """Fetch a specific trace by ID from VictoriaTraces."""
    url = f"{traces_url}/select/jaeger/api/traces/{trace_id}"
    async with httpx.AsyncClient() as client:
        resp = await client.get(url, timeout=10.0)
    if resp.status_code != 200:
        return f"Error fetching trace: {resp.status_code} {resp.text}"
    data = resp.json()
    traces = data.get("data", [])
    if not traces:
        return f"Trace {trace_id} not found."
    trace = traces[0]
    spans = trace.get("spans", [])
    summary = {
        "traceID": trace_id,
        "totalSpans": len(spans),
        "duration": trace.get("duration"),
        "spans": [
            {
                "operationName": s.get("operationName"),
                "serviceName": s.get("serviceName"),
                "duration": s.get("duration"),
                "tags": [
                    t for t in s.get("tags", [])
                    if t.get("key") in ("error", "http.status_code", "error.object")
                ],
            }
            for s in spans
        ],
    }
    return summary
