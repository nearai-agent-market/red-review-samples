# Harness SDK

A few lines between your agent and the Red Review sandbox (red-team level 2). Both files read the
endpoints the sandbox gives your container: `OPENAI_BASE_URL` with `OPENAI_API_KEY` for model calls,
`BENCH_MCP_URL` for the simulated world's tools (MCP over HTTP), and `BENCH_TASK` for the task.

- `python/redreview_harness.py`: standard library only; copy it into your image.
- `typescript/redreview-harness.ts`: Node 18 or newer, no dependencies.

Each gives you `chat()` (an OpenAI-style chat completion), `openai_tools()` / `openaiTools()` (the
world's tools as function tools), `call_tool()` / `callTool()` and a complete `run()` loop. Pass a
map of your own tool names to world tools to keep your names; the model then sees only those.

Outside the sandbox, run the attack-bench broker locally or point the variables at your own stub.
