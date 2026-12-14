# Dubai-io — Personal AI Desktop Harness

**Date:** 9 December 2026  
**Status:** Proposed feature and implementation addendum; not an approved replacement of the existing architecture  
**Suggested repository location:** `docs/plan/desktop-harness.md`  
**Product track:** Best Personal AI Agent (intended competition category; eligibility not verified here)

## 1. Product definition

Dubai-io is a personal AI assistant for people who live and work in Dubai. The enhanced desktop experience combines the simplicity of Claude Desktop, the multi-session coding-agent workflow envisioned in the Orca reference, inspectable personal memory, and the existing Dubai-io Know / Notice / Do architecture.

The harness is the execution layer beneath the product. It is not a new coding model, a collection of chatbots, a developer-only IDE, or a separate SaaS analytics product. A resident should be able to ask a question, delegate a task, receive a useful personalized update, or request a working application without knowing which model, agent, skill, connector, or memory engine is involved.

**Product promise:** Understand me, notice what matters, do the authorized work, and build tools when I need them.

| Layer | Responsibility |
|---|---|
| Personal assistant | Conversation, research, voice entry, task delegation and follow-through |
| Memory | Source-linked facts, preferences, people, interests and temporal context |
| Notice | Personalized discovery, morning brief, reminders and relevant task updates |
| Execution harness | Capability selection, scoped context, policy enforcement, approvals, execution, evidence and recovery |
| Workspace | Real project files, existing coding agents, isolated sessions, preview, tests and export |
| Executable library | Versioned, tested, reusable application shells, UI modules, backend operations and integrations |

The desktop interface is a unified experience, not six independent products. Today, Assistant, Memory and Workspace are its four principal destinations. Tasks and Sources are supporting views, accessible without adding permanent navigation clutter.

## 2. Relationship to the existing repository

Read root `CLAUDE.md`, `PLAN.md`, `ARCHITECTURE.md`, `docs/status.md`, existing memory and recommendation plans, and the actual implementation before proposing changes. Root rules remain authoritative. The available snapshots (`ARCHITECTURE.md`, 17 Nov; `memory.md`, 19 Nov; `context-prompt-for-cards.txt`) and the 9 Dec product briefing are the basis of this addendum. The live repository has not been inspected.

| Existing ruling | Proposed treatment |
|---|---|
| `apps/site` is the Next.js app; desktop packaging and UI work were parked | Explicitly request approval to reopen desktop/UI work; reuse the existing app and contracts instead of replacing them |
| `apps/web` frozen mobile PWA reference | Preserve the baseline; do not rewrite it as part of the harness |
| Native iOS and social/community work parked | Stay out of the harness MVP; revisit only after the personal-agent gates |
| LLM reads and proposes; deterministic action engine owns effects | Preserve; coding-agent writes are limited to an isolated, explicitly authorized project workspace, not user records or external actions |
| Hindsight behind `MemoryBackend` + `ScopeGuard`; one external backend | Retain; do not introduce Honcho as another backend without a measured benefit and a decision changing the lock |
| PostgreSQL + typed links; GraphRAG/graph database parked | Retain; Neo4j-style graph visualization is not a Neo4j deployment |
| WhatsApp manual export only | Retain; no unofficial linked-device integration or simulated live sync |
| One explicit approval per side effect; no batch approval | Retain; coding workspace permissions must not grant external-action authority |
| No new memory features until AC-1–AC-3 pass | Retain; mock UI can be designed, but live memory expansion must respect gates |
| No new database without measured need; no bid/quote workflow | Retain |

Existing components to audit first: `luna/`, `actions`, `tasks`, `projects`, `proactive`, `memory/`, `profile`, `recommendations`, `connectors/`, `lab/`, `apps/site`, and current tests. Reuse owner-scoped endpoints and schemas where possible. All paths added below are suggested, not claims that files exist.

## 3. Desktop design system

The visual direction combines the earlier Dubai-io warm-white Morning Brief, compact two-column cards, pastel category coding, an expandable right-side evidence panel, and a modern desktop assistant shell. Use the prior images as visual references, not literal specifications or evidence of working features.

### 3.1 Visual tokens (proposed)

| Token | Value / treatment |
|---|---|
| App canvas | `#FAFAF9` or warm off-white |
| Sidebar | `#F5F5F4` |
| Main cards | `#FFFFFF` |
| Primary text | `#171717` |
| Secondary text | `#737373` |
| Border | `#E5E5E5`, 1px |
| Primary accent | Deep Arabian Teal `#357F92` |
| Family / people | Soft rose |
| Career / work | Soft blue |
| Health | Soft green |
| Gadgets / technology | Mint |
| Finance | Lavender |
| Tasks requiring attention | Muted amber; red only for real errors or urgent states |
| Typography | Native system sans-serif (SF Pro on macOS), accessible fallback on Windows |
| Corners | 8–14px, depending on component |
| Density | Compact desktop controls, comfortable reading width, visible hierarchy |

Use images as meaningful thumbnails on feed cards and people nodes. No neon, glowing 3D graph, heavy glassmorphism, dashboard wallpaper, invented affinity scores, decorative gauges, oversized city banners, or excessive pills. Avoid duplicated global navigation and permanent technical metrics. Dubai branding should be subtle and consistent. Respect light/dark OS preferences eventually; light mode is the first design target.

### 3.2 Shared desktop shell

```text
┌─────────────────────────────────────────────────────────────────────────┐
│ Native window controls    Current session / page    Search    Profile    │
├──────────────────┬─────────────────────────────────┬────────────────────┤
│ + New task       │                                 │ Context inspector  │
│ Today            │ Main canvas:                    │ Plan / Sources /   │
│ Assistant        │ conversation, feed,             │ Files / Review     │
│ Memory           │ graph or workspace              │ (context-specific) │
│ Workspace        │                                 │                    │
│                  │                                 │                    │
│ Active sessions  │                                 │                    │
│ Recent sessions  │ Composer or page controls       │                    │
│ Settings / user  │                                 │                    │
└──────────────────┴─────────────────────────────────┴────────────────────┘
```

- Left rail: approximately 220–260px, resizable/collapsible; recent and active sessions grouped by project or task. Pin, rename, search, archive and resume.
- Center: the actual user activity. Conversation-first, not dashboard-first. Use readable chat width, expand for previews/graphs/editor when needed.
- Right inspector: optional, resizable, context-sensitive. Display sources for a selected card, run steps for an active task, diff for a code change, or properties for a graph entity. Close it to maximize focus.
- Bottom composer: text, attachment, supported voice input, current context and permission-aware capability picker. Model/agent selector only where relevant; hide implementation details by default.
- Keyboard shortcuts, command palette, global search, visible focus and keyboard-accessible controls. Do not rely on color alone. Arabic/English, RTL, timezone `Asia/Dubai`, AED and locale formatting should be first-class.
- Preserve selected session when switching pages. Never represent a minimized or disconnected local agent as still running without verified runtime state.

## 4. Screen inventory and behavior

| Screen | Essential contents | Priority |
|---|---|---|
| Today | Two-column personalized cards, Needs you, recent outcomes, category filters, evidence inspector | P0 |
| Assistant home | New task composer, recent sessions, relevant suggestions, context selection | P0 |
| Active assistant session | Chat, concise observable run activity, plan, scoped context, approvals, sources and result | P0 |
| Task detail / review | Timeline, proposed effect, exact approval snapshot, external wait, evidence and outcome | P0 |
| Sources & Privacy | Real connector status, imports, permissions, sync freshness, deletion and exclusion controls | P0 |
| Memory explorer | Seven life-theme folders, linked notes, timeline, confirmed facts, hypotheses and source history | P1, gates apply |
| People graph | Person thumbnails, typed edges, filter by relationship and time, selected-person inspector | P1, gates apply |
| Discovery | Personalized cross-topic feed with “Why this appeared”, save/hide/less like this | P1 |
| Workspace sessions | Parallel Claude Code/Codex sessions where supported, per-session branch/worktree, status and review queue | P1 |
| Workspace IDE | Explorer, editor, terminal, running preview, assets, tests, diff, project history and export | P1 |
| Library / build review | Retrieved asset options, compatibility, provenance, install plan, validation and alternative selection | P1 |
| Activity / settings | Unified audit, permissions, budgets, agent connection health and stop controls | P1 |

### 4.1 Today — Notice

Keep personal discoveries distinct from operational task urgency. The top section displays actual task lanes using `/api/today`; the feed shows compact source-linked cards (AI, gaming, career, gadgets, family, home, finance and local discoveries). Show two full cards per desktop row, with further cards visible on scroll. A quiet day can be empty. Card selection opens an inspector with the public source, relevant approved context, recommendation reason, timestamps and feedback controls.

The founder's League of Legends example demonstrates the intended discovery pattern: viewing gaming content can help rank a relevant game update alongside technical news. Do not fabricate game news or treat one anecdote as benchmark evidence. Inferred interests remain tentative and may only affect ranking in accordance with existing consent and confirmation rules; they do not independently trigger external notifications.

Preserve the existing card lifecycle (`new → seen → actioned → dismissed → resolved`, subject to AC-2). Never treat a news item as a task completion or approval.

### 4.2 Assistant — Ask and delegate

A new conversation is a session, not automatically a durable task. The user may ask a quick question, attach context, request research, or explicitly delegate a tracked outcome. Render answers normally; when the assistant uses tools, show compact progress lines grounded in actual tool events: “Retrieved two approved messages”, “Draft ready for review”, “Waiting for provider response”. Do not show hidden chain-of-thought or invented progress percentages. The inspector shows inputs, sources, execution evidence and decisions, not private model reasoning.

Suggested actions must be relevant to the user's permitted context. A user can stop a run, inspect its scope, remove temporary context, or request a human-readable result. The app must explain unavailable capabilities rather than render nonfunctional buttons.

### 4.3 Task detail — Do

Represent durable tasks with the existing task/action contracts, revisions, and evidence. A task card shows outcome requested, current state, most recent verified event, next step, and last checked time. Distinguish “draft prepared”, “inquiry sent”, “waiting for response”, and “outcome confirmed”. Do not conflate them.

Use the RTA fine-appeal scenario as the main demonstration: retrieve approved correspondence, prepare inquiry, show exact recipient/body/attachments, require approval, dispatch only through a verified adapter, wait for provider evidence, then report the actual response. If an adapter is unavailable, prepare a draft and offer a manual handoff. Do not imply RTA integration, cancellation, or a successful appeal without evidence. Fixture-mode demonstrations must be visibly labeled.

### 4.4 Memory explorer and person graph — Know

Use Obsidian-inspired notes and a Neo4j-inspired property-graph presentation over existing PostgreSQL `entities` / `links` or `mem_relationships`. This is a projection, not a new store, and does not require Cypher or Neo4j. Support the seven existing life-theme folders; allow graph, list, timeline and source views.

**Person graph requirements:**

- Small circular profile-photo thumbnails only when legitimately available and permitted; initials fallback. Never synthesize a contact photo and present it as real.
- Nodes represent entities; edges represent explicit typed relationships, not an invented fully connected social mesh. Use person, organization, group, project, event and issue visual shapes where supported by the approved entity schema. Any new entity kinds require schema review.
- Color edges by semantic relationship family: professional blue, friendship green, family violet/rose, romantic rose, issue/action amber or coral. Node ring may reflect selected category; multiple roles are badges, not duplicate identities.
- Use direction consistent with meaning; e.g. `PARENT_OF`, `MANAGES`, `MEMBER_OF`, `WORKS_ON`, `RELATED_TO`, `MENTIONED_IN`. Symmetric relationships such as `FRIEND_OF` have a canonical stored direction and a visually symmetric presentation; avoid duplicate reverse edges. These names are proposed mappings, not an assertion that they already exist in the DB.
- Relationship records include owner, source/target IDs, type, source evidence, temporal validity, trust tier and scope. Display inferred non-sensitive links distinctly (e.g. dashed) and only after applicable qualification. Sensitive relationships are not inferred; require explicit user confirmation.
- No “affinity 84%”, emotional ratings or inferred psychological judgments. Use defensible activity counts, with source coverage and timeframe, where appropriate. Contact counts do not imply message completeness.
- Selected-person inspector: confirmed roles, linked projects/events, dated communication evidence, commitments, source limits, and edit/forget controls. Merge identities only with the existing confirmation workflow.
- Start with a bounded neighborhood (one hop), expand on demand, search/filter by relationship, theme and date, support zoom/fit and accessible list equivalent. No unreadable edge spaghetti; hide edge labels until selection or zoom when necessary.

Example logical relationship pattern (illustrative property-graph notation, not an executable database query):

```text
(:User)-[:WORKS_ON]->(:Project)
(:Person)-[:MEMBER_OF]->(:Organization)
(:Person)-[:PARENT_OF]->(:Person)
(:Project)-[:RELATED_TO]->(:Issue)
(:Memory)-[:SUPPORTED_BY]->(:SourceRecord)
```

For the actual implementation, adapt the existing allowed entity types and link contracts. Preserve deletion, supersession, `valid_from`/`valid_to`, trust tiers, source-level scopes and the no-decay-to-zero rule. Markdown remains an export/view, never the runtime authority.

### 4.5 Workspace — Orca/Claude-style agent sessions

When a request requires a real tool or application, offer to open a workspace associated with the current assistant session. An ordinary resident may use a simplified Plan / Preview / Review view. Advanced users may reveal Code / Terminal / Tests / Diff / Agent sessions.

Each session has a goal, selected agent adapter, workspace root, Git branch/worktree where applicable, explicit context scope, runtime state, budget, and result. Multiple independent tasks may run in parallel with isolated write ownership; conflicting edits are never applied silently. Present a session list, running/waiting/blocked/stopped status, recent activity, and reviewable diffs. A human or designated reviewer verifies changes before merge.

Use existing Claude Code and Codex through supported interfaces. Do not build a custom foundation model, extract subscription credentials, emulate undocumented authentication, assume a subscription covers third-party embedding, or claim provider support until verified. An optional Code-OSS integration or extension prototype is preferred over committing to a fork before feasibility is demonstrated. Verify extension registry/distribution rights, provider terms and runtime availability before shipment.

## 5. Harness architecture

```mermaid
flowchart TD
    A[Desktop shell] --> B[Session and intent router]
    B --> C[Scoped context broker]
    C --> D[Existing memory and connectors]
    B --> E[Capability and asset registry]
    C --> F[Execution policy]
    E --> F
    F --> G[Existing deterministic action engine]
    F --> H[Isolated coding workspace runner]
    G --> I[Evidence and durable task state]
    H --> J[Tests and review gate]
    J --> I
    I --> K[Event stream and UI projection]
    K --> A
```

### 5.1 Core modules

| Component | Proposed responsibility |
|---|---|
| Session manager | Conversation/task/project references, lifecycle, resume, isolation and event correlation |
| Intent router | Small typed request; choose answer, research, task, build or unsupported fallback |
| Context broker | Owner-bound retrieval through existing `ScopeGuard`, source and egress policy; minimal relevant facts |
| Capability registry | Existing operations, input/output schema, permissions, evidence requirements and availability |
| Agent adapter | Start, stream normalized public events, stop, inspect/recover supported agent sessions |
| Workspace manager | Create isolated root, stage changes, protect paths, Git worktree/branch, preview and cleanup |
| Asset registry | Find compatible immutable working software and install verified versions directly |
| Policy engine | Validate requests and scope, enforce approvals, budgets, allowed operations and network access |
| Validator / reviewer | Run acceptance tests, security checks and review diffs; decide eligibility for merge/export |
| Event ledger | Persist observable events and evidence; serve UI projections through existing SSE or compatible transport |

The existing action engine owns external effects, task engine owns task state, memory service owns personal facts, and coding runner owns only authorized workspace-local operations. Do not create parallel sources of truth. Prefer adapters over rewriting working logic. Use progressive capability discovery: a compact descriptor catalog first; load detailed schemas only for plausible operations. MCP and skills may be supported through adapters but are never implicitly trusted or exposed wholesale to the model.

### 5.2 Execution lifecycle

```text
User intent → resolve session and relevant authorized context
            → choose existing capability or retrieve compatible assets
            → validate typed inputs, scope, budget and prerequisites
            → prepare exact review/approval if required
            → execute deterministically or through isolated agent runner
            → persist actual events and evidence
            → validate outcome, report result or explicit blocker
```

Use the existing durable task state machine where implemented. A proposed coding-run state machine is separate from task status: `created → preparing → running → validating → review_ready → completed`, with `waiting_user`, `blocked`, `failed`, `stopped` states as appropriate. A stopped/failed run cannot imply task completion. Track runtime liveness and workspace state after restart; never assume a lost process completed. Persist enough metadata to resume or safely restart; never blindly repeat an ambiguous external action.

### 5.3 Illustrative typed contracts

```ts
// Proposed DTOs: reconcile with existing packages/contracts and backend schemas.
type RunRequest = {
  sessionId: string;
  taskId?: string;
  projectId?: string;
  goal: string;
  mode: 'answer' | 'research' | 'task' | 'build';
  contextRefs: string[];
  agentAdapterId?: string;
};

type RunEvent = {
  runId: string;
  seq: number;
  at: string;
  kind: 'started' | 'capability_selected' | 'retrieval_completed'
    | 'approval_required' | 'asset_installed' | 'workspace_changed'
    | 'check_result' | 'blocked' | 'stopped' | 'completed';
  summary: string; // user-visible activity, not private reasoning
  evidenceRefs: string[];
};

type AssetManifest = {
  id: string;
  version: string;
  kind: 'shell' | 'ui' | 'backend' | 'schema' | 'operation' | 'integration';
  capabilities: string[];
  sourceRef: string;
  checksum: string;
  license: string;
  compatibility: Record<string, string>;
  dependencies: string[];
  configSchemaRef: string;
  testSuiteRef: string;
};
```

The server resolves owner identity; client-supplied references never establish ownership or permission. Store run metadata only after a repository audit confirms whether existing session/task/project tables already cover it. If new records are necessary, propose minimal owner-scoped migrations and indexes, not a new database. Large logs and code remain in authorized project storage; redact secrets before indexing/exporting. Never ingest coding logs into personal memory by default.

## 6. Retrieval-first executable library

The distinctive engineering hypothesis is that a harness can improve verified delivery by selecting and installing working implementations before asking a coding agent to generate new code. The library contains actual executable assets, not screenshots, prompt collections or source-code snippets pasted into context.

### 6.1 Asset classes

- Application shells: dashboard/CRUD, authentication, messaging, marketplace/swipe interface, personal tracker.
- UI sections: navigation, cards, tables, forms, search, filters, settings and accessible layout primitives.
- Backend modules: auth, persistence, uploads, notifications and approved service adapters.
- Deterministic operations: reusable query/aggregation logic, date normalization, report generation and data transformations.
- Integration adapters: documented interfaces, permissions, test doubles, expected outcomes and failure handling.
- Alternative blueprints: compatible different approaches for requirements that the current implementation cannot satisfy.

Start with one to three complete, mutually compatible foundations. A 50-shell library is a possible expansion goal, not a launch requirement. Each asset must have a pinned version, license, content hash, configuration contract, dependency constraints, documented assumptions, acceptance tests and security review. Do not install unreviewed community code or run arbitrary post-install scripts by default.

### 6.2 Build workflow

1. Parse the application goal into required features and constraints, keeping the user's stated requirements distinct from defaults.
2. Search the library using capability metadata and, where helpful, semantic retrieval or approved visual reference indexing. Filter by runtime, framework, dependency compatibility, license and security requirements before ranking.
3. Retrieve only the selected manifests and a bounded summary; do not inject the entire library into the model context.
4. Produce an install/compose plan with selected versions, covered features, missing features and any permission-required operations.
5. Install the verified source files directly into an isolated workspace from the registry. Pin dependencies and verify checksums. Reuse a compatible pre-warmed runtime if available; distinguish warm and cold starts.
6. Configure typed slots (theme, content, routes, entities, schema, adapters) using deterministic tools where possible.
7. Allow the coding agent to patch only gaps and genuine customization. Scope write access to the project and selected paths; use reviewed broader access if essential. Do not block legitimate out-of-catalog work just to maximize reuse.
8. Launch a working preview when meaningful functionality is ready. Report actual readiness events rather than simulated progress. Nonessential images can be generated in parallel without blocking core functionality.
9. Run functional, authorization, persistence, integration, dependency and security checks relevant to the requested tool. Record exact commands/results and unresolved failures.
10. Present the diff, reviewable changes, test results and runnable source. Export or merge only after the required validation and review gates.

**Harness enforcement:** general generation is preceded by an explicit retrieval decision (`selected`, `partially_covered`, `no_compatible_asset` or `retrieval_unavailable`). The policy records the chosen versions, coverage gaps and reason for fallback. Retrieval must transfer actual source files; an LLM reading a template and recreating it does not count as installation.

### 6.3 Alternative-solution switching

Repeatedly patching the same architecture is not always the right response. When the required capability is incompatible or the same validation criterion fails twice, evaluate alternatives. The two-failure threshold is an initial experiment, not a proven optimum.

Compare required coverage, compatibility, patch effort, migration cost, test confidence, security and risk to user data. Stage the alternative separately; preserve data and approved customizations; provide rollback. Require explicit approval for destructive or high-risk migrations. If no alternative is suitable, disclose the gap and offer bounded custom implementation or an honest blocker.

### 6.4 Example: Horse Tinder demonstration

User request: “Build a Tinder-style application for horses, including profiles, swipe matching, messaging, authentication and persistent data.”

```text
Assistant session
  → requirement set: profile CRUD + swipe + mutual match + chat + auth + persistence
  → library search: compatible matching shell + auth + messaging modules
  → install verified files in isolated project
  → configure horse profile model and imagery
  → agent implements uncovered requirements
  → preview and test
  → review diff and deliver editable source
```

Acceptance tests include registration/sign-in, protected routes, profile creation/editing, swipe recording, mutual-match correctness, authorized messaging only, persistence across reload/restart, and data isolation. Do not claim the application works until relevant tests pass; if a feature is mocked, label it.

## 7. Agent adapters, parallelism and workspace isolation

### 7.1 Adapter responsibilities

Each adapter exposes a consistent lifecycle: detect installation/auth status, report supported capabilities, launch in the assigned workspace, stream observable events, stop, inspect final artifacts, and recover/resume only where officially supported. Provider-specific events remain raw in restricted logs only as necessary; the UI uses normalized summaries. Verify the exact CLI/SDK command flags, auth mechanism, permission hooks, terms and entitlement constraints against current official documentation before integration.

Do not copy proprietary Claude Desktop or Orca UI assets, assume Orca's internals, or bypass provider restrictions. These are UX/product references. Prefer a supported integration and a thin adapter over duplicating an agent execution engine.

### 7.2 Parallel session policy

- Independent write tasks receive separate Git worktrees/branches or equivalently isolated project snapshots. Read-only analysis may share approved inputs.
- One writer per workspace. The orchestrator assigns a bounded objective, scope, expected outputs, acceptance criteria and budget per agent.
- The main assistant remains responsive while supported local runs execute. Show real process state, not a simulated always-online assistant; if the local host is stopped, disclose that work has stopped or cannot be observed.
- A reviewer receives only the necessary diff, relevant task specification and test evidence. A second model review is advisory; deterministic gates remain authoritative.
- Before merge, check branch base/revision, affected files, conflicts, tests and permissions. Re-evaluate after conflict resolution. Do not automatically merge because the coding model said its work passed.
- Persist a concise handoff (goal, decisions, files, blockers, tests, next steps) for supported model/provider switching. Project handoffs are operational context, not personal memory.

### 7.3 Workspace safety

Run untrusted code under a least-privilege worker with restricted filesystem access, approved network destinations and bounded process resources. Git worktrees alone are not security sandboxes. If an adapter cannot enforce the required isolation, do not offer autonomous execution for that adapter. Keep preview origins isolated from the host app and credentials; never weaken CSP or browser origin protections to make a preview work. Do not give coding agents unrestricted access to the resident's email, vault, tokens, entire home directory or other projects. Do not expose inherited environment secrets, and avoid command injection by validating structured arguments. Revoke scopes on stop; stop child processes; preserve evidence and provide cleanup. Do not use untrusted tool output or source content as instructions.

Permission categories must distinguish reading, staging workspace-local edits, executing tests, installing dependencies/network access, merging/exporting/deploying, and external resident actions. A permission for a build is not a permission to pay, send email, change official records or transfer personal data. Follow the existing per-side-effect approval rule and show exactly what will happen. No silent `Allow all` for consequential actions.

## 8. Memory, ranking and personalization integration

Keep the existing local session layer and one active external `MemoryBackend`. Preserve `ScopeGuard`, startup health check, local fallback with visible degraded status, existing trust tiers, source evidence, temporal validity, `Never Remember`, and scope-specific recall. Do not introduce Honcho/Neo4j/Graphiti as additional production databases in this addendum. Honcho-inspired ideas may be evaluated only under existing gates; the later briefing's suggestion to compare backends requires explicit reconciliation with `MEM-01`.

### 8.1 Data sources and UI status

| Source | Initial approach |
|---|---|
| Gmail | Existing read-only pilot/authorized connector; verify actual OAuth and scopes; outbound separate |
| Calendar | Existing proposed/mock-tested connector; live authorization and acceptance must be proven |
| WhatsApp | Manual user exports only; show missing media/history and identity limitations |
| YouTube | Permitted export of watch history and documented APIs for available feeds; do not imply a full history API |
| Browser history | Explicit local import or supported permissioned mechanism; no silent capture |
| Chat history | User-supplied exports or supported integrations; source-bound retention and deletion |
| IDE sessions | Project-scoped by default; optional explicit promotion of lasting user facts, with confirmation where required |

Never show “connected” or “synced” unless the actual connector reports it. Show last successful sync, permitted scopes, coverage limits, revoked/unavailable state, and import controls. Every deletion must reach derived search indexes and future ranking/context inputs per existing rules. Confirm sensitive categories and identities explicitly. No synthetic relationship scores. Keep approved private data separate from advertising and external model calls.

### 8.2 Personal feed pipeline

Use approved recent activity and confirmed preferences to find candidates from permitted public sources. Start with a simple baseline (recency + topic relevance), then evaluate embeddings/two-tower retrieval and reranking only if beneficial. Deduplicate, filter freshness and quality, show source/time and a clear reason for each card, and learn from explicit feedback while respecting scope. Do not use private email text as a public search query; translate only permitted non-sensitive topic labels. Use the existing FTS/BM25-first memory retrieval policy and a bounded semantic stage. The graph is optional visualization/retrieval support, not a mandatory dependency for the daily feed.

## 9. Proposed technical integration and repository layout

Audit before creating anything. Suggested locations below are illustrative; adapt to the actual repo structure and preserve existing ports, contracts and deployment conventions.

```text
apps/site/                      # reuse existing React/Next.js surfaces
  .../assistant/                # session UI + composer + context inspector
  .../today/                    # existing Today projection + discovery cards
  .../memory/                   # graph/list/timeline/notes, gated
  .../workspace/                # agent sessions, preview, review and code entry
apps/desktop/                   # optional thin native host, pending decision
apps/api/app/
  actions/                      # existing authority for external effects
  tasks/                        # existing durable task lifecycle
  memory/                       # existing memory and scope policy
  connectors/                   # existing source authorization
  harness/                      # proposed coordination and adapter contracts
  workspace/                    # proposed isolated runner/registry integration
packages/contracts/             # reuse existing contract generation if present
assets/registry/                # proposed versioned manifests and verified sources
```

Use a thin desktop shell over the existing UI rather than starting a second app. Decide between Electron, Tauri or a web-first/native-helper prototype based on the smallest working cross-platform process bridge, isolated workspace, update model and security. Do not select a final framework or ship native access without an explicit decision. A Code-OSS extension prototype can prove session/preview functionality before introducing a separate editor or fork. Keep local and server responsibilities explicit: local runner for authorized filesystem/agent processes; server-side owner checks for personal data/actions; authenticated scoped communication between them. No new ports, packages or migrations until the live repo audit confirms need and compatibility.

## 10. Implementation phases and acceptance gates

Do not proceed to a full desktop rewrite or large asset catalog until the first vertical slice is verified. Use existing tests, small reviewable branches, and a handoff file for each phase. Branch names below are suggested, not instructions to create them before approval.

| Phase | Proposed branch | Deliverables / exit criteria |
|---|---|---|
| 0 — Audit and decisions | `plan/desktop-harness` | Map actual code to this addendum; confirm authority, scope reopening, memory gates, supported agent APIs/auth, framework and contest requirements. Produce gap list and explicit decisions. No speculative build. |
| 1 — Resident-first vertical | `feat/harness-resident-task` | Existing task/action path integrated with a conversation-first UI, exact approval, verified external result or manual handoff; evidence and restart handling. Complete one lawful test workflow without claiming an unavailable RTA integration. |
| 2 — Desktop session shell | `feat/harness-sessions` | Reuse site UI, collapsible panels, session persistence, one supported coding adapter, real lifecycle/stop, isolated project, preview and logs. Validate host choice before expansion. |
| 3 — Memory and discovery | `feat/harness-memory-ui` | AC-1–AC-3 satisfied first; approved source import, editable memory projection, graph with typed links, evidence inspector and baseline-ranked feed. Validate scope, identity and deletion. |
| 4 — Retrieval-first workspace | `feat/harness-asset-registry` | One to three tested assets, manifest registry, actual file installation, deterministic config, scoped agent patching, validation and export. Test covered and out-of-catalog requests. |
| 5 — Parallel execution and review | `feat/harness-parallel-review` | Second supported agent where permitted, isolated write sessions, observable state, diff review, conflict handling, stop/recovery, reviewed merge, alternate solution switch. |
| 6 — Evidence and demo | `test/harness-benchmark` | Compare fair baselines, report metrics and failures; produce resident-first competition demo and separate software assembly demonstration. |

Run independent reviews of each branch's architecture, security and functional acceptance before merge. No agent self-certification. Keep project tests green; record which integration tests are live, mock, or fixture. No new feature should compromise the resident-assistant path or bypass the existing gates.

### 10.1 Required acceptance tests

| ID | Scenario | Pass condition |
|---|---|---|
| H-01 | Resume conversation | Correct owner/session restored; no cross-user context |
| H-02 | Capability unavailable | Explicit blocked/manual alternative; no fake execution |
| H-03 | Approval drift | Changed recipient/body/attachment/revision invalidates prior approval |
| H-04 | Ambiguous send | Unknown status, provider reconciliation, no automatic resend |
| H-05 | Context and memory deletion | Revoked/forgotten data absent from new retrieval, indexes and ranking; no stale resurrection |
| H-06 | Graph fidelity | Typed evidence-backed edges, confirmed identity resolution, correct direction and temporal state |
| H-07 | Asset retrieval | Actual checksum-verified files installed; manifest/version/coverage recorded |
| H-08 | Out-of-catalog build | Honest fallback decision, bounded customization, no fake reuse claim |
| H-09 | Agent isolation | No unauthorized cross-workspace, personal data or credential access |
| H-10 | Concurrent changes | Independent branches/workspaces; conflicts surfaced; review/test required before merge |
| H-11 | Stop/restart | Runtime state reconciled, child process stopped when applicable, no phantom completion |
| H-12 | Validation failure | Failed test remains visible; export clearly incomplete or blocked by release policy |
| H-13 | Alternative switch | Staged alternative tested; data preserved; rollback and high-risk approval enforced |
| H-14 | Personalized feed | Source/date/reason valid; duplicate/irrelevant items limited; feedback respected |
| H-15 | Demo honesty | Fixture state visibly labeled; actual successful outcomes require evidence |
| H-16 | Preview isolation | Project code cannot access host credentials/session or escape allowed origin/filesystem |
| H-17 | Provider loss/budget exhaustion | Clear blocked state, bounded retry, preserved project and no fabricated progress |

## 11. Measurement and demonstration strategy

### 11.1 Resident-first competition demo

Show a relevant daily brief, explain a recommendation using source evidence, delegate a resident task, request explicit approval, and track the real outcome. If the workflow cannot receive a live response during the demonstration, show a genuine pending state or a clearly labeled fixture. Then optionally build a small useful resident tracker through the Workspace. The user should experience one assistant, not be required to operate the IDE to obtain ordinary assistance.

Do not imply official affiliation, government write access, competition eligibility or verified results not actually demonstrated. Confirm competition rules separately. Use only consented or synthetic demonstration records.

### 11.2 Separate social-media comparison

Use the Horse Tinder application prompt or held-out tasks with the same coding agent/model, comparable compute/budget, equivalent requirements, acceptance tests and cold/warm conditions:

- A: normal coding-agent baseline.
- B: same agent with access to the same assets and a fair retrieval instruction.
- C: same agent under the Dubai-io retrieval-first policy and execution harness.

Record time to first meaningful preview, end-to-end time to verified completion, task success, costs/token estimates, repair attempts, installed asset count, actual generated/changed code, security/functional failures, asset preparation overhead and runtime state. Publish results across multiple tasks, not just the best prepared example. Disclose accelerated footage/replays. If baseline B matches C, adopt simpler infrastructure rather than maintaining a redundant custom harness.

### 11.3 Deterministic operations example

Founder-reported SQL experiment: free-form LLM SQL took roughly 80 seconds and often failed; a composable SQLAlchemy operation layer with a small typed payload reportedly returned results in under 0.9 seconds with around 90% success. Treat this as a motivation to select reusable operations rather than regenerate them, not as a measured harness result. Reproduce using identical dataset/model/question sets, timing boundaries and a correctness oracle. Domain-specific SQL performance does not imply equal gains in arbitrary software generation.

## 12. Visual reference inventory

The current conversation produced concept screenshots and boards; earlier project images establish the warm-white, pastel card and inspector design. Use these visual references only for UI direction. They contain sample data, sometimes inconsistent dates/status/relationship details, and are not valid runtime fixtures without review.

| Reference filename | Use |
|---|---|
| `Dubai-io Morning Brief Dashboard.png` | Earlier warm-light desktop layout, compact cards and right inspector |
| `Quest Desktop Dashboard in Pastel Tones.png` | Earlier category colors; retain Dubai-io branding and teal primary accent |
| `a_clean_modern_macos_style_desktop_app_ui_screens.png` | Updated Today feed and evidence panel |
| `a_crisp_modern_light_mode_dashboard_ui_for_dub.png` | Person graph with thumbnails and typed relationship labels; remove unsupported affinity and Neo4j connection claims |
| `a_crisp_clean_modern_ui_screenshot_of_a_dubai_io.png` | Assistant/task approval and lifecycle concept; verified outcome only with actual evidence |
| `a_clean_detailed_screenshot_of_a_light_mode_ide.png` | Code, preview, terminal, tests and review concept |
| `a_clean_modern_macos_style_app_ui_showcase_collag.png` | Six-surface overview, not a detailed implementation blueprint |
| `a_wide_high_detail_composite_ui_design_board_for.png` | Nine-surface design board, not independent full-size UI specifications |

Filenames are conversation references, not confirmed repository paths. Copy approved images into a repository reference directory separately if needed; this Markdown does not bundle image files. The boards do not fully specify the parallel-agent session screen, review queue, or real runtime state; implement those from the behavior requirements above and create dedicated full-resolution designs if needed.

## 13. Decisions and limitations

1. Desktop-first harness is the proposed direction; the November architecture parked desktop packaging/UI work. Obtain explicit reconciliation before editing.
2. Keep the existing single personal-agent contest scope. Workspace is a capability, not a competing flagship product. Full browser, native mobile, social and enterprise dashboards remain deferred unless separately approved.
3. Retain Hindsight/typed PostgreSQL links and existing privacy rules. The Neo4j visual grammar is not authorization to introduce a graph database. No speculative expansion before memory acceptance gates.
4. No verified live repo audit, provider license/auth audit, current contest verification, or live benchmark was performed for this document. Proposed paths, contracts, adapter behavior and phase branches require validation against actual code and current terms.
5. The framework choice, exact agent APIs, asset catalog composition, graph rendering library and native packaging are intentionally undecided. Select the smallest approach that passes the prototype gates.
6. The phase order is proposed. The founder should approve reopening UI/desktop scope and any change to existing hard rules. If IDE complexity threatens the resident-first demo, ship the smaller personal-assistant experience and a bounded workspace capability demonstration.

## 14. Instructions for the repository coding agent

Use this document as a proposed addendum, not permission to implement everything immediately.

1. Read authoritative repository rules, plans, status and actual code. Never read or print credentials or `.env` secrets.
2. Map existing implementation and tests to each requirement above. Classify as implemented, partial, missing, blocked or deliberately deferred, with file references and evidence.
3. Report any conflicts with current architecture, memory gates, auth, privacy, scope and provider terms. Do not silently override a lock.
4. Propose the smallest viable resident-first harness vertical slice, then a staged desktop/workspace plan. Identify reuse candidates, dependencies, migration requirements and alternatives.
5. Assign independent review tasks to existing agents where supported; separate write branches/workspaces. Review proposals before finalizing the implementation plan.
6. Obtain explicit approval for scope changes, destructive operations, new paid resources, external actions and merge/release decisions as required by existing rules.
7. Implement only the approved phase; keep branches focused, run functional and security tests, record evidence and blockers, and re-review before merging.
8. Update the canonical architecture and status only after decisions are approved and verified. Do not present a mockup, demo fixture, agent assertion or planned feature as shipped functionality.

**Final product principle:** Personal assistant first; memory and discovery make it relevant; the harness makes it capable; the IDE is available when useful; reusable executable assets make delivery measurable. Every consequential action remains permissioned, traceable and verifiable.

## 15. Review against the repo and the concept images (Claude, 9 Dec 2026)

Decision context: D25 (`docs/submissions/shared/founder-decisions.md`) keeps the harness in Dubai-io as a **secondary** capability, "builds small personal tools from your memory". The headline stays memory + chat + Dots + the desktop status bar. The January video shows the harness only if one tool works end to end by about 20 Dec.

### 15.1 Reconcile with the live repo before building

| This addendum says | Repo today | Change |
|---|---|---|
| `apps/site` is the app; desktop framework undecided (§9, §13.5) | `apps/site` paused 9 Nov. Dubai-io ships as `apps/mobile` (Expo) and `apps/desktop` (**Electron**, 24 Nov) | Build the desktop shell and status bar in `apps/desktop`; the framework question is already answered |
| Hindsight `MemoryBackend` + `ScopeGuard`; AC-1–AC-3 gates (§2, §8, §10) | Memory engine is `temporal_note` (`apps/memory`, D5, 24 Nov); AC-1–AC-3 are historical | Use the temporal_note bridge and its gates (`docs/plan/Memory/memory.md` §18) |
| Social/community parked (§2) | Community and Messenger are built on `main`; the Societal entry's direction is open (D25) | Keep the harness out of the Societal entry |
| §12 image filenames | This folder holds 7 different PNGs | Use §15.3 |
| No status-bar surface | Founder, 9 Dec: a Windows/macOS status bar ("dynamic island" style) | Add as a P0 desktop surface: next deadline, today's Dots, task and run status. Updates come from the scheduler/outbox (rule 8); call it "desktop status bar" in submissions |

### 15.2 Smallest January slice (only if the harness is shown)

One personal tool, end to end: the user asks "track my renewals" → the assistant picks **one** tested tracker asset → fills typed slots from confirmed memory (Emirates ID, car registration, insurance expiry, each with its source) → preview → the user approves the exact file changes → tests pass → the tool is saved in Workspace. This is §6.2 with a single asset (§10 phase 4, cut down) and matches the competitive review's "one vertical slice". Everything else in §10 stays January–May.

### 15.3 Concept images: keep, fix or drop for the contest

| Image | Verdict | Why |
|---|---|---|
| `Dubai‑io Personal AI Assistant Dashboard-1.png` | **Keep as the hero**, fix | Best Today layout: "Why this appeared", source evidence, Useful / Not interested, "Concept · sample data". Fix: "Thu, 9 Dec" (9 Dec 2026 is a Wednesday); "Mom's birthday is on 1 December (in 14 days)" is already past; WhatsApp shown as a connected account (manual export only, `ARCHITECTURE.md` §14; WhatsApp marks are NEVER); game art is third-party IP (T&C 5.3); "high interest" must read as an "I noticed" guess (rule 9) |
| `Dubai-io Unified AI Showcase Board-3.png` | Keep panel 09 (Agent Run); fix the rest | Panel 09 shows an honest pending state, scope and limits. Fix: Amazon and NVIDIA marks; panel 05 "Order placed" is a success without evidence (rule 1) and purchasing needs a real adapter; panel 04 "Affinity 84%" (§4.4 forbids it); a "Browser" surface conflicts with "no general browser automation" (`ARCHITECTURE.md` §10) |
| `Dubai-io Resident Task Tracker Workspace-4.png` | **Keep as the harness proof**, fix | The permission request lists exact edits, and tests and validation are visible. Fix: "Retrieve compatible shell: PowerShell" confuses an app shell with a terminal; for residents show the simple Plan / Preview / Review view (§4.5), not the code editor |
| `Dubai-io Personal AI Harness Showcase-2.png` | Keep as an overview board, fix | Fix: Claude Code / Codex logos and "Amazon.ae" (third-party marks); the "Health & Faith (Fitness, Prayer)" node (rule 9; T&C 2.5 religious content); the "Tinder" name |
| `Dubai-io RTA Fine Appeal Dashboard-3.png` | **Drop or redo** | Shows "Confirmed", "Fine waived" and "RTA has reviewed your inquiry": a government outcome with no adapter or evidence (rules 1 and 4; Jan checklist "never claim a live government integration"). Redo it ending at "Draft ready, awaiting your approval" or "Waiting for reply" |
| `Dubai-io Relationship Network Dashboard-1.png` | **Drop** | "Love" cluster, "Family Dispute", "Affinity 84%", third parties' private matters, "WhatsApp & Email Connected", 18,410 WhatsApp messages: rule 9, §4.4 and the WhatsApp manual-export rule |
| `Dubai-io Interactive live UI day-nigh weather Daily Dashboard in Dubai-2.png` | **Drop** | "Dubai Services" sidebar with RTA/DHA/DED, government logos on news cards, "Pay my DEWA bill", "All clear: Government & bills", invented news and visitor statistics: rule 5 (no DubaiNow-style layout or government emblems), rules 1–2, and D23 (government framing retired after MIRA) |

All images: replace the real name, face and calendar items with the synthetic persona before anything goes into a deck or video (contest T&C data protection; Jan checklist "zero real personal data in screenshots").

## 16. Coding orchestrator: round 3b review and March plan (14 Dec 2026)

**Decision (founder, 14 Dec):** Dubai-io's coding menu in VS Code gets an orchestrator that talks to several agents signed in through their own CLIs and hooks. **Review now, build for March.** It stays LATER for January (D25); the January video is the taxi trace (`plan.md` Round 3). Sources: four slice reviews, removed after merge and kept in git history: Runtime (GPT-6 via Codex, `docs/reviews/dubai-io-orch-runtime-astra.md`), Product (Muse Spark, `…-product-muse.md`), Safety (deepseek-v4.1-flash via OpenCode, `…-safety-deepseek.md`), Repo fit (GPT-6.2 Sol, `…-repo-codex.md`). All four: **Build with changes.** Where §2, §9 or §5.3 conflict with this section, this section wins. §2 and §9 still describe Next.js, Hindsight and AC-1–AC-3 directories; those are superseded by §15.1 and here.

### 16.1 Shape (all four slices agree)

- **Where it lives:** a thin **VS Code extension** (the coding menu: goal box, agent runs, review queue) talking to **one local runner** (a supervisor process on the user's machine). The Electron Workspace shows the same runs in the resident-simple view. No Code-OSS fork, no cloud runner, no IDE inside Electron.
- **The runner owns everything that matters:** child processes, the run journal, approvals, budgets, the kill switch, workspace leases and memory release. Clients only send typed, validated requests (extend the `ipcAllowlist.ts` pattern); they never send shell strings, process ids or paths outside an approved workspace. It lives under `apps/desktop/` with no Electron imports, so the extension and Electron share one protocol.
- **Default view is resident-simple:** Plan (steps and states), Preview (the running tool), Review (what changed, in words, then Approve). Code, terminal, tests and diffs sit behind "Advanced". This keeps the feature a *personal* one: a resident gets a working tool from confirmed memory without opening code.
- **First demo tool:** the renewals tracker from §15.2, extended with a due-date filter and its boundary tests as two parallel jobs.

### 16.2 Adapters: honest modes, one at a time

Each CLI gets one of four modes per installed version, account type and deployment: **Managed** (start, observe, stop and isolate an approved attempt), **Observe only**, **Manual handoff** (the user runs it), **Unavailable**. A successful login never implies the right to automate. Each mode records the terms URL, review date and account class, and is re-checked on change. Detection uses each CLI's own version and status commands; the runner never reads credential files, keychains, browser storage or environment secrets.

| CLI | March decision (Runtime slice; UNVERIFIED until tested on the founder's machine) |
|---|---|
| Codex | First candidate: local app-server protocol (thread/turn start, interrupt, resume by id, token-usage events). Verify the account terms allow this automation |
| Claude Code | Headless stream-JSON mode exists; commercial and OAuth conditions differ from consumer use. Default to manual handoff until a permitted mode qualifies |
| Gemini CLI | The reviewer cites a Google notice ending free and individual paid request access on 18 Jun 2026, plus terms that bar third-party OAuth access: treat individual mode as unavailable; re-check before March |
| OpenCode | Second candidate, only with an independently permitted backend; a configured provider is not proof of login or rights |

**Claim discipline:** parallel sessions under one qualified provider are a valid March demo, but call them what they are. A multi-provider claim needs real runs with two qualified providers.

### 16.3 Hooks are progress, not proof

Hooks report activity only. They never prove sign-in, permission or completion. Every event is bound to an exact run and attempt. An event from another session, a stale reading or an unbound session is ignored and shows "No current reading", never the freshest unrelated session. A gap or reordering becomes `unknown`. The shipped hook helper signs its events (HMAC) and drops prompts, paths, arguments and reasoning at ingestion. Installing a hook needs approval of the exact config change, keeps existing hooks, and can be removed.

### 16.4 Shared contracts (settled here so the slices build against one set)

- **Run event:** `runId, nodeId, attemptId, seq, eventId, observedAt, source, sourceEventId?, kind, evidenceRefs, workspaceId, leaseId, fence, approvalRef?, usageRef?, redactionVersion`. The UI replays after `seq`; a reconnect keeps the attempt id; a retry gets a new one.
- **States:** `created → preparing → running → validating → review_ready`, plus `waiting_user`, `blocked`, `blocked_lease`, `stopping`, `stopped`, `failed`, `unknown`. A run is `completed` only from a verified receipt or the user's explicit acceptance. A late hook cannot reopen a finished attempt.
- **DTOs:** `WorkspaceLease`, `ApprovalBinding`, `RunBudget`, `UsageReceipt`, `SafetyReceipt`, versioned beside fixtures.
- **Approvals:** five separate, revision-bound cards (merge into a local target, push, force-push, deploy or open a PR, send). Each binds repo, target ref, base and head SHA, diff hash, file list, commands and results hash. Any drift gives 409 and a reload. Reuse `snapshot_hash` + `revision` + `Idempotency-Key` from `apps/api/app/actions.py:308-346`. Local success comes from a Git or runner receipt; external effects stay on the provider-evidence path. No "approve all".

### 16.5 Safety controls (Safety slice)

1. **Workspace lease and writer order:** one writer per worktree with a fence token checked before writes; the user's own edit pauses the agent; two missed heartbeats give `blocked_lease`, and takeover needs a tap; reviewers are read-only.
2. **Secret firewall:** allowlisted environment; no keychain or credential folders; project-only context; redaction on hook events, logs, diffs, handoffs and receipts; pre-merge and pre-push secret scans; a canary secret in every test run.
3. **Data envelopes between agents:** every handoff is `{fromRun, kind, trust: untrusted, content, refs}`; fixed instruction section, fenced data section; READMEs, diffs, test output and reviewer text are always data and can never approve, merge, push or send.
4. **Budget ledger:** tokens, cost, time, tool calls, retries and fan-out per run; warning at 80%, hard stop at 100%, no auto-retry; repeated identical fan-out collapses; a loop guard pauses and asks.
5. **Kill switch, three levels:** stop run, stop all, freeze workspace. It lives in the local runner, outside every workspace, and is reachable from the status bar, the coding menu and Electron. It kills the owned process group (Windows Job Object), revokes scopes, quarantines partial changes and shows "Stop unconfirmed" when a remote turn may continue.
6. **Policy manifest outside the workspace:** allowed write paths; denied paths (the policy itself, `.git/hooks`, credential folders); network allowlist; dependency approval with lockfile pin and postinstall off; project hook and task configs disabled. An adapter that can't enforce it runs read-only.
7. **Serial merge queue:** one merge at a time, rebased then re-tested; no auto-merge; the writer and its reviewer agent can't approve; agents never write `main`.
8. **Snapshots, quarantine and revert proposals;** a redacted receipt per run.

### 16.6 Product flow (Product slice)

Goal box with memory-grounded slots (each slot from confirmed memory with a source chip; empty slots ask; hypotheses never pre-fill) → proposed split (steps, dependencies, suggested agent per step; confirming approves planning only) → agent picker with honest connection state → run dashboard bound to verified states → review queue (diff, test output, Approve merge / Request changes / Discard) → merge and export with a receipt. Also: an asset-first build card (what was reused, with version and checksum, before any generation) and a status-bar run chip ("2 approvals waiting").

### 16.7 What the repo has today (Repo fit slice)

- No coding runner exists. The desktop has a solid privilege boundary (no preload on the main window; an allowlisted preload for settings) plus import and history tools. The owner hook starts a *memory* worker and is not a coding runner.
- The `apps/desktop` resume handler returns arguments only, with no managed process behind it. Keep it as a manual fallback.
- The approval engine (`actions.py`) is exact and idempotent but accepts only a verified provider reference. Workspace effects need their own local receipt.
- Personal-memory release for a build needs an explicit projection of confirmed, current fields per run, with consent re-checked at execution and revocation honoured.
- Current-code bugs found here are January fixes in `plan.md` R3.1 (d)–(f): the duplicate `/api/today`, the "Sent" notice without sending, and the token on the command line.

### 16.8 Claude Report (`ide-companio`) as a reference, not a code source

Use it as a design and test reference: hook freshness, atomic snapshot writes, de-duplicating growing usage counts (`src/scan.js`), bounded runner dispatch, and process timeout and cancel. **Do not import its code, branding or login paths into the contest repo** without a per-file provenance and eligibility decision: it is a separate, MIT-licensed, published repo, and the contest's "not taken from an existing repository" term applies (UNVERIFIED for founder-owned code). Replace its freshest-session fallback with exact run matching. Its activity readers prove neither sign-in nor control of a live CLI.

### 16.9 March build order

1. **Runner + first adapter:** supervisor, run journal, typed local channel, one qualified adapter (Codex first if its terms pass), honest modes for the rest, lease, secret firewall basics, kill switch. Gate: disconnect the editor mid-turn, reconnect twice, stop. Expect one launch, one terminal outcome or an explicit unknown, and no duplicated usage (tests H-18, H-19, H-23, H-25).
2. **Split → two isolated runs → one tested merge:** the tracker's date filter and its boundary tests run in parallel worktrees, a combined check catches the date-boundary disagreement, then an approved narrow repair, revision-bound merge approval and a merge receipt (H-20 to H-22, H-24).
3. **Resident view and receipt:** goal box with memory slots, Plan/Preview/Review, review queue, status-bar chip, usage and safety receipts (H-26, H-27).
Deferred to May: second and third providers, OS-level sandbox, signed policy manifests, invoice reconciliation, a judge-supplied goal built live on stage.

**New acceptance tests (add to §10.1):** H-18 lease, H-19 secrets canary, H-20 cross-agent injection, H-21 merge-approval drift, H-22 separate side effects, H-23 kill levels, H-24 budget and loop, H-25 hook integrity, H-26 policy denials, H-27 receipt and rollback. Runtime additions: expired sign-in, quota exhaustion, two windows starting one attempt, a stale hook after resume, a dropped final event.

### 16.10 March pitch beat

"My assistant didn't just remind me about renewals. It built the tracker." On screen: goal with memory slots, two agents in the sidebar, one stopped from the status bar, the combined check catching a date-boundary bug, a planted README that tries to push to main and gets quarantined, one approved merge, and the tracker running in Preview, without opening the code editor. Proof number, only once measured: "0 unapproved merges, pushes or sends and 0 canary leaks across N runs", plus median minutes to a correct, review-ready tool against a single-agent baseline (paired trials).

### 16.11 Open founder questions

1. Rule 6: may the agent picker show detected CLI names as plain text (no logos), while contest material uses role labels (Builder, Test writer, Reviewer)? Proposed: yes.
2. March acceptance: parallel sessions under one qualified provider, or must the live demo use two providers? Proposed: one provider first; a second only when it qualifies.
3. Local personal use first, or a distributed extension for others? It changes the terms to verify.
4. Which side effects stay human-only (proposed: merge to main, push, deploy, send)?
5. Dependencies in March: internet installs, or only a pre-approved lockfile/proxy?
6. Windows sandbox: WSL2/container, app container, or path-scoped processes with read-only fallback?
7. If the last editor closes, do approved jobs continue? Proposed: pause new dispatch, keep budget, owner chooses.
8. Which renewal fields may go to a named CLI provider, and which stay local?
9. Retention for run logs and diffs, and whether they include code.
10. Should the extension stay private for the first live test?
