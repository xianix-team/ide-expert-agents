# Spec Format

Keep the spec as `<product-slug>-asset-threat-model.spec.json` next to the workbook. It is the source of truth
for reruns. Only use the allowed values listed here: the script reads the template's dropdowns and refuses
anything else.

## meta

| Key | Notes |
|---|---|
| `project_name` | Product name as the team uses it. |
| `team_lead` | "Team / Lead" exactly as the user gave it. |
| `filled_by` | The person running the skill. Add "(drafted with AI assistance)". |
| `date` | `YYYY-MM-DD`, the date of this draft. |

## assets (one object per asset; the script adds rows when there are more than 40)

| Key | Column | Allowed values / notes |
|---|---|---|
| `name` | Asset name | Required. Specific and recognisable ("Orders PostgreSQL (prod)", not "Database"). |
| `type` | Asset type | `Data`, `Source code`, `Application / Service`, `Infrastructure`, `Secrets / Credentials`, `Third-party / SaaS`, `CI/CD pipeline`, `AI model / agent`, `Client engagement`, `Documentation`, `Endpoint / Device`, `Other` |
| `description` | Description / Business purpose | What it is and what it is for. |
| `data_held` | What data it holds | Concrete data types. |
| `classification` | Information classification | `Sensitive - IP`, `Sensitive - PII`, `Confidential`, `Restricted`, `Internal`, `Public` |
| `personal_data` | Personal or sensitive data processed? | `No`, `Personal`, `Sensitive`, `Both` |
| `owner` | Owner | Only a name or role the user gave. Never invent. Leave out if unknown. |
| `custodian` | Information custodian | Same rule as owner. |
| `primary_users` | Primary users | People, roles or services that use it. |
| `location` | Where it lives | Environment, cloud resource, supplier, region if known. If it appears in several repositories or places, list them all. |
| `iso_ref` | ISO 27001 register ref | The existing register ID if the user has one. For a component another team owns, their register ID. Otherwise leave out. |
| `can_access` | What it can access | Outbound reach: systems, data, client environments it can touch. |
| `client_env_access` | Client environment access | `None`, `Non-production`, `Production`. Must be confirmed by the user when a client is involved. |
| `confidentiality` / `integrity` / `availability` | CIA ratings | `Low`, `Moderate`, `High` (use the rating guide under the asset list). Leave one out only if it truly can't be judged: the tier then shows "Incomplete". |
| `contract_min_tier` | Contract minimum tier | `None`, `P1`, `P2`, `P3`, `P4`. Only from a contract the user confirmed. |
| `rating_rationale` | Why this rating? | One or two sentences on the worst realistic outcome if leaked, altered or down. |
| `last_reviewed` | Last reviewed | `YYYY-MM-DD`. Leave out for an AI draft: a person sets it when they review the row. |
| `sources` | (cell comment) | List of files, links or "Stated by <name>" that support the row. |
| `to_confirm` | (cell comment) | List of points in the row that still need confirming. Each also goes into `open_questions`. |

## checklist (only questions you have evidence or an answer for)

| Key | Notes |
|---|---|
| `id` | Question ID from '2. Checklist', e.g. `"3.4"`. |
| `status` | Yes/No questions: `Yes` or `No`. Follow-up (↳) Yes/No questions: `Yes`, `No` or `N/A`. Open questions: `Answered`, `Not answered` or `N/A`. |
| `answer` | Short factual answer. Required with `Yes` or `Answered` unless `evidence` is given. |
| `evidence` | Path, URL or ticket that proves it (repo path, pipeline file, Confluence page). |
| `owner`, `target_date` | Only for a `No` the team has committed to fix, and only if the user gave them. |

Leave a question out entirely when you have no evidence and the user hasn't answered. Blank is honest. A guessed `Yes` hides risk.

## threats

| Key | Notes |
|---|---|
| `id` | `T01`, `T02`, ... |
| `system` | The system or component the threat sits in (group assets the way the architecture does). |
| `threat` | One-line threat statement: who or what does what to which asset. |
| `likelihood` | `Low`, `Moderate`, `High` (see 5. Risk Criteria). |
| `impact` | `Low`, `Moderate`, `High`. Take the affected asset's own rating for the property the threat attacks (C for leaks, I for tampering, A for outages); the highest if several. |
| `assets` | Row numbers from '1. Assets' column #, as text: `"3, 7, 12"`. The script checks they exist. |
| `category` | STRIDE category (Spoofing, Tampering, Repudiation, Information disclosure, Denial of service, Elevation of privilege), `AI-specific (<OWASP LLM item>)`, or `Compliance`. |
| `scenario` | How it could happen, concretely, for this product. |
| `controls_live` | Controls that exist today, with what proves it. Don't list a control you only saw promised. |
| `controls_planned` | Committed or roadmap controls that are not live yet. |
| `gaps` | What is missing or unverified. |
| `treatment` | Proposed treatment, specific enough to become a ticket. |
| `decision` | `To decide` (default), `Treat`, `Accept`, `Transfer`, `Avoid`. Only set something other than `To decide` if the user decided it. |
| `risk_owner`, `target_date` | Only if the user gave them. |
| `annex_a` | ISO 27001:2022 Annex A control numbers, e.g. `"8.3, 8.29"`. |
| `evidence` | Where the facts in this row came from. |
| `confidence` | `Verified` (facts checked in sources), `Inferred` (reasoned from evidence), `To confirm` (needs a person to confirm). |

## open_questions

`question`, `why`, `related` (assets, threat IDs or checklist IDs, written as in `item` below), `ask` (role who can answer),
and once answered: `answer`, `answered_by`, `date`.

Always write assets as `Asset N` or `Assets N, M` and checklist questions as `Checklist 3.4`. When rows are
renumbered, `read_workbook.py` only remaps numbers written that way, and warns about any other bare number.

## evidence

`item` (e.g. "Asset 4", "Assets 1, 3", "T03", "Checklist 3.4"), `fact`, `source` (`<source name>: <path>` such as
`orders-infra: main.bicep`, a URL, a document name, or "Stated by <role or name>"), `basis` (`Verified in source`, `Stated by user`, `Inferred`), optional `recorded_on`.

## Minimal example

```json
{
  "meta": {"project_name": "Orders Portal", "team_lead": "Payments team / team lead", "filled_by": "Product engineer (drafted with AI assistance)", "date": "2026-12-09"},
  "assets": [
    {"name": "Orders PostgreSQL (prod)", "type": "Data", "description": "Stores customer accounts and orders",
     "data_held": "Names, emails, phone numbers, order history", "classification": "Sensitive - PII",
     "personal_data": "Personal", "owner": "Product owner", "location": "Azure, rg-orders-prod (West Europe)",
     "can_access": "Nothing outbound", "client_env_access": "None", "confidentiality": "High",
     "integrity": "High", "availability": "Moderate", "contract_min_tier": "None",
     "rating_rationale": "Personal data of customers. A leak means GDPR notification and fines.",
     "sources": ["orders-infra: infra/main.bicep", "orders-api: docs/architecture.md"], "to_confirm": ["Backup retention period"]}
  ],
  "checklist": [{"id": "3.4", "status": "Yes", "answer": "CodeQL on every PR", "evidence": "orders-api: .github/workflows/codeql.yml"}],
  "threats": [
    {"id": "T01", "system": "Orders API", "threat": "Customer reads another customer's orders through an ID change",
     "likelihood": "Moderate", "impact": "High", "assets": "1", "category": "Elevation of privilege",
     "scenario": "GET /orders/{id} only checks the user is logged in, not that the order is theirs.",
     "controls_live": "Authentication on all endpoints (orders-api: src/api/auth.ts)", "controls_planned": "None",
     "gaps": "No ownership check found in OrdersController", "treatment": "Add ownership check and an automated test",
     "annex_a": "8.3, 8.26, 8.29", "evidence": "orders-api: src/api/OrdersController.ts", "confidence": "Verified"}
  ],
  "open_questions": [{"question": "How long are database backups kept?", "why": "Needed to rate backup exposure", "related": "Asset 1", "ask": "DevOps lead"}],
  "evidence": [{"item": "Asset 1", "fact": "Database is Azure PostgreSQL in West Europe", "source": "orders-infra: infra/main.bicep", "basis": "Verified in source"}]
}
```
