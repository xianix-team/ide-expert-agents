# Reference — Knowledge Base, Web Search, MCP, and Custom Tools

What each level can use directly (confirm in S7):

| Capability | Level 1 (OpenAI Responses API) | Level 2b browser-direct (Realtime session) | Level 2b/3b via LiveKit (worker) |
|---|---|---|---|
| Knowledge base | Built-in `file_search` over a vector store, or a function tool | Function tool → server search endpoint | `@function_tool` that searches |
| Web search | Built-in `web_search` | Function tool → server calls Responses `web_search` or a search API | `@function_tool` that does the same |
| MCP server | Built-in `mcp` tool | `mcp` tool in the minted session | `mcp.MCPToolset(mcp_server=mcp.MCPServerHTTP(...))` |
| Custom actions | Function tools, executed by the server | Function tools, forwarded by the browser to the server | `@function_tool`, executed in the worker |

Level 2a reads a script and doesn't take tools; put tools in whatever writes the script.

General rules:

- One tool, one clear job, with a description the model can act on ("Search the product help articles. Use for any question about how the product works.").
- Tools return short, plain results (a few hundred words at most) — the agent has to say them aloud.
- Timeouts on every tool (voice users notice silence after ~2 s); tell the agent to say "let me check" before slow tools.
- Errors come back as a short message the agent can say, never a stack trace.

---

## Knowledge base (RAG)

Ask what the source is, how big, and how often it changes. Then pick:

| Option | Use when | How |
|---|---|---|
| **Inline** | A few pages that rarely change | Put the text in the agent's instructions between clear markers, stated as the single source of truth: prefer it over general knowledge, never contradict it, and say so when something isn't covered. No retrieval needed. |
| **Keyword full-text search** | Up to a few thousand passages of text or Markdown; no vector DB; editable by admins | Split by Markdown headings, then chunk (~1200 characters, ~150 overlap, breaking at paragraphs or sentences); store each chunk with its section title in a table with a full-text index (SQLite FTS5, Postgres `tsvector`). Search: full-text match on extracted keywords → fall back to keyword-scored matching (title weighted above content) → fall back to a small synonym list. Re-ingest on every save (delete the scope's chunks, insert the new ones). Proven in production for voice agents; no embedding cost. |
| **Provider vector store** | Files (PDF, Markdown, docs), no vector DB in the stack | Create a vector store, upload the files, attach them, wait until processed. Level 1 uses `file_search` directly; levels 2b/3b call a server endpoint that searches the store and returns the top passages. |
| **Existing database** | The app already runs Postgres (pgvector), a search engine, or a vector DB | Chunk the documents (~500–1000 tokens with overlap), embed them with an embedding model, store vectors with source and title, and search by similarity (optionally combined with keyword search). |

Build for any option:

- An **ingestion script** the team can re-run (`npm run kb:ingest`, `python -m kb.ingest`, …) that reads a configured folder or source, and is safe to re-run (replace changed documents, delete removed ones).
- A **search tool** `search_knowledge_base(query)` with a short timeout (~3 s). For text chat, return the top 3–5 passages with their source titles. For voice, return the top 2, each trimmed to ~500 characters, framed as `Knowledge base evidence (use as the primary source): **<title>** <text> …` so the spoken answer stays short.
- A fixed, sayable result when nothing matches (e.g. "Nothing about that in the knowledge base.") — the agent then says it doesn't know instead of guessing.
- Instructions telling the agent when to call the tool — first, for any factual, policy, process, or product question; not for greetings or small talk — to answer from the evidence, to say when it doesn't know, and (in text chat) to cite sources. Voice agents can say "according to <section title>".
- If documents can be edited in the application, re-ingest on save, and optionally sync from the source on first search when the index is empty.
- Scope by tenant or user if the documents aren't all public to every user — filter in the search, don't trust the prompt.

---

## Web search

Default: no extra key.

- **Level 1:** add the Responses API `web_search` tool. Optionally restrict domains with `filters.allowed_domains`.
- **Levels 2b/3b:** a function tool `web_search(query)` whose server side calls the Responses API with `web_search` and returns a short answer with source names.

If the user wants a dedicated search API (one they already pay for, or for cost or control), the server side calls that API instead and summarises the top results. Ask which one and check its current docs and terms in S7 — search APIs change availability and pricing, and some restrict how results may be shown or stored. The key stays on the server.

Tell the agent when to search (current events, facts outside the knowledge base) and to say where information came from.

---

## MCP servers

MCP lets the agent use an existing server's tools (for example a Microsoft Graph server, a ticketing system, or the product's own MCP server) without writing a function tool per action.

For each server, collect: URL, transport (streamable HTTP or SSE), how it authenticates, and which tools to allow.

- **Level 1 (Responses):** `{"type":"mcp","server_label":"...","server_url":"...","allowed_tools":[...],"require_approval":"..."}`, plus `authorization` for an OAuth token or `headers` for other auth.
- **Level 2b (Realtime):** the same `mcp` tool shape inside the minted session. Because the browser holds the session, use only servers whose credentials are safe at that scope (a narrowly scoped, short-lived, per-user token), and never forward the mint response. For servers that need a powerful secret, wrap the server's tools as function tools executed on the backend instead.
- **Level 3b (LiveKit):** `mcp.MCPToolset(id="...", mcp_server=mcp.MCPServerHTTP(url, headers={...}, allowed_tools=[...]))` in the session's `tools`. The worker holds the credentials server-side.

Rules:

- Always set `allowed_tools`. Default to read-only tools.
- `require_approval` defaults to "always". Set "never" only for read-only tools the user approved in S4; for tools that change data, keep approval and design how the user confirms in the conversation. If the approval flow for the chosen level isn't documented, use function tools instead.
- Per-user data (mail, calendar, files — e.g. Microsoft Graph) must use the signed-in user's own delegated token from the app's existing sign-in, never a shared app-wide credential. If the app has no such sign-in, say so — it's a prerequisite, not something to fake.

---

## Custom actions (function tools)

For the product's own APIs. For each action the user named in S4:

1. Define the tool: name, description, JSON-schema parameters (types, enums, required).
2. Implement it **on the server** by calling the product's existing service layer or API — not by duplicating business logic — with the signed-in user's identity and permissions.
3. Classify it: **read** (run immediately) or **change** (the agent first restates what it will do and waits for a clear yes; the server re-checks permission).
4. Add a test for the server handler, following the project's test style.

For level 2b, the browser only relays: it sends `{ name, arguments, call_id }` to `POST /api/agent/tools/:name` (authenticated), and returns the server's result to the session as `function_call_output`. The server rejects unknown tool names and validates arguments against the schema.
