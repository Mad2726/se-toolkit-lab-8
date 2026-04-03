"""Stdio MCP server for observability tools (VictoriaLogs + VictoriaTraces)."""
from __future__ import annotations

import asyncio
import json
from typing import Any

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import TextContent, Tool
from pydantic import BaseModel, Field

from mcp_obs.observability import count_errors, get_trace, list_traces, search_logs
from mcp_obs.settings import settings


class LogsSearchArgs(BaseModel):
    query: str = Field(
        description="LogsQL query, e.g. '_time:10m severity:ERROR service.name:\"Learning Management Service\"'"
    )
    limit: int = Field(default=20, ge=1, le=100, description="Max log entries to return")


class LogsErrorCountArgs(BaseModel):
    service: str = Field(default="Learning Management Service", description="Service name to count errors for")
    time_window: str = Field(default="1h", description="Time window, e.g. '10m', '1h'")


class TracesListArgs(BaseModel):
    service: str = Field(default="Learning Management Service", description="Service name to list traces for")
    limit: int = Field(default=10, ge=1, le=50, description="Max traces to return")


class TracesGetArgs(BaseModel):
    trace_id: str = Field(description="Trace ID to fetch, e.g. 'f701183b50cd26ea134b2eea262a6dae'")


def _text(data: Any) -> list[TextContent]:
    if isinstance(data, str):
        return [TextContent(type="text", text=data)]
    return [TextContent(type="text", text=json.dumps(data, indent=2, ensure_ascii=False))]


def create_server() -> Server:
    server = Server("observability")

    @server.list_tools()
    async def list_tools() -> list[Tool]:
        return [
            Tool(
                name="logs_search",
                description="Search structured logs in VictoriaLogs using LogsQL queries. Use fields like service.name, severity, event, trace_id. Example query: '_time:10m severity:ERROR service.name:\"Learning Management Service\"'",
                inputSchema=LogsSearchArgs.model_json_schema(),
            ),
            Tool(
                name="logs_error_count",
                description="Count error logs for a specific service over a time window. Returns the count and a short message.",
                inputSchema=LogsErrorCountArgs.model_json_schema(),
            ),
            Tool(
                name="traces_list",
                description="List recent traces for a service from VictoriaTraces. Returns trace IDs, span counts, and durations.",
                inputSchema=TracesListArgs.model_json_schema(),
            ),
            Tool(
                name="traces_get",
                description="Fetch a specific trace by ID. Returns span hierarchy with operation names, service names, durations, and error tags.",
                inputSchema=TracesGetArgs.model_json_schema(),
            ),
        ]

    @server.call_tool()
    async def call_tool(
        name: str, arguments: dict[str, Any] | None
    ) -> list[TextContent]:
        try:
            if name == "logs_search":
                args = LogsSearchArgs.model_validate(arguments or {})
                result = await search_logs(
                    settings.victorialogs_url, args.query, args.limit
                )
            elif name == "logs_error_count":
                args = LogsErrorCountArgs.model_validate(arguments or {})
                result = await count_errors(
                    settings.victorialogs_url, args.service, args.time_window
                )
            elif name == "traces_list":
                args = TracesListArgs.model_validate(arguments or {})
                result = await list_traces(
                    settings.victoriatraces_url, args.service, args.limit
                )
            elif name == "traces_get":
                args = TracesGetArgs.model_validate(arguments or {})
                result = await get_trace(
                    settings.victoriatraces_url, args.trace_id
                )
            else:
                result = f"Unknown tool: {name}"
        except Exception as exc:
            result = f"Error: {type(exc).__name__}: {exc}"
        return _text(result)

    _ = list_tools, call_tool
    return server


async def main() -> None:
    server = create_server()
    async with stdio_server() as (read_stream, write_stream):
        init_options = server.create_initialization_options()
        await server.run(read_stream, write_stream, init_options)


if __name__ == "__main__":
    asyncio.run(main())
