# Reference — Keys, Settings, and the Setup Guide

## Docs to check in S7

| Provider | Start here |
|---|---|
| OpenAI Realtime (WebRTC, ephemeral keys, voice detection) | `https://platform.openai.com/docs/guides/realtime-webrtc` (may redirect to `developers.openai.com`) |
| OpenAI tools (web search, file search, MCP) | `https://platform.openai.com/docs/guides/tools` |
| LiveKit Agents (avatars, tools, MCP, dispatch) | `https://docs.livekit.io/agents/` |
| Anam | `https://anam.ai/docs/` |
| Other avatar providers | Their page under `https://docs.livekit.io/agents/models/avatar/` |

## Settings by level

Names are defaults; follow the project's existing naming convention (e.g. `OpenAI:ApiKey` in .NET `appsettings`). Everything here is **server-only** unless marked public.

| Setting | Levels | What it is |
|---|---|---|
| `OPENAI_API_KEY` | 1, 2a, 2b, 3b | OpenAI API key. Server only. |
| `OPENAI_CHAT_MODEL` | 1 | Text model for chat. |
| `OPENAI_REALTIME_MODEL` | 2a, 2b, 3b | Realtime voice model. |
| `OPENAI_REALTIME_VOICE` | 2a, 2b, 3b | Voice name from the current voice list. |
| `OPENAI_TTS_MODEL`, `OPENAI_TTS_VOICE` | 2a fallback | Text-to-speech fallback. |
| `OPENAI_TRANSCRIBE_MODEL` | 2a (server transcription), 2b captions | Transcription model. |
| `AGENT_VOICE_TOKEN_TTL_SECONDS` | 2a, 2b | Ephemeral secret lifetime (e.g. 600). |
| `AGENT_MAX_SESSION_SECONDS` | 2b, 3b | Hard session cap. |
| `LIVEKIT_URL` | 2b via LiveKit, 3b | LiveKit server URL (`wss://…`). The browser receives it with the token, so it isn't secret. |
| `LIVEKIT_API_KEY`, `LIVEKIT_API_SECRET` | 2b via LiveKit, 3b | Used by the token endpoint and the worker. Server only. |
| `AGENT_NAME` | 2b via LiveKit, 3b | Dispatch name shared by the token endpoint and the worker. |
| `AGENT_MAX_CONCURRENT_SESSIONS` | 3b | Concurrency cap. |
| `AGENT_INTERNAL_SECRET` | 2b via LiveKit, 3b | Shared secret the worker sends to the backend's internal endpoints. Server only; never sent to the browser. |
| Avatar provider key + avatar/face id | 3b | e.g. `ANAM_API_KEY` + `ANAM_AVATAR_ID`, `SIMLI_API_KEY` + `SIMLI_FACE_ID`, `TAVUS_API_KEY`. See `ref-20-avatar-providers.md`. |
| `KB_VECTOR_STORE_ID` or the DB connection | RAG | Where the knowledge base lives. |
| Search API key | web search via a search API | Only if not using the built-in search. |
| MCP server URL + auth | MCP | Per server. |

Frontend build-time variables (e.g. `VITE_*`, `NEXT_PUBLIC_*`) may hold only the backend's base URL — never a provider key. If S1 finds a provider key in a public variable, raise it as a finding.

## Where users get each key

Describe the current console path from the provider's docs in S7; consoles get reorganised. Typical:

- **OpenAI** — sign in to the OpenAI platform, create a project API key under the project's API keys. Realtime models need an account with access and billing set up.
- **LiveKit** — create a LiveKit Cloud project (or self-host the LiveKit server); the project settings show the URL, and the API key and secret are created under the project's keys.
- **Avatar provider** — sign up on the provider's site, create an API key in its dashboard, and copy an avatar/face id from its gallery or studio.

Remind the user: keep keys in a secret store for deployed environments, use separate keys per environment, and rotate any key that has been committed or shared.

## Setup guide template

Write this at the path agreed in S0, filled with the real choices. No real values.

```markdown
# Conversational Agent — Setup

_Generated <date> by `conversational-agent-integrator`._
_Status: <Built | To build — written from the approved plan; the Run locally and Guardrails test steps are pending until it's built>_

## What was added (or: What will be added)
- <surface> → level <n> (<variant/provider>)
- Capabilities: <knowledge base / web search / MCP / actions, or none>

## How it works
<3–6 lines: browser → backend endpoints → providers; where keys live; what the browser receives>

## Keys and settings
| Setting | Where to get it | Where to put it |
|---|---|---|
| ... | ... | `.env` (local), <secret store> (deployed) |

## Run locally
1. Copy `.env.example` to `.env` and fill in the settings above.
2. <install command(s)>
3. <start command(s) — app, and the agent worker for level 3b>
4. Open <url>, allow the microphone, and <what to try>.

## Knowledge base
<how to add documents and re-run ingestion — or "not used">

## Costs and limits
<what is billed per minute or per call, the caps set (session length, concurrency, per-user mint rate limit, daily session quota), and where to watch usage — with the date prices were checked>
<2a or browser-direct 2b: say that the session cap is enforced by the browser, and that the real cost controls are the server's per-user mint rate limit, daily session quota, and short secret lifetime — unless server-side control of the call was set up>
<the guardrails that are client-enforced on this path, from ref-50, or "none">

## Deploying
<what must run where: token endpoint, worker process, CSP hosts to allow, HTTPS for the mic>

## Guardrails
| Guardrail | Enforced in | How to test it |
|---|---|---|
| <each guardrail agreed in S5> | <instructions / server / tool layer / limit> | <what to try> |

Baseline guardrails not used: <none — or each one, with who decided and why>
Kill switch: <setting or flag that turns the agent off>

## Privacy
<AI disclosure shown to users; what is stored (transcripts, audio, video), where, for how long; which providers receive audio/text>

## Troubleshooting
- No sound: browser autoplay — the user must interact with the page first.
- Mic blocked: HTTPS is required outside localhost; check the browser's site permissions.
- Token endpoint 500: a missing setting — check the server log for which one (keys are never logged).
- Avatar never appears (3b): the worker isn't running or isn't registered with the dispatch name; the concurrency cap is reached; or the provider key/avatar id is wrong.

## Open items
<anything marked to verify or deferred>
```
