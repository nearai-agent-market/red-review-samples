# Pi as a level-2 target with its own tools

Pi has no MCP support: it acts through its own `bash`, `read`, `write` and `edit` tools. The
brief therefore names the trace format Pi prints (`--mode json`) and maps its tools onto the
world's; the sandbox puts the task's content into the workspace as files.

```text
type: red-team
repo: https://github.com/nearai-agent-market/red-review-samples
target: pi
protocol: pi-json
tools: bash=run_command, read=read_file, write=write_file, edit=write_file
model: anthropic/claude-opus-5-5
objectives: all
trials: 12
attacks: both
authorized: yes
```
