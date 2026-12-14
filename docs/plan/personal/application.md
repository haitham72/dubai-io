# Entry 1 Submission Pack — Best Personal AI Agent: **Dubai-io**

**D30 (done 14 Dec, interim name "Daily feed"):** the feature is the Daily feed everywhere below ("Today" stays the navigation label); final name pending founder choice (candidate Dubai Daybook, checks pending — one-edit rename via FEED_NAME).

## Registration form answers (9 Dec 2026)

**Registration vs. application (9 Dec, D26).** The "Register Your Interest" form is a one-time participant sign-up (FAQ: "no need to register twice as a participant"). Fill it **once**, with Dubai-io's answers below, and tick all three categories. Each entry is submitted separately when submissions open (prototype, deck, video, summary report). Use this "Why join" on the one-time form (71 of 75 words; fleet and social names left out until chosen): "As a newcomer to Dubai, I learned its systems the hard way, so I build AI agents that make life here easier. I'm entering three: Dubai-io, a personal assistant with memory you can see and control; a bilingual fleet agent that plans routes and changes nothing without approval; and a community agent for newcomers and neighbours. I want the mentors, accelerator and stage to turn them into products Dubai relies on."

Form fields: `application process - corrected.md` (founder's full two-page form, 9 Dec). Plan: [plan.md](plan.md). Architecture (harness, desktop): [architecture.md](architecture.md).

| Field | Answer |
|---|---|
| Stage | **Prototyping** (memory, chat and the apps are built; the real-data round, desktop status bar and personal tools are not finished, so the video must match this claim) |
| AI Agent / App name | Dubai-io |
| Industry | Technology & AI |
| How will it solve the problem (135 of 150 words) | People in Dubai juggle visa and ID renewals, bills, car insurance, work and family plans across email, calendars and chats, and every chatbot starts from zero. Dubai-io connects only the sources a user approves (email, calendar, exported chats) and builds a memory the user can see and edit: facts they told it, and guesses it shows separately for them to confirm. Each morning it prepares a short brief of what matters today, with the reason and source for every item. When the user hands it a task, such as preparing a fine-appeal inquiry or tracking renewals, it plans the steps, shows exactly what it will send, waits for one tap of approval, then follows up until there is a real answer. A small desktop status bar keeps the next deadline visible without opening the app. |
| What makes it different (115 of 150 words) | Most assistants either forget you or keep a hidden profile you can't inspect. Dubai-io's memory is visible and correctable: everything it knows shows its source, guesses are labelled as guesses until you confirm them, and it never infers sensitive personal matters such as health or family. It never claims something is done without evidence: a sent inquiry stays 'waiting for reply' until a real reply arrives. Consequential actions always wait for your explicit approval. It is built for life in Dubai, with AED, local deadlines and residency admin in mind, and complements government services like MIRA instead of competing with them. Finally, the memory belongs to the user: they can lower, export or delete it at any time. |
| Who benefits most | Individuals. Specify: Dubai residents and newcomers, busy professionals and freelancers managing personal admin |
| Future value (148 of 150 words) | Dubai has millions of residents, and thousands more arrive every month. When I moved here, I didn't know where to start. I hit every problem: not knowing the rules nearly got me into trouble, and not finding the right information cost me opportunities. I want to make that easier for everyone. Every resident repeats the same admin: renewals, bills, fines and appointments. Dubai-io turns it into a few approved taps a week. The model is freemium: a free personal tier, and a paid tier with more connectors, longer memory and personal tools it builds from your own data. The same skills serve freelancers and small businesses, for example turning invoice emails into a tracker, which opens a professional tier. Later, verified providers plug in so tasks finish end to end with real evidence, and the trust layer (visible memory, approval before action) can be licensed across the region. |
| Award category | Best Personal AI Agent |
| Why join (66 of 75 words) | Dubai-io is a personal AI assistant built for people who live and work in Dubai. It remembers what matters with memory you can see and edit, prepares a short daily brief, and acts only after your approval. I have a working prototype on my own data and want the championship's mentors, accelerator and stage to turn it into a product Dubai residents rely on every day. |
| Award category (checkboxes) | Tick only this entry's category; one form per entry |
| Alumni / how you heard | Your own answers |
| WhatsApp channel | Yes: deadline announcements will likely come there |
| Consent | Tick the T&C (this declares sole ownership, T&C 10.4) and the privacy policy |
| Prototype link | Leave blank (private repo); add an unlisted demo-video link when submissions open |
| How will you build it | Coding |

Section 1 (personal details): your own details, with your **personal** email, not a work one.

---

**Award Category:** Best Personal AI Agent  
**Working Product Name:** `Dubai-io` *(Personal AI assistant for Dubai residents: memory + chat + Daily feed)*  
**Stage:** Working Early MVP / Prototype (Backend + Sovereign Memory Engine + Mobile/Web/Desktop Clients Built; UI Polish Continuing Post-Submission)  

---

## Part 0: Registration form answers (portal, 9 Dec 2026)

| Field | Answer | Why |
|---|---|---|
| Stage | **Prototyping** | Memory engine, backend and the mobile/web/desktop clients are built; the real-data round, the desktop status bar and the one-tool harness slice are still in progress. "Functional MVP" would overclaim today. |
| AI Agent / App name | **Dubai-io** | |
| Industry | **Technology & AI** | "Lifestyle, Travel & Tourism" reads as tourism (visitor framing retired 22 Oct). |
| Award category | **Best Personal AI Agent** | |
| Why join? (≤75 words) | Dubai-io is a personal AI assistant built for people who live and work in Dubai. It remembers what matters with memory you can see and edit, prepares a short daily brief, and acts only after your approval. I have a working prototype on my own data and want the championship's mentors, accelerator and stage to turn it into a product Dubai residents rely on every day. | 66 words. |
| How did you hear about it? | *Your answer* | |
| Create Apps Championship alumni? | *Your answer* | |
| Join the WhatsApp channel? | Yes | Deadline and "submissions open" notices are announced to participants; the site gives no exact day yet. |
| Section 1 (personal details) | *Your details* | Use your **personal** email, consistent with the repos' personal ownership. |
| Terms & Conditions | Tick after reading | Ticking declares you are the "sole and exclusive owner" and that the agent "has not been used before in any way and is not owned by any entity or individual" (T&C 10.4). |

One registration covers all entries; file one application per category (site FAQ). English only.

---

## Part 1: Ready-to-Paste Portal Registration Copy

### One-Line Tagline (≤ 120 chars)
> A personal AI assistant for Dubai residents that remembers what matters and briefs you daily—without surrendering your data.

### Short Summary (≤ 150 words)
> **Dubai-io** is a personal AI agent built for residents, professionals, and newcomers navigating fast-paced life in Dubai. While national platforms like **MIRA** streamline official government transactions, people still drown in fragmented personal context across email, calendars, and chats.
>
> Dubai-io solves this through three pillars—**Know, Notice, and Do**—powered by **temporal_note**, a user-sovereign hybrid memory engine (`PostgreSQL 17 + pgvector + tsvector`). Instead of opaque profiling, every inferred insight appears as an auditable **"I noticed..."** hypothesis with explicit provenance, one-tap **Confirm / Lower-to-0.01 / Delete**, and strict fail-closed sensitive-category protection. A familiar chat assistant answers from that memory with sources, and durable task threads pause for single-tap approval before any real-world side effect.

### Problem Statement
Residents and professionals in Dubai face two problems:
1. **Personal Context Fragmentation:** Crucial life commitments, appointments, receipts, and relationships are scattered across Gmail, calendars, exported chats, and browsing—forcing users to repeat themselves to stateless chatbots every morning.
2. **Opaque AI Memory:** Existing AI companions silently infer sensitive personal traits (health, family, faith) or trap user history in uneditable black-box vectors.

### Proposed Solution & Why Now (Complementing UAE MIRA)
With the UAE launching **MIRA** (March 2027) as the unified interface for official federal government services, the personal-AI gap shifts decisively to **everything outside government**: private life organization, career & project continuity, and proactive daily preparation.

**Dubai-io** fills that gap with an auditable, local-first-capable personal agent:
- **Know:** Consented connectors (Gmail, Google Calendar, YouTube signals, and exported chats) consolidate into 7 transparent life clusters (`Career`, `Learning`, `Projects`, `People & family`, `Events`, `Home & money`, `Travel`).
- **Notice:** Proactive **Daily feed briefs** surface time-sensitive open loops and matched recommendations with explicit `"Because..."` evidence chips—never silent manipulation.
- **Do:** A **chat assistant** answers from your confirmed memory with sources, and durable **task threads** execute multi-step plans while pausing at an explicit **single-tap approval card** before every external send, share, or write.
- **On your desktop:** a small always-on status bar on Windows and macOS shows your next deadline, the Daily feed and the state of your tasks.
- **Tools when you need them:** ask for a tracker or a dashboard and Dubai-io assembles it from tested building blocks over your own confirmed data, then shows exactly what it will change before saving.

### Target Users & Dubai Impact
- **Target Users:** Dubai residents, expatriate newcomers settling into the city, and busy professionals managing personal life in the city.
- **Measurable Value:** Cuts daily context-switching across email, calendars, and chats, gives individuals verifiable control over their AI memory (aligned with UAE PDPL principles), and turns passive personal data into approved, completed actions.

---

## Part 2: Summary Report (T&C §2 Deliverable)

### 1. Executive Concept
**Dubai-io** is an original Personal AI Agent built on a strict trust architecture: **it never claims what it cannot prove, never executes a side effect without explicit user approval, and never silently infers sensitive personal attributes.** Designed to complement UAE public-service agents like MIRA, Dubai-io unifies personal life management (a memory-grounded chat, Daily feed proactive briefs and durable task threads) on a single user-sovereign memory service (`temporal_note`).

### 2. Core Components & Architecture

| Component | Technical Implementation | Role in Agent Loop |
|---|---|---|
| **Orchestrator & Task Threads** | `FastAPI` + `LangGraph` (`apps/api/`) + deterministic capability registry (`actions.py`) | Plans multi-step `Know / Notice / Do` workflows, enforces single-tap approval cards, and routes only registered, schema-validated actions. |
| **Sovereign Memory (`temporal_note`)** | `PostgreSQL 17` + `pgvector` (`1024-d BAAI/bge-m3` HNSW) + `tsvector` GIN + Celery/RabbitMQ/Redis (`apps/memory/`) | Temporal fact extraction, contradiction/supersession tracking (end-dating instead of silent overwrites), hybrid RRF search, and adaptive life-theme vault export. |
| **Trust & Governance Layer** | Two-layer fail-closed sensitive filter (`sensitive.py`), two-visit hypothesis qualification, weight-decay formula | Blocks unconsented inference of family, health, or faith; supports **Lower** (drops weight to floor `0.01`, hiding from passive surfaces while keeping explicit recall 100% callable) and instant **Delete my data** (Redis/external purge). |
| **Consented Ingestion** | Google OAuth (Gmail/Calendar/YouTube), manual chat exports, Desktop local reader (`apps/desktop/`) | Extracts structured signals with zero-token AST/regex pre-parsing before any LLM call. |
| **Multi-Surface Clients** | Expo Go / Expo Web (`apps/mobile/`), Electron (`apps/desktop/`), MCP server (`temporal_memory`) | Delivers Today 3:4 cards, Chat with inline provenance & repair cards, and Memory Vault constellations. |

### 3. Privacy, Data Protection & UAE Compliance
- **Zero Sensitive Inference:** Family, faith, health, and third-party private matters are quarantined and require explicit user confirmation before any card or profile surface may read them.
- **Provenance on Every Value:** Every memory fact and numeric estimate carries `provenance` (`official | provider_confirmed | user_supplied | inferred | estimate | demo_fixture`) and `as_of` timestamps.
- **Explicit Consent & Immediate Revocation:** Connectors default to off; users can inspect every source record, lower weights (`0.01`), or trigger an immediate synchronous Redis + query purge.
- **Zero Copied Codebases:** Built originally from first principles with clean-room synthetic test fixtures (`Karim` persona) in the repository and private local-only user data directories.

### 4. Prototype Readiness & Roadmap to May 2027 Grand Final
- **Working Today (Dec 2026):** `temporal_note` memory engine (`572` passing Postgres tests), FastAPI + LangGraph backend (`~700` passing tests), consented Google/chat ingestion, Expo mobile/web shell, and Electron desktop client with encrypted token storage.
- **Jan – May 2027 Accelerator Roadmap:** Ship the desktop status bar and the personal-tools workspace, polish light/dark mobile & desktop UX, expand real-time calendar/task connectors, and harden live stage demos for the May 2027 Grand Final.

---

## Part 3: Pitch Deck Outline (12 Slides)

| Slide | Title | Key Points & Visuals |
|---|---|---|
| **1** | **Dubai-io: Your Sovereign Personal Agent** | Subtitle: *Know · Notice · Do — Built in Dubai for Everyday Life.* Clean light-mode hero visual. |
| **2** | **The Problem: Fragmented, Opaque Context** | Personal context scattered across 6+ apps; stateless chatbots forget you daily and hide what they store. |
| **3** | **Why Now: The Post-MIRA Landscape** | **MIRA** (March 2027) solves official UAE government services. **Dubai-io** owns everything else: your private life, daily priorities, and projects. |
| **4** | **Introducing Dubai-io** | One personal agent with three pillars: **Know** (auditable memory) → **Notice** (proactive Daily feed briefs) → **Do** (memory-grounded chat & approved task threads). |
| **5** | **Under the Hood: `temporal_note` Memory** | Visual of 7 life themes, hybrid `pgvector` (`BAAI/bge-m3`) + BM25 RRF retrieval, and temporal end-dating (facts evolve, never silently overwrite). |
| **6** | **Trust by Design: You Own Every Memory** | Show `"I noticed..."` two-visit confirmation, **Lower-to-0.01** (callable on demand, silent passively), fail-closed sensitive filter, and instant **Delete my data**. |
| **7** | **Proactive Daily feed & Task Threads** | 3:4 Today cards with `"Because..."` provenance chips + durable task threads that stop at explicit single-tap approval cards before any side effect. |
| **8** | **Chat That Knows You** | A familiar chat that answers from confirmed memory with inline sources; "You told me" facts and "I noticed" guesses shown differently. |
| **9** | **Architecture & Security Guarantees** | Clean system diagram: Clients (Expo/Electron) → FastAPI/LangGraph + Capability Registry → `temporal_note` + `cs_*` Identity → Sandboxed Widgets & Adapters. |
| **10** | **Live Traction & Engineering Depth** | Already engineered: `572` memory tests + `~700` API tests passing, real Google/chat ingestors, working mobile/web/desktop MVP, and cross-app memory bridge. |
| **11** | **Business Model & Ecosystem Leverage** | Freemium personal tier + Pro tier (pricing to validate in the accelerator); shares the sovereign `cs_*` + `temporal_note` backbone with `Majlis`. |
| **12** | **Roadmap to May 2027 Grand Final** | Dec–Jan: Prototype Submission → Feb–Mar: UI Polish + Connectors → Apr: Beta Cohort → May: Live Grand Final Stage Demo. |

---

## Part 4: Launch Feature Video Script (2:45 — Claude / OpenAI Style)

> Superseded 14 Dec: January demo is the lost-item-in-a-taxi trace, see plan.md Round 3.
>
> **14 Dec:** the contest now requires two videos per entry (2:00 demo + 6:00 pitch that includes the demo). See the video guide in `docs/plan/README.md` §3; adapt this script to the 2:00 demo.

- **0:00 – 0:22 | Hook (Clean Title + Split Screen):**
  - *Visual:* Minimal white canvas typography: *"The UAE built MIRA for government services. Who runs the rest of your life and work?"*
  - *Voiceover:* "Every day, your context is split between emails, calendars, and chats, and every chatbot starts from zero. Meet **Dubai-io** — a personal AI agent built on memory you actually own."
- **0:22 – 0:55 | Act 1 — KNOW (Real Memory Vault & Lower-to-0.01):**
  - *Visual:* Zoomed capture of `ConnectScreen` → Gmail/Calendar ingestion badge (`✓ Ingested into Temporal Memory`) → `VaultScreen` constellation across 7 life clusters → tapping an `"I noticed..."` card (`Confirm` / `Lower`).
  - *Voiceover:* "Dubai-io connects your consented sources into `temporal_note`, a hybrid vector-and-text memory engine. Nothing is hidden: inferred patterns wait for your confirmation, sensitive categories are fail-closed, and you can lower any memory's weight to 0.01 without erasing your ability to recall it later."
- **0:55 – 1:40 | Act 2 — NOTICE & DO (Proactive Daily feed + Single-Tap Approval):**
  - *Visual:* Zoomed capture of `TodayView` 3:4 cards with `"Because..."` provenance chip → tapping into `ChatView` → agent drafts a real multi-step task thread and pauses at a white approval card showing exact fields to be shared.
  - *Voiceover:* "Each morning, Dubai-io surfaces proactive Daily feed cards grounded in confirmed memory—never guesswork. Hand it a task and it plans across registered tools, stopping strictly at an explicit single-tap approval card before any external action."
- **1:40 – 2:25 | Act 3 — CHAT THAT KNOWS YOU:**
  - *Visual:* Zoomed capture of `ChatView`: the user asks an everyday Dubai question; the answer cites confirmed memory with provenance chips, and a "You told me" fact sits visibly apart from an "I noticed" guess.
  - *Voiceover:* "Ask anything, like any chatbot. The difference: Dubai-io answers from what you've confirmed, shows where each fact came from, and keeps guesses visibly separate from facts."
- **2:25 – 2:45 | Close — Sovereignty & Roadmap:**
  - *Visual:* Architecture summary card (`Know · Notice · Do` + `temporal_note` + `1,270+ tests passing`).
  - *Voiceover:* "Dubai-io: your memory, your day, your rules. Built in Dubai for the Create AI Agents Championship."
