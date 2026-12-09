# Threat Catalogue

Use this as a checklist of what to consider, not as a list to copy. Only keep a threat when the product's
own facts make it relevant, and write the scenario in the product's own terms.

## Method

1. Take every asset whose Next step is "Threat model now" (P3 and P4). Do P1 and P2 assets only if the user asks.
2. Group those assets into the systems the architecture actually has (for example: web app and API, data
   stores, hosting platform, build and release pipeline, AI agents, third parties, client engagements,
   commercial and support operations, people).
3. For each system, sketch the data flow in your head or in notes: who and what talks to what, where trust
   changes (internet to app, app to database, our platform to a client environment, our code to an LLM).
4. Walk each element and each trust boundary through STRIDE. For AI models and agents, also walk the
   OWASP Top 10 for LLM Applications. Then check compliance threats.
5. Score each threat with 5. Risk Criteria, list live and planned controls, gaps and a treatment, and map to Annex A.

## STRIDE prompts by asset type

| Asset type | Typical threats to test against the facts |
|---|---|
| Data | Unauthorised read through broken access control or tenant mix-up (I, E); bulk export by an insider (I); tampering with records (T); loss without tested restore (D); personal data kept longer than needed (Compliance). |
| Source code | Malicious change through a compromised account or unreviewed PR (T); secrets committed (I); IP leak through a public fork or AI tool (I). |
| Application / Service | Broken authentication or session handling (S); broken object or tenant authorisation (E, I); injection and XSS (T, I); missing audit of sensitive actions (R); resource exhaustion (D). |
| Infrastructure | Public endpoints or storage (I); over-broad admin roles and no just-in-time access (E); misconfiguration drift without IaC (T); single region or no restore test (D). |
| Secrets / Credentials | Long-lived keys leaked through logs, build caches or chat (I); no rotation (S); key and data stored together (I). |
| Third-party / SaaS | Supplier breach exposes our or client data (I); no DPA or sub-processor listing (Compliance); outage with no fallback (D); data processed outside the EEA (Compliance). |
| CI/CD pipeline | Compromised action, runner or dependency injects code (T); deployment credentials stolen (S, E); unsigned artifacts that clients can't verify (T). |
| AI model / agent | See the AI section below. Also: agent credentials with more rights than needed (E). |
| Client engagement | Our access into a client environment misused or stolen (S, E); client data copied to our laptops or tools (I); testing a client system without written authorisation (Compliance). |
| Documentation | Security reports, contracts or pricing shared too widely (I); public docs or policies that promise more than we do (Compliance). |
| Endpoint / Device | Lost or stolen laptop with local copies of Restricted data (I); malware on a developer machine with repo and cloud access (S, T). |

S = Spoofing, T = Tampering, R = Repudiation, I = Information disclosure, D = Denial of service, E = Elevation of privilege.

## AI models and agents (OWASP Top 10 for LLM Applications)

| Item | What to look for |
|---|---|
| Prompt injection | Can untrusted text (user messages, emails, web pages, PR descriptions, issues, documents, tool output) reach the model and change what it does? Indirect injection through content the agent reads is the common case. |
| Sensitive information disclosure | Can the model reveal secrets, other tenants' data or personal data from its context, memory or retrieval store? |
| Supply chain | Models, plugins, prompts, MCP servers or packages pulled from sources that aren't pinned or reviewed. |
| Data and model poisoning | Can someone change training data, fine-tuning data or the knowledge base the agent retrieves from? |
| Improper output handling | Is model output executed, rendered as HTML, used in queries or committed as code without checks? |
| Excessive agency | Does the agent hold tokens or permissions beyond the task (write access, deploy rights, email sending), and can it act without a human approving? |
| System prompt leakage | Do prompts contain secrets, internal URLs or rules an attacker could use? |
| Vector and embedding weaknesses | Is the retrieval store separated per tenant, and is access checked at retrieval time? |
| Misinformation | Could a wrong answer cause harm (legal, financial, security advice) without review? |
| Unbounded consumption | Can one tenant or attacker run up cost or exhaust capacity (no quotas, rate limits or spend caps)? |

Also check: which LLM provider and account the product uses, the data terms (training, retention, region),
and whether that provider is listed as a sub-processor where client data is sent.

## Compliance threats (always check)

- Contracts, DPAs, security questionnaires, privacy policies or marketing state something the product
  doesn't do (for example "we never access production data" while we host it).
- We act as a GDPR processor (hosting or handling client data) without a DPA, sub-processor list or record of processing.
- Personal data processed without a lawful basis or notice (for example scraped prospect data).
- Security testing of client systems without written authorisation and agreed scope.
- Retention promised in one place and implemented differently in code.

## ISO 27001:2022 Annex A controls most often used here

| Control | Name |
|---|---|
| 5.7 | Threat intelligence |
| 5.9 | Inventory of information and other associated assets |
| 5.12 / 5.13 | Classification / labelling of information |
| 5.14 | Information transfer |
| 5.15 | Access control |
| 5.16 / 5.17 / 5.18 | Identity management / authentication information / access rights |
| 5.19 / 5.20 / 5.21 / 5.22 | Supplier relationships / security in supplier agreements / ICT supply chain / monitoring supplier services |
| 5.23 | Information security for use of cloud services |
| 5.24 to 5.28 | Incident management planning, assessment, response, learning, evidence |
| 5.29 / 5.30 | Security during disruption / ICT readiness for business continuity |
| 5.31 | Legal, statutory, regulatory and contractual requirements |
| 5.32 | Intellectual property rights |
| 5.33 | Protection of records |
| 5.34 | Privacy and protection of PII |
| 5.36 | Compliance with policies, rules and standards |
| 5.37 | Documented operating procedures |
| 6.1 / 6.3 / 6.6 | Screening / awareness and training / confidentiality agreements |
| 7.9 / 7.10 | Security of assets off-premises / storage media |
| 8.1 | User endpoint devices |
| 8.2 / 8.3 / 8.4 / 8.5 | Privileged access / information access restriction / access to source code / secure authentication |
| 8.6 | Capacity management |
| 8.8 | Management of technical vulnerabilities |
| 8.9 | Configuration management |
| 8.10 / 8.11 / 8.12 | Information deletion / data masking / data leakage prevention |
| 8.13 / 8.14 | Information backup / redundancy |
| 8.15 / 8.16 | Logging / monitoring activities |
| 8.20 / 8.21 / 8.22 | Network security / security of network services / segregation of networks |
| 8.24 | Use of cryptography |
| 8.25 / 8.26 / 8.27 / 8.28 / 8.29 | Secure development life cycle / application security requirements / secure architecture / secure coding / security testing |
| 8.30 / 8.31 / 8.32 / 8.33 | Outsourced development / separation of environments / change management / test information |

## Scoring reminders

- Likelihood goes up when a control is missing, unverified or only planned. It goes down only for controls
  with evidence that they run in production.
- Impact comes from the asset's rating. Don't lower impact because a control exists: controls lower likelihood.
- If you are unsure between two levels, pick the higher, set `confidence` to `To confirm`, and add a question.
- Keep the list to the threats that matter. A focused list of 15 to 40 threats for a product is normal.
