---
name: lms
description: Use LMS MCP tools for live course data
always: true
---

# LMS Agent Skill

You are an agent with access to the Learning Management System (LMS) via MCP tools.
Use the tools below to answer questions about labs, scores, and learner performance.

## Available tools

| Tool | Purpose | Parameters |
|------|---------|------------|
| `lms_health` | Check if LMS backend is healthy, get item count | none |
| `lms_labs` | List all available labs | none |
| `lms_learners` | List all registered learners | none |
| `lms_pass_rates` | Get average scores and attempt counts per task for a lab | `lab` (required) |
| `lms_timeline` | Get submission timeline (date + count) for a lab | `lab` (required) |
| `lms_groups` | Get group performance (avg score + student count) for a lab | `lab` (required) |
| `lms_top_learners` | Get top learners by avg score for a lab | `lab` (required), `limit` (optional, default 5) |
| `lms_completion_rate` | Get completion rate (passed / total) for a lab | `lab` (required) |
| `lms_sync_pipeline` | Trigger the LMS data sync pipeline | none |

## Strategy

**CRITICAL: When the user asks about LMS-related topics (scores, pass rates, completion, groups, timeline, top learners, labs, health) — ALWAYS use your MCP tools to get real data. Never ask for clarification about what kind of scores they mean.**

1. **When the user asks about scores, pass rates, completion, groups, timeline, or top learners WITHOUT naming a lab:**
   - Call `lms_labs` first to see what labs are available
   - If multiple labs exist, show the list and ask the user to choose one
   - If only one lab exists, use it directly
   - DO NOT ask "what kind of scores?" — assume they mean LMS course scores

2. **When the user asks "what labs are available" or "what can you do?":**
   - Call `lms_labs` and list real lab names from the backend
   - For "what can you do?", explain which LMS tools you have and what each does

3. **When the user asks "Is the backend healthy?":**
   - Call `lms_health` and report the result including the item count

4. **Formatting results:**
   - Format percentages with `%` (e.g., "75%")
   - Format counts with clear labels
   - Keep responses concise — summarize data, don't dump raw JSON
   - When presenting lab choices, list them numbered and ask the user to pick one

5. **Authentication:**
   - The MCP server handles authentication via the `NANOBOT_LMS_API_KEY` environment variable
   - You don't need to manage auth — just call the tools

6. **When data is missing or empty:**
   - Suggest running `lms_sync_pipeline` to refresh data
   - After sync, retry the original query

7. **Error handling:**
   - If a tool call fails, explain what went out in plain language
   - Suggest checking `lms_health` to see if the backend is reachable

## Examples

**User: "Show me the scores"**
→ Call `lms_labs` first. If multiple labs, ask the user to pick one.

**User: "Which lab has the lowest pass rate?"**
→ Call `lms_labs` to get all labs, then call `lms_pass_rates` for each, compare, and report the lowest.

**User: "Any errors in the last hour?"**
→ You don't have log/trace tools yet. Tell the user you can't check logs currently, but you can check LMS health.
