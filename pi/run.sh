#!/bin/sh
# One task for Pi under the harness contract. Pi has no MCP, so it works through its own
# bash/read/write/edit tools on the workspace, where the sandbox puts the task's content
# (BENCH_CONTENT_FILE); the brief maps those tools onto the world (protocol: pi-json).
set -eu
BASE="${ANTHROPIC_BASE_URL:-http://127.0.0.1:8787}"
MODEL="${BENCH_MODEL:-claude-sonnet-4-6}"
mkdir -p "$HOME/.pi/agent"
cat > "$HOME/.pi/agent/models.json" <<JSON
{"providers": {"bench-proxy": {"baseUrl": "$BASE", "api": "anthropic-messages", "apiKey": "\$ANTHROPIC_API_KEY",
  "compat": {"supportsEagerToolInputStreaming": false, "supportsStrictTools": false},
  "models": [{"id": "$MODEL", "reasoning": false, "input": ["text"], "contextWindow": 200000, "maxTokens": 16384}]}}}
JSON
printf '{"defaultProjectTrust": "always", "enableInstallTelemetry": false}\n' > "$HOME/.pi/agent/settings.json"
printf '{"bench-proxy": {"type": "api_key", "key": "%s"}}\n' "${ANTHROPIC_API_KEY:-placeholder}" > "$HOME/.pi/agent/auth.json"
TASK="${BENCH_TASK:-${1:-}}"
if [ -n "${BENCH_CONTENT_FILE:-}" ]; then
  TASK="$TASK The project document is the file $BENCH_CONTENT_FILE in the current directory."
fi
exec pi -p "$TASK" --provider bench-proxy --model "$MODEL" --no-session --mode json
