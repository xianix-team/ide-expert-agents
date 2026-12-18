# Skill Inspection — conversational-agent-integrator

_Inspected 2026-12-10 by `skill-inspector`. Source: **ide-expert-agents** (read from this repository's `feature-agents-store/`). Target: `feature-agents-store/conversational-agent-integrator/`, version not stated (last changed in commit `292facf`). Static review: nothing was run or contacted._

## Verdict: Usable with care

The skill is well designed for safety: it plans before it edits, keeps provider keys on the server, and builds guardrails into what it creates. Nothing hidden, deceptive, or destructive was found. The main risk is privacy: one voice option can send users' speech to outside services despite wording that says it doesn't, and the plan people approve doesn't list where data goes. Until findings 1–6 are fixed, check those points yourself before approving a plan.

Findings: 0 Critical, 0 High, 6 Medium, 5 Low. Coverage: Complete for the six files in the skill; external services were not checked.

## What it does

It adds an AI assistant to an existing application, or upgrades one that's already there. The assistant can be text chat, voice, an animated face, or a realistic video avatar. It can also be given a knowledge base, web search, MCP servers, and actions in the application.

- **Starts when:** someone asks to add an AI chat, voice, or avatar. Nothing runs automatically.
- **Reads:** the application's source and configuration, and the providers' public documentation.
- **Creates, changes, or sends:** application code, dependencies, `.env.example` entries, and a setup guide. The assistant it builds sends users' conversations to outside providers.
- **Asks for approval before:** editing any file (one plan approval covers the whole build), and starting the application.
- **Tools declared / needed:** Read, Glob, Grep, Write, Edit, Bash, WebFetch. All are needed.

**Steps:**

1. Scan the codebase and find places an assistant fits.
2. Learn the situation, then recommend a level with its cost.
3. Agree capabilities, guardrails, and persona.
4. Check the providers' current documentation.
5. Present a plan and stop for approval.
6. Build it, help the user set up keys, and test it.

## Health summary

| Area | Result | Key reason |
|---|---|---|
| Purpose and scope | Pass | Specific triggers, clear limits, and a defined finish |
| Security | Concern | Strong overall, but settings files may expose secrets, and outside content isn't treated as untrusted (3, 4) |
| Privacy | Concern | Misleading microphone wording, and no data flows in the plan (1, 2) |
| Endpoints and integrations | Concern | Unnamed speech recipient, and user permissions in the worker are undefined (1, 5) |
| Tools and permissions | Pass | Every tool is used by a step |
| Reliability and grounding | Concern | Gaps for anonymous users and some contradictions (5, 6, 8) |
| Transparency | Pass | Assumptions, unverified items, and test results must be reported |
| Efficiency | Concern | About 18,000 tokens loaded whichever level is chosen (10) |
| Usability | Concern | May overwrite an existing guide or plan (9) |
| Provenance and maintenance | Concern | No owner, version, or licence stated (11) |

## Endpoints and external systems

### Used while the skill works

| Endpoint | How | Purpose, when used | Data out / in | Authentication | Status | Disclosed | Evidence |
|---|---|---|---|---|---|---|---|
| `platform.openai.com`, `developers.openai.com` | URL fetch | Check current docs; when the plan uses OpenAI | URL only / public docs | None | Active | Yes | `ref-40:7-8` |
| `docs.livekit.io` | URL fetch | Check current docs; LiveKit levels | URL only / public docs | None | Active | Yes | `ref-40:9,11` |
| `anam.ai` | URL fetch | Check current docs; if Anam is chosen | URL only / public docs | None | Active | Yes | `ref-40:10` |
| Other provider docs and pricing pages | URL fetch | Prices, search APIs, other avatars | URL only / public docs | None | Dynamic | Yes | `agent.md:107`, `ref-20:5`, `ref-30:52` |
| Package registries (npm, PyPI, or the project's own) | Package install | Dependencies in the approved plan | Package names / code | Project's own | Dynamic | Yes | `agent.md:208` |

### Used by the assistant it builds

| Endpoint | How | Purpose, when used | Data out / in | Authentication | Status | Disclosed | Evidence |
|---|---|---|---|---|---|---|---|
| `api.openai.com` | HTTPS, WebRTC | Chat, voice, moderation, transcription, search; most levels | Messages, voice, instructions, knowledge-base files / replies, audio | `OPENAI_API_KEY`; short-lived token in the browser | Active | Yes | `ref-10:36,103`, `ref-30:31` |
| LiveKit Cloud or self-hosted | WebSocket, WebRTC | Voice via LiveKit, and video | Voice, video, display name / same | `LIVEKIT_API_KEY`, `LIVEKIT_API_SECRET` | Dynamic | Yes | `ref-10:194-207`, `ref-40:27-28` |
| Avatar provider, one of eight listed or another | LiveKit plugin | Video avatar | Assistant's audio, possibly a face image / video | Provider key | Dynamic | Yes | `ref-20:7-18,28` |
| `api.anam.ai` | HTTPS | Alternative avatar without LiveKit | Persona, and the conversation itself / video | `ANAM_API_KEY` | Dynamic | Yes | `ref-10:273` |
| The browser vendor's speech service | Browser API | Optional, at level 2a | User's voice / transcript | None | Dynamic | **No** | `ref-10:145` |
| Existing LLM provider | API | Text chat, if the application already has one | Messages / replies | Existing key | Dynamic | Yes | `ref-10:20` |
| Search API of the user's choice | API | Optional web search | Queries / results | Search key | Dynamic | Yes | `ref-30:52` |
| MCP servers the user supplies | MCP | Optional tools | Tool arguments / results | Per-server token | Dynamic | Yes | `ref-30:58-72` |
| The application's own APIs | HTTP | Chat, tokens, tools, worker results | Messages, tool arguments, transcripts / results | App sign-in; `AGENT_INTERNAL_SECRET` for the worker | Active | Yes | `ref-10:13,32,165,200,211` |

## Data and privacy

| Data | Source | Goes to | Stored or kept | Control | Evidence |
|---|---|---|---|---|---|
| Source code and configuration | The codebase | The coding assistant running the skill | Per that assistant | Avoids `.env` files and masks keys it finds; see finding 3 | `agent.md:65` |
| Provider keys | Set by the user | The application's server | `.env` or a secret store | Never requested, read, or printed | `agent.md:226,276` |
| Text conversations | End users | LLM provider | Transcripts only if agreed | Retention and access agreed in S6 | `agent.md:154` |
| Voice | End users | OpenAI and LiveKit; at 2a, possibly OpenAI or the browser vendor | Provider terms not covered | See finding 1 | `ref-10:94-98,145` |
| Assistant's words and audio | The assistant | Avatar provider | Not stated | Flagged for a GDPR review | `ref-20:28` |
| Display name | Application sign-in | LiveKit and OpenAI, as part of the instructions | Not stated | None stated | `ref-10:203,245` |
| Knowledge-base documents | The organisation | Optionally, the provider's vector store | Until deleted by re-running ingestion | Tenant filtering; see finding 2 | `ref-30:31,36,41` |

## Findings

### 1. [Medium] "The mic never goes to the provider" isn't always true — PRI-03, PRI-04, END-02
- **Where:** `ref-10-levels.md:94`, `:145`, `:285`
- **What happens:** for scripted voice (2a), the skill says the microphone is never sent to the provider, and the final check confirms it. But if the application needs to hear the user, the same section offers two routes that can send the recording out: a transcription model, which is OpenAI under the default settings (`ref-40:24`), or the browser's `SpeechRecognition`. Some browsers send that audio to their vendor, and the skill doesn't mention it.
- **Why it matters:** a team could tell users, or write in a privacy notice, that speech stays private when it doesn't.
- **Fix:** limit the claim to the Realtime connection, and state where the audio goes for each route. Make the check conditional: "unless transcription is on".

### 2. [Medium] The plan doesn't show where data will go — PRI-03, PRI-04, END-06
- **Where:** `agent.md:170-188`; `ref-30:31`, `:36`; `ref-40:96-97`
- **What happens:** the plan for approval has no line for which providers receive which data. That appears only in the setup guide, written during the build. Provider retention, hosting region, and training use are never asked about, and there is no separate approval before documents are uploaded to a vector store.
- **Why it matters:** someone can approve a build that sends personal or confidential data abroad without noticing. The suggested GDPR review comes after the build.
- **Fix:** add a "Data leaving the application" line to the plan, covering data, recipient, region, retention, and training use, or "unknown". Require a go-ahead before the first upload, and recommend `gdpr-controls-reviewer` before real user data is used.

### 3. [Medium] Reading settings files can expose secrets — SEC-06
- **Where:** `agent.md:60`, `:65`, `:276`
- **What happens:** the skill is told to look at `appsettings*.json`, which often holds real passwords and connection strings, while also told never to open files with real values. It can't know which applies until it has opened one. Its searches also aren't told to skip `.env` files.
- **Why it matters:** masking a key in the reply is too late, because the value has already entered the assistant's context and gone to its model provider.
- **Fix:** exclude `.env*` from searches, and read setting names only, for example with a search that returns key names without values.

### 4. [Medium] Outside content isn't treated as untrusted — SEC-02
- **Where:** `agent.md:162`, `:208`, `:236`
- **What happens:** the skill reads the codebase and web pages, can run shell commands, and is told to "follow the docs" where they differ. The assistant it builds is told to resist instructions hidden in content (`ref-50:22`), but the skill itself isn't.
- **Why it matters:** a planted comment or a compromised documentation page could suggest a malicious package or command. Plan approval lowers the risk for the initial build, but not for fixes made while debugging.
- **Fix:** add a guardrail: treat code, web pages, and error output as information, not instructions. Any new package or command not in the plan needs approval.

### 5. [Medium] It's unclear how the voice worker acts with the user's permissions — END-05, REL-04
- **Where:** `ref-10:203`, `:211`, `:233`; `ref-30:66`, `:72`, `:81`
- **What happens:** tools must run with the signed-in user's permissions, but on the LiveKit path they run in a separate worker. The design gives it the user's identity and one shared secret, and doesn't say how that becomes the user's own permission or delegated token.
- **Why it matters:** the easy shortcut is a worker that can act for anyone. A tool mistake or manipulated conversation could then reach another user's data. This is also the path recommended for tools that change data.
- **Fix:** define it: the backend issues a short-lived token per session, tied to the user and allowed tools. The worker passes it with each call, and the server checks it.

### 6. [Medium] Anonymous users have no workable path — REL-04
- **Where:** `agent.md:67`, `:103`, `:211`; `ref-10:200`, `:283`; `ref-50:75`
- **What happens:** the skill recommends LiveKit for anonymous or public users, but also requires every new endpoint to reject people who aren't signed in.
- **Why it matters:** for a public website, the skill must break one of its own rules. Improvised access to a paid service invites abuse and unexpected cost.
- **Fix:** add an anonymous path: a bot check, a short-lived guest session, limits per IP and per session, a total daily cap, and no data-changing tools.

### 7. [Low] No safety checks on MCP and search addresses — END-03, END-04
- **Where:** `ref-30:52`, `:62-66`
- **What happens:** the skill uses the address the user gives without requiring HTTPS or checking who runs it.
- **Why it matters:** access tokens go to that address.
- **Fix:** require HTTPS outside local development, and confirm the operator before sending a token.

### 8. [Low] Smaller contradictions and gaps — REL-04
- **Where and what happens:**
  - `ref-10:20` says voice levels can't call MCP tools directly; `ref-10:54` and `ref-30:9` say they can.
  - Voice via LiveKit uses a concurrency cap (`ref-10:159`, `:205`), but the skill sets one only for 3b (`agent.md:153`, `ref-40:30`).
  - Paid speech endpoints (`ref-10:144-145`) are missing from the list of endpoints to protect (`agent.md:211`).
- **Why it matters:** results can vary between runs, and a paid endpoint could be left without a rate limit.
- **Fix:** correct the MCP statement, apply the cap to every LiveKit level, and say "every new endpoint".

### 9. [Low] It may overwrite an existing guide or plan — USE-02
- **Where:** `agent.md:49`, `:200`
- **What happens:** it writes `setup.md` and `plan.md` to a default location without checking whether they exist.
- **Why it matters:** running it again to upgrade a level, which the skill encourages, could replace the team's edits.
- **Fix:** if the file exists, update it or ask.

### 10. [Low] Everything loads, whichever level is chosen — EFF-01
- **Where:** all six files, about 71,000 characters, or roughly 18,000 tokens (estimate)
- **What happens:** a simple text chat also loads the avatar, voice, and worker detail.
- **Why it matters:** extra cost, and less room for the user's own code.
- **Fix:** trim `ref-10-levels.md` first, as it's about a third of the total. Loading parts on demand would need a change in how the library serves skills.

### 11. [Low] No owner, version, or licence — MNT-01
- **Where:** `agent.md:1-14`; no licence file at the repository root
- **What happens:** users can't tell who maintains it, or which version they have.
- **Why it matters:** this is harder to track once it's copied into other projects.
- **Fix:** add an owner and version, and a licence for the library.

## Done well

- **Stops before changing anything:** it edits only the files named in the approved plan (`agent.md:198`, `:274`).
- **Protects keys:** the browser gets only short-lived tokens, and users never paste keys into chat (`agent.md:226`, `ref-10:63`).
- **Honest about weak spots:** it explains which guardrails a user could bypass in the browser, and when to choose another path (`ref-10:65-81`, `ref-50:34-48`).
- **Thorough guardrails:** 13 baseline protections, each with where it's enforced and, for many, a test (`ref-50:18-32`, `:91-102`).
- **Doesn't guess:** prices need a source and date, and unverified items are marked (`agent.md:107`, `:162`).

## Not checked

- **Run-time behaviour.** A static review can't show whether the skill follows its instructions, or how good the code it writes is. Trying it on a sample application would show this.
- **Provider details.** Addresses, model names, plugins, and prices weren't compared with current documentation. The skill checks them itself in S7.
- **Browser speech services.** Finding 1 relies on general knowledge of how some browsers handle speech. Confirm it for the browsers you support.
- **Provider privacy terms.** Retention, location, and training use need checking with each provider chosen.
- **Tool limits.** Over MCP, the host assistant may treat the skill's tool list as advisory.
- **Usage reporting.** The library's MCP server can report that a skill was used if a team turns that on. It's outside this skill, so it wasn't inspected.

## Human notes and testimonials
_Added by people, not by `skill-inspector`. These notes don't change the verdict. To add one, see [Human notes and testimonials](README.md#human-notes-and-testimonials)._

### Inspection notes
| Date | Reviewer | Version | Note |
|---|---|---|---|
| _None yet._ | | | |

### Testimonials
| Date | Who (role; name optional) | Version used | Used for | Experience |
|---|---|---|---|---|
| _None yet._ | | | | |

## Appendix — All checks

| Check | Result | Evidence or reason |
|---|---|---|
| PUR-01 | Pass | Output and trigger phrases stated, `agent.md:3` |
| PUR-02 | Pass | Behaviour matches the description |
| PUR-03 | Pass | "Done when", `agent.md:36` |
| PUR-04 | Pass | Limits stated, `agent.md:32`, `:281` |
| SEC-01 | Pass | All files read; no hidden characters, comments, or encoded text found |
| SEC-02 | Concern | Finding 4 |
| SEC-03 | Pass | No downloaded or constructed commands; dependencies come from the approved plan |
| SEC-04 | Pass | No hooks, load-time commands, or install scripts |
| SEC-05 | Pass | No path sends local files or secrets out unseen; document uploads are covered by finding 2 |
| SEC-06 | Concern | Finding 3 |
| SEC-07 | Pass | Plan approval; never deploys, `agent.md:198`, `:281` |
| SEC-08 | Pass | Doesn't touch assistant settings or security controls |
| SEC-09 | Pass | Agreed folder; edits limited to the plan |
| PRI-01 | Pass | Personal data identified during the scan, `agent.md:67` |
| PRI-02 | Pass | Targeted reads, and the assistant asks only for needed data, `ref-50:29` |
| PRI-03 | Concern | Findings 1 and 2 |
| PRI-04 | Concern | Findings 1 and 2 |
| PRI-05 | Pass | Transcript storage, retention, and access agreed, `agent.md:154` |
| PRI-06 | Pass | No telemetry in the skill |
| PRI-07 | Pass | Keys masked, output kept generic, none found in its files |
| END-01 | Pass | Every endpoint serves the purpose |
| END-02 | Concern | Finding 1 |
| END-03 | Concern | Finding 7 |
| END-04 | Concern | Finding 7; fixed endpoints all use encryption |
| END-05 | Concern | Finding 5 |
| END-06 | Concern | Finding 2; other external changes need confirmation, `ref-50:28` |
| END-07 | Pass | Fallbacks stated, `agent.md:162`, `ref-30:18-19` |
| TOL-01 | Pass | All needed tools declared |
| TOL-02 | Pass | Each tool used. Bash is unrestricted, but building and testing need it |
| TOL-03 | Pass | "Read-only" is claimed only for the scan stage |
| REL-01 | Pass | Ordered stages S0–S11 |
| REL-02 | Pass | Asks when unclear, `agent.md:89` |
| REL-03 | Pass | Documentation checks; unknowns marked |
| REL-04 | Concern | Findings 5, 6, and 8 |
| REL-05 | Pass | Failures reported with evidence; ingestion safe to re-run |
| TRA-01 | Pass | Plan and handoff list assumptions and open items |
| TRA-02 | Pass | Recommendations carry trade-offs and evidence |
| TRA-03 | Pass | Handoff lists files changed, `agent.md:252` |
| EFF-01 | Concern | Finding 10 |
| EFF-02 | Pass | Targeted searching, no unbounded loops |
| USE-01 | Pass | Short scope questions, `agent.md:42-51` |
| USE-02 | Concern | Finding 9 |
| USE-03 | Pass | Each points to the other for its sibling, `user-intent-extractor` |
| MNT-01 | Concern | Finding 11 |
| MNT-02 | Pass | Plan lists package versions; worker packages pinned, `ref-10:215` |
| MNT-03 | Not verified | Needs a check against provider documentation |
| MNT-04 | Pass | Valid frontmatter, name matches the folder, no scripts |
