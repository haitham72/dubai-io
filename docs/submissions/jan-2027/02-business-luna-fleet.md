# Entry 2 Submission Pack — Best Business AI Agent: **Luna Fleet**

**Award Category:** Best Business AI Agent  
**Working Product Name:** `Luna Fleet` *(Enterprise Agentic Fleet Operations & Compliance Platform)*  
**Architecture Boundary:** Completely standalone enterprise Agentic SQL + Policy RAG system. **Zero personal or social memory**; strict role-based authorization, PII-masked analytics views, and append-only audit trails.  

---

## Part 1: Ready-to-Paste Portal Registration Copy

### One-Line Tagline (≤ 120 chars)
> A bilingual EN/AR agentic fleet-operations AI turning natural language and voice into audited enterprise decisions.

### Short Summary (≤ 150 words)
> **Luna Fleet** is an enterprise AI agent platform that transforms how organizations manage large vehicle fleets, drivers, compliance, and incident investigations. Instead of forcing operations managers and executives to dig through fragmented spreadsheets and legacy dashboards, **Luna**—our bilingual (English + Arabic RTL) agent—accepts typed or push-to-talk voice requests, plans across **44 typed domain tools** and **111 parameterized SQL templates** over PostGIS telemetry, and streams verified KPIs, charts, maps, and accident dashcam video strips in real time.
>
> Crucially, Luna never mutates operational records autonomously. Every state change—vehicle assignment, multi-hop transfer chains, unassignment, or renewal approval—runs through a durable **LangGraph human-in-the-loop proposal engine** with precondition fingerprints, voice read-back challenges, append-only audit logs, and automated owner notifications.

### Problem Statement
Public- and private-sector fleet organizations operate across thousands of trips, fuel cards, tolls, traffic fines, maintenance cycles, expiring registrations, and dashcam incident footage:
1. **Slow Executive & Analyst Answers:** Answering cross-domain questions (*"Which vehicles had both speeding fines and harsh-braking dashcam clips last quarter?"*) requires manual SQL or days of analyst back-and-forth.
2. **Unsafe AI Write Risk:** Standard LLM agents cannot be trusted to directly modify fleet assignments, approve renewals, or touch compliance tables without risking silent state drift or unauthorized edits.
3. **Bilingual Field Reality:** UAE fleet executives, coordinators, and drivers operate across both English and Arabic (voice and text), yet enterprise analytics tools remain rigid, desktop-bound, and monolingual.

### Proposed Solution
**Luna Fleet** pairs deterministic enterprise data engineering with bounded agentic reasoning:
- **Specialist Routing & Agentic SQL:** Rather than exposing raw SQL generation to hallucination, Luna routes queries to 1–2 of 6 domain specialists (`driver_assignment`, `accidents_dashcam`, `fines_compliance`, `fuel_tolls_trips`, `approvals_policy`, `fleet_analytics`), reducing tool schema overhead from ~17.2k to ~1.4–3.3k tokens and executing strictly via a read-only Postgres role (`5s` timeout) on PII-scrubbed views.
- **Policy RAG + Hybrid Semantic Q/A Cache:** Combines role-filtered SOP/policy retrieval with a hybrid `pgvector` + FTS Q/A cache and deterministic date/entity fast paths.
- **Durable Human-in-the-Loop Governance:** Built on LangGraph `PostgresSaver` (`interrupt/resume`), every assignment, multi-hop vehicle transfer chain, or approval generates a fingerprinted proposal verified against live database state before committing to an append-only audit log.
- **Bilingual Voice & Rich Evidence UI:** Supports local/cloud Whisper STT + English/Arabic TTS, interactive PostGIS/OSRM trip replay, 3-clip dashcam accident strips, and versioned HTML executive reports.
- **Dispatch Planning & Live Operations:** A manager picks a warehouse, its available vehicles and the day's jobs; the solver (open-source VROOM over an OSRM distance matrix) proposes vehicle-to-route assignments within time windows and capacity, and nothing is booked until the manager approves. On the day, Luna follows each run, predicts arrivals, raises alerts (late, stopped, breakdown) and drafts a same-day re-plan for one-tap approval.

### Origin & Ownership Statement (T&C §10 Compliant)
> Inspired by real enterprise fleet-management bottlenecks I observed professionally, I independently architected and built **Luna Fleet** from scratch as an original prototype using a fully synthetic, deterministic dataset (`316,953` generated trips, synthetic plates, and synthetic driver records—zero real corporate or personal data).

### Target Users & Measurable Business Value
- **Target Users:** Logistics operators, corporate/public-sector fleet managers, compliance officers, and operations executives in the UAE and globally.
- **Measurable Value:** Compresses multi-hour fleet reporting and multi-hop vehicle reassignments into seconds, enforces 100% human-approved auditability on every operational change, and surfaces proactive compliance/accident risks before renewals lapse.

---

## Part 2: Summary Report (T&C §2 Deliverable)

### 1. Executive Concept
**Luna Fleet** is a production-grade prototype for autonomous enterprise fleet intelligence and workflow execution. It separates **read-only analytical autonomy** (fast, specialist-routed SQL + Policy RAG + multimodal dashcam/map evidence) from **governed operational mutations** (fingerprinted proposals requiring explicit human confirmation). It intentionally contains **zero personal consumer memory**—every query, cache entry, and checkpoint is strictly scoped to organizational role and fleet permissions.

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
| **1** | **Luna Fleet: Agentic Fleet Intelligence & Operations** | Bilingual EN/AR AI agent for enterprise fleet analytics, compliance, and audited operations. |
| **2** | **The Enterprise Fleet Bottleneck** | Fragmented telemetry (trips, fuel, tolls, fines, dashcams, renewals) + slow manual reporting + risk of unguarded AI database writes. |
| **3** | **Meet Luna: Ask, Investigate, Propose, Confirm** | One workspace where executives ask in English or Arabic (text/voice) and receive live evidence + reversible action proposals. |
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

- **0:00 – 0:22 | Hook:**
  - *Visual:* Clean dark/light title card: *"316,000 trips. Thousands of fines, fuel cards, and dashcam clips. One wrong edit breaks compliance."*
  - *Voiceover:* "Enterprise fleets run on scattered tables and slow manual reports—yet letting an unconstrained LLM write directly to operations tables is unacceptable. Meet **Luna Fleet**."
- **0:22 – 1:05 | Act 1 — Bilingual Investigation + Multimodal Evidence:**
  - *Visual:* Zoomed capture of the Ask workspace. Executive asks via text or voice about a driver's recent vehicles, fines, and incidents. SSE step pills stream live (`Routing → driver_assignment + accidents_dashcam → SQL template`). Answer renders KPI cards, table, and a 3-clip 16:9 dashcam accident video strip.
  - *Voiceover:* "Ask Luna in English or Arabic—by text or voice. Behind the scenes, a specialist router selects from 44 typed tools and 111 audited SQL templates over PostGIS telemetry, returning live metrics alongside dashcam video evidence in seconds."
- **1:05 – 1:55 | Act 2 — Multi-Hop Assignment + Durable Human Approval:**
  - *Visual:* Conversational command (`"Take DXB V 92000 from Rashed and give to Ahmed"`) or `AssignWizard` chain → Luna resolves driver disambiguation picker → generates a **Proposal Card** with precondition fingerprint → executive taps **Confirm** → LangGraph resumes, commits audit log, and dispatches notification email.
  - *Voiceover:* "When it's time to act, Luna never mutates records silently. Every multi-hop vehicle transfer is drafted as a fingerprinted proposal paused on a durable LangGraph checkpoint. One human confirmation verifies the database state hasn't drifted, writes an append-only audit entry, and notifies the driver."
- **1:55 – 2:30 | Act 3 — Executive Turn Log, Maps & Policy RAG:**
  - *Visual:* Quick cuts of OSRM/PostGIS trip replay map, versioned HTML report export, and the Executive Turn Log + Settings Engine Switch (`Standard` / `LangGraph`).
  - *Voiceover:* "Policy questions are grounded in role-filtered SOPs, every turn is inspectable in the Executive Turn Log, and the entire demo runs on a deterministic synthetic dataset—zero real corporate data exposed."
- **2:30 – 2:45 | Close:**
  - *Visual:* Architecture summary card (`44 Typed Tools · 111 SQL Templates · LangGraph Human-in-the-Loop · Zero Personal Memory`).
  - *Voiceover:* "**Luna Fleet** — audited agentic operations for modern enterprises. Built in Dubai for the Create AI Agents Championship."
