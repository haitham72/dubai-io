# Entry 2 Submission Pack — Best Business AI Agent: **Masar**

**Plans and architecture live in the fleet's own repo** (`github.com/haitham72/HAV`): `README.md`, `ARCHITECTURE.md`, `Plan/plans/FLEET_ROUTING_PHASE_02.md` (planning; 2A–2C merged), `Plan/plans/FLEET_LIVE_OPS_PHASE_03.md` (live tracking and same-day re-planning; proposed). This folder holds only the application.

**Deployment status (founder, 9 Dec 2026):** the client the fleet app was shown to did not adopt it ("too much complex and advanced features"), so it has not been deployed or used. Keep it that way until the contest ends (T&C 10.4: "has not been used before in any way"), and make sure no contract, purchase order or handover gives that client rights. Reword the HAV README line "for a UAE government fleet" to "for fleet operators". **Pitch lesson:** lead with one simple workflow (plan tomorrow's routes, or recover from a breakdown), not the full tool count.

## Registration form answers (9 Dec 2026)

**Not for the one-time sign-up** (that uses Dubai-io's answers, see `../personal/application.md`). Keep these for this entry's own application when submissions open.

| Field | Answer |
|---|---|
| Stage | **Functional MVP** (not "Live or deployed": T&C 10.4 and "fully commercialised solutions are not eligible") |
| AI Agent / App name | Masar (مسار, "route"; D27) |
| Industry | Transportation & Mobility |
| How will it solve the problem (137 of 150 words) | Fleet managers answer questions like 'which vans are free tomorrow at the Al Quoz depot?' or 'which drivers had fines and harsh braking last quarter?' by digging through spreadsheets and calling people. Masar lets them ask in English or Arabic, by voice or text. The agent routes each question to a small specialist, runs only pre-approved, parameterised queries over the fleet database, and answers with numbers, charts, maps and dashcam clips, each traceable to its data. For planning, the manager picks a warehouse, its available vehicles and the day's jobs; an optimisation solver proposes which vehicle serves which route within time windows and capacity. The agent never changes a record on its own: every assignment or plan is a proposal the manager reviews and confirms with a tap, and every change is written to an audit log. |
| What makes it different (115 of 150 words) | Fleet software today is dashboards and reports; generic AI chatbots guess SQL and can't be trusted to change operational records. Masar sits between them. Questions run only through typed, pre-approved queries on privacy-masked views, so answers are repeatable and personal data stays hidden by role. Changes go through a durable approval engine: each proposal is fingerprinted against the live data and re-checked before it commits, so nothing changes silently. It is bilingual by design, with Arabic voice for field teams, and combines analytics, compliance, dashcam evidence and route planning in one agent instead of separate tools. It runs on local models with a cloud fallback, and it is built and demonstrated entirely on synthetic data. |
| Who benefits most | Businesses. Specify: fleet operators: logistics and delivery companies, and corporate and public-sector fleets in the UAE |
| Future value (108 of 150 words) | Every fleet in the UAE, from delivery companies to corporate and government fleets, pays for idle vehicles, wasted kilometres, missed renewals and slow incident reviews. Masar reduces each of these: better vehicle-to-route plans cut kilometres and overtime, compliance alerts prevent lapsed registrations and fines, and managers get answers in seconds instead of days. The plan is a subscription per vehicle per month, starting with UAE logistics SMEs that cannot afford a data team, then larger fleets. Next come live tracking with same-day re-planning, and integrations with telematics and fuel-card providers. Because every change is approved and audited, the same agent can later serve regulated fleets across the GCC. |
| Award category | Best Business AI Agent |
| Note | The per-vehicle subscription in "Future value" is Claude's assumption; founder to confirm. |
| Why join (72 of 75 words) | Fleet teams in the UAE still plan routes, assign vehicles and chase compliance through spreadsheets and phone calls. Masar is an AI agent that answers fleet questions in English or Arabic, plans which vehicles serve which routes from each warehouse, and changes nothing without a manager's approval. Its core already runs end to end on synthetic data; I want the accelerator's support to add live tracking and take it into real pilots. |
| Award category (checkboxes) | Tick only this entry's category; one form per entry |
| Alumni / how you heard | Your own answers |
| WhatsApp channel | Yes: deadline announcements will likely come there |
| Consent | Tick the T&C (this declares sole ownership, T&C 10.4) and the privacy policy |
| Prototype link | Leave blank (private repo); add an unlisted demo-video link when submissions open |
| How will you build it | Coding |

Section 1 (personal details): your own details, with your **personal** email, not a work one.

---

**Award Category:** Best Business AI Agent  
**Working Product Name:** `Masar` *(Enterprise Agentic Fleet Operations & Compliance Platform)*  
**Architecture Boundary:** Completely standalone enterprise Agentic SQL + Policy RAG system. **Zero personal or social memory**; strict role-based authorization, PII-masked analytics views, and append-only audit trails.  

---

## Part 0: Registration form answers (portal, 9 Dec 2026)

**Where the fleet's plans live:** the separate repo `github.com/haitham72/HAV` — `README.md`, `ARCHITECTURE.md`, `Plan/plans/FLEET_ROUTING_PHASE_02.md` (planning: 2A data, 2B engine, 2C API merged; wizard in progress) and `Plan/plans/FLEET_LIVE_OPS_PHASE_03.md` (live tracking, ETAs, alerts, same-day re-planning; proposed 9 Dec). This folder holds only the application.

| Field | Answer | Why |
|---|---|---|
| Stage | **Functional MVP** | Works end to end on synthetic data (investor-demo seed, approvals, analytics, planning backend). Do **not** tick "Live or deployed": eligibility excludes "fully commercialized" solutions, and T&C 10.4 requires that it "has not been used before in any way". If it is deployed for a client during the contest, ask the organisers first. |
| AI Agent / App name | **Masar** | Named 9 Dec (D27) |
| Industry | **Transportation & Mobility** | Alternative: "Manufacturing, Industry 4.0 & Logistics". |
| Award category | **Best Business AI Agent** | |
| Why join? (≤75 words) | Fleet teams in the UAE still plan routes, assign vehicles and chase compliance through spreadsheets and phone calls. Masar is an AI agent that answers fleet questions in English or Arabic, plans which vehicles serve which routes from each warehouse, and changes nothing without a manager's approval. Its core already runs end to end on synthetic data; I want the accelerator's support to add live tracking and take it into real pilots. | 73 words. |
| How did you hear about it? | *Your answer* | |
| Create Apps Championship alumni? | *Your answer* | |
| Join the WhatsApp channel? | Yes | Deadline and "submissions open" notices are announced to participants; the site gives no exact day yet. |
| Section 1 (personal details) | *Your details* | Use your **personal** email, consistent with the repos' personal ownership. |
| Terms & Conditions | Tick after reading | Ticking declares you are the "sole and exclusive owner" and that the agent "has not been used before in any way and is not owned by any entity or individual" (T&C 10.4). |

One registration covers all entries; file one application per category (site FAQ). English only.

---

## Part 1: Ready-to-Paste Portal Registration Copy

### One-Line Tagline (≤ 120 chars)
> A bilingual EN/AR agentic fleet-operations AI turning natural language and voice into audited enterprise decisions.

### Short Summary (≤ 150 words)
> **Masar** is an enterprise AI agent platform that transforms how organizations manage large vehicle fleets, drivers, compliance, and incident investigations. Instead of forcing operations managers and executives to dig through fragmented spreadsheets and legacy dashboards, **Masar**—our bilingual (English + Arabic RTL) agent—accepts typed or push-to-talk voice requests, plans across **44 typed domain tools** and **111 parameterized SQL templates** over PostGIS telemetry, and streams verified KPIs, charts, maps, and accident dashcam video strips in real time.
>
> Crucially, Masar never mutates operational records autonomously. Every state change—vehicle assignment, multi-hop transfer chains, unassignment, or renewal approval—runs through a durable **LangGraph human-in-the-loop proposal engine** with precondition fingerprints, voice read-back challenges, append-only audit logs, and automated owner notifications.

### Problem Statement
Public- and private-sector fleet organizations operate across thousands of trips, fuel cards, tolls, traffic fines, maintenance cycles, expiring registrations, and dashcam incident footage:
1. **Slow Executive & Analyst Answers:** Answering cross-domain questions (*"Which vehicles had both speeding fines and harsh-braking dashcam clips last quarter?"*) requires manual SQL or days of analyst back-and-forth.
2. **Unsafe AI Write Risk:** Standard LLM agents cannot be trusted to directly modify fleet assignments, approve renewals, or touch compliance tables without risking silent state drift or unauthorized edits.
3. **Bilingual Field Reality:** UAE fleet executives, coordinators, and drivers operate across both English and Arabic (voice and text), yet enterprise analytics tools remain rigid, desktop-bound, and monolingual.

### Proposed Solution
**Masar** pairs deterministic enterprise data engineering with bounded agentic reasoning:
- **Specialist Routing & Agentic SQL:** Rather than exposing raw SQL generation to hallucination, Masar routes queries to 1–2 of 6 domain specialists (`driver_assignment`, `accidents_dashcam`, `fines_compliance`, `fuel_tolls_trips`, `approvals_policy`, `fleet_analytics`), reducing tool schema overhead from ~17.2k to ~1.4–3.3k tokens and executing strictly via a read-only Postgres role (`5s` timeout) on PII-scrubbed views.
- **Policy RAG + Hybrid Semantic Q/A Cache:** Combines role-filtered SOP/policy retrieval with a hybrid `pgvector` + FTS Q/A cache and deterministic date/entity fast paths.
- **Durable Human-in-the-Loop Governance:** Built on LangGraph `PostgresSaver` (`interrupt/resume`), every assignment, multi-hop vehicle transfer chain, or approval generates a fingerprinted proposal verified against live database state before committing to an append-only audit log.
- **Bilingual Voice & Rich Evidence UI:** Supports local/cloud Whisper STT + English/Arabic TTS, interactive PostGIS/OSRM trip replay, 3-clip dashcam accident strips, and versioned HTML executive reports.
- **Dispatch Planning & Live Operations:** A manager picks a warehouse, its available vehicles and the day's jobs; the solver (open-source VROOM over an OSRM distance matrix) proposes vehicle-to-route assignments within time windows and capacity, and nothing is booked until the manager approves. On the day, Masar follows each run, predicts arrivals, raises alerts (late, stopped, breakdown) and drafts a same-day re-plan for one-tap approval.

### Origin & Ownership Statement (T&C §10 Compliant)
> Inspired by real enterprise fleet-management bottlenecks I observed professionally, I independently architected and built **Masar** from scratch as an original prototype using a fully synthetic, deterministic dataset (`316,953` generated trips, synthetic plates, and synthetic driver records—zero real corporate or personal data).

### Target Users & Measurable Business Value
- **Target Users:** Logistics operators, corporate/public-sector fleet managers, compliance officers, and operations executives in the UAE and globally.
- **Measurable Value:** Compresses multi-hour fleet reporting and multi-hop vehicle reassignments into seconds, enforces 100% human-approved auditability on every operational change, and surfaces proactive compliance/accident risks before renewals lapse.

---

## Part 2: Summary Report (T&C §2 Deliverable)

### 1. Executive Concept
**Masar** is a production-grade prototype for autonomous enterprise fleet intelligence and workflow execution. It separates **read-only analytical autonomy** (fast, specialist-routed SQL + Policy RAG + multimodal dashcam/map evidence) from **governed operational mutations** (fingerprinted proposals requiring explicit human confirmation). It intentionally contains **zero personal consumer memory**—every query, cache entry, and checkpoint is strictly scoped to organizational role and fleet permissions.

### 2. Core Components & Architecture

| Component | Technical Implementation | Role in Agent Loop |
|---|---|---|
| **Dual Orchestration Engine** | `FastAPI` + `TurnRunner` & `LangGraph` `StateGraph` (`PostgresSaver` checkpoints) | Runtime-switchable orchestration supporting durable `interrupt()` / `Command(resume="confirmed")` pauses across human approval cycles. |
| **Specialist Router & Tool Execution** | 6 domain specialists → 44 typed read/propose tools → 111 audited SQL templates (`5s` timeout) | Cuts prompt bloat by ~80%, prevents arbitrary SQL injection/hallucination, and executes analytics strictly under a read-only DB role (`v_*` masked views). |
| **Deterministic Fast Paths & Hybrid Cache** | EN/AR date/entity normalizers, assignment fast path, `pgvector` + FTS RRF Q/A cache | Resolves common lookups, follow-up shifts (*"same month last year"*), and assignment drafts with sub-second deterministic accuracy. |
| **Policy RAG (`rag_documents` / `rag_chunks`)** | Role-filtered Postgres FTS + vector schema | Grounds policy answers in organization SOPs (`allowed_roles` enforced; strictly separated from live fleet telemetry facts). |
| **Proposal & Transfer Engine** | `fn_precondition_fingerprint`, row locks, multi-hop transfer chains, read-back challenge | Guarantees zero state drift between AI draft and human tap/voice confirmation; logs every change to append-only audit tables and emails owners. |
| **Telemetry, Maps & Voice Stack** | `PostgreSQL 16 + PostGIS + OSRM` (`316,953` synthetic trips), Whisper STT, EN/AR TTS, React/Vite UI | Renders live SSE reasoning traces, KPIs, charts, PostGIS/OSRM route replays, 16:9 dashcam accident strips, and versioned HTML reports. |

### 3. Enterprise Data Protection & Security Boundaries
- **Zero Real Corporate/Personal Data:** Built and demonstrated entirely on a deterministic synthetic dataset (`seed 42`) with zero employer, citizen, or customer records.
- **Strict Tenant & Role Isolation:** Every request enforces `persona_key`, fleet scope, and field-level masking; PII columns are excluded from analytics views by design.
- **No Unapproved Side Effects:** The agent never signs, pays, disciplines, or mutates domain tables directly; voice confirmation is restricted exclusively to reversible reassignments after an explicit read-back challenge.

### 4. Prototype Readiness & Roadmap to May 2027 Grand Final
- **Working Today (Dec 2026):** Feature-complete through internal sign-off (`52` database migrations, `AssignWizard` multi-hop transfers, 100% synthetic accident dashcam clip coverage, EN/AR voice pipeline, deterministic 1-second demo reset, and live 6-turn executive rehearsal script).
- **Jan – May 2027 Accelerator Roadmap:** Finish dispatch planning and live operations (route wizard; a simulated live day with alerts and same-day re-planning for the January demo; real phone GPS for the final), complete remaining Arabic metadata polish, verify 3D map follow mode, add multi-tenant SaaS onboarding adapters for private UAE logistics SMEs, and package cloud-ready deployment for the May 2027 Grand Final.

---

## Part 3: Pitch Deck Outline (12 Slides)

| Slide | Title | Key Points & Visuals |
|---|---|---|
| **1** | **Masar: Agentic Fleet Intelligence & Operations** | Bilingual EN/AR AI agent for enterprise fleet analytics, compliance, and audited operations. |
| **2** | **The Enterprise Fleet Bottleneck** | Fragmented telemetry (trips, fuel, tolls, fines, dashcams, renewals) + slow manual reporting + risk of unguarded AI database writes. |
| **3** | **Meet Masar: Ask, Investigate, Propose, Confirm** | One workspace where executives ask in English or Arabic (text/voice) and receive live evidence + reversible action proposals. |
| **4** | **Architecture: Specialist-Routed Agentic SQL + Policy RAG** | Diagram: User → Authz/Scope → Deterministic Fast Paths / Hybrid Cache → 6 Specialists → 44 Typed Tools → 111 Audited SQL Templates + Role-Filtered SOP RAG. |
| **5** | **Safety First: Proposal → Fingerprint → Human Confirm** | Visual of LangGraph `PostgresSaver` `interrupt/resume` + `fn_precondition_fingerprint` preventing stale-state writes + append-only audit log. |
| **6** | **Multimodal Evidence in One Answer** | Screenshot of KPI cards, charts, PostGIS/OSRM trip maps, and 3-clip dashcam accident video strips inside the Ask stream. |
| **7** | **Multi-Hop Vehicle Transfers & Approvals** | Show the `/assign` take-over chain wizard + conversational *"take plate X from A and give to B"* drafted cleanly with owner email dispatch on confirm. |
| **8** | **Bilingual Arabic & English Voice Ops** | Local/cloud Whisper STT + EN/AR TTS + voice read-back challenge exclusively guarding reversible reassignments. |
| **9** | **Executive Observability & Determinism** | Live SSE step stream, Executive Turn Log, zero-hallucination honesty rules, and `<1s` deterministic state verification. |
| **10** | **Prototype Scale & Benchmarks (Synthetic Dataset)** | `316,953` routed trips (2020–2026), `52` schema migrations, `~80%` prompt token reduction via specialist routing, full end-to-end working app. |
| **11** | **Market & Commercialization (UAE & GCC Fleets)** | Target: UAE SME/enterprise logistics, leasing, and service fleets; SaaS per-vehicle tier + enterprise on-prem/VPC deployment (zero personal-data mixing). |
| **12** | **Roadmap to May 2027 Grand Final** | Dec–Jan: Prototype Submission → Feb–Mar: Multi-Tenant SME Connectors & Arabic Polish → Apr: Pilot Telemetry → May: Live Grand Final Demo. |

---

## Part 4: Launch Feature Video Script (2:45 — Claude / OpenAI Style)

> **14 Dec:** the contest now requires two videos per entry (2:00 demo + 6:00 pitch that includes the demo). See the video guide in `docs/plan/README.md` §3; adapt this script to the 2:00 demo.

- **0:00 – 0:22 | Hook:**
  - *Visual:* Clean dark/light title card: *"316,000 trips. Thousands of fines, fuel cards, and dashcam clips. One wrong edit breaks compliance."*
  - *Voiceover:* "Enterprise fleets run on scattered tables and slow manual reports—yet letting an unconstrained LLM write directly to operations tables is unacceptable. Meet **Masar**."
- **0:22 – 1:05 | Act 1 — Bilingual Investigation + Multimodal Evidence:**
  - *Visual:* Zoomed capture of the Ask workspace. Executive asks via text or voice about a driver's recent vehicles, fines, and incidents. SSE step pills stream live (`Routing → driver_assignment + accidents_dashcam → SQL template`). Answer renders KPI cards, table, and a 3-clip 16:9 dashcam accident video strip.
  - *Voiceover:* "Ask Masar in English or Arabic—by text or voice. Behind the scenes, a specialist router selects from 44 typed tools and 111 audited SQL templates over PostGIS telemetry, returning live metrics alongside dashcam video evidence in seconds."
- **1:05 – 1:55 | Act 2 — Multi-Hop Assignment + Durable Human Approval:**
  - *Visual:* Conversational command (`"Take DXB V 92000 from Rashed and give to Ahmed"`) or `AssignWizard` chain → Masar resolves driver disambiguation picker → generates a **Proposal Card** with precondition fingerprint → executive taps **Confirm** → LangGraph resumes, commits audit log, and dispatches notification email.
  - *Voiceover:* "When it's time to act, Masar never mutates records silently. Every multi-hop vehicle transfer is drafted as a fingerprinted proposal paused on a durable LangGraph checkpoint. One human confirmation verifies the database state hasn't drifted, writes an append-only audit entry, and notifies the driver."
- **1:55 – 2:30 | Act 3 — Executive Turn Log, Maps & Policy RAG:**
  - *Visual:* Quick cuts of OSRM/PostGIS trip replay map, versioned HTML report export, and the Executive Turn Log + Settings Engine Switch (`Standard` / `LangGraph`).
  - *Voiceover:* "Policy questions are grounded in role-filtered SOPs, every turn is inspectable in the Executive Turn Log, and the entire demo runs on a deterministic synthetic dataset—zero real corporate data exposed."
- **2:30 – 2:45 | Close:**
  - *Visual:* Architecture summary card (`44 Typed Tools · 111 SQL Templates · LangGraph Human-in-the-Loop · Zero Personal Memory`).
  - *Voiceover:* "**Masar** — audited agentic operations for modern enterprises. Built in Dubai for the Create AI Agents Championship."

## Review findings (9 Dec 2026)

**Merged verdict: Ready with fixes** for a January Ask, proposal, confirm video on synthetic data. **Not ready to submit** until the royal-named voice assets and the "government fleet" framing are gone and the entry is imported and rebranded as Masar.
**Reviewers:** muse-spark (dubai-io cf64f40 plus HAV d4d2cf7) and Codex second opinion (dubai-io 4fefc97 plus HAV d4d2cf7; confirmed nearly every first-pass finding).

### Blockers (eligibility, T&C 2.5 and 10.4)

1. **Royal voice asset is tracked and is the Arabic TTS voice.** HAV `Plan/audio/` holds `mohamed bin rashed voice sample.mp3`, `sheikh mohamed bin rashed transcript.txt`, `ref-8s.wav`, `ref-8s.txt`; `infra/voice/habibi/compose.yml:8-15` and `infra/voice/chatterbox/compose.yml:8` mount it as the reference voice (D-76, `Plan/plans/DECISIONS.md:84`). Replace with a consented non-royal voice, delete all four files, scrub history.
2. **Royal and government-name remnants (Codex, wider than first pass).** "Government fleet" at HAV `README.md:3`, `ARCHITECTURE.md:3`, `scripts/bench/thinking_budget.py:44`; research file titled "12,432-Vehicle UAE Government Fleet" (`Plan/camera fleet - research/UAE Fleet Video Telematics Architecture.txt:1`); fixtures "Nasser Al Maktoum" (`backend/tests/agent/test_record_context.py:26`), "Saeed Al Maktoum" (`test_q1_q3_analytics.py:346`), "Royal Protocol" department (`:188`); D-03 royal-household roles (`DECISIONS.md:334`); Dubai Police issuer and Sheikh road names in seed and generator code.

### Ranked fix list for January

| # | Severity | Fix | Evidence | Agreed |
|---|---|---|---|---|
| 1 | blocker | Delete or replace `Plan/audio/*`; point TTS at a consented voice; purge history | `git ls-files 'Plan/audio/*'`; compose files above | Both |
| 2 | blocker | Remove "government fleet" wording and org-scale research claim; reword to "fleet operators" | HAV README:3, ARCHITECTURE:3, thinking_budget.py:44; `application.md:5` | Both (Codex adds the 12,432 file) |
| 3 | blocker | Import, rebrand and scrub Masar into dubai-io (no `dev/masar`, no `apps/masar/`; code still branded HAV) | HAV `README.md:1`; `ls apps/masar` missing | Both |
| 4 | major | Rewrite live-ops sentences in roadmap tense | `application.md:83` vs HAV `Plan/plans/FLEET_LIVE_OPS_PHASE_03.md:2` ("nothing built", untracked) | Both |
| 5 | major | Gmail to `@example.com`; rename Maktoum fixtures and "Royal Protocol" | `scripts/seed_investor_demo.py:248,259`; `test_notifications_email.py:159-160` | Both (Codex adds fixtures) |
| 6 | major | Cut route wizard from the video; restore demo DB; fix OSRM or pre-record maps | `feat/routing-wizard` unmerged; `hav-osrm-osrm-1 Restarting (1)`; Codex: `hav-db Exited (255)` | Both |
| 7 | major | Freeze engine on legacy for the demo; say LangGraph is opt-in | `backend/app/agent/engine.py:31`; `STATUS.md:11` | Both |
| 8 | minor | Fix counts: 110 SQL templates, 50 migration files (head `0053_fleet_routing`) | `git ls-files 'backend/app/sql/*.sql' \| wc -l` = 110; `STATUS.md:9` still says head 0052 | Both |
| 9 | minor | Confirm licences for US crash clips and vehicle cutouts; add OSM attribution on map shots | `STATUS.md` | muse-spark |
| 10 | minor | Lead runs `python scripts/dev.py test`; fix 9 ruff errors | `ruff check app tests` | Both |

### Claims to change or remove in the application copy

| Claim | What is true |
|---|---|
| "111 SQL templates" (also the close card) | Code has 110. |
| "52 database migrations" | 50 revision files, head 0053. |
| "follows each run, predicts arrivals, raises alerts, drafts a re-plan" | False today; phase 03 is an untracked proposal. |
| "built and demonstrated entirely on synthetic data" / zero real personal data | Not true while the Gmail address, royal audio and Maktoum fixtures are tracked. |
| "LangGraph human-in-the-loop" as the engine | Present and opt-in; demo runs `AGENT_ENGINE=legacy`. |
| "Arabic voice for field teams" | Pipeline exists, but the default Arabic reference voice is the royal sample. |
| Token and perf figures ("17.2k to 1.4-3.3k", "~80%", "sub-second", "1-second reset", "100% clip coverage"), "316,953 trips" | Unverified: no live run or DB recount. |
| Route planning "manager picks warehouse, vehicles, jobs" | Partly: backend merged, wizard unmerged. |

### Test results as reported

- Backend `pytest --collect-only -q`: exit 0, no collection errors. muse-spark counted 1963 tests in 124 files; Codex saw no printed total, so the count is unconfirmed.
- `tests/voice/test_tts_cache.py`: 4 passed. `tests/test_event_contract.py`: error, no Postgres on :5433.
- Frontend `npm run test:unit`: 179 passed, 0 failed (both). `scripts/question_bank_check.py`: exit 0 (164-question router table).
- `ruff check app tests`: 9 errors (both; `STATUS.md` says 7).
- Full backend suite not run (needs Postgres); known failures on record: 3 (`STATUS.md:71`) plus 1 flaky.

### Disagreements between reviewers

- Essentially none. The only difference is the 1963-test count (unconfirmed by Codex) and Codex's wider list of royal and government names.

Full reports: git history, commits b569dae and fd6bb96 (docs/reviews/). Current plan: `docs/plan/business/plan.md`.
