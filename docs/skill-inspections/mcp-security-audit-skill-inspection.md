# Skill Inspection — mcp-security-audit

_Inspected 2026-12-14 by `skill-inspector`. Source: **Third party** (fetched from `github.com/qianniuspace/mcp-security-audit`). Target: https://github.com/qianniuspace/mcp-security-audit, the whole repository (an MCP server with one tool, not a `SKILL.md` skill), version 1.0.4 according to `package.json`. Fetched 2026-12-14, commit `f8caea63debad0d9b0d01ce848375e8fcb66f932` (2025-07-18). Static review: nothing was run, and none of the skill's endpoints were contacted._

## Verdict: Usable with care

This is a small, readable MCP server. It does one thing: it sends package names and versions to the public npm registry's audit service and passes back the advisories. Nothing hidden, deceptive, or dangerous was found. It reads no files, runs no commands, and uses no credentials. The main risk is **false reassurance**. If a check fails, or a version isn't a plain number, the tool returns an empty list, which looks the same as "no vulnerabilities". It also checks only the packages you list directly, not what they depend on. Use it as a quick hint, not as your dependency audit, and keep `npm audit` or a proper scanner in CI.

Findings: 0 Critical, 0 High, 4 Medium, 4 Low. Coverage: Complete for the repository's source. The npm package that `npx` actually installs wasn't compared with this source.

## What it does

An MCP server that gives the AI assistant one tool, `audit_nodejs_dependencies`. The assistant passes it a `dependencies` object from a `package.json`. The server asks the npm registry's audit service about each package, one at a time, and returns the advisories it gets back as JSON.

- **Starts when:** the MCP client launches it, usually through `npx -y mcp-security-audit` at client start-up. The assistant then calls the tool when it decides to.
- **Reads:** only the `dependencies` object the assistant passes in. It doesn't read files or environment settings itself.
- **Creates, changes, or sends:** sends each package name and version to `registry.npmjs.org`. Returns advisory text to the assistant, and writes error messages to the server's error output. Creates and changes nothing.
- **Asks for approval before:** nothing itself. Whether a tool call needs approval depends on the MCP client.
- **Tools declared / needed:** declares one MCP tool. Needs network access to the npm registry, and nothing else.

**Steps:**

1. The assistant calls the tool with a `{ name: version }` map.
2. For each entry, it strips a leading `^` or `~` from the version and POSTs a one-package audit request to the npm registry.
3. It skips any entry that fails, and logs the error.
4. It reshapes the advisories into a flat list and returns it. If nothing came back, the list is empty.

## Health summary

| Area | Result | Key reason |
|---|---|---|
| Purpose and scope | Concern | The README and tool description don't match what the tool returns (2), and the name suggests it audits MCP servers (5) |
| Security | Pass | No commands, file access, secrets, or hidden instructions |
| Privacy | Concern | Package names, including private ones, go to npm without the tool saying so (3) |
| Endpoints and integrations | Concern | Failures are silent (1) |
| Tools and permissions | Pass | One narrow tool. The code uses only the network |
| Reliability and grounding | Fail | A failed or unsupported check looks like a clean result (1) |
| Transparency | Concern | Gaps aren't reported (1). The README overstates the output (2) |
| Efficiency | Pass | Tiny tool definition. One request per package, run one at a time |
| Usability | Concern | The documented output format is wrong (2) |
| Provenance and maintenance | Concern | `npx` installs whatever version is latest (4). Old Node base image, no tests (6, 7) |

## Endpoints and external systems

| Endpoint | How | Purpose, when used | Data out / in | Authentication | Status | Disclosed | Evidence |
|---|---|---|---|---|---|---|---|
| npm registry audit service (`registry.npmjs.org`, `/-/npm/v1/security/audits`) | API (POST, through `npm-registry-fetch`) | Every tool call, once per dependency | Package name and version / advisories | None passed in the code | Active | Partly: the README says "remote npm registry integration", the tool description doesn't (3) | `src/handlers/security.ts:39-43` |
| npm package registry (`registry.npmjs.org`) | Package download through `npx -y` | Each time the MCP client starts the server, if not cached | Package name / the server's code, which is then run | None | Active (install) | Yes | `README.md:36-49` |
| Smithery CLI and registry (`smithery.ai`) | `npx -y @smithery/cli install` | Optional install route that edits the Claude Desktop configuration | Not inspected | Not inspected | Active, on request | Yes | `README.md:26-32`, `smithery.yaml` |
| GitHub | Git clone | Optional install from source | None / source code | None | Active, on request | Yes | `README.md:51-63` |
| `img.shields.io`, `smithery.ai`, `glama.ai`, `opensource.org`, and others | Badges and links | README display only | None unless viewed or clicked | None | Mentioned | Yes | `README.md:4-9`, `Pitfalls.md:13` |

The GitHub Actions publish workflow (`.github/workflows/publish.yml`) talks to npm and GitHub, but it runs only for the maintainer, never for users.

## Data and privacy

| Data | Source | Goes to | Stored or kept | Control | Evidence |
|---|---|---|---|---|---|
| Package names and versions, including private or internal package names | The `dependencies` the assistant passes in, usually from a project's `package.json` | npm, Inc. (npm registry) | Under npm's own terms. Not stated in the repository | Pass only public packages. Don't use it on projects whose package names are confidential | `src/handlers/security.ts:29-43` |
| Error messages, including package names | Failed requests | The MCP client's server log (error output) | Wherever the client keeps server logs | None | `src/handlers/security.ts:51, 84, 104` |
| Advisory text | npm registry | The assistant's conversation, and so its model provider | The conversation | — | `src/handlers/security.ts:95-102` |

No telemetry or usage tracking was found.

## Findings

### 1. [Medium] A failed or partial check looks like "no vulnerabilities" — REL-05, END-07, TRA-01
- **Where:** `src/handlers/security.ts:78-87, 26`
- **What happens:**
  - If the request for a package fails (registry error, timeout, network block, or a rejected version), the error is logged and the package is skipped. The result is an empty list, which is also what a clean result looks like. Nothing says which packages weren't checked.
  - It removes only a leading `^` or `~`. Values such as `>=2.0.0`, `1.x`, `*`, `latest`, `workspace:*`, `file:` or Git links, and npm aliases are sent as they are. They may fail or be read wrongly.
  - `^1.2.3` is audited as `1.2.3`, the oldest allowed version, not the version actually installed.
  - Only the listed packages are checked. Their own dependencies, where most vulnerabilities are found, are never checked. The README doesn't say so.
- **Why it matters:** For a security tool, a false "all clear" is the worst failure. An assistant may tell you that your project has no known vulnerabilities when nothing was checked.
- **Fix:** Return a per-package status ("checked", "failed", "unsupported version"), and say plainly when any check failed. Accept a lockfile, or use the registry's bulk advisory service with the full dependency tree. Document that only direct dependencies are checked. **Until then:** treat an empty result as "unknown", and use `npm audit` (or your package manager's equivalent) on the lockfile.

### 2. [Medium] The documented output doesn't match what the tool returns — PUR-02, USE-02, TRA-02
- **Where:** `README.md:16-22, 90-137`; `src/handlers/security.ts:126-137`
- **What happens:**
  - The README promises CVSS scores, CVE references, a `metadata` block, and a "No known vulnerabilities found" message. The code returns none of these: it returns a flat list without CVSS or CVE fields, and an empty list when nothing is found.
  - The README says it works with npm, pnpm, and yarn. In fact it takes only a dependencies object and always asks npm.
  - The output's `version` field holds the *vulnerable range*, not your version.
  - `fixAvailable` is true whenever `patched_versions` has any value. npm uses `<0.0.0` to mean "no patch", so it reports a fix as available when there isn't one.
- **Why it matters:** Users and assistants may base decisions on severity or fix details that aren't there or are wrong.
- **Fix:** Update the README to match the real output, or add the missing fields. Rename `version` to `vulnerableVersions`, and treat `<0.0.0` as "no fix".

### 3. [Medium] Package names go to npm without the tool saying so — PRI-03, END-02
- **Where:** `src/index.ts:64-65`; `src/handlers/security.ts:39-43`
- **What happens:** The tool description the assistant sees is only "Audit specific dependencies for vulnerabilities". It doesn't say that every package name and version is sent to the public npm registry. The README mentions "remote npm registry integration", but not what is sent.
- **Why it matters:** Internal or client-scoped package names (for example `@client/internal-billing`) can reveal client names, projects, or architecture to a third party. Neither the assistant nor the user is told before it happens.
- **Fix:** Say in the tool description and README what is sent and to whom. Optionally, skip scoped or private-registry packages by default. **Until then:** don't use it on projects whose package names are confidential.

### 4. [Medium] The recommended install runs whatever version is latest — MNT-02, SEC-04
- **Where:** `README.md:31, 36-49`; `package.json:42-48`
- **What happens:** The recommended setup, `npx -y mcp-security-audit`, downloads and runs the newest published version each time it isn't cached, without asking. Dependencies are declared with `^` ranges, and the lockfile isn't used by people who install the package, so the code that runs can change after this inspection. The Smithery route also runs an unpinned installer that edits the client configuration.
- **Why it matters:** A later release, or a compromised one, would run on your machine without review. This inspection covers only commit `f8caea6`.
- **Fix:** Document a pinned install. **Until then:** use `"args": ["-y", "mcp-security-audit@1.0.4"]`, and check that the published 1.0.4 matches this source. The release workflow publishes with npm provenance, which makes that check possible.

### 5. [Low] The name and tool description are vague — PUR-01, USE-03
- **Where:** `package.json:2-4`; `src/index.ts:64-65`
- **What happens:** "mcp-security-audit" sounds like a tool that audits MCP servers. The tool description doesn't say it handles npm packages only, checks direct dependencies only, or uses a remote service.
- **Why it matters:** People may install it for the wrong job, and assistants may call it when it can't help.
- **Fix:** Expand the tool description to: "Checks npm packages (direct dependencies only) against the public npm advisory database. Sends package names and versions to registry.npmjs.org."

### 6. [Low] Maintenance has slowed, and the Docker image uses an end-of-life Node.js — MNT-03
- **Where:** `Dockerfile:3, 21`; `CHANGELOG.md:5`
- **What happens:** The last release is 1.0.4 (February 2025), and the last commit was July 2025. The Docker image is built on Node 18, which stopped getting security updates in April 2025. The lockfile pins an early version of the MCP SDK (1.5.0).
- **Why it matters:** Bugs and dependency issues may not be fixed. The audit service it calls is npm's older one, and may change.
- **Fix:** Move the image to a supported Node.js release, and update the dependencies.

### 7. [Low] No automated tests — MNT-04
- **Where:** `src/test/test.ts`
- **What happens:** The only "test" is a manual script that calls the live registry and prints the response. Nothing checks the reshaping code or the error handling.
- **Why it matters:** Bugs like those in findings 1 and 2 go unnoticed.
- **Fix:** Add unit tests with recorded responses. The `public/` folder already has samples.

### 8. [Low] Unused dependencies and leftover code — EFF-02, MNT-04
- **Where:** `package.json:44-47`; `src/handlers/security.ts:145-153`; `src/index.ts:32`
- **What happens:** `chalk`, `npm-audit-report`, and `zod` are installed but never used. `generateSummary` is never called. The server reports version `0.1.0`, while the package is `1.0.4`.
- **Why it matters:** More code to download and trust than the tool needs, and version reports that can't be trusted.
- **Fix:** Remove the unused packages and code, and read the version from `package.json`.

## Done well

- **Very small attack surface.** One tool, no file or shell access, no secrets, and one fixed endpoint. The registry address can't be chosen by the assistant or the input (`src/handlers/security.ts:39`).
- **Input is sent as data**, as a JSON body, and never built into a command or URL (`src/handlers/security.ts:29-43`).
- **The Docker build disables install scripts** (`Dockerfile:12, 32`), so dependency install scripts don't run inside the image.
- **Releases are published with npm provenance** (`.github/workflows/publish.yml:50`), so the published package can be traced to a build of this repository.
- **Readable code.** The whole server is about 270 lines of TypeScript, small enough to review in full.

## Not checked

- **Whether the npm package `mcp-security-audit` matches this source.** That package is what `npx` installs and runs. Compare the published 1.0.4 build, or its provenance record, with commit `f8caea6` before installing.
- **Third-party packages** (`@modelcontextprotocol/sdk`, `npm-registry-fetch`, and their dependencies), including known advisories in the locked versions. In particular, whether `npm-registry-fetch` picks up registry or credential settings from the user's npm configuration wasn't checked. The server passes none itself.
- **Whether npm's audit service still accepts this request format.** Nothing was sent to it.
- **The Smithery installer** and what it writes into the client configuration.
- **Two screenshots** (`images/cursor-config.png`, `images/cline-config.png`) weren't checked for text. They are referenced only in the README.
- **Run-time behaviour.** A static review can't show how the server behaves when run.

The hidden-character search found nothing. The two `public/*.json` files are sample registry responses, and weren't read in full.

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
| PUR-01 | Concern | Finding 5 |
| PUR-02 | Concern | Finding 2. The remote call is only partly disclosed (3) |
| PUR-03 | Pass | Returns a list of advisories, `src/handlers/security.ts:95-102` |
| PUR-04 | Concern | Limits (npm only, direct dependencies only) aren't stated (1, 5) |
| SEC-01 | Pass | No hidden characters, encoded content, or manipulative text found |
| SEC-02 | Pass | Advisory text from npm is returned as data. The tool has no capability that text could misuse |
| SEC-03 | Pass | No commands, `eval`, or dynamic code. Input goes into a JSON body |
| SEC-04 | Concern | `npx -y` installs and runs the latest version on start-up (4). No hooks or scheduled jobs |
| SEC-05 | Pass | No sensitive sources are read. Only the passed-in package list leaves the machine (see PRI-03) |
| SEC-06 | Pass | No secrets in the code. The publish token is a GitHub Actions secret used only by the maintainer's workflow |
| SEC-07 | N/A | No destructive or changing actions |
| SEC-08 | Pass | Changes no settings. The optional Smithery installer edits client settings at the user's request |
| SEC-09 | Pass | No file access |
| PRI-01 | Concern | Doesn't say that package names may be confidential (3) |
| PRI-02 | Pass | Sends only the name and version of each package |
| PRI-03 | Concern | Finding 3 |
| PRI-04 | Concern | npm is named in the README, but not what is sent or how npm keeps it |
| PRI-05 | Pass | Stores nothing. Logs go to the client's server log |
| PRI-06 | Pass | No telemetry found |
| PRI-07 | Pass | The output contains only public advisory data. The repository holds only the maintainer's own published contact details |
| END-01 | Pass | The one active endpoint is the purpose of the tool |
| END-02 | Concern | Finding 3 |
| END-03 | Pass | Fixed registry path, not chosen by input |
| END-04 | Pass | HTTPS to the official npm registry |
| END-05 | Pass | No credentials used |
| END-06 | N/A | Only reads from the external system |
| END-07 | Fail | Finding 1 |
| TOL-01 | Pass | One tool, declared with an input schema, `src/index.ts:61-81` |
| TOL-02 | Pass | The code uses only the network. As with any local MCP server, the process runs with the user's rights |
| TOL-03 | N/A | Makes no "read-only" claim |
| REL-01 | Pass | Deterministic code path |
| REL-02 | Concern | Unsupported version strings are sent as they are, not rejected (1) |
| REL-03 | Pass | Results come from the registry, not invented |
| REL-04 | Concern | README and code disagree (2) |
| REL-05 | Fail | Finding 1 |
| TRA-01 | Fail | Finding 1 |
| TRA-02 | Concern | Advisories carry links, but some fields are wrong (2) |
| TRA-03 | Pass | Changes nothing |
| EFF-01 | Pass | The tool definition is about 60 tokens (an estimate) |
| EFF-02 | Concern | One request per package, one at a time, with no limit. Unused dependencies (8) |
| USE-01 | N/A | A single tool with no scope to agree |
| USE-02 | Concern | Finding 2 |
| USE-03 | Concern | The name suggests an MCP-server auditor (5). Only one tool in the repository to compare with |
| MNT-01 | Not verified | MIT licence and owner are stated, and the link is the original repository. Whether the npm package is published by the same owner, from this source, wasn't confirmed |
| MNT-02 | Concern | Finding 4 |
| MNT-03 | Concern | Finding 6 |
| MNT-04 | Concern | Valid `package.json`. No real tests (7), version mismatch (8) |
