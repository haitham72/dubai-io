# Masar plan (Business entry)

> **14 Dec, D29:** the January entry is the fleet (warehouse → vehicles → routes) with agentic composable SQL. The company-operations proposal below (§0–§11, draft D29-1..10) is superseded for January and kept as a possible May direction.

## Driver app (D31, 14 Dec): January scope
Proposal for the HAV build; extends phase 02 routing (`depots`, `route_jobs`, `route_plans`, `route_runs`) and the phase 03 live-ops plan (`HAV/Plan/plans/FLEET_LIVE_OPS_PHASE_03.md`, uncommitted on the founder's Mac; reconcile with it before building).

**Today in HAV:** roles are executive, manager, analyst, viewer (no driver). Route jobs go `open → planned → done | cancelled`; plans `draft → confirmed → cancelled | expired`. No per-stop progress, no proof of delivery, no live positions. The phone uses the web dashboard's mobile layout over LAN HTTPS (D-82, PR #235).

**What the driver sees (phone page, driver role, own runs only):**
1. *My deliveries today*: the confirmed run(s) assigned to the signed-in driver: vehicle, depot, ordered stops with time windows, demand and notes. The driver sees the exact location of their own stops only (redaction policy stays for every other role).
2. *Start journey*: marks the run in progress and turns location sharing on, with a visible "Location on" indicator.
3. Per stop: *Arrived* (optional), *Delivered* (requires proof: a photo or the recipient's signature, reusing the approvals signature component), or *Not delivered* with a reason (recipient absent, wrong address, refused, no access).
4. *End journey*: location sharing stops.

**What the manager sees:** the live map with each active vehicle's last position and its freshness, stop-by-stop progress, ETA to the next stop (OSRM from the last position, labelled estimate), late and failed stops, and the delivery proof.

**Data (to design against the real schema):** per-stop status `planned → en_route → arrived → delivered | failed (reason)`, each change an append-only event with actor and time; run status `confirmed → in_progress → completed`; a positions table keyed by run, written only while the run is in progress; proof stored like other evidence media. Retention of positions: founder to set.

**Rules:** Delivered only from the driver's tap with proof (rule 1); never inferred from GPS or AI text. Location only during a started journey and only while the page is open: no background tracking (rule 8). ETAs are estimates (rule 2). A simulated drive (for the video, if no real drive is recorded) is labelled Demo data.

**Agent tie-in (D29):** delivery events become QuerySpec metrics: deliveries done / failed / late per depot, driver or day; on-time rate; planned vs actual km. These are the first warehouse/vehicle/route metrics the `composable-sql` skill adds.

**January demo (2:00):** manager asks a fleet question → composable query answer → route plan approved → driver phone: Start journey → live dot moves on the manager's map → Delivered with photo → manager asks "how many deliveries are done at <depot> today?" and gets the compiled answer.

**Before building:** push from the Mac the phase 03 plan, QuerySpec stage 2 (`92d8f49`, `a25b180`) and routing wiring (`13e135b`); start the HAV DB; assign the builder.

**Updated:** 11 Dec 2026, by Claude Opus 5.5 (`claude-opus-5-5`)
**For:** the founder, and every agent that builds or reviews Masar
**Status:** **proposal**. Nothing here is IN until the founder records D29 (§9) and `PLAN.md` and the ledger agree ("a plan proposes", `docs/CLAUDE.md`). This is the single Masar plan. Code-level plans for the fleet module stay in HAV `Plan/plans/`.
**Labels:** **[Built]** in code today · **[Partly]** · **[New]** not built · **[Web]** public source (links in Appendix C) · **[Rec]** recommendation · **[Unverified]**

## Sources merged into this plan (`docs/reviews/` was flushed on 11 Dec)

| Source | Where it lives now | What this plan keeps | What it drops |
|---|---|---|---|
| Claude review of Masar, 10 Dec | `git show fd6bb96:docs/reviews/masar-claude.md` | Truth table, OSS map, January demo script, test checklist, May deferrals, founder asks | — |
| Codex portfolio review (Masar parts) | `git show fd6bb96:docs/reviews/portfolio-codex.md` | Blockers 1, 3, 6, 7; the validation metric; "creation must be a build-time step with a receipt" | — |
| subq portfolio review (Masar parts) | `git show fd6bb96:docs/reviews/subq-review.md` | 10–18 Dec schedule; claims fixes; isolation rules | Keeping dashcam in January (Codex and Claude cut it) |
| MD-00–MD-09 "next steps" (external LLM, founder-supplied) | Never committed; summarised here | The mechanism: bounded router → deterministic map → binder → adaptation slots; three field classes; `proposal_targets`; 4-field proposal; 3-part audit log; anti-noise rules; 5-step validation; language warnings; decision order | The printing vertical; "zero fleet assets" (now a founder decision, §9) |
| MD-10 Orca + Hermes architecture (external LLM, founder-supplied) | Never committed; summarised here and in Appendix C | Orca and Hermes *patterns*; both tools as the **build-time** factory | Orca and Hermes as the **runtime**; three print/fleet/HR bots; WhatsApp through anything other than the official API |
| DeepSeek, Muse Spark and GPT-6 research on the same question (founder-supplied) | Never committed; merged in §11 | See §11 | — |
| Claude Opus 5.5 research, 11 Dec (market, UAE rules, 5 reference repos, pydantic.dev, Code Review) | Never committed; condensed into Appendix C | All findings and sources | — |
| Founder messages, 11 Dec | — | The business-agent pivot; the five example repos; the pydantic.dev link; **company and project memory that lasts**; Code Review | — |

---

## 0. One-page summary

**What Masar becomes:** *"Masar sets up and runs a Dubai company's operations agent from a two-line description: the company's own departments, rules and UAE obligations, with every change proposed, approved and audited. Fleet is the first module."*

**How:**
- A **company model** (typed facts, each with a source).
- **Packs**: versioned bundles of schema, tools, skills, policies, obligations, evals and seed. Fleet and petty cash already exist in HAV.
- **Departments stored as data**, plus a coordinator.
- HAV's **proposal → confirm → audit** engine.
- A **company memory**: a separate `temporal_note` instance, owner = company. It lasts across projects, versions and staff.
- **Improvement loops** that change things only through approved, measured proposals.
- Packs are produced and reviewed in a **build-time factory**: Orca/Hermes workers + Code Review + Approvals, each pack with a receipt.

**Where things stand (11 Dec):**
- The runtime core is built in HAV.
- The setup layer (company model, registry, install, tenants, memory, improvement) is not built.
- Masar is **not yet in `apps/masar/`** and **not scrubbed**: royal voice sample, "government fleet" wording, Maktoum fixtures, a Gmail address, wrong counts.

**The plan:**

| Stage | Date | What it shows |
|---|---|---|
| **January** | video 22–26 Dec, submit about 30 Dec | Scrub and import, then the 2:30 fleet flow. The story changes to "fleet is the first pack". Optionally a read-only "Company and packs" screen |
| **March** | semi-final | Describe a company → Masar picks and installs its packs. Company memory. Obligations calendar. One improvement cycle. One pack built by the factory |
| **May** | final | A judge gives a company live; Masar sets it up and runs one approved workflow, with Arabic and evidence logs |

**Top risks:**
1. The 19 days to submission.
2. Prior use ("not taken from an existing repository").
3. No measurable value on screen.
4. Looking like a rival to Chamber AI Hub, which the organiser runs.
5. Company memory leaking staff personal data, or one company's data reaching another.

**Decisions needed now:** D29-1 to D29-9 (§9). Send the organiser email (§10.1) this week.

---

## 1. Product definition

### 1.1 Users and jobs

| User | Job Masar does |
|---|---|
| Owner or GM | Describes the company once. Approves the setup. Reads the morning brief: act today / FYI / already known. Approves proposals above their threshold |
| Department manager (operations, finance, warehouse, HR) | Asks in plain EN/AR. Gets sourced answers. Confirms or rejects proposals. Sees why |
| Staff | Asks within their role. Never sees masked fields |
| Accountant or compliance lead | Gets the obligation calendar with sources. Masar prepares, never files (rule 4) |

### 1.2 What Masar is not

- Not a catalogue of generic agents (that is Chamber AI Hub).
- Not an ERP replacement: Masar reads from and writes to existing systems through registered adapters.
- Never files, pays or registers by itself.
- Never runs bidding, quotes or negotiation (PLAN NEVER).
- No unofficial messaging integrations.
- No personal-life memory of users.

### 1.3 Reference personas (synthetic, for demos)

- **Demo Water Co.:** bottling and home delivery, 140 staff, 18 trucks, 2 sites. Packs: fleet ✅, petty cash ✅, base obligations, stock, quality samples (gap).
- **Demo Home Goods:** online plus 3 stores, Shopify, 40 staff, 1 warehouse. Packs: catalogue (read-only Shopify), stock, vendors, warehouse, base obligations.

---

## 2. Current state

| Area | State | Evidence and notes |
|---|---|---|
| Agentic Q&A: router → 6 specialists → 44 `ToolSpec`s → **110** parameterised SQL templates over masked `v_*` views | **[Built]** | HAV `agent/specialists.py`, `tools_specs.py`, `backend/app/sql/`. Fix the copy: 110 templates, not 111 |
| Proposal → read-back → confirm: idempotent receipts, `proposal_versions` + `diff_hash`, precondition fingerprint; the model cannot confirm (D-26) | **[Built]** | `proposals/service.py` |
| Append-only audit, turn log, SSE event contract | **[Built]** | `models/workflow.py`, `contracts/agent-events.v1.json` |
| RBAC (executive / manager / analyst / viewer) + field masks + fail-closed fleet scope | **[Built]**; auth is demo personas only (D-75) | `authz/policy.py`, `scope.py` |
| Hybrid Q/A cache (pgvector + FTS, RRF; key binds role + scope + data version + locale) | **[Built]** | `ask_cache.py` |
| Policy RAG | **[Partly]**: FTS only, `'simple'` config (no Arabic stemming), 20 docs open to every role | `rag/retriever.py` |
| Petty cash | **[Partly]**: service exists; demo readiness **[Unverified]** | `petty_cash/service.py` |
| QuerySpec (Pydantic spec → compiled SQL) | **[Partly]**: stage 1 has 2 metrics and is not wired in; stage 2 branch: 90 pass, 7 fail | `queryspec/`, branch `feat/queryspec-stage2` |
| Routing phase 02: 2A–2C merged; 2D wizard and Google compare unmerged or on the founder's machine; 2E agent tool not built | **[Partly]** | `pyvroom` does not import on this Windows PC |
| Live ops (phase 03) | **[New]**: no plan file, no code | `FLEET_LIVE_OPS_PHASE_03.md` does not exist |
| Bilingual voice | **[Built] but blocked**: the Arabic TTS reference is the royal sample | `Plan/audio/ref-8s.wav` |
| LangGraph | **Opt-in** (`AGENT_ENGINE=legacy` is the default) | `agent/engine.py` |
| `apps/masar/` in the monorepo | **Absent** | `git ls-tree -d HEAD apps/masar` is empty |
| Tenants, plugin system, schema registry, departments as data, company model, company memory, improvement loop | **[New]** | — |
| Open HAV items | Google key rotation; Gmail OAuth expiry; failing report tests; N+1 on the driver list; the licence-class / open-fines policy needs an owner decision | `STATUS.md`, `HANDOFF.md` |

---

## 3. Architecture (target)

### 3.1 Map

```
                         ┌──────────── BUILD TIME (outside the running app) ────────────┐
                         │  Pack factory: gap → Hermes brief → Orca worker per pack →    │
                         │  schema + tools + skills + seed + evals → tests → Code Review │
                         │  + Approvals → human diff review → RECEIPT → registry          │
                         └──────────────────────────────┬────────────────────────────────┘
                                                        │ signed, versioned packs
RUN TIME (apps/masar, per company = tenant)             ▼
 [1] INTAKE ──► Company model ◄──────────┐     Pack registry (filters + hybrid search,
      one round of questions             │     select / search / get, REST + MCP)
 [2] SELECT ──► ranked packs + reasons + gaps
 [3] APPROVE ─► one card: packs, tables, roles, data each pack may read (rule 6)
 [4] INSTALL ─► plan + SHA-256 hash → tenant tables, masked views, tools, skills, seed ("Demo data")
 [5] RUN ─────► coordinator → departments → answers (QuerySpec) + proposals → confirm → audit
      │         operations review: find → verify → rank → post (act today / FYI / already known)
      │         outbox: obligation reminders, deterministic (rule 8)
 [6] IMPROVE ─► gaps · playbook changes · threshold proposals · new-pack requests → proposals only
      │
      └─► COMPANY MEMORY (temporal_note engine, separate Masar instance, owner = company)
          decisions, reasons, outcomes, incidents, vendors, sites, projects; hybrid recall; "why";
          weekly "I noticed" hypotheses; readable Markdown handbook export
```

### 3.2 Five stores, five jobs

| Store | Holds | Changes by | Never holds |
|---|---|---|---|
| **Company model** (Masar DB) | Current confirmed facts: licence, activities, bands, departments, systems, assets | Owner confirms; obligations recompute | Guesses as facts |
| **Domain tables** (Masar DB, per pack, `tenant_id`) | Operational records: vehicles, petty cash, stock… | Registered tools through approved proposals | Free text from models |
| **Audit log** (Masar DB, append-only) | Every proposal, version, confirm, receipt, notification | Append only | Edits or deletes |
| **Outcome log** (Masar DB) | `(template_version, measured_outcome, triggering_data_window)` | The improvement loop after each post-change window | Unmeasured claims |
| **Company memory** (`temporal_note` instance) | What the company has learned over time: decisions and reasons, outcomes, incidents, counterparties, project history; hypotheses | Ingest from audit, outcomes, documents and notes; owner Confirm / Edit / Not true / Lower | Staff private lives; sensitive categories; another company's data |

### 3.3 Company model (sketch)

```python
class Fact(BaseModel, Generic[T]):
    value: T
    provenance: Literal["user_supplied", "document_extracted", "registry_lookup", "inferred"]
    source: str | None            # "trade licence p.1", "owner, intake 11 Dec"
    as_of: date
    confirmed: bool               # inferred facts stay unconfirmed until the owner confirms

class Company(BaseModel):
    tenant_id: UUID
    legal_name: Fact[str]
    dul_number: Fact[str] | None              # Dubai Unified Licence (mainland + free zones)
    licensing_authority: Fact[str]            # DET mainland | named free zone
    activities: list[Fact[str]]               # the authority's own activity names or codes
    legal_form: Fact[str]
    emirates: list[str]
    headcount_band: Literal["1-9", "10-19", "20-49", "50-249", "250+"]   # Emiratisation tiers
    revenue_band: Literal["<375k", "375k-3m", "3m-50m", ">=50m"]       # VAT, CT relief, e-invoicing phase
    vat_registered: Fact[bool]
    fiscal_year_end: Fact[date]
    departments: list[OrgUnit]
    systems: list[ExistingSystem]             # Shopify, Zoho Books, Excel …
    assets: dict[str, int]                    # {"vehicles": 18, "sites": 2}
```

**Intake:**
- Two-line summary + optional licence PDF + counts.
- Typed extraction with the local Qwen 9B (HAV default), with a cloud fallback.
- Then **one round of clarifying questions**, the Hermes `brief` pattern, e.g. "Are you in one of the 14 Emiratisation sectors?".
- The owner confirms each field.
- A Clairic-type extraction model is possible later; its UAE data residency is **[Unverified]**.

### 3.4 Packs

**Folder:** `pack.yaml` · `schema/spec.json` · `views/*.sql` · `tools/*.py` · `queries/metrics.py` · `skills/*/SKILL.md` · `policies/*.md` · `obligations/*.yaml` · `evals/{golden,holdout}.jsonl` · `fixtures/seed-42/`.

**Manifest** (validated by a Pydantic `PackManifest`):

```yaml
id: uae.fleet-ops
version: 1.4.0
maturity: shipped            # shipped | beta | proposed  (proposed never installs)
applies_to: {assets: {vehicles: ">=3"}, activities_any: [transport, distribution, delivery],
             jurisdictions: [dubai-mainland, dubai-freezone, abu-dhabi, sharjah]}
requires: [uae.base-obligations]
provides:
  entities: [asset, vehicle_assignment, fine, toll_transaction, service_order]
  tools: [find_eligible_vehicle, propose_reassignment]
  skills: [reassign-after-breakdown]
  metrics: [vehicles_off_road, on_time_dispatch_rate]
  obligations: [vehicle_registration_renewal, insurance_renewal]
  memory_subjects: [fleet/incidents, fleet/vendors]      # where this pack writes in company memory
roles: [executive, manager, analyst, viewer]
proposal_targets: [{id: reassignment_eligibility_rule, moves: vehicles_off_road}]
pii: {columns: [licence_number, vin], masked_for: [analyst, viewer]}
evals: {golden: evals/golden.jsonl, holdout: evals/holdout.jsonl, pass_bar: 0.95}
provenance: {source_rev: "<git sha>", receipt: receipts/1.4.0.json, licence: proprietary}
```

**Rules:**
- **Structure is never written by a model.** It comes from the pack.
- Business values come from the company model. Only small, logged adaptation slots are filled by a model (MD-03, MD-04).
- No conditionals or loops in manifests or specs.

**Drift tests** (like HAV's `AUTHZ.md` test):
- every manifest tool is registered;
- every view hides the listed PII;
- every obligation has `source` + `as_of`;
- evals pass before `shipped`.

**Skills** follow the open Agent Skills `SKILL.md` standard, with `allowed-tools`. Only first-party signed packs; no third-party skill install (supply-chain risk).

### 3.5 Registry and selection

This copies the shape of the `pydantic.dev/models` registry:

| Registry feature | How Masar does it |
|---|---|
| Entries | Typed manifest entries plus eval scores per version |
| `select(company)` | Hard filters (activities, jurisdiction, size, assets), then hybrid search (embeddings + FTS, RRF, rerank) over manifest text. Returns 3–5 ranked packs, each with a reason, coverage and gaps |
| Gap statuses | Use the Dubai-io harness verdicts: `selected · partially_covered · no_compatible_pack · retrieval_unavailable` |
| Interfaces | REST + **MCP** (`select_packs`, `search_packs`, `get_pack`, `list_packs`), so the factory and coding agents use the same catalogue |
| Database | No new one: pgvector + FTS + RRF already run in HAV's ask cache |
| Low-confidence fallback | Show 3–4 pack-set cards to choose from (MD-03 §3.3) |

### 3.6 Install

- The schemasmith method, re-implemented in `apps/masar/`:
  1. closed spec → validation with JSON-path errors;
  2. plan (additive / risky / destructive) + **SHA-256 plan hash**;
  3. apply under an advisory lock, with a 409 on hash mismatch;
  4. archive, never drop.
- `tenant_id` is a reserved engine field. All views, queries and memory calls are tenant-scoped and fail closed.
- Seed loads per pack and shows `Demo data`.
- The `[3] APPROVE` card lists packs, tables, roles and which data each pack may read.

### 3.7 Runtime

- **Departments stored as data:** each is a role + skills + tool subset + RBAC role + monthly budget + reporting line. This is HAV's `specialists.py` dict moved to rows; Paperclip's org chart and budgets are the precedent.
- **Coordinator:** routes questions and writes the morning brief. It never confirms anything.
- **Engine:** keep HAV's TurnRunner. **No new framework before January.** Pydantic AI (typed outputs, durable execution with human approval, evals) is a candidate for new packs after May.
- **Operations review** (the Code Review pattern):

  | Step | What happens |
  |---|---|
  | Find | Department agents look for issues |
  | Verify | Re-check against live data (HAV fingerprint) |
  | Rank | **Act today / FYI / Already known** ("Already known" stops alarm fatigue) |
  | Post | To the inbox and brief, with caps (e.g. at most 5 FYIs a day) |

- **Approval policy per company**, like `approvals.yml`: who approves which proposal kind (1 manager for a reassignment, 2 people for a payment). New companies run it in **observe mode** for their first weeks.
- **Budgets:** usage caps per department. Over the cap, the agent says it skipped and why.
- **Proactivity:** only from the outbox or scheduler, with `dedupe_key`, consent and quiet hours (rule 8). Obligation dates are RRULEs.

### 3.8 Company memory (founder, 11 Dec: "projects also has memory layer … should be sustained")

**Decision proposed (D29-7):** run **the same `temporal_note` engine as a separate Masar instance**:
- Its own DB, port, compose project, tokens and `.env`.
- **owner = company `tenant_id`.**
- No `memory_bridge`, no `cs_*`, no personal owners.

Masar calls it as a **service** (HTTP and MCP), never by importing Dubai-io code. This setup:
- keeps "zero *personal* memory": no personal owner exists in Masar's instance;
- avoids "a second competing memory engine" (ARCHITECTURE §10);
- follows the 10 Dec Claude review (OSS map): a separate instance, not a shared service.

**What is already there** (apps/memory) **[Built]**:
- owner-scoped API (`/v1/owners/{owner}/…`), a lock per owner, tokens scoped by owner (`mcp/tokens.py`);
- MCP tools `memory_search · memory_context · memory_vault · memory_whoami` (scope from the token only);
- `context_pack` (no LLM, p95 < 150 ms);
- `reflect_week` (hypotheses only), `why/{fact_id}`, Markdown export (Quest-style tree);
- two-visit promotion, the sensitive-category gate, lower-not-delete (D19);
- bge-m3 hybrid retrieval.

**What it needs:**

| Need | Change | Who |
|---|---|---|
| Business topic tree instead of personal clusters (`career, learning, projects, people-family, …`) | Make clusters configurable per instance, e.g. `departments → packs → projects`. This touches `models.py` (`CLUSTERS`), so it is a **contract request**: apps/memory CLAUDE.md rule 1 bars editing it directly | apps/memory owner |
| Entity kinds for business | Map: person → staff or contact (role-level, masked), org → vendor / customer / authority, place → site, project → project or pack instance, event → incident / meeting / deadline | Config + extraction prompts |
| Scopes inside one company | Department-level read scopes. A token carries `(company, role, department)`; memory results are filtered like `v_*` views | Masar side (filter) + engine token claims |
| Ingest sources | Audit events (decision + reason), outcome log, approved policy docs, meeting notes, **company** mailboxes only, with consent. All text is inert data (apps/memory rule 7) | Masar ingest jobs |
| Staying alive across projects and time | One long-lived service. Memory outlives pack upgrades, model changes and staff changes. Each generated project or system gets its own subject subtree, recallable across the company by RBAC. No hard delete; Lower to 0.01 (D19). Company offboarding = Markdown export, then delete | Ops + policy |
| Staff privacy | Rule 9 applies to employees: family, health, faith (and the other sensitive categories) are never inferred and never stored without explicit consent. Hypotheses about people are off by default. PDPL minimisation and a retention period per class | Engine privacy policy + Masar config |
| Visible to the owner | Markdown export as a readable **company handbook** (the Orca/MD-10 "editable Markdown memory" idea, generated from the typed store). Edits go back as Confirm / Edit / Not true / Lower | Existing export + UI |

**How memory is used:**
- context packs for department agents;
- "why" links on every proposal card ("you rejected this on 3 Mar because…");
- `reflect_week` produces company "I noticed" hypotheses. They need two separate weeks of evidence before they may re-rank anything, and never pre-fill or trigger anything;
- hypotheses can propose company-model updates, which the owner confirms;
- the rejected-then-revised improvement cycle reads the earlier rejection reason from memory.

**Founder dev note ("it only works on 1 project"):**
- The hooks README registers the MCP with `claude mcp add --transport http temporal-memory …` and no `--scope`. Claude Code then uses **local** scope, which means only the current project.
- Re-add it with `--scope user` to use it from every project, and put the SessionEnd hook in `~/.claude/settings.json` instead of a project settings file.
- Keep **one owner per company or person**; never mix the founder's personal owner with a company.

### 3.9 Improvement loops

| Loop | Trigger | May change | Gate |
|---|---|---|---|
| Skill playbook | Runs, corrections, rejections | Small additions or edits to a skill's playbook (ACE: incremental changes, no full rewrites) | Proposal → skill evals pass → owner approves → new skill version |
| Pack thresholds | Cross-domain pattern: ≥10 events, effect size above the threshold, 14-day cooldown after a rejection, max 3 open per company (MD-05 §5.5) | Only fields in `proposal_targets` | 4-field card + **previous version's actual result on this company** + deadline-risk flag → approve → 3-part outcome log after a fixed window |
| New pack | Repeated `unsupported` or `no_compatible_pack` gaps | Requests a pack from the factory | Factory receipt → `beta` → install only after the owner approves |
| Company model | Licence renewal, new activity, band change, memory hypothesis | Facts | Owner confirms; obligations recompute deterministically |

**Safety rules:**
- **A change is judged by the current approved version's evals and policy, never by its own** (the Code Review "rules from the base branch" principle).
- A version with no outcome after its window is `unevaluated` and blocks the next change on that target. If the domain is removed, mark it `retired` (escape hatch).
- To convince a sceptical judge, show one **rejected-then-revised** cycle.

### 3.10 Build-time pack factory

Outside the running app, as Codex asked:
1. A gap or a request becomes a **Hermes `brief`**: research plus one round of questions.
2. One **Orca** worker per pack in its own worktree generates schema, tools, skills, seed and evals.
3. Tests and evals run.
4. A **Claude Code Review** runs against `REVIEW.md` (§10.2).
5. **Approvals** requires a human seat for `**/migrations/**`, `authz/**` and `packs/*/obligations/**`.
6. A human reviews the diff.
7. A **receipt** is written: pack version, source revision, rights, approvals, test and eval results, artifact hash.

Rules for the factory:
- Pin Orca and Hermes versions.
- Workers never touch customer data, only synthetic seeds.
- Bill reviews to a **personal** plan, or use local `/code-review`. Using an employer's organisation could blur ownership (T&C 10.4).

### 3.11 Models

- Local first: Qwen 3.5 9B main and 4B router (HAV), with a cloud fallback only on synthetic data.
- When a pack is set up, model choice per department can use the pydantic.dev registry API or MCP (cost per task). Cache the answer, because `select` allows 10 calls a day per IP.

### 3.12 CLAUDE.md rules for a business

| Rule | Business meaning |
|---|---|
| 1 | No `Filed`, `Paid`, `Renewed` or `Registered` without the authority's evidence or a verified adapter response |
| 2 | Every amount, date and count has provenance + `as_of`. Obligations cite the regulation and the date checked |
| 4 | FTA/EmaraTax, MoHRE, DET and goAML only through real adapters. Otherwise show what blocks it and keep the draft |
| 5 | No authority or Chamber logos or look-alikes |
| 6, 7 | The approval card, and a registry that behaves like Dubai-io's `actions.py` (400 on unknown, 409 on drift, BLOCKED without an adapter) |
| 8 | Reminders come only from the obligation calendar and outbox |
| 9 | Company facts: "You told me", "Read from your licence", "I noticed". Staff sensitive traits are never inferred |
| 10 | Pack UI widgets that render provider HTML run in a sandbox |

### 3.13 Where each pattern comes from

| Pattern | Source |
|---|---|
| Proposal engine, audit, RBAC, masks, specialists, policy RAG, generator → invariants → golden Q&A | HAV |
| Closed schema spec → plan hash → archive-not-drop → generic CRUD, workflow, reports | schemasmith |
| QuerySpec, `unsupported` mode, 2-call cap, golden + holdout benchmark, Arabic/Latin name matching | agentic-assisstance |
| Version-in-force from printed metadata; authority filter; confidence tiers; abstain with a fixed sentence. **Add a server-side citation check** | regulense |
| Checks before side effects; a crashing check = block; unknown → manual; ticket-first jobs; price first; daily cap | stickerloom (pattern only, until the D6 check) |
| Pre-filter → judge → adaptive audit; missing output → review | Social-CMO (**pattern only; never named**) |
| Registry semantics (400, 409, BLOCKED); `AssetManifest`; retrieval verdicts | Dubai-io `actions.py`, harness design |
| Company memory engine | `temporal_note` (separate instance) |
| Router / binder / slots; `proposal_targets`; 4-field card; 3-part log; anti-noise | MD-03, MD-04, MD-05 |
| Editable Markdown memory; read-only "look around"; brief + one question round; waiting without tokens; who-can-ask | MD-10 (Orca, Hermes) |
| Find → verify → rank → post; Pre-existing; separate approval policy; observe mode; rules from the base version | Claude Code Review and Approvals |
| Org chart + budgets | Paperclip |
| Incremental playbook changes | ACE (ICLR 2026) |

---

## 4. UAE base pack (obligations)

Every row becomes `obligations/*.yaml` with source, `as_of` and a review date. Masar reminds and prepares; it never files. Each authority also carries a coverage state `confirmed · partial · stale · unavailable`; missing evidence shows "Evidence missing", never a green badge; the official Arabic text prevails; the agent never invents licence names or requirements (§11.1 #5).

| Obligation | Key facts | Label |
|---|---|---|
| Trade licence + DUL | DUL (Law No. 6 of 2023) gives one ID across mainland and free zones; QR code; renew through the authority | [Web] |
| Activity codes | DET 2,000–3,000+; federal platform 4,000+; free zones keep their own lists. **No public API** (Dubai Pulse API needs permission, last updated 2021). Curate the list with its source | [Web] |
| Corporate Tax | 0% up to AED 375k, 9% above. Return and payment due 9 months after the period ends. Small Business Relief (≤ AED 3m revenue) runs to periods ending 31 Dec 2029, **must be elected**, and still needs a simplified return | [Web] |
| VAT | 5%; mandatory registration above AED 375k | [Domain] |
| E-invoicing | Peppol through an Accredited Service Provider. ≥ AED 50m: ASP by 30 Oct 2026, live 1 Jan 2027. < AED 50m: ASP by 31 Mar 2027, live 1 Jul 2027. B2G: 1 Oct 2027. Check Ministry of Finance guidance | [Web] |
| WPS | Resolution 340/2026 (from 1 Jun 2026): wages due on the 1st through WPS. Free zones may differ | [Web] |
| Emiratisation | 50+ staff: half-year targets. 20–49 staff in 14 sectors: counts disputed. Use MoHRE text only | [Web], partly [Unverified] |
| goAML | Real-estate brokers, precious-metal dealers (DPMSR, cash ≥ AED 55k), accountants and auditors, corporate service providers | [Web] |
| Data protection | PDPL (45/2021). Executive regulations **not confirmed issued**. New federal AI and data authority (14 Jun 2026). DIFC and ADGM have their own laws | [Web], [Unverified] |
| Sector | Health: DHA, DoH, MOHAP (regulense pattern). Transport: registration, Salik, fines (fleet pack) | [Built] (fleet) |

---

## 5. Contest strategy

- **Category: Business.** *"Can your agent transform how an organization works? … delivers measurable value."*
  - Pitch the platform in one sentence.
  - Demo **one company, one decision, one dated number**.
- **Metric** (Codex): **time-to-audited-assignment** and **ineligible assignments blocked**, over a fixed synthetic case set, as a dated, repeatable run. Plus 100% of stale and role-denied confirmations rejected.
- **Wording:**
  - Avoid "builder" (D6 contested), "multi-agent platform" and "business operating system".
  - Lead with the decision moment and the audit trail.
- **Chamber AI Hub** (the organiser's marketplace, 22 → 100 agents):
  - complementary, not a rival;
  - the Hub offers generic agents; Masar builds a company-specific model and keeps improving it;
  - Masar packs could later be offered through the Hub.
- **Overlap with Dubai-io:**
  - separate code, data, demo and story;
  - Masar never uses `memory_bridge` or `cs_*`;
  - "Dubai-io created Masar" may be claimed **only** with the build-time receipt (§3.10).
- **Originality:**
  - Don't present the five example repos as Masar's output.
  - Social-CMO is never named.
  - stickerloom only after the D6 lineage check ("emoji-bank" tokens).
  - Re-implement patterns inside `apps/masar/`.
  - Send the organiser email (§10.1).

---

## 6. Delivery plan

### 6.1 Critical path to January

| Dates | Work | Gate |
|---|---|---|
| **11–12 Dec** | Founder records D29; sends the organiser email; pins the HAV source revision | D29 recorded |
| **11–13 Dec** | **HAV scrub:** remove `Plan/audio/*` and **purge it from history**; repoint the voice compose at a consented non-royal voice (or text-only); remove "government fleet", Maktoum/"Royal Protocol" fixtures and the Gmail address; README/ARCHITECTURE "for fleet operators"; drop the phase 03 references or commit the file | `git ls-files "Plan/audio/*"` empty; `git grep -n -i -E "government fleet\|maktoum\|royal\|sheikh\|dubai police\|bin rashed\|gmail\.com"` returns zero or reviewed hits |
| **12–14 Dec** | **Import** a clean snapshot to `apps/masar/` (D28) with its own `.env.masar`, DB, compose project and port (not 8000). Add an **isolation guard**: `git grep -n -E "memory_bridge\|temporal_note\|cs_users\|app\.identity\|:8040" -- apps/masar` must be empty; a `cs_*` token as fleet credential is rejected | Clean start command documented |
| **13–16 Dec** | Demo DB: restore the dump → `alembic upgrade head` (0053) → `reset_demo.py`, no routing seed. Rehearse 3 EN turns + 1 AR turn twice with identical numbers (cache bypassed once, hit once). Proposal → confirm writes exactly one audit row; replay is idempotent; changed body → 409; stale → clean message; viewer masked with no Confirm. Add 1–2 **manager-only** policy docs so the role filter is visible | Every §6.3 functional check passes twice |
| **14–16 Dec** | **Copy:** rewrite `application.md`, deck and summary to the new identity; 110 templates and 50 revisions; LangGraph "opt-in"; policy RAG "FTS"; phase 03, route wizard and Arabic TTS in **roadmap tense**; drop unmeasured numbers ("~80%", "316,953", "sub-second") unless there is saved command output; "Functional MVP" | Claims table all verified |
| **16 Dec decision** | If every gate above is green: do **Option B** (16–18 Dec) — `PackManifest` + 3 manifests (fleet shipped, petty cash shipped only if rehearsed, base obligations preview) + read-only **Company and packs** screen for Demo Water Co. + drift test. Otherwise A only | Founder go/no-go |
| **18 Dec** | Internal checkpoint: rough footage | — |
| **20 Dec** | **Cut line**: anything not green twice is out | — |
| **22–26 Dec** | Record; deck; summary report; 390 px EN/AR screenshots with no RTL breaks | — |
| **~30 Dec** | Submit (exact day unpublished; ask the organisers) | — |

### 6.2 January video (2:30): "Back on the road, by the rules"

Persona: fleet manager at **Demo Water Co. (synthetic)**. A `Synthetic data` badge is shown throughout.

| Time | Beat | Notes |
|---|---|---|
| 0:00–0:10 | *(Option B only)* Company card: "Demo Water Co. · 18 trucks · 2 sites · Packs: Fleet, Petty cash, UAE obligations (preview)" | — |
| 0:10–0:20 | Hook | "A truck fails inspection at 7am. Its driver has a shift at 8." |
| 0:20–0:50 | **Ask** | Which vehicles are off the road this week, and who drives them? Step pills, table, KPI; hover shows template + `as_of` |
| 0:50–1:08 | **Policy** | The answer cites *Vehicle assignment eligibility and comparable stock* |
| 1:08–1:16 | **Arabic** | The same question by voice (Whisper); Arabic text answer citing the AR doc. **No Arabic TTS** |
| 1:16–1:52 | **Propose → confirm** | Picker → proposal card (before/after, read-back) → tap Confirm → audit row → email to an `@example.com` inbox |
| 1:52–2:12 | **Safety proof** | Stale data (re-propose) **or** viewer persona (masked, no Confirm), whichever passes rehearsal |
| 2:12–2:24 | Roadmap card | "Next: describe your company, and Masar picks and installs its packs; company memory; obligations calendar; live tracking." |
| 2:24–2:30 | Close | Masar · مسار — "Your company's operations, proposed, approved and audited." |

**Cut from January:** route wizard; OSRM-dependent maps (unless healthy, with OSM attribution); dashcam; engine switch; Arabic TTS; tool and template counts; any selector or live install.

### 6.3 January checklist (all must pass before recording)

- **Eligibility:**
  - audio purged;
  - consented voice or text-only;
  - scrub grep clean;
  - "for fleet operators";
  - nothing deployed and nothing that gives a client rights;
  - organiser email sent.
- **Isolation:**
  - grep guard empty;
  - own `.env`, DB and port;
  - `cs_*` token rejected;
  - fleet starts with no personal services running.
- **Runtime:**
  - demo DB at `0053`;
  - `/api/v1/health` reports PostGIS and pgvector;
  - Whisper healthy;
  - `AGENT_ENGINE=legacy`;
  - cache warm *and* tested cold.
- **Functional** (twice, identical results):
  - 3 EN turns + 1 AR turn;
  - policy cites the correct doc in EN and AR with the exact spoken Arabic phrasing;
  - manager-only doc hidden from the viewer;
  - exactly 1 audit row per confirm;
  - idempotent replay;
  - 409 on a changed body;
  - stale precondition fails cleanly;
  - viewer masked with no Confirm;
  - cached manager answer never served to the viewer;
  - email only to `@example.com`;
  - voice confirm rejected for anything other than `reassignment`.
- **Gates:**
  - `python scripts/dev.py test` green, or known failures listed;
  - `npm run test:unit`;
  - `scripts/question_bank_check.py`;
  - every figure in the narration has saved command output;
  - local `/code-review` run on the import branch.
- **Option B only:**
  - `PackManifest` tests (happy path + failure path);
  - drift test;
  - company card fields all labelled `Demo data` with provenance.

### 6.4 March semi-final milestones

| # | Milestone | Acceptance |
|---|---|---|
| M1 | `tenant_id` everywhere + real org/role auth | Cross-tenant read attempt fails closed (test); 2 synthetic companies side by side |
| M2 | Packs: `PackManifest`, registry, drift tests; fleet + petty cash as packs; departments as data | Fleet behaves the same after the move (same golden answers); drift tests green |
| M3 | Intake → company model (one question round; licence PDF extraction) | ≥95% field accuracy on 10 synthetic licences; every field has provenance |
| M4 | `select` + approval card + install with plan hash | On 20 labelled company descriptions: right pack in the top 3 ≥ 90%; MD-03 test: ≥95% binding, 100% structure, ≤10 min |
| M5 | UAE base pack + obligations calendar through the outbox | 100% of rows have source + `as_of`; reminders deduplicated; quiet hours respected |
| M6 | **Company memory** instance (owner = company) | Context pack p95 < 150 ms; department scope filter test; a second company cannot recall the first company's facts; no sensitive-category facts from synthetic staff notes |
| M7 | Operations review (find → verify → rank → post) + approval policy in observe mode | Caps respected; "already known" items not re-raised; observe mode logs would-be decisions |
| M8 | Improvement loop v1 | One rejected-then-revised cycle with the 3-part log; the change was judged by the base version's evals |
| M9 | Factory: one new pack (`inventory.stock`) with a receipt | Receipt shows source revision, tests, Code Review check, approval, hash |

### 6.5 May final (fully working, live)

- A judge gives a two-line company. Masar shows ranked packs + gaps → approval card → install with seed → one workflow (ask → proposal → confirm → audit) → one cross-pack proposal → one Arabic turn.
- Evidence: 2–3 months of outcome logs from synthetic companies; a second vertical (retail).
- From the 10 Dec review's May deferral list, each only through its gate:
  - route planning (wizard + `propose_route_plan`, 0 wrong numbers on the 20-question EN/AR set, pyvroom on the demo machine);
  - live ops (replayed synthetic day, then Traccar);
  - pgvector policy RAG with an Arabic recall eval;
  - LangGraph as default (only if the rehearsal is green twice).

### 6.6 Cut order if time runs out

**March:** M9 → M8's revision cycle → MCP interface → M4's selector (keep a fixed company → pack map).

**January:** Option B → Arabic turn → safety-proof beat.

---

## 7. Validation and metrics

| Stage | Metric | Bar |
|---|---|---|
| January | Time-to-audited-assignment on a fixed synthetic case set (dated run, n stated) vs a labelled manual estimate | Reported with denominator and date |
| January | Ineligible assignments blocked; stale and role-denied confirms rejected | 100% |
| March | Intake field accuracy; pack selection top-3; instantiation (MD-03) | ≥95%; ≥90%; 95% / 100% / ≤10 min |
| March | Pack evals (golden + holdout) | ≥ pass bar per manifest |
| March | Memory: recall@5 on a company question set; tenant isolation; sensitive gate | Recall reported; isolation 100%; 0 sensitive leaks |
| May | Outcome log completeness; proposals accepted, rejected, revised | Every version has an outcome or is `unevaluated`/`retired` |

Also run MD-07's guard: add a **second, unannounced pattern** to the synthetic data, so the demo is not tuned to one injected pattern.

---

## 8. Risks

| # | Risk | Severity | Mitigation |
|---|---|---|---|
| R1 | 19 days; scope creep | High | §6.1 gates; Option B only if green on 16 Dec |
| R2 | Prior use / "taken from an existing repository" (HAV client history, public repos) | High | Organiser email; re-implement; receipts; never present the repos as Masar output |
| R3 | No measurable value on screen | High | One dated metric (§7) |
| R4 | Seen as a rival to Chamber AI Hub | Med | Complementary positioning |
| R5 | Cross-domain couplings are weak (MD-02) | Med | Start with fleet maintenance ↔ fuel/petty cash (already in HAV data); validate with one real operator per pack before `shipped` |
| R6 | "Self-improving" can't be checked | Med | 3-part log; previous-version line on the card; rejected-then-revised cycle |
| R7 | Compliance dates stale or wrong | Med | Source + `as_of` + review date; abstain if stale; never file |
| R8 | Malicious or poisoned skills | Med | First-party signed packs; `allowed-tools`; no third-party install |
| R9 | Cloud model data residency | Med | Local first; cloud only on synthetic data |
| R10 | Entries bleed into each other | Med | Separate code, data, demo and story; isolation guard |
| R11 | Social-CMO political or royal content reaches contest material | High | Never named, never imported |
| R12 | **Company memory leaks staff personal data or crosses tenants** | High | Separate instance; owner = company; department scopes; sensitive gate; person hypotheses off; isolation tests (M6) |
| R13 | Orca/Hermes version churn | Low (build time only) | Pin versions; factory is not on the demo path |
| R14 | Cold start (no history) | Med | Synthetic seed per pack; memory starts empty and says so |
| R15 | `pyvroom` missing on the Windows demo PC | Med | Routing out of January; Docker/WSL for May |
| R16 | Review billing through an employer organisation | Med | Personal plan or local `/code-review` |
| R17 | Proposal spam | Med | MD-05 anti-noise caps + "already known" |
| R18 | `unevaluated` deadlock | Low | `retired` escape hatch |

---

## 9. Founder decisions (draft D29)

| # | Decision | Recommendation |
|---|---|---|
| D29-1 | Masar's identity | "Sets up and runs a Dubai company's operations agent; fleet is the first pack." Supersedes D24's Business part |
| D29-2 | Code home | `apps/masar/` only; no imports from Dubai-io; copy contracts as docs |
| D29-3 | January scope | **A**, plus **B** only if green by 16 Dec |
| D29-4 | Reference repos in contest material | None by name. Social-CMO excluded. stickerloom only after the D6 lineage check |
| D29-5 | Organiser email | Send now (§10.1). **Fallback** if reuse is refused: enter an original, cleared workflow built inside `apps/masar/`, with HAV as a design reference only (§11.1 #1) |
| D29-6 | Word "builder" | Drop from product copy |
| D29-7 | Company memory | Separate `temporal_note` instance, owner = company, used as a service; business topic tree through a contract request to apps/memory |
| D29-8 | Pack factory | Orca/Hermes + Code Review + Approvals at **build time only**; receipts; personal-plan billing |
| D29-9 | Canon wording | `application.md`: "zero personal memory; company memory only". PLAN LATER items (harness phases, civic RAG, Arabic RTL) scoped to Dubai-io. ARCHITECTURE §7 line on `memory_bridge` reworded: "Dubai-io and Majlis; Masar never calls `memory_bridge`, `identity` or the Dubai-io `temporal_note` instance" |
| D29-10 | Contest registration | Change the industry field from *Transportation & Mobility* to match D29-1 before submission (R20) |

**Still owed by the founder** (from the 10 Dec review):
- HEAD SHAs for the routing and QuerySpec branches;
- whether `0053` is applied on the demo DB;
- a run log of `agent_questions.py --investor-demo` and `dev.py test`;
- the Habibi-TTS licence and the consent of the replacement voice;
- confirmation of the per-vehicle pricing assumption.

---

## 10. Appendices

### 10.1 Email to the organisers (draft)

To: `createaiagents@dubaichamber.com`
Subject: Eligibility question before submission (Business category)

> Dear Create AI Agents team,
>
> Before we submit, we'd like to confirm three eligibility points for our Business entry:
> 1. Our agent builds on software we wrote ourselves earlier. It was demonstrated to one organisation, but never adopted, deployed or transferred to it. May we submit an agent built on that earlier code of ours, with all third-party and prior-client material removed?
> 2. We own several public repositories with related ideas. May we use them as design references for the submitted agent, or reuse code from them?
> 3. Your rules allow existing businesses to propose "a new AI Agent solution or capability". Does a new company-setup and improvement capability, built over an earlier operations module of ours, qualify under that clause?
>
> Thank you,
> [Name], [registration email]

### 10.2 `REVIEW.md` for pack pull requests (draft)

```markdown
# Review rules for Masar packs
Report as Important:
- A tool named in pack.yaml that is not registered, or a registered tool missing from pack.yaml.
- A view that exposes a column listed under pii without masking for the listed roles.
- An obligation without `source` and `as_of`, or a date with no regulation reference.
- Any model-generated SQL, HTML, URL or executable payload; SQL must be a parameterised template.
- Any status set to Filed/Paid/Renewed/Registered/Confirmed without an evidence path.
- Any query or memory call without tenant scope.
- Any write to company memory of family, health, faith or other sensitive categories.
- Any import of memory_bridge, cs_*, app.identity, or the Dubai-io temporal_note endpoint.
Report at most five Nits. Skip fixtures/ and generated files except seed invariants.
```

### 10.3 Where the details live

- Evidence, market and sources: Appendix C below.
- January test detail and OSS map: `git show fd6bb96:docs/reviews/masar-claude.md`.
- Portfolio rules and the build-receipt idea: `git show fd6bb96:docs/reviews/portfolio-codex.md`.
- Memory engine contract: `apps/memory/CLAUDE.md`, `apps/memory/src/temporal_memory/models.py`.
- HAV runtime: `HHAV - His higness agentic vehicles/` (`backend/app/proposals/`, `authz/`, `agent/`, `petty_cash/`).

---

## 11. What the other models added (DeepSeek, Muse Spark, GPT-6)

Three founder-supplied reports (11 Dec) answered the same question. Read and compared on 11 Dec.

### 11.1 Adopted: these amend the sections named

| # | Addition | Source | Amends |
|---|---|---|---|
| 1 | **Eligibility fallback:** if the organisers refuse reuse of earlier code, enter an original, cleared workflow built inside `apps/masar/` and keep HAV only as a design reference. Track the origin of voices and model weights too | GPT-6 | §5, D29-5 |
| 2 | **Per-tenant lockfile.** Pack upgrade or swap is a diffed install plan with parity checks (units, locations, timing) and a rollback, never a silent update. In-flight jobs finish on their pinned revision. A completed external effect is *reconciled*, never "undone" | DeepSeek, GPT-6 | §3.6, M2, M4 |
| 3 | **Approval and receipt binding:** an approval binds tenant + action digest + approver + data revision + policy revision + `expires_at`. Receipt status includes `unknown`. Dispatch at most once through a transactional outbox; check an uncertain provider response before any resend | DeepSeek, GPT-6 | §3.7, §3.12 (rules 1, 6) |
| 4 | **Manifest effect classes** `read · draft · reversible_write · external_side_effect · financial`. A pack's required permissions must fit within the tenant's grants | DeepSeek | §3.4 |
| 5 | **UAE coverage ledger** per authority: `confirmed · partial · stale · unavailable`. Show "Evidence missing" instead of a green badge. "Arabic prevails": link the official Arabic text and label translations unofficial. A jurisdiction gate before any answer. No legal advice. **The agent never invents licence names or requirements** (D27 rule). Third-party fee figures are never hard-coded | DeepSeek, Muse Spark, GPT-6 | §4 |
| 6 | **Official sources to fetch for the base pack:** DET activity search; National Economic Register; u.ae licence directory; DET **Free Zone Mainland Operating Permit** (check it before treating a free-zone licence as mainland evidence); DMCC rules; Dubai Municipality; MoIAT conformity; FTA; MOHRE; ADGM data protection | GPT-6 | §4 |
| 7 | **Benchmarks:** (a) Masar vs manual setup vs a general coding agent on the same brief and fixtures (completion, corrections, cost, time); (b) pack selection must **beat a lexical baseline**, with its wrong-pack rate reported; (c) Arabic recall | DeepSeek, GPT-6 | §7, M4 |
| 8 | **Tenant isolation suite:** pooled connections, revocation mid-run, restored backups, Postgres row-level security with non-owner roles. Cache and retrieval keys include tenant + access revision + locale + corpus revision. Re-check authorization when a citation is opened. Invalidate indexes when access changes | DeepSeek, GPT-6 | M1, M6, §3.5 |
| 9 | **Reuse more from regulense and stickerloom:** UAE PII redaction (Emirates ID `784-…`, +971 phones) and the injection screen tuned so compliance questions still pass; supersession runs over the complete document list. From stickerloom: *technical* gates are always final, *judgement* gates can be overridden with a recorded reason; an offline fake provider for demos | Muse Spark | §3.4, §3.13 |
| 10 | **Intake data profiling:** grain, units, join coverage, duplicates; values from a sample stay *provisional*; extraction cites the source span. Operating variants, e.g. owned fleet / outsourced delivery / pickup only; for water, manufacturing vs importing vs distributing | GPT-6, Muse Spark | §3.3, M3 |
| 11 | **Improvement hygiene:** evaluate dismissed and edited proposals offline; canary release with held-out replay; a tenant's learning stays local unless that tenant permits sharing | GPT-6 | §3.9 |
| 12 | **CI per pack:** a fresh install *and* an upgrade from the previous version | GPT-6 | §3.4 drift tests |
| 13 | **Demo hardening:** one no-signal or seeded-counterexample case (the agent correctly proposes nothing); for water, a lot-on-hold gap and unmatched petty-cash receipts; a "regenerate a reference system from a brief" receipt beat (March) | DeepSeek, GPT-6 | §6.4, §7 |
| 14 | **Orca/Hermes cautions:** invited users act with the bot owner's access; ACP `.hermes.md` and shared-gateway identity issues (Orca PRs 45260, 47179); log what crosses the cloud relay. Start the factory trial only after the second-pack fixture exists | GPT-6 | §3.10, M9 |
| 15 | **Shopify (retail pack):** pin the API version, verify webhooks, read-only scopes first | GPT-6 | §1.3 retail persona |
| 16 | **New risks:** R19 "complexity repeats the client's earlier rejection" (keep January to one flow); R20 the contest registration's industry field still says *Transportation & Mobility* | DeepSeek, Muse Spark | §8, D29-10 |

### 11.2 Disagreements and the call made here

| Topic | Other report(s) | This plan's call |
|---|---|---|
| Company memory | DeepSeek, GPT-6: no `temporal_note`; keep company context in Masar-owned tenant records | **Both.** Facts, domain data, audit and outcomes stay in Masar-owned tenant tables (§3.2). The separate `temporal_note` instance holds only *learned* knowledge (decisions and reasons, history, hypotheses), as the founder asked on 11 Dec. If D29-7 is rejected, memory falls back to a tenant-table "decision log" |
| Code home | DeepSeek, GPT-6: wrap HAV through an adapter in a separate deployment | **Import to `apps/masar/`** per D28. If the organisers refuse reuse, the eligibility fallback (11.1 #1) applies |
| January scope | DeepSeek: workspace shell + registry page + a second pack "if green". GPT-6: a retail switch if both run | **Option A, plus B only if green on 16 Dec** (§6.1). Every review warns about scope, and the client already rejected the app as "too complex" |
| Lead demo company | GPT-6: retail first, then water | **Water first**: fleet and petty cash already exist in HAV. Retail is the second vertical (March/May) |
| Build now? | Muse Spark: "the shift FAILS as build-now" | Agreed for January: only the story and an optional screen change. Building starts after D29 |
| Porting harness seams (`lab/skills`, `actions.py`) | Muse Spark | Copy the *contracts* as docs, never import (D15, D16, zero personal memory) |
| Social-CMO as a reuse source | Muse Spark | Pattern only, never named (C.2) |
| Video length | DeepSeek: 2:40 | 2:30 (either fits; no published limit) |

### 11.3 Facts from these reports that are not yet verified (do not use until checked)

- Licence types (industrial, commercial, professional, e-trader, dual, instant, SME, Intelaq), Ejari cost, late-renewal and expired-trading penalties, the 3-month Corporate Tax registration window with an AED 10k penalty, the 60-day UBO deadline: **third-party figures, no official URL** (Muse Spark).
- WPS "85%" threshold and UBO 25%: no source (DeepSeek).
- MoF e-invoicing guidelines (Nov 2026): no URL.
- Clairic Flash on Workers AI is a research preview (sourced by GPT-6); UAE residency still unverified.

---

## Appendix C: Evidence and sources

### C.1 Market

| Product | What it does | Gap Masar fills |
|---|---|---|
| **Chamber AI Hub** (Dubai Chambers, 26 Oct 2026) | 22 ready-made agents across compliance, procurement, operations, finance, sales, HR and logistics. Sandbox, admin portal, UAE-hosted, AR/EN, free credits then usage-based. Target: 100 agents, 295,000+ companies. **Run by the contest organiser** | A generic catalogue: no company-specific model, no improvement from the company's own outcomes, no published way to submit agents |
| Symphony by Wix (11 Aug 2026) | Coordinator "Maestro" + specialist agents; agent payments through Stripe Link (Oct 2026) | Global SMB product; no UAE obligations; pre-built templates |
| Paperclip (MIT, about Mar 2026) | "Human control plane for AI labour": org chart, budgets, governance over any agent runtime | An engine only; Masar copies the org chart and budgets |
| Sintra, Marblism | "AI employees" sharing one business profile | Marketing and inbox work; no operations data or audit |
| Frappe/ERPNext + Caffyne, ERPSmith | DocTypes give every entity a REST API automatically; AI creates DocTypes after a confirm step | Needs ERPNext. Shows that typed metadata makes generation safe |
| Invest in Dubai (DBLC) | Agentic features announced for end-2026; licence "within five minutes" | Company formation, not operations; live status unverified |
| Digital Dubai / Dubai AI | Agents complete government services for residents | Residents, not companies; rule 5 (no government look) |

**Why now:**
- E-invoicing phases in 2027.
- Small Business Relief must be elected, now to 2029.
- WPS Resolution 340/2026.
- Dubai Chambers training 14,000 companies in agentic AI.
- New federal AI and data authority (14 Jun 2026).

### C.2 The five reference repos (what they really are)

| Repo | What it is | Flags |
|---|---|---|
| schemasmith (public) | Use case → closed Pydantic spec → plan + SHA-256 hash → apply; archives instead of dropping; generic CRUD, workflow, reports; 164 test functions | No tenant scope; limits of 20 entities, 30 fields, 12 states |
| regulense (public) | UAE health-regulation Q&A (DHA, DoH, MOHAP); version in force from printed footers; hybrid search; confidence tiers; abstains | Inline citations enforced only by the prompt; add a server-side check before claiming "no citation, no answer" |
| agentic-assisstance (public) | Charity-grant Q&A (not a business builder); QuerySpec + compiler + `unsupported` mode; 109-question golden set + 20 holdout | `case_truth.severity` uses health conditions (rule 9 if reused) |
| stickerloom (public, MIT) | Prompt → verified Telegram sticker pack; 44 checks (31 block, 13 warn); gates G1–G5; ticket-first jobs | Uses "emoji-bank" tokens, a term in PLAN.md's NEVER item on the contested sticker Builder (D6). Check lineage before naming it |
| Social-CMO (private) | Instagram comment moderation for Gulf public-figure accounts (`ruler_attack` category), not a CMO agent | **Never name or import**: T&C 2.5, commenters' personal data |

None was produced by Masar; never present them as Masar output (rule 1, T&C 10.4).

### C.3 Tools checked

| Tool | Facts | How Masar uses it |
|---|---|---|
| `pydantic.dev/models` | A registry of 226 **LLMs** (not schemas); REST + OpenAPI + MCP (`select_models`, `search_models`, `get_model`, …); `select` = task description → up to 5 ranked models with reasons; limit of 10 calls a day per IP | Copy its shape for the pack registry (§3.5); use it to pick models per department (§3.11) |
| `clairic-flash` | Cloudflare, a 9B Qwen3.5 fine-tune, Apache-2.0, 18 Nov 2026; fills typed fields from text or up to 4 PDF pages; $0.10 per 1M input tokens; Workers AI only | Possible licence-PDF extraction; UAE residency unverified |
| Pydantic AI v2.80.0 (8 Dec 2026, security release) | Typed outputs, toolsets, MCP, durable execution (Temporal, DBOS, Restate, …) with human approval, evals | Candidate for new packs after May |
| Agent Skills (`SKILL.md`) | Open standard, donated to the Linux Foundation AAIF in Oct 2026; 70+ platforms | Skill format inside packs |
| Orca (`stablyai/orca`) | Bot fleet on the owner's Claude Code/Codex/Grok subscriptions; per-bot soul and memory files; worktrees; cloud relay | Build-time factory only (§3.10) |
| Hermes `conductor` (Nous Research) | Leads coding agents incl. Orca terminals; approval before each start or steer; logs in `~/.conductor` | Build-time briefs only |
| Claude Code Review + Approvals | Find → verify → rank → post; Important / Nit / Pre-existing; rules from the base branch; `approvals.yml` with seats and observe mode; Team/Enterprise, usage-billed; local `/code-review` on any plan | Factory gate (§3.10) + operations-review pattern (§3.7) |
| Research | ACE (ICLR 2026): small incremental playbook edits beat rewrites (+10.6% on agents). Tool RAG: hybrid retrieval, 3–5 tools per step | §3.9, §3.5 |

### C.4 Not verified

- Petty-cash demo readiness.
- HAV tests on the demo PC.
- Whether the agentic Invest in Dubai is live.
- Whether Chamber AI Hub accepts third-party agents.
- Emiratisation counts for 20–49 staff.
- PDPL executive regulations.
- stickerloom lineage.
- Workers AI residency.
- The exact January submission day.
- Judging weights.

### C.5 Sources

- **Market:**
  - [Chamber AI Hub (WAM)](https://www.wam.ae/en/article/17hu2lh-dubai-chambers-launches-world’s-first-chamber-led) · [tbreak](https://tbreak.com/dubai-chamber-ai-hub-22-assistants-100/) · [Euronews](https://www.euronews.com/2026/11/18/dubais-businesses-gain-an-ai-workforce-on-demand) · [14,000 companies](https://cd1.mediaoffice.ae/en/news/2026/september/01-09/dubai-chambers-launches-agentic-ai-training-for-14000-member-companies)
  - [Wix Symphony](https://www.globenewswire.com/news-release/2026/08/11/3342741/0/en/index.html) · [Paperclip](https://raw.githubusercontent.com/paperclipai/paperclip/master/README.md) · [Frappe agentic thread](https://discuss.frappe.io/t/frappe-erpnext-is-the-perfect-meta-framework-for-agentic-harness/164654) · [Invest in Dubai AI](https://www.khaleejtimes.com/business/invest-in-dubai-platform-ai-revamped-get-licence-17-seconds) · [Digital Dubai at GITEX 2026](https://mena.entrepreneur.com/business-news/gitex-global-2026-digital-dubai-unveils-ai-agents-that-complete-government-tasks-on-residents-behalf)
- **UAE:**
  - [E-invoicing (ACCA)](https://abmagazine.accaglobal.com/global/articles/2026/feb/practice/uae-s-e-invoicing-deadline-approaches.html) · [Sovos](https://sovos.com/vat/tax-rules/uae-e-invoicing/)
  - [MoF Small Business Relief to 2029](https://mof.gov.ae/en/news/ministry-of-finance-announces-extension-of-small-business-relief-for-corporate-tax-purposes-until-31-december-2029/) · [FTA simplified returns](https://tax.gov.ae/en/media.centre/news/fta.confirms.taxable.persons.eligible.for.the.small.business.relief.must.submit.simplified.corporate.tax.returns.within.prescribed.legal.deadline.aspx)
  - [WPS 340/2026 (EY)](https://www.ey.com/en_gl/technical/tax-alerts/uae-introduces-enhanced-wage-protection-system-effective-1-june-2026) · [Emiratisation (u.ae)](https://u.ae/en/information-and-services/jobs/Sector-of-employment/employment-in-the-private-sector/emiratis-employment-in-private-sector) · [MoET AML Circular 2/2026](https://www.moet.gov.ae/documents/20121/4623913/MoET+AMLCFT+Department+-+MoET+AML0022026.pdf)
  - [PDPL status (Cyble)](https://cyble.com/blog/saudi-and-uae-cyber-compliance-2027/) · [AI and Data Authority](https://mediaoffice.ae/en/news/2026/june/14-06/mohammed-bin-rashid-approves-establishing-artificial-intelligence-and-data-authority)
  - [DUL](https://www.investindubai.gov.ae/en/dubai-for-business/dubai-unified-license) · [Dubai Pulse licences API](https://www.dubaipulse.gov.ae/organisation/ded/service/ded-licenses) · [National Economic Register](https://u.ae/en/information-and-services/business/important-digital-services/national-economic-register)
- **Technical:**
  - [pydantic.dev models](https://pydantic.dev/models/) · [clairic-flash](https://pydantic.dev/models/list/clairic-flash/) · [Pydantic AI](https://pydantic.dev/docs/ai/) · [Pydantic AI releases](https://github.com/pydantic/pydantic-ai/releases)
  - [Agent Skills → AAIF](https://www.anthropic.com/news/donating-agent-skills-to-the-agentic-ai-foundation) · [ACE](https://arxiv.org/abs/2510.04618) · [Semantic Tool Discovery](https://arxiv.org/abs/2603.20313) · [Red Hat Tool RAG](https://next.redhat.com/2025/12/05/a-practical-approach-to-smart-tool-retrieval-for-enterprise-ai-agents/)
  - [Orca bot orchestration](https://www.greptile.com/grepository/stablyai/orca/docs/bot-orchestration) · [Hermes conductor](https://hermes-agent.nousresearch.com/marketplace/conductor) · [Claude Code Review](https://code.claude.com/docs/en/code-review)
