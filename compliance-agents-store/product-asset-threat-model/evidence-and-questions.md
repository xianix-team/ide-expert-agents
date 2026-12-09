# Evidence and Questions

The workbook is only useful if every entry can be traced to a fact. This file says where to look,
how to stay safe while looking, and what to ask the person running the skill.

## Ground rules while gathering

- **Read only.** Never change, commit, deploy or run anything that alters the product or its environments.
- **No live testing.** Never run scanners, port scans, pentest tools or login attempts against any
  environment, even if the user asks in passing. Use existing scan and pentest reports instead.
- **No secret values.** When reading `.env`, config, Key Vault exports or CI settings, record the key
  names only. Strip values before they reach your context, for example
  `sed 's/=.*/=<redacted>/' .env.example`. Never put a secret, token, password or connection string
  into the workbook, the spec, the evidence log or chat. If you come across a real secret in a repo,
  stop and tell the user privately that it should be rotated.
- **Record as you go.** Every fact you use goes into `evidence` with its source and basis
  (`Verified in source`, `Stated by user`, `Inferred`). Write the source as `<source name>: <path>`
  (for example `orders-api: infra/main.bicep`) or `Stated by <role>`, so a reviewer can find it.
- **Promised is not live.** A control mentioned in a sales deck, roadmap, ADR marked "Proposed",
  backlog or contract commitment is `controls_planned`, not `controls_live`, until code, config or a
  report shows it running.

## Sources inventory

Before reading anything, list every source the product spans and give each a short name:

| Source | Kind | What it holds | Owner | Status |
|---|---|---|---|---|
| `orders-api` | Repository | API and database migrations | Product team | To read |
| `orders-infra` | Repository | Bicep for all environments | Platform team | To read |
| `prod-subscription` | Cloud account | Production resources | Platform team | Via DevOps lead |
| `support-desk` | SaaS | Customer tickets and attachments | Support lead | Ask |

Show it to the user and ask what is missing. Keep the status current: *read*, *asked*, or *not read* (no access).
Never guess what an unread source holds. It gets an open question instead.

## Where to look (in priority order)

1. **The existing ISO 27001 asset register** or any earlier checklist for this product. Reuse IDs (`iso_ref`).
2. **Source repositories**
   - README, `docs/`, architecture notes, ADRs (`docs/adr`, `decisions/`): purpose, components, data stores, design decisions.
   - Infrastructure as code (`*.tf`, `*.bicep`, ARM, Helm, `docker-compose*.yml`, Kubernetes manifests, deploy scripts): where it runs, data stores, networking, regions.
   - CI/CD (`.github/workflows`, `azure-pipelines.yml`, `.gitlab-ci.yml`): scanners in use (SAST, SCA, secret scanning, container, IaC), branch protection hints, deployment credentials, signing.
   - Config templates (`.env.example`, `appsettings*.json`): integrations, identity providers, third-party services, telemetry destinations (keys only).
   - Auth, tenancy, logging and encryption code: grep for `Authorize`, `tenant`, `audit`, `logger`, `OpenTelemetry`, `encrypt`, `ttl`/`expire`, `backup`.
   - Dependency manifests (`package.json`, `*.csproj`, `requirements.txt`, `go.mod`): third-party libraries and SaaS SDKs (each SaaS SDK usually means a supplier asset).
   - `SECURITY.md`, `CODEOWNERS`, `dependabot.yml`, `.gitleaks.toml`, pre-commit config.
3. **Security reports**: pentest, DAST, infra scan, SAST exports. Note the date, scope, what was *not* tested, and open findings.
4. **Commercial and legal documents the user points you to**: contracts, order forms, DPAs, SLAs, security questionnaires, privacy policy, terms of service. Check that what they promise matches what the code and hosting actually do. A mismatch is a compliance threat.
5. **Connected tools** (if this session has them and the user agrees): ticketing for security issues, cloud consoles, identity provider settings. Read only.

## Several repositories

- **One workbook per product**, not per repository.
- **Read infrastructure repositories first**, to learn what exists, then application repositories, to learn how
  each part is used, then shared libraries.
- **Merge duplicates.** The same database, secret, pipeline, registry or SaaS account seen in several repositories
  is one asset. Key it on the real thing (resource name, account, service), not on the config file that mentions it,
  and list every repository under "Where it lives" and in the evidence.
- **Shared components owned by another team** (identity service, platform, CI runners, common libraries): list
  them as assets this product depends on, owned by that team, with their register ID if they have one. Threat-model
  only this product's use of the component and the integration point, and ask that team the open questions.
- **A repository you can't read** stays in the sources inventory as *not read*, with an open question. Don't infer
  its contents from the others.

## The sweep beyond the code

Many assets never appear in a repository. After reading, walk these categories and ask the user only about the
ones the evidence hasn't already covered. Record each answer, including "none", with who gave it.

| Category | Look for | Usually confirmed by |
|---|---|---|
| Cloud and hosting | Subscriptions or accounts, resources created by hand outside IaC, staging copies of production data, managed databases, storage, key vaults | Cloud console (read-only connector), DevOps lead |
| Backups, exports and copies | Backups and snapshots, data exports, analytics extracts, test data copied from production | DevOps lead, data owner |
| Logs and monitoring | Application and audit logs, telemetry and APM tools, where they're kept and for how long | Config, DevOps lead |
| Identity and access | Identity providers, admin and service accounts, shared or break-glass accounts, password managers | IdP settings, tech lead |
| Delivery tooling | Code hosting, CI/CD runners, artifact and container registries, package feeds, signing keys | CI files, DevOps lead |
| Collaboration and support | Ticketing, chat channels where customers or staff share files, document stores, wikis, shared mailboxes, support portals | Product owner, support lead |
| Commercial | CRM, contracts, DPAs, SLAs, security questionnaires, proposals and pricing | Account or commercial owner |
| AI tools and providers | LLM providers the product calls, AI coding assistants and chat tools the team uses, their accounts and data terms | Tech lead |
| Customer engagements | Access into customer environments, VPNs, customer-provided accounts, customer data held by the team | Delivery lead, contracts |
| Endpoints and people | Laptops with local copies, contractor devices, people with production or privileged access, key-person dependencies | Team lead |
| Third parties | Email, SMS, payment, maps or search APIs, sub-processors, outsourced developers | Dependency manifests, contracts |

## Things only a person can tell you

Ask these. Never fill them from assumption:

- Scope: which product, which repos, which environments, and what is out of scope.
- Hosting model: self-hosted by clients, hosted by us, or both, and for which clients.
- **Client environment access** per asset (None / Non-production / Production), and which clients.
- Contract minimum tiers or specific security clauses.
- Owners and custodians (names or roles).
- Where tickets, documents and CRM data live (systems of record).
- Which AI tools and LLM providers the team and the product use, and under which accounts or terms.
- Backup, restore and disaster recovery arrangements, if not in code.
- Whether controls seen in config are actually switched on in production.
- Existing ISO 27001 register IDs.
- Any incident, audit finding or client complaint that should shape the threat model.

## How to ask

- Ask before you draft anything that depends on the answer. Scope and hosting model come first.
- Ask in one message, numbered, at most five questions at a time, the most important first. Each question
  should stand on its own: say what you found that prompted it, and offer choices where the answers can be listed.
- Say briefly why each question matters ("This decides whether the database is P3 or P4").
- If an answer is still missing when you build, do not guess: leave the cell blank or mark the threat
  `To confirm`, and add the question to `open_questions`.
- When the user answers, record it in `evidence` with basis `Stated by user` and their name.

## Checklist answers: what counts as evidence

| Area | Evidence that supports "Yes" |
|---|---|
| 1. Requirements | Security requirements or a threat model stored next to feature specs; this workbook counts for 1.2 only once the team has reviewed it. |
| 2. Design | A current architecture diagram with trust boundaries; ADRs on security decisions; review notes. |
| 3. Development | CI workflow files running SAST / SCA / secret scanning; branch protection rules or CODEOWNERS; an SBOM job; a pre-commit config. |
| 4. Access Management | A documented access list, an access request process with recorded approvals, audit logging config, offboarding checklist. Mostly needs the user. |
| 5. Testing | Pentest or VAPT reports with dates and a findings tracker; load test scripts; security-labelled tickets. |
| 6. Deployment | IaC files; IaC scan results; a rollback procedure; hardening config (TLS, headers, debug off). |
| 7. Maintenance | Central logging and alerting config; an incident response plan that names this product; DR plan with RTO/RPO; restore test records. |

A scan that runs but has open High findings still makes 3.4 or 3.5 a "Yes", but 5.5 becomes "No" if Highs
were open at release. Put the facts in the answer column so a reviewer can judge.
