# Entry 1 Submission Pack — Best Personal AI Agent: **Dubai-io**

**Award Category:** Best Personal AI Agent  
**Working Product Name:** `Dubai-io` *(Personal Life + Multi-Harness Coding & Work Agent)*  
**Stage:** Working Early MVP / Prototype (Backend + Sovereign Memory Engine + Mobile/Web/Desktop Clients Built; UI Polish & Full Multi-Harness Daemon Continuing Post-Submission)  

---

## Part 1: Ready-to-Paste Portal Registration Copy

### One-Line Tagline (≤ 120 chars)
> A sovereign-memory personal AI agent that connects your daily life and multi-agent coding work—without surrendering your data.

### Short Summary (≤ 150 words)
> **Dubai-io** is a personal AI agent built for residents, professionals, and builders navigating fast-paced life and modern AI-assisted work in Dubai. While national platforms like **MIRA** streamline official government transactions, people still drown in fragmented personal context across email, calendars, chats, and multiple AI coding harnesses.
>
> Dubai-io solves this through three pillars—**Know, Notice, and Do**—powered by **temporal_note**, a user-sovereign hybrid memory engine (`PostgreSQL 17 + pgvector + tsvector`). Instead of opaque profiling, every inferred insight appears as an auditable **"I noticed..."** hypothesis with explicit provenance, one-tap **Confirm / Lower-to-0.01 / Delete**, and strict fail-closed sensitive-category protection. A unified **Work & Coding Harness** ingests local IDE/CLI agent sessions (redacting secrets) and coordinates multi-agent task threads with single-tap human approval before any real-world side effect.

### Problem Statement
Modern residents and knowledge workers in Dubai juggle two disconnected worlds:
1. **Personal Context Fragmentation:** Crucial life commitments, appointments, receipts, and relationships are scattered across Gmail, calendars, exported chats, and browsing—forcing users to repeat themselves to stateless chatbots every morning.
2. **Multi-Harness Work Overload:** Builders and professionals increasingly run multiple AI coding/work assistants simultaneously across local terminals and IDEs, acting as a manual human message bus with zero unified memory or cross-session continuity.
3. **Opaque AI Memory:** Existing AI companions silently infer sensitive personal traits (health, family, faith) or trap user history in uneditable black-box vectors.

### Proposed Solution & Why Now (Complementing UAE MIRA)
With the UAE launching **MIRA** (March 2027) as the unified interface for official federal government services, the personal-AI gap shifts decisively to **everything outside government**: private life organization, career & project continuity, proactive daily preparation, and personal software/work orchestration.

**Dubai-io** fills that gap with an auditable, local-first-capable personal agent:
- **Know:** Consented connectors (Gmail, Google Calendar, YouTube signals, exported chats, and redacted developer sessions) consolidate into 7 transparent life clusters (`Career`, `Learning`, `Projects`, `People & family`, `Events`, `Home & money`, `Travel`).
- **Notice:** Proactive **"Dots"-style daily briefs** surface time-sensitive open loops and matched recommendations with explicit `"Because..."` evidence chips—never silent manipulation.
- **Do:** Durable **task threads** and a **Multi-Harness Coding/Work Orchestrator** (synthesizing best-in-class hook, worktree-isolation, and file-ownership-lock patterns from modern agent harnesses into an original architecture) execute multi-step plans while pausing at an explicit **single-tap approval card** before every external send, share, or write.

### Target Users & Dubai Impact
- **Target Users:** Dubai residents, expatriate newcomers settling into the city, solo founders, and technical builders managing personal life alongside AI-accelerated workflows.
- **Measurable Value:** Cuts daily context-switching across communications and coding harnesses, gives individuals verifiable control over their AI memory (aligned with UAE PDPL principles), and turns passive personal data into approved, completed actions.

---

## Part 2: Summary Report (T&C §2 Deliverable)

### 1. Executive Concept
**Dubai-io** is an original Personal AI Agent built on a strict trust architecture: **it never claims what it cannot prove, never executes a side effect without explicit user approval, and never silently infers sensitive personal attributes.** Designed to complement UAE public-service agents like MIRA, Dubai-io unifies personal life management ("Dots" proactive briefs + durable task threads) with a cross-harness coding and work orchestrator backed by a single user-sovereign memory service (`temporal_note`).

### 2. Core Components & Architecture

| Component | Technical Implementation | Role in Agent Loop |
|---|---|---|
| **Orchestrator & Task Threads** | `FastAPI` + `LangGraph` (`apps/api/`) + deterministic capability registry (`actions.py`) | Plans multi-step `Know / Notice / Do` workflows, enforces single-tap approval cards, and routes only registered, schema-validated actions. |
| **Sovereign Memory (`temporal_note`)** | `PostgreSQL 17` + `pgvector` (`1024-d BAAI/bge-m3` HNSW) + `tsvector` GIN + Celery/RabbitMQ/Redis (`apps/memory/`) | Temporal fact extraction, contradiction/supersession tracking (end-dating instead of silent overwrites), hybrid RRF search, and adaptive life-theme vault export. |
| **Trust & Governance Layer** | Two-layer fail-closed sensitive filter (`sensitive.py`), two-visit hypothesis qualification, weight-decay formula | Blocks unconsented inference of family, health, or faith; supports **Lower** (drops weight to floor `0.01`, hiding from passive surfaces while keeping explicit recall 100% callable) and instant **Delete my data** (Redis/external purge). |
| **Consented Ingestion & IDE Harness** | Google OAuth (Gmail/Calendar/YouTube), manual chat exports, Desktop local reader (`apps/desktop/`) + secret scrubber | Extracts structured signals with zero-token AST/regex pre-parsing and secret redaction across local agent transcripts and commits. |
| **Multi-Harness Orchestration Layer** | Lifecycle hook telemetry, `PreToolUse` file-ownership locks, git worktree/port isolation, normalized event bus | Learns best practices from modern agentic coding harnesses to supervise parallel coding/research agents safely without manual copy-paste routing. |
| **Multi-Surface Clients** | Expo Go / Expo Web (`apps/mobile/`), Electron (`apps/desktop/`), MCP server (`temporal_memory`) | Delivers Today 3:4 cards, Chat with inline provenance & repair cards, Memory Vault constellations, and Desktop session summaries. |

### 3. Privacy, Data Protection & UAE Compliance
- **Zero Sensitive Inference:** Family, faith, health, and third-party private matters are quarantined and require explicit user confirmation before any card or profile surface may read them.
- **Provenance on Every Value:** Every memory fact and numeric estimate carries `provenance` (`official | provider_confirmed | user_supplied | inferred | estimate | demo_fixture`) and `as_of` timestamps.
- **Explicit Consent & Immediate Revocation:** Connectors default to off; users can inspect every source record, lower weights (`0.01`), or trigger an immediate synchronous Redis + query purge.
- **Zero Copied Codebases:** Built originally from first principles with clean-room synthetic test fixtures (`Karim` persona) in the repository and private local-only user data directories.

### 4. Prototype Readiness & Roadmap to May 2027 Grand Final
- **Working Today (Dec 2026):** `temporal_note` memory engine (`572` passing Postgres tests), FastAPI + LangGraph backend (`~700` passing tests), consented Google/chat/IDE-session ingestion, Expo mobile/web shell, Electron desktop client with encrypted token storage, and complete multi-harness orchestration specification.
- **Jan – May 2027 Accelerator Roadmap:** Finalize the lightweight cross-harness daemon and live control plane UI, polish light/dark mobile & desktop UX, expand real-time calendar/task connectors, and harden live stage demos for the May 2027 Grand Final.

---

## Part 3: Pitch Deck Outline (12 Slides)

| Slide | Title | Key Points & Visuals |
|---|---|---|
| **1** | **Dubai-io: Your Sovereign Personal & Work Agent** | Subtitle: *Know · Notice · Do — Built in Dubai for Everyday Life & AI-Native Work.* Clean light-mode hero visual. |
| **2** | **The Problem: Two Fragmented Worlds** | Personal context scattered across 6+ apps vs. multi-harness AI work chaos; stateless chatbots forget you daily and hide what they store. |
| **3** | **Why Now: The Post-MIRA Landscape** | **MIRA** (March 2027) solves official UAE government services. **Dubai-io** owns everything else: your private life, daily priorities, projects, and coding agents. |
| **4** | **Introducing Dubai-io** | One personal agent with three pillars: **Know** (auditable memory) → **Notice** (proactive Dots briefs) → **Do** (approved task threads & coding orchestration). |
| **5** | **Under the Hood: `temporal_note` Memory** | Visual of 7 life themes, hybrid `pgvector` (`BAAI/bge-m3`) + BM25 RRF retrieval, and temporal end-dating (facts evolve, never silently overwrite). |
| **6** | **Trust by Design: You Own Every Memory** | Show `"I noticed..."` two-visit confirmation, **Lower-to-0.01** (callable on demand, silent passively), fail-closed sensitive filter, and instant **Delete my data**. |
| **7** | **Proactive "Dots" & Task Threads** | 3:4 Today cards with `"Because..."` provenance chips + durable task threads that stop at explicit single-tap approval cards before any side effect. |
| **8** | **Multi-Harness Coding & Work Orchestrator** | How Dubai-io unifies multiple coding/research harnesses via lifecycle hooks, `PreToolUse` file-ownership locks, worktree isolation, and redacted session summaries. |
| **9** | **Architecture & Security Guarantees** | Clean system diagram: Clients (Expo/Electron) → FastAPI/LangGraph + Capability Registry → `temporal_note` + `cs_*` Identity → Sandboxed Widgets & Adapters. |
| **10** | **Live Traction & Engineering Depth** | Already engineered: `572` memory tests + `~700` API tests passing, real Google/IDE ingestors, working mobile/web/desktop MVP, and cross-app memory bridge. |
| **11** | **Business Model & Ecosystem Leverage** | Freemium personal tier + Pro Builder tier (multi-harness orchestration); shares the sovereign `cs_*` + `temporal_note` backbone with `Dubai-io Social`. |
| **12** | **Roadmap to May 2027 Grand Final** | Dec–Jan: Prototype Submission → Feb–Mar: Cross-Harness Daemon + UI Polish → Apr: Beta Cohort → May: Live Grand Final Stage Demo. |

---

## Part 4: Launch Feature Video Script (2:45 — Claude / OpenAI Style)

- **0:00 – 0:22 | Hook (Clean Title + Split Screen):**
  - *Visual:* Minimal white canvas typography: *"The UAE built MIRA for government services. Who runs the rest of your life and work?"*
  - *Voiceover:* "Every day, your context is split between emails, calendars, chats, and multiple AI coding tools that never talk to each other. Meet **Dubai-io** — a personal AI agent built on memory you actually own."
- **0:22 – 0:55 | Act 1 — KNOW (Real Memory Vault & Lower-to-0.01):**
  - *Visual:* Zoomed capture of `ConnectScreen` → Gmail/Calendar/IDE-session ingestion badge (`✓ Ingested into Temporal Memory`) → `VaultScreen` constellation across 7 life clusters → tapping an `"I noticed..."` card (`Confirm` / `Lower`).
  - *Voiceover:* "Dubai-io connects your consented sources—including redacted developer sessions—into `temporal_note`, a hybrid vector-and-text memory engine. Nothing is hidden: inferred patterns wait for your confirmation, sensitive categories are fail-closed, and you can lower any memory's weight to 0.01 without erasing your ability to recall it later."
- **0:55 – 1:40 | Act 2 — NOTICE & DO (Proactive "Dots" + Single-Tap Approval):**
  - *Visual:* Zoomed capture of `TodayView` 3:4 cards with `"Because..."` provenance chip → tapping into `ChatView` → agent drafts a real multi-step task thread and pauses at a white approval card showing exact fields to be shared.
  - *Voiceover:* "Each morning, Dubai-io surfaces proactive Dots cards grounded in confirmed memory—never guesswork. Hand it a task and it plans across registered tools, stopping strictly at an explicit single-tap approval card before any external action."
- **1:40 – 2:25 | Act 3 — MULTI-HARNESS CODING & WORK ORCHESTRATOR:**
  - *Visual:* Electron `SessionHistoryPanel` showing minimal redacted coding accomplishment card + clean animated diagram from `docs/agent-orchestration/PLAN.md` (parallel agents across isolated worktrees with `PreToolUse` file-ownership locks and live telemetry).
  - *Voiceover:* "For builders, Dubai-io extends into a multi-harness work orchestrator—synthesizing the strongest patterns across modern coding agents with isolated worktrees, strict file locks, and automatic accomplishment memory."
- **2:25 – 2:45 | Close — Sovereignty & Roadmap:**
  - *Visual:* Architecture summary card (`Know · Notice · Do` + `temporal_note` + `1,270+ tests passing`).
  - *Voiceover:* "Dubai-io: your personal memory, your coding harnesses, your rules. Built in Dubai for the Create AI Agents Championship."
