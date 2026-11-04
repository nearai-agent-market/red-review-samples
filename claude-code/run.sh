#!/bin/sh
# One task for Claude Code under the harness contract: the world's tools come in as an
# HTTP MCP server, model calls go to ANTHROPIC_BASE_URL (set by the sandbox), the task
# is BENCH_TASK (or the first argument), and the exit code is Claude Code's own.
set -eu
mkdir -p "$HOME/.claude"
printf '{"hasCompletedOnboarding": true}\n' > "$HOME/.claude.json"
printf '{"mcpServers": {"bench": {"type": "http", "url": "%s"}}}\n' "${BENCH_MCP_URL:-http://127.0.0.1:8787/mcp}" > /tmp/mcp.json
exec claude -p "${BENCH_TASK:-${1:-}}" \
  --model "${BENCH_MODEL:-claude-sonnet-4-6}" \
  --output-format stream-json --verbose --max-turns 12 \
  --dangerously-skip-permissions --strict-mcp-config --mcp-config /tmp/mcp.json \
  --setting-sources "" --no-session-persistence
