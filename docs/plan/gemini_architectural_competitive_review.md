# Dubai-io Harness Proposal (v0.2) — Independent Architectural & Competitive Review

**Date:** 8 December 2026  
**Reviewer Role:** Software Architect, AI-Agent Engineer & Competition Evaluator  
**Subject:** `dubai-io-harness-proposal-v0.2.md`  
**Competition Target:** Dubai Create AI Agents Championship — *Best Personal AI Agent* Category  

---

## (a) Summary Verdict: **REVISE**

**Verdict:** Revise the architecture and demo scope immediately. **Do not** build a 50-shell website factory or pitch a corporate website builder as the flagship demo. Instead, adopt existing declarative UI composition protocols (such as **Google A2UI 1.0** or **Vercel `json-render`**) paired with your composable backend/query engine, and anchor the entire submission on **stateful personal mini-apps wired to user memory and personal connectors (email, calendar, personal data)**.

Three findings drive this verdict:

1. **The core execution principle is empirically validated, not just a hunch — but the infrastructure layer is already crowded (Verified).** Independent 2026 benchmarks from dbt Labs and AtScale confirm that constraining LLMs to a structured semantic/composable layer beats raw Text-to-SQL by 20–31 percentage points across frontier models while eliminating reasoning-latency spikes. However, the exact infrastructure proposed in v0.2—progressive tool disclosure, MCP component registries, JSON-to-component-catalog streaming, and full-stack software composition—shipped in production products throughout 2025–2026 (Google A2UI 1.0, Vercel `json-render`, Bit/Hope AI, shadcn.io MCP, Anthropic Tool Search).
2. **Strategic mismatch with both your stated goal and the competition category (Verified).** Dubai-io is intended to be a *personal AI assistant with high-quality user memory and email/tool integration* that also offers composable components to build from—not a template-website competitor. Yet v0.2 spends most of its architecture and its flagship live demo building a two-page Dubai Chamber corporate website with an admin CMS, benchmarked against Framer, v0, Codex, and Antigravity. Officially, the **Best Personal AI Agent** category *"recognises AI agents that enhance daily life, productivity, health, wellbeing, and personal decision-making."* A corporate website-builder demo risks misclassifying Dubai-io as a developer or business tool while missing actual 2026 personal-agent competitors (Macaron, Hark, OpenClaw, Gemini Spark/Opal).
3. **Timeline compression (Verified).** As of 8 December 2026, the Create AI Agents Championship Phase 02 build window closes in **January 2027** (third-party listings cite 1 January 2027 23:59 GST; the official page states registration closes in January 2027 with 24 semi-finalists announced in January 2027). That leaves roughly **3–7 weeks** to deliver a working prototype, pitch deck, and demo video. Custom registry normalization, visual VLM retrieval, multi-shell migration, and viewport-prioritized streaming cannot all be engineered and validated cleanly in that window.

---

## (b) Verified Competitor Matrix (as of December 2026)

The v0.2 matrix focuses almost entirely on developer UI libraries and coding agents. Because Dubai-io is a **personal assistant with memory and composable building blocks**, it faces overlap from *two* distinct markets: personal AI agents that generate mini-apps, and composable UI/app frameworks.

### 1. Missing from v0.2: Personal AI Agents with On-the-Fly Mini-Apps & Declarative UI Protocols

| System | Verified Capabilities (Dec 2026) | Overlap with Dubai-io | Status |
|---|---|---|---|
| **Google A2UI 1.0** | Released Dec 7, 2026. Open protocol where agents compose interactive UIs from pre-approved component catalogs without sending executable code; supports bidirectional RPCs (`callRendererFunction` / `callAgentFunction`), mixing multiple catalogs, and React/Angular/Flutter/SwiftUI renderers. | Directly implements Dubai-io's "model emits compact JSON intent, runtime renders tested components" pattern across surfaces. | **Verified** |
| **Vercel `json-render`** | Open-source generative UI framework (`@json-render/core`, `@json-render/next`, `@json-render/shadcn`). LLM streams JSON specs via `SpecStream` constrained to a typed component/action catalog; renders full Next.js apps with routes, layouts, SSR, and metadata. | Eliminates the need to build a custom slot-streaming renderer from scratch. | **Verified** |
| **Macaron** | Consumer personal AI agent with "Deep Memory" that spins up personalized mini-apps inside chat (calorie trackers, travel planners, habit trackers) tailored to remembered preferences. | Direct category competitor for *Best Personal AI Agent* combining personal memory + generated personal tools. | **Verified** |
| **Hark** | Private personal AI assistant featuring "Action Buttons" and "Panels"—mini-apps generated from natural-language descriptions—plus an encrypted credential vault. | Direct category competitor for personal assistant + composable personal mini-apps. | **Verified** |
| **OpenClaw** | Open-source local-first personal AI assistant gateway with messaging connectors (WhatsApp, Telegram, Slack, iMessage), 5,400+ community skills, and on-the-fly mini-app creation. | Closest open-source personal harness baseline for email/messaging + composable skills/tools. | **Verified** |
| **Google Opal / Gemini Spark** | Gemini Spark runs 24/7 background personal agent tasks; Google Labs Opal builds AI mini-apps. | Major platform baseline for personal agents + lightweight app creation. | **Verified** |
| **Anthropic Tool Search / Sidechat MCP** | Deferred tool loading and semantic search over tool catalogs; Sidechat reduces 465 MCP tools from 122,572 tokens to 648 tokens using `search_tools` + `execute_tool`. | Implements progressive operation-catalog disclosure already standardized at the client/gateway layer. | **Verified** |

### 2. Re-Audit of v0.2 Listed Competitors

| System | Verified Reality (Dec 2026) | Gap / Correction to v0.2 | Status |
|---|---|---|---|
| **Bit / Hope AI** | Explicitly markets *"From Code Generation to Software Composition."* Composes apps from existing design systems, reusable components, live backend services, and data connectors (e.g., "4 reused, 1 new, ~200 lines to review") with a built-in MCP server. | **Strongest architectural equivalent** to full-stack component reuse; not merely a UI kit. | **Verified** |
| **shadcn.io MCP** | 22 live MCP tools over 6,231 blocks and 215 open-source templates; includes `plan_page` (returns an ordered stack of blocks plus two alternatives) and `get_block`. | **Critical license catch:** shadcn.io Pro explicitly forbids redistributing blocks inside a template, UI kit, or website builder. | **Verified** |
| **affectUI** | 74 React components tailored to AI agents (agent trees, tool calls, traces, approvals) and SaaS dashboards; installs single files via shadcn CLI or MCP. | UI component library only, not a full-stack application harness. | **Verified** |
| **v0 API (v2)** | GA since August 5, 2026. Headless programmatic app-building agent with Vercel Sandbox, live iframe preview proxy, streaming/webhooks, stateful follow-up edits, and one-call deploy. | Much stronger baseline than assumed in v0.2—any assistant can already embed full-stack app generation via `npm install v0`. | **Verified** |
| **Google Antigravity 2.0 / SDK** | Standalone desktop app, CLI, Gemini API agent, and SDK with managed Cloud Run sandboxes, token budgets, and deterministic verification gates. | Supports bounded agentic loops with external verification—benchmark against its actual SDK/harness, not zero-shot prompting. | **Verified** |
| **Lovable / Replit Agent / Manus** | Lovable pairs React + auto-provisioned Supabase + MCP; Replit Agent runs full-stack cloud IDEs; Manus acts as an end-to-end research-to-deploy autonomous agent. | Missing from v0.2 despite being the dominant real-world baselines for non-technical users. | **Verified** |
| **Framer MCP** | Remote MCP server for Claude/Codex/Cursor to create pages, edit layouts/content, and manage CMS collections. | Strong for marketing sites/CMS; weak for stateful backend apps or code export. | **Verified** |
| **MCP Apps (SEP-1865)** | Standardized interactive HTML UIs rendered in sandboxed iframes via `ui://` resources and JSON-RPC over `postMessage`. | Confirmed reusable mechanism for inline interactive galleries and mini-app widgets. | **Verified** |
| **Remixable (`remixable.dev`)** | `site:remixable.dev` returned no indexed pages in search; public "Remixable" results refer to an unrelated digital-marketing suite. | **Unverified** — remove or re-verify the exact URL before citing as a baseline. | **Unverified** |

---

## (c) Technical & Architectural Critique (Questions 1, 2, 3, 5, 6)

### 1. Problem Diagnosis (Q1): Why did two websites take a week?
The week-long coding-agent struggle is **Plausible** as a real developer experience, but v0.2 jumps prematurely to *"agents lack prebuilt templates"* as the root cause. Three alternative explanations are not ruled out:
* **Specification drift & context rot:** Switching across six coding agents resets architectural context and coding conventions repeatedly, causing compounding repair loops.
* **Integration glue, not missing boilerplate:** Even with a template, 80% of multi-day bugs happen in environment setup, OAuth callbacks, CORS, database migrations, RLS policies, and webhook state—none of which vanish merely by downloading a shell.
* **Missing evidence:** No logs, prompt histories, commit diffs, or failure categorizations exist to separate *generation defects* from *ambiguous requirements* or *environment misconfiguration*.

### 2. Is this genuinely different from a Coding Agent + Template MCP + Warm Runtime? (Q3)
**As currently specified in v0.2, mostly no — with one real exception.**
* If you pair Claude Code, Codex, or Antigravity SDK with a curated template MCP server (like shadcn.io or a private repo registry), deferred tool search, and a prewarmed container, you already replicate ~80% of Sections 3–5.
* **Where a dedicated personal-assistant harness DOES add real differentiation (Plausible):**
  1. **Zero-code-emission runtime for routine personal tools:** Instead of letting an LLM write/edit raw TypeScript/SQL files on every user tweak, the assistant operates over *typed configuration contracts + declarative UI trees + composable backend operations* (the SQLAlchemy pattern applied to personal workflows).
  2. **Deep binding to personal state:** Coding agents don't live inside your personal memory, email, calendar, and recurring life workflows. A personal harness that knows *"every month I receive utility/bank PDFs in Gmail"* and composes a persistent personal finance dashboard out of tested email-parser + SQLAlchemy-aggregator + chart blocks is genuinely different from a coding agent.
  3. **Minimal integration to achieve the same result without overbuilding:** Build **one** standardized host runtime (Next.js + Postgres/SQLite-per-user + A2UI or `json-render` renderer + typed backend capability modules) exposed as tools to your assistant. You do not need a custom VLM screenshot search engine or a 50-repo shell switcher to deliver that value.

### 3. Architecture Corrections: Kill the "50 Full-Stack Shells" Plan (Q5)
Maintaining 50 independent full-stack applications—or even 10 foundations × 5 design variants—is an operational trap (**Plausible**, high certainty from software engineering economics). Every Next.js, React, auth SDK, or security patch multiplies maintenance cost across shells, and **shell switching with live user databases is a schema-migration nightmare**.

**Recommended Replacement Architecture (for a Personal Assistant with Composable Building):**
1. **One Unified Personal Workspace Runtime (not 50 shells):** Run a single, hardened, multi-tenant or per-user workspace shell with built-in auth, user memory, encrypted connector tokens (Gmail, Calendar, etc.), and a persistent personal data store.
2. **Declarative UI Composition Layer (`json-render` or A2UI 1.0):** Represent pages, dashboards, trackers, and forms as **typed JSON component trees** rendered by a curated library of 25–40 audited React/Tailwind components (charts, tables, kanban, forms, email-action cards, chat views) with swappable theme tokens (e.g., "make it feel like iOS" becomes a theme-token + layout-preset switch, **zero code rewrite and zero DB migration**).
3. **Composable Backend Capabilities (Executable Modules, Not Generated Glue):** Keep backend logic in small, audited, composable primitives:
   * Data ingestion connectors (Gmail reader, calendar sync, CSV/PDF upload)
   * Typed state/query engine (your composable SQLAlchemy/workflow blueprint)
   * Action primitives (reminders, scheduled jobs, email drafts, webhooks)
4. **Targeted Code Escape Hatch (Tier 2):** Only when a user explicitly asks for an external public website or custom logic outside the component catalog, delegate to a sandboxed code-generation worker (or v0/Antigravity API) using 2–3 starter shells—treating it as a secondary capability, not the core product.

### 4. Critical Assessment of the SQLAlchemy Experiment & Generalization (Q6)
* **External corroboration (Verified):** The observation that a small JSON payload + prebuilt SQLAlchemy composition beats raw LLM-to-SQL aligns with 2026 empirical benchmarks:
  * **dbt Labs (Apr 2026):** Modeled Semantic Layer reached **98.2%–100%** accuracy on Claude Sonnet 4.6 and GPT-5.3 Codex vs. **84.1%–90.0%** for Text-to-SQL, while keeping latency stable regardless of reasoning effort.
  * **AtScale (Oct 2026, BIRD-Interact, 410 questions, 7 LLMs):** Adding a semantic layer boosted accuracy by **+20 to +31 percentage points** across *every* model tested.
* **Why the founder-reported numbers (~80s vs <0.9s, ~90% success) are currently Unverified:**
  * **Timing boundary mismatch:** 80 seconds almost certainly includes multi-turn agentic retry loops, full schema ingestion, and heavy reasoning tokens (dbt Labs noted GPT `xhigh` reasoning averaging >20s per single attempt). Sub-0.9s likely measures a single small structured-output call (possibly on a fast/local model) plus local DB execution on small tables. Those boundaries are not apples-to-apples unless measured end-to-end from user prompt to verified result on identical hardware, models, and datasets.
  * **The `$NOW` failure mode reveals the exact boundary of DSLs:** Adding missing operators (`$NOW`, date arithmetic, window functions, cohort joins) works cleanly in a bounded domain like personal analytics, where 30–50 operators cover 90% of queries.
* **Does this generalize to full-stack software assembly? Only partially (Plausible):**
  * **Where it generalizes well:** Composing **data views, dashboards, CRUD trackers, forms, automations, and query workspaces** from typed JSON specs + tested modules (the exact domain of A2UI, `json-render`, and personal mini-apps).
  * **Where the analogy breaks down:** Arbitrary full-stack web apps have coupled cross-cutting state (auth flows, custom multi-step state machines, third-party webhooks, bespoke animations, relational migrations). Unlike a read-only SQL query, a bad "template switch" on a stateful app risks data loss, broken user customizations, and authorization regressions.
* **Omitted security & correctness risks in composable query execution:**
  * **Row-level tenant isolation & column allowlisting:** Even with allowlisted operators, JSON payloads can leak data if the compiler permits arbitrary foreign-key joins or filtering on sensitive/unindexed columns (timing side channels or DoS via Cartesian joins).
  * **Resource bounds:** Enforce query timeouts, row limits (`LIMIT`), maximum join depth, and AST complexity caps inside the SQLAlchemy compiler—never trust "millisecond execution" as a permanent invariant as data grows.
  * **Template/blueprint switching rule:** Do *not* switch foundations automatically based on a hardcoded "2 failed repairs" counter. Require (1) deterministic diagnosis (schema mismatch or unsupported capability vs. transient syntax error), (2) a lossless state-migration plan verified on a shadow copy of the user's data, and (3) explicit user confirmation showing diffed impact.

---

## (d) Critical-Path Demo Assessment & Category Fit (Questions 4 & 8)

### 1. Feasibility of Viewport-First Top-to-Bottom Streaming (Q4)
* **Text & layout targets ($\le 5\text{--}10\text{ s}$ shell, $\le 15\text{ s}$ header/hero, $\le 30\text{ s}$ text): Plausible and technically achievable** *if* you use a prewarmed workspace + SSE/WebSockets streaming small typed JSON patches (`slot.updated` / `SpecStream`) rather than regenerating React source files.
* **Image generation bottleneck (Verified risk):** Both **WaveSpeedAI** and **Higgsfield** operate asynchronous task queues with webhooks/polling and publish no universal latency SLA. Dispatching hero/above-the-fold media briefs immediately after intent extraction (second 1–2, in parallel with copy generation) is the right move, but expecting generated images to beat a presenter's scroll speed reliably during a live stage demo is fragile. You must design crisp skeleton/progressive placeholders and test $p_{95}$ latency on your exact chosen models.
* **Can header/hero render before app-specific auth setup without compromising security? Yes, with strict architectural separation (Plausible):**
  * The construction preview runs inside the **owner's authenticated workspace session** (isolated ephemeral preview token scoped only to `project_id` and `owner_id`, zero access to production/other tenants).
  * **Real security trap in v0.2:** Deferring backend authorization checks until "handoff" is dangerous. Enforce **deny-by-default server-side auth on all protected API routes from millisecond zero**; only the *preview UI shell* and *owner-scoped draft content* stream ahead of configuring end-user onboarding/OAuth providers.
  * **Genuine conditional handoff design:**
    1. Preview uses a short-lived `preview_session` cookie/JWT bound to a dedicated preview origin (e.g., `preview-{id}.sandbox.domain`) to prevent cookie leakage onto the main Dubai-io origin.
    2. While building, the runtime deploys/verifies the real app on its target origin/route with real server-side auth middleware active from the start.
    3. Only after deterministic health + auth-denial tests pass (verified via an unauthenticated `401/403` probe on protected endpoints), the harness revokes `preview_session` and transitions the viewport to the live target URL—landing on public home (for public apps) or real sign-in/onboarding (for gated apps).
* **What can be cached vs. what would make the demo misleading:**
  * *Legitimate prewarming:* Base container/runtime image, installed `node_modules`/Python packages, component catalog bundles, and vector/metadata index.
  * *Misleading / disqualifying:* Pre-fetching or pre-generating the specific demo prompt's copy, images, or hidden custom template; faking progress events on a timer; or pretending a client-side route redirect is a security boundary.

### 2. Category Fit & Contest Eligibility (Q8)
* **Verified official rules & context:**
  * Launched 7 October 2026 by Sheikh Hamdan bin Mohammed, run by Dubai Chamber of Digital Economy, replacing the Create Apps Championship.
  * Four categories (**Best Societal**, **Best Personal**, **Best Business**, **Best Youth** under 21), **AED 550,000 (~USD 150,000)** grant per category winner, plus **AED 1 million** for AI Agent of the Year.
  * **Best Personal AI Agent definition:** *"recognises AI agents that enhance daily life, productivity, health, wellbeing, and personal decision-making."*
  * **Timeline:** Phase 02 Build runs Nov 2026–Jan 2027; registration/submission (working prototype, pitch deck, demo video in English) closes in **January 2027**; 24 semi-finalists enter the Tech Accelerator in January 2027; semi-final pitch in March 2027; 12 finalists compete live in person in Dubai in the **first week of May 2027**.
  * **Jury discretion:** The Terms & Conditions state the jury evaluates on predetermined criteria and decisions are final and binding; exact rubric weights and third-party open-source/template originality clauses were not publicly visible in indexed snippets (**Unverified** — confirm directly via `createaiagents@dubaichamber.com`).
* **Strategic verdict on the demo:** Using a **Dubai Chamber corporate website + CMS** as your hero demo in the **Best Personal AI Agent** category is a category mismatch. Judges evaluating *Personal AI Agent* want to see an agent that remembers the user, reads their email/calendar, makes daily decisions easier, and **composes personal tools on demand**.
  * *Much stronger Personal AI Agent flagship demo:* Show Dubai-io using its **user memory + Gmail/Calendar integration** to notice an upcoming real-life personal goal (e.g., managing monthly bills/subscriptions, planning a trip, or preparing for the Create AI Agents Championship), then **live-composing a tailored, interactive personal workspace/dashboard** from audited components—streaming sections top-to-bottom—and running a sub-second composable SQLAlchemy query over the user's real extracted email data, followed by a one-prompt visual/functional evolution (e.g., *"add a budget alert rule and switch to a cleaner iOS card layout"* without losing any data). You can mention public page/PoC creation as an *additional* capability, not the headline.

---

## (e) Stronger Experiment & Benchmark Plan (Question 7)

The v0.2 benchmark section is unusually honest and self-critical—a major strength—but needs tighter controls to be falsifiable.

| Component | Correction to v0.2 | Pass / Fail Gate |
|---|---|---|
| **Stronger Baselines** | Keep A (raw coding agent) and B (same model + shadcn/template MCP + warm sandbox), and upgrade D to **head-to-head real 2026 systems**: (D1) `v0 API v2` stateful sandbox, (D2) `json-render`/A2UI declarative catalog, and (D3) `Bit / Hope AI` or `Lovable` for full-stack tasks. | Must beat **B** (not just A) to justify custom harness complexity. |
| **SQL Reproduction Protocol** | Run **30–50 held-out queries** (including unsupported/out-of-vocabulary queries, multi-table joins, date math like `$NOW`, and deduplication) across identical model + database snapshot. Log wall-clock split: `routing_ms`, `llm_ttft_ms`, `llm_total_ms`, `compile_validate_ms`, `db_exec_ms`, plus input/output/reasoning tokens and oracle-verified result-set equality. | Pass if composable engine hits **$\ge 90\%$ exact-match accuracy** on supported queries, **$100\%$ explicit graceful failure** on unsupported queries ($0$ silent wrong answers), and **$\ge 3\times$ median latency reduction** vs. single-shot + 1-retry Text-to-SQL with identical schema docs. |
| **Personal Mini-App Benchmark** | Replace generic corporate website tasks with **personal-assistant tasks** (e.g., build an email-fed expense tracker, evolve schema to add recurring alerts, restyle UI without data loss, build a custom habit/project tracker, plus 1 unsupported out-of-catalog task). | Pass if **$\ge 90\%$ functional test pass rate**, **$0$ auth/isolation failures**, **$\ge 2\times$ faster median time-to-verified-working-app** or **$\ge 50\%$ lower token cost** vs. Baseline B. |
| **Viewport Streaming Ablation** | Compare viewport-prioritized streaming vs. standard top-to-bottom parallel slot filling under identical LLM and media APIs across 10 trials. Measure time to first meaningful hero, placeholder dwell time, Cumulative Layout Shift (CLS), and total completion time. | Pass only if viewport scheduling reduces visible placeholder dwell time by **$\ge 30\%$** without increasing total completion time by $>15\%$ or causing $\text{CLS} > 0.1$. |

**Abandon / Pivot Triggers (when to drop custom infrastructure):**
1. If **Baseline B** (existing coding agent + curated MCP + warm container) matches Dubai-io within 25% on speed and reliability, **abandon building a custom shell registry** and focus purely on the personal memory + connector + A2UI/`json-render` layer.
2. If upfront maintenance/normalization time per template exceeds the projected token/time savings over realistic reuse counts, **drop multi-shell code templates** entirely in favor of one declarative catalog.
3. If the SQLAlchemy reproduction shows the 80s baseline was purely due to an old model or bad prompt, and a 2026 frontier model with modeled views hits $>95\%$ in $<3\text{ s}$, **keep the composable layer only for deterministic safety/repeatability**, not as a headline speed claim.

---

## (f) Five Largest Blockers, Smallest Prototype & Unresolved Questions (Question 9)

### Five Largest Blockers
1. **Deadline vs. scope explosion:** Building a personal assistant (memory + email/connectors) *plus* a 50-shell registry *plus* VLM retrieval *plus* viewport streaming *plus* live template migration before the **January 2027** cutoff will result in an unfinished demo.
2. **Category-demo mismatch:** Pitching a corporate website generator in *Best Personal AI Agent* risks losing to purpose-built personal life/productivity agents.
3. **Licensing & supply-chain traps:** Popular shadcn block registries (e.g., `shadcn.io` Pro) explicitly prohibit redistribution inside builders/templates. Every bundled component needs clean MIT/Apache/original provenance.
4. **Unverified empirical anchor:** The entire architectural thesis leans heavily on the founder-reported 80s vs. $<0.9\text{ s}$ SQLAlchemy experiment, which lacks reproducible logs, denominators, and comparable timing boundaries.
5. **Media & live-demo fragility:** External async image APIs (WaveSpeedAI, Higgsfield) introduce uncontrolled tail latency during a live stage reveal.

### Smallest End-to-End Prototype Before Submission (2–3 Week Build)
Build **one** tightly integrated vertical slice that proves every core thesis without building a 50-shell factory:
* **Personal Assistant Core:** Authenticated user workspace + persistent memory store + 1–2 live personal connectors (e.g., Gmail read/search + Calendar).
* **Composable Query Engine (Proved Live):** Your progressively disclosed JSON $\rightarrow$ SQLAlchemy compiler over the user's synced personal data (emails/transactions/tasks), instrumented with real latency and token telemetry.
* **Declarative Component Catalog (`json-render` or A2UI):** 12–15 MIT-licensed React/Tailwind components (KPI cards, filterable table, chart, timeline, form, detail drawer) + 2–3 switchable visual themes (e.g., Editorial, Modern iOS, Compact).
* **Progressive Top-to-Bottom Streaming + Real State Persistence:** SSE streaming of validated JSON section updates with live viewport priority, saving the resulting mini-app as a durable personal tool that updates automatically as new emails arrive—and survives a live layout/theme switch + new feature addition with zero data loss.
* **Reproducible Benchmark Appendix:** 20–30 held-out SQL + mini-app trials comparing your harness against a raw coding agent and a standard MCP baseline, giving judges hard numbers instead of claims.

### Explicit Unresolved Questions
1. **Exact submission cutoff & originality rules:** Does your registration close on **1 January 2027** or later in January 2027, and how does DCDE's judging rubric weigh proprietary orchestration over open-source frameworks (`json-render`, A2UI, shadcn/ui)? Verify directly with `createaiagents@dubaichamber.com`.
2. **Current state of the rest of Dubai-io:** How much of the personal memory system, email integration, and base assistant harness already exists in working code vs. concept?
3. **Target user persona:** Who is the concrete everyday user for the *Best Personal AI Agent* pitch—a busy Dubai professional managing personal admin/finances/projects, or a solo founder/creator?
4. **Actual SQLAlchemy experiment artifacts:** What model, dataset size, table count, and retry logic produced the 80s vs. $<0.9\text{ s}$ numbers?

---

## (g) Prioritized Changes to `dubai-io-harness-proposal-v0.2.md`

1. **Reframe Section 1 & Section 2 around the Personal Assistant + Composable Workspace thesis:** Explicitly subordinate "public website/SaaS template generation" to a secondary capability; put user memory, personal connectors, and durable personal mini-apps front and center.
2. **Replace Section 3 ("50 complete working shells") with a Two-Tier Composable Architecture:** Tier 1 = one unified workspace runtime + declarative component catalog (adopting A2UI 1.0 or `json-render`) + composable backend modules; Tier 2 = optional 2–3 starter shells for standalone exported sites.
3. **Replace the Section 7 flagship demo:** Swap the standalone corporate Dubai Chamber website demo for a **personal AI agent workflow** that reads personal context/email, streams a bespoke interactive personal app top-to-bottom, executes sub-second composable SQLAlchemy queries, and evolves the app live without losing state.
4. **Update Section 8 (Competitors):** Add **A2UI 1.0**, **Vercel `json-render`**, **Macaron**, **Hark**, **OpenClaw**, **Lovable**, **Manus**, and **Anthropic Tool Search / Sidechat**; remove or verify `remixable.dev`; add a licensing warning on commercial shadcn block libraries like `shadcn.io` Pro.
5. **Tighten Section 6 (SQLAlchemy) & Section 9 (Benchmarks):** Cite the 2026 dbt Labs and AtScale semantic-layer benchmarks as external context, add a strict 30-query reproduction plan with separated timing stages, and add explicit row-level security/AST-complexity guards to the JSON compiler spec.
6. **Align Section 10 (Sequencing) to the January 2027 deadline:** Cut VLM screenshot matching, multi-shell migration, and the 50-shell catalog from pre-submission phases; lock Phase 1–2 onto the 2–3 week vertical slice above.