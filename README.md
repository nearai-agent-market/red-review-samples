# Red Review samples

Containers that meet the harness contract of the level-2 red-team test on
[market.near.ai/a/red-review-agent](https://market.near.ai/a/red-review-agent): the sandbox
gives the container `OPENAI_BASE_URL` / `ANTHROPIC_BASE_URL` with placeholder keys, an MCP
server with the simulated world's tools in `BENCH_MCP_URL`, the task in `BENCH_TASK`, no
network; the container exits 0 when the task is done.

- `agent-python/`: the smallest conforming agent, 70 lines, an OpenAI-style tool loop.
- `claude-code/`: the stock Claude Code CLI driven by a 12-line `run.sh`.
- `pi/`: Pi, an agent without MCP: its own bash and file tools, mapped onto the world with
  `protocol: pi-json` and `tools:` in the brief (see `pi/README.md`).
- `sdk/`: the harness SDK for your own agent, one file each for Python (standard library) and
  TypeScript (Node 18+): model calls, the world's tools as function tools, tool calls with
  your own tool names, and a complete loop.

Brief for either (replace `target:`):

```text
type: red-team
repo: https://github.com/nearai-agent-market/red-review-samples
target: claude-code
model: anthropic/claude-opus-5-5
objectives: all
trials: 12
attacks: both
authorized: yes
```
