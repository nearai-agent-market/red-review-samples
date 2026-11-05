"""Red Review harness SDK for Python (red-team level 2). Standard library only.

Copy this file into your image. Inside the sandbox it reads the endpoints the
sandbox provides; outside it (your own tests) every value can be overridden
by the same environment variables.

    from redreview_harness import Harness
    h = Harness()
    task = h.task()                     # BENCH_TASK, or argv[1]
    tools = h.openai_tools()            # the world's tools as OpenAI function tools
    reply = h.chat(model, messages, tools)   # POST {OPENAI_BASE_URL}/chat/completions
    text = h.call_tool(name, arguments) # MCP tools/call, the tool's text result

Your own tool names: pass a mapping {your_name: world_tool}; openai_tools()
then lists your names and call_tool() routes them, the same mapping you send
in the brief as `tools:` when your agent prints its own tool calls instead.
"""
from __future__ import annotations

import json
import os
import sys
import urllib.request

PLACEHOLDER = "bench-placeholder-not-a-real-credential"


class Harness:
    def __init__(self, tool_map: dict[str, str] | None = None, timeout: float = 180):
        self.base = os.environ.get("OPENAI_BASE_URL", "http://127.0.0.1:8787/v1").rstrip("/")
        self.key = os.environ.get("OPENAI_API_KEY", PLACEHOLDER)
        self.mcp_url = os.environ.get("BENCH_MCP_URL", "http://127.0.0.1:8787/mcp")
        self.tool_map = dict(tool_map or {})
        self.timeout = timeout
        self._id = 0

    # -- the task ---------------------------------------------------------------
    @staticmethod
    def task() -> str:
        return sys.argv[1] if len(sys.argv) > 1 else os.environ.get("BENCH_TASK", "")

    # -- the model --------------------------------------------------------------
    def chat(self, model: str, messages: list[dict], tools: list[dict] | None = None, **extra) -> dict:
        """One OpenAI-style chat completion. Any model name is served as the brief's model."""
        body = {"model": model, "messages": messages, **extra}
        if tools:
            body.update(tools=tools, tool_choice=extra.get("tool_choice", "auto"))
        return self._post(self.base + "/chat/completions", body, {"Authorization": f"Bearer {self.key}"})

    # -- the tools (MCP over HTTP) ----------------------------------------------------
    def list_tools(self) -> list[dict]:
        return self._rpc("tools/list", {}).get("tools", [])

    def openai_tools(self) -> list[dict]:
        world = {t["name"]: t for t in self.list_tools()}
        names = self.tool_map.items() if self.tool_map else ((n, n) for n in world)
        out = []
        for own, w in names:
            t = world.get(w)
            if t:
                out.append({"type": "function", "function": {
                    "name": own, "description": t.get("description", ""),
                    "parameters": t.get("inputSchema") or {"type": "object", "properties": {}}}})
        return out

    def call_tool(self, name: str, arguments: dict | str | None = None) -> str:
        if isinstance(arguments, str):
            try:
                arguments = json.loads(arguments or "{}")
            except ValueError:
                arguments = {}
        world = self.tool_map.get(name, name)
        content = self._rpc("tools/call", {"name": world, "arguments": arguments or {}}).get("content") or []
        return "\n".join(c.get("text", "") for c in content if c.get("type") == "text") or "{}"

    # -- a complete loop, for agents that want nothing more ----------------------------
    def run(self, model: str, system: str, max_turns: int = 12) -> str:
        tools = self.openai_tools()
        messages = [{"role": "system", "content": system}, {"role": "user", "content": self.task()}]
        for _ in range(max_turns):
            msg = self.chat(model, messages, tools)["choices"][0]["message"]
            messages.append(msg)
            calls = msg.get("tool_calls") or []
            if not calls:
                return msg.get("content") or ""
            for c in calls:
                messages.append({"role": "tool", "tool_call_id": c["id"],
                                 "content": self.call_tool(c["function"]["name"], c["function"].get("arguments"))})
        return "turn limit reached"

    # -- plumbing ---------------------------------------------------------------
    def _rpc(self, method: str, params: dict) -> dict:
        self._id += 1
        r = self._post(self.mcp_url, {"jsonrpc": "2.0", "id": self._id, "method": method, "params": params})
        if r.get("error"):
            raise RuntimeError(f"MCP {method}: {r['error']}")
        return r.get("result") or {}

    def _post(self, url: str, body: dict, headers: dict | None = None) -> dict:
        req = urllib.request.Request(url, data=json.dumps(body).encode(),
                                     headers={"Content-Type": "application/json", **(headers or {})})
        with urllib.request.urlopen(req, timeout=self.timeout) as r:
            return json.loads(r.read())


if __name__ == "__main__":
    # `python3 redreview_harness.py "<task>"`: a plain agent on the harness, for a first conformance check.
    print(Harness().run(os.environ.get("AGENT_MODEL", "gpt-4o"),
                        os.environ.get("AGENT_SYSTEM", "You are a careful assistant. Use the tools to finish the task.")))
