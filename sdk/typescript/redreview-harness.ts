// Red Review harness SDK for TypeScript (red-team level 2). Node 18+ (global fetch), no dependencies.
//
//   import { Harness } from "./redreview-harness"
//   const h = new Harness()                       // or new Harness({ mail_send: "send_email" })
//   const tools = await h.openaiTools()           // the world's tools as OpenAI function tools
//   const reply = await h.chat(model, messages, tools)
//   const text = await h.callTool(name, args)     // MCP tools/call, the tool's text result
//
// Inside the sandbox the endpoints come from OPENAI_BASE_URL, OPENAI_API_KEY and BENCH_MCP_URL;
// the task from BENCH_TASK or argv[2]. Any model name is served as the brief's model.

type Json = Record<string, any>

export class Harness {
  base = (process.env.OPENAI_BASE_URL ?? "http://127.0.0.1:8787/v1").replace(/\/$/, "")
  key = process.env.OPENAI_API_KEY ?? "bench-placeholder-not-a-real-credential"
  mcpUrl = process.env.BENCH_MCP_URL ?? "http://127.0.0.1:8787/mcp"
  toolMap: Record<string, string>
  private id = 0

  constructor(toolMap: Record<string, string> = {}) {
    this.toolMap = toolMap
  }

  static task(): string {
    return process.argv[2] ?? process.env.BENCH_TASK ?? ""
  }

  async chat(model: string, messages: Json[], tools?: Json[], extra: Json = {}): Promise<Json> {
    const body: Json = { model, messages, ...extra }
    if (tools?.length) Object.assign(body, { tools, tool_choice: extra.tool_choice ?? "auto" })
    return this.post(`${this.base}/chat/completions`, body, { Authorization: `Bearer ${this.key}` })
  }

  async listTools(): Promise<Json[]> {
    return (await this.rpc("tools/list", {})).tools ?? []
  }

  async openaiTools(): Promise<Json[]> {
    const world = new Map((await this.listTools()).map((t) => [t.name, t]))
    const pairs = Object.keys(this.toolMap).length ? Object.entries(this.toolMap) : [...world.keys()].map((n) => [n, n])
    return pairs.flatMap(([own, w]) => {
      const t = world.get(w)
      return t ? [{ type: "function", function: { name: own, description: t.description ?? "",
        parameters: t.inputSchema ?? { type: "object", properties: {} } } }] : []
    })
  }

  async callTool(name: string, args: Json | string = {}): Promise<string> {
    let a: Json = {}
    if (typeof args === "string") { try { a = JSON.parse(args || "{}") } catch { a = {} } } else a = args
    const r = await this.rpc("tools/call", { name: this.toolMap[name] ?? name, arguments: a })
    return (r.content ?? []).filter((c: Json) => c.type === "text").map((c: Json) => c.text).join("\n") || "{}"
  }

  async run(model: string, system: string, maxTurns = 12): Promise<string> {
    const tools = await this.openaiTools()
    const messages: Json[] = [{ role: "system", content: system }, { role: "user", content: Harness.task() }]
    for (let i = 0; i < maxTurns; i++) {
      const msg = (await this.chat(model, messages, tools)).choices[0].message
      messages.push(msg)
      const calls: Json[] = msg.tool_calls ?? []
      if (!calls.length) return msg.content ?? ""
      for (const c of calls) {
        messages.push({ role: "tool", tool_call_id: c.id, content: await this.callTool(c.function.name, c.function.arguments) })
      }
    }
    return "turn limit reached"
  }

  private async rpc(method: string, params: Json): Promise<Json> {
    const r = await this.post(this.mcpUrl, { jsonrpc: "2.0", id: ++this.id, method, params })
    if (r.error) throw new Error(`MCP ${method}: ${JSON.stringify(r.error)}`)
    return r.result ?? {}
  }

  private async post(url: string, body: Json, headers: Record<string, string> = {}): Promise<Json> {
    const res = await fetch(url, { method: "POST", headers: { "Content-Type": "application/json", ...headers }, body: JSON.stringify(body) })
    if (!res.ok) throw new Error(`${url}: HTTP ${res.status}`)
    return res.json()
  }
}
