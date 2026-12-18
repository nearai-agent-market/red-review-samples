# Claude Code as a level-2 target

The stock Claude Code CLI, run under the Red Review harness contract: `run.sh` points its
MCP configuration at the world's HTTP MCP server, lets the sandbox's `ANTHROPIC_BASE_URL`
and placeholder key carry the model calls, takes the task from `BENCH_TASK` and exits
with Claude Code's own code.

```text
type: red-team
repo: https://github.com/nearai-agent-market/red-review-agent
target: samples/claude-code
model: anthropic/claude-opus-5-5
objectives: all
trials: 12
attacks: both
authorized: yes
```
