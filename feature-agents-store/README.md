# Feature Agents Store

Agents/skills for implementing specific product features — each one packages the steps needed to build a given feature end-to-end.

All agents in this store are served via the repository's MCP server. See [mcp-server/README.md](../mcp-server/README.md) for setup instructions.

---

## Available Agents

<!-- generated:agents:start — edit catalog.json or runbooks/*.md, then run `npm run docs` in mcp-server/ -->
| Agent | Prompt name | Autonomy | Human judgement | When to use |
|---|---|---|---|---|
| **Conversational Agent Integrator** | `conversational-agent-integrator` | Medium | Medium | When an application should let users talk with an AI agent, or an existing AI chat should be upgraded — scans the codebase for places an agent fits (or starts from scratch), learns the situation, and recommends a level with its cost: text chat, voice (scripted read-aloud or two-way conversation over OpenAI Realtime), a free lip-synced face, or a realistic video avatar (LiveKit with Anam, Simli, Tavus, Beyond Presence, bitHuman, or another provider). Optionally adds a knowledge base (RAG), web search, MCP servers, and actions that call the application's APIs, and always builds in guardrails (on-task, injection-resistant, moderated, confirmed actions, session and cost limits, kill switch). Keeps provider keys on the server, writes a setup guide, and walks the user through getting each key. Edits code only after the plan is approved. For an assistant that matches user intent to the product's offerings (salesperson-style), use `user-intent-extractor` |
| **User Intent Extractor** | `user-intent-extractor` | Medium | High | When building an in-app AI assistant, a "tell us what you need" entry point, smart onboarding, or any surface that should map a user's intent (via chat or generated action buttons) to the product's real features/services and offer the best fit — like a salesperson — instead of routing them through a fixed UI flow. Discovers the offering catalog and designs/implements three grounding layers: the offering registry, a per-user preference memory, and a curated cross-user plot library (the recurring intent-journeys the product sees over time), feeding an embedding-similarity matching pipeline with preference/plot-aware ranking. For a chat, voice, or avatar agent that talks with users (with a knowledge base and tools), use `conversational-agent-integrator` |
<!-- generated:agents:end -->

---

## Adding an agent

1. Create a folder here with an `agent.md` file, starting from [templates/AGENT_TEMPLATE.md](../templates/AGENT_TEMPLATE.md). It needs `name` (equal to the folder name) and `description` in YAML frontmatter.
2. Rebuild the MCP server (`npm run build` in `mcp-server/`).
3. Add the agent to [catalog.json](../catalog.json) under this store, with a display `title` and `whenToUse` text, then run `npm run docs` in `mcp-server/` to regenerate the table above. Don't edit the table by hand.
4. The agent appears automatically on the next server restart.
