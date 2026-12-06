# Cross-Harness Agent Orchestration Platform & Extension Plan (`Orca-Style Harness + Control Plane`)

**Status:** Proposed (`2026-12-06`)
**Target branch:** [`dev/dubai-io`](https://github.com/haitham72/dubai-io/tree/dev/dubai-io)
**Scope:** Local orchestration daemon, cross-harness lifecycle hooks (`Antigravity` + `Claude Code` + `Codex CLI`), `PreToolUse` file-ownership locks, isolated git worktree/preview-port manager, persistent long-standing agent sessions, and a React + `affectUI Pro` Control Plane embedded in an IDE/desktop extension (`Agent Orchestration`).

---

## 1. Executive Summary & Real-World Motivation

Modern multi-agent software engineering fails when a human lead has to act as a **manual message bus** — copying prompts, branch names, file-lock rules, preview port numbers, and gate reports between separate assistants (`Lead`, `Hydrogen` subagents in Antigravity, `Sonnet` in Claude Code, and `Codex CLI` workers).

During the `HAV` sprint (`2026-12-06`), our real parallel workflow proved the exact operating model that works in production:

1. **Long-standing specialist workers stay alive and idle** (preserving deep repository context across turns instead of cold-starting every sub-task).
2. **Each worker operates in its own isolated git worktree + dedicated preview ports** (`D:\Vscode\<repo>-<lane>`, `:8001/:5173`, `:8002/:5174`, ...) while live runtime ports (`:8000/:5180`, `:5433`, local LLM/voice servers) remain strictly protected.
3. **Strict non-overlapping file lanes prevent merge conflicts by construction** (e.g., `Sonnet` owns `assignment_flow/*`, `routes_assign.py`, `router_args.py`, `record_nav.py`, `loop.py` while `Hydrogen` owns `person_lookup.py`, `time_window.py`, `router_answer.py`, `answer_blocks.py`, `loop_actions.py`, `loop_support.py`).
4. **Workers execute tests + live preview + write a structured verdict, then STOP.** Only the human / designated coordinator merges and pushes `main` after review.

The goal of this architecture is to turn that **proven manual discipline** into an **automated harness + visual control plane**, powered by lifecycle hooks and `affectUI Pro` interactive React visualizations.

### Concrete Example Prompt (Verbatim Case Study from HAV Parallel Dispatch)

This is the exact real-world coordinator handoff that the Orchestration Harness will express declaratively as a **Lane Contract + Graph Run**:

```text
Step 1 (`feat/assignment-flow` @ `a6346e5`) is reviewed and READY — go step 2 stacked on `feat/assignment-flow` in `D:\Vscode\HAV-assignment-flow` (preview on API :8001 / web :5173; keep live :8000 / :5180 untouched, do NOT merge or push). Leave the DB snapshot local for now (we can publish after Step 4).

PARALLEL WORK BOUNDARY (strict — Hydrogen is concurrently building `feat/agent-hardening` in `D:\Vscode\HAV-agent-hardening` on :8002 / :5174):
- Your lane owns: `backend/app/assignment_flow/*`, `backend/app/api/v1/routes_assign.py`, `backend/app/schemas/assign.py`, `backend/app/sql/assign_*.sql`, `backend/app/agent/router_args.py`, `backend/app/agent/record_nav.py`, `backend/app/agent/loop.py` (hook for your assignment fast path), `contracts/openapi.json`, `frontend/src/api/generated/schema.d.ts`, `backend/tests/agent/test_investor_demo.py`, `backend/tests/test_assign_catalog.py`, and new Step 2 test/module files.
- Do NOT edit `person_lookup.py`, `time_window.py`, `router_answer.py`, `answer_blocks.py`, `loop_actions.py`, or `loop_support.py` (Hydrogen owns those on `feat/agent-hardening`, so merges stay conflict-free).

STEP 2 SCOPE & LEAD GUARDRAILS:
1. Build the deterministic, no-model agent fast path for assignment write commands (`assign`, `unassign`, `reassign`, `take <plate> from X and give to Y`, EN & AR), backed by the shared `assignment_flow` + existing `proposals` service & checks.
2. Lead regex fix confirmed in `router_args.py` (lines 767-782): fix `_ASSIGN_REMOVE_EN_RE` and `_ASSIGN_REMOVE_AR_RE` so `"vehicle"`/`"car"`/`"plate"` is an optional prefix (not `|`), and support multi-part UAE plates (`DXB V 92000` as well as `VG-00439`).
3. Ensure `record_nav.detect()` NEVER intercepts any sentence with an assignment/write verb (`assign`, `unassign`, `reassign`, `remove`, `take`, `give`, `swap`, `transfer`, AR equivalents).
4. Clarify with the real `find_beneficiary` choice picker only when a driver name is ambiguous, resume straight into `assignment_flow` on pick, draft the confirm proposal card, and test `"Unassign vehicle VG-00439 from Ahmed Al Balooshi"`, `"assign VG-00439 to Rashed Al Balooshi"`, and `"take DXB V 92000 from Rashed and give to Ahmed"`.
5. Run gates, commit on `feat/assignment-flow`, update preview (:8001/:5173), write Step 2 report & verdict, and STOP for review.
```

---

## 2. Three-Layer System Architecture

```mermaid
flowchart TB
  subgraph L3["Layer 3: Control Plane UI (React + Tailwind + shadcn + affectUI Pro + Extension Webview)"]
    V1["Org & Hierarchy View (AgentOrgChart)"]
    V2["Live Execution Trace (AgentFlameGraph)"]
    V3["Routing & Triage View (AgentRouter)"]
    V4["Per-Agent State Flow (AgentStateMachine)"]
    V5["Worker & Tool Console (AgentWorkbench + CodeBlock)"]
    V6["Parallel Barrier & Merge Join (PetriNet)"]
  end

  subgraph L2["Layer 2: Local Orchestration Daemon (`orca-daemon`, Node/TS + SQLite + WebSocket + MCP)"]
    REG["Persistent Session Registry\n(long-standing worker IDs + resume handles)"]
    LOCK["File-Ownership Lock Table\n(glob allowlists/denylists per lane)"]
    WT["Worktree & Port Manager\n(git worktree + non-colliding preview ports)"]
    MCP["Coordinator MCP Server\n(spawn_worker, message_worker, lock_files, escalate)"]
    BUS["Normalized Event Bus + SQLite Store\n(SSE / WebSocket stream to UI)"]
  end

  subgraph L1["Layer 1: Harness Shims & Lifecycle Hooks"]
    H1["Antigravity (`hooks.json`)\nSessionStart, PreToolUse, PostToolUse, PreInvocation, PostInvocation, Stop"]
    H2["Claude Code (`~/.claude/settings.json`)\nSessionStart, PreToolUse, PostToolUse, SubagentStart, SubagentStop, Stop"]
    H3["Codex CLI (`codex exec --json` / `resume`)\nthread.started, turn.started, item.completed, turn.completed"]
  end

  H1 -->|"HTTP POST / stdin JSON"| BUS
  H2 -->|"HTTP POST / stdin JSON"| BUS
  H3 -->|"JSONL stdout bridge"| BUS
  LOCK -->|"allow / deny exit code"| H1
  LOCK -->|"allow / deny exit code"| H2
  MCP --> REG
  MCP --> WT
  MCP --> LOCK
  BUS <-->|"WebSocket + REST actions"| L3
```

---

## 3. Layer 1 — Cross-Harness Hooks & Normalized Telemetry

### 3.1 Supported Harnesses

| Harness | Hook / Stream Mechanism | Resume / Long-Standing Handle | File-Guard Enforcement |
|---|---|---|---|
| **Antigravity** | `.agents/hooks.json` (`SessionStart`, `PreInvocation`, `PostInvocation`, `PreToolUse`, `PostToolUse`, `Stop`) | `conversationId` + local Conversations HTTP API | Synchronous `PreToolUse` stdout `{ "decision": "deny", "reason": "..." }` |
| **Claude Code (Sonnet / Opus)** | `~/.claude/settings.json` hooks (`SessionStart`, `PreToolUse`, `PostToolUse`, `SubagentStart`, `SubagentStop`, `Stop`, `Notification`) | `claude --resume <session_id>` | Synchronous `PreToolUse` exit code `2` + stderr block reason |
| **Codex CLI** | Daemon launcher wrapping `codex exec --json` & `codex exec resume` | `thread_id` from `thread.started` | Read-only `-s read-only` or lane-scoped git pre-commit / sandbox wrapper |

### 3.2 Canonical Event Schema

Every hook script (~30 lines of Node/Python) normalizes harness-specific payloads into a single JSON event sent to `POST http://127.0.0.1:4789/events`:

```ts
export type HarnessKind = "antigravity" | "claude_code" | "codex_cli";
export type AgentStatus = "working" | "idle" | "waiting" | "done" | "failed" | "paused";
export type SpanKind = "agent" | "llm" | "tool";

export interface NormalizedHookEvent {
  id: string;
  ts: number; // epoch ms
  runId: string;
  laneId?: string;
  agentId: string; // e.g. "lead", "hydrogen", "sonnet", "test-runner"
  parentAgentId?: string;
  harness: HarnessKind;
  sessionHandle: string; // conversationId / claude session_id / codex thread_id
  model?: string; // e.g. "claude-sonnet-4.5", "gemini-2.5-pro", "gpt-5"
  branch?: string;
  worktreePath?: string;
  previewPorts?: { api?: number; web?: number };

  event:
    | "session_start"
    | "agent_spawn"
    | "llm_start"
    | "llm_end"
    | "tool_start"
    | "tool_end"
    | "agent_idle"
    | "agent_waiting"
    | "escalation"
    | "gate_result"
    | "session_stop";

  // Execution trace fields (feed AgentFlameGraph & AgentStateMachine)
  spanId?: string;
  parentSpanId?: string;
  spanKind?: SpanKind;
  toolName?: string;
  targetPath?: string; // inspected by PreToolUse lock engine
  status?: "ok" | "failed" | "blocked";
  error?: string;
  summary?: string;

  // Token & context window metrics (feed Hierarchy Gauge & FlameGraph Costs tab)
  tokensIn?: number;
  tokensCached?: number;
  tokensOut?: number;
  contextUsed?: number;
  contextLimit?: number;
  costUsd?: number;
}
```

### 3.3 Antigravity `hooks.json` Blueprint

```json
{
  "orca-telemetry-and-guard": {
    "SessionStart": [{ "type": "command", "command": "node ./scripts/orca-hook.mjs antigravity SessionStart" }],
    "PreInvocation": [{ "type": "command", "command": "node ./scripts/orca-hook.mjs antigravity PreInvocation" }],
    "PostInvocation": [{ "type": "command", "command": "node ./scripts/orca-hook.mjs antigravity PostInvocation" }],
    "PreToolUse": [
      {
        "matcher": "edit_file|write_file|run_command|invoke_subagent|send_message",
        "hooks": [{ "type": "command", "command": "node ./scripts/orca-hook.mjs antigravity PreToolUse", "timeout": 5 }]
      }
    ],
    "PostToolUse": [
      {
        "matcher": "*",
        "hooks": [{ "type": "command", "command": "node ./scripts/orca-hook.mjs antigravity PostToolUse", "timeout": 5 }]
      }
    ],
    "Stop": [{ "type": "command", "command": "node ./scripts/orca-hook.mjs antigravity Stop" }]
  }
}
```

---

## 4. Layer 2 — Orchestrator Daemon (`orca-daemon`)

### 4.1 SQLite Persistence Schema

1. `runs (id, repo_root, title, status, created_at, ended_at)`
2. `lanes (id, run_id, branch, worktree_path, owner_agent_id, allow_globs_json, deny_globs_json, preview_api_port, preview_web_port, status)`
3. `agents (id, run_id, parent_agent_id, name, role, harness, model, session_handle, status, context_used, context_limit, tokens_total, cost_usd)`
4. `spans (id, run_id, agent_id, parent_span_id, kind, name, tool_name, start_ms, end_ms, tokens, cost_usd, status, error, detail)`
5. `transitions (id, run_id, agent_id, from_state, to_state, label, count)`
6. `escalations (id, run_id, agent_id, lane_id, kind, summary, artifact_path, options_json, resolved_action, created_at, resolved_at)`
7. `router_requests (id, run_id, title, sender, channel, preview, status, target_agent_id, confidence, scores_json, reason)`

### 4.2 Hard Guardrails Learned from Production

| Guardrail | What Goes Wrong Without It | Daemon Enforcement |
|---|---|---|
| **PreToolUse File-Ownership Lock** | Parallel agents touch `loop.py` / `Shell.tsx` / `v2.ts` and collide on merge | `PreToolUse` checks `targetPath` against `lanes.allow_globs` & sibling `lanes`. Out-of-lane writes return **BLOCKED** immediately with the owning lane name. |
| **NTFS Junction-Safe Worktree Removal** | Removing worktrees linked to `main`'s `node_modules` / `.venv` wipes dependencies | Worktree manager prohibits junctions (`npm ci` per worktree) and runs recursive reparse-point scan + unlink-only before `git worktree remove`. |
| **Live-Port Shield & Preview Allocator** | Two previews collide on `:5173/:8001` or accidentally kill live `:8000/:5180/:5433` | Protected-port denylist (`1234`, `5180`, `5433`, `8000`, `8010`, `8021–8023`). Allocates isolated pairs starting at `:8001/:5173`, `:8002/:5174`, ... with PID tracking. |
| **Long-Standing Worker Registry** | Re-spawning workers drops repo context and repeats mistakes | `message_worker(agentId, prompt)` resumes the exact `sessionHandle` via `send_message`, `claude --resume`, or `codex exec resume`. |
| **Never-Auto-Merge Escalation Gate** | Worker merges or deletes branches before verification or human sign-off | `PreToolUse` blocks `git merge`, `git push origin main`, `git branch -D` by workers; completing gates transitions the worker to **`waiting`** and raises a human approval card. |

### 4.3 Coordinator MCP Server Tools

Exposed to the Lead orchestrator so cross-harness delegation is native tool calls instead of copy-paste:

- `create_lane({ branch, baseBranch, ownerAgentId, allowGlobs, denyGlobs, allocatePreviewPorts })`
- `spawn_or_resume_worker({ agentId, harness, role, model, laneId, keepAlive: true, prompt })`
- `send_to_worker({ agentId, message })`
- `report_gate_and_wait({ agentId, laneId, gates, reportPath, verdict })` -> pushes escalation up to the human lead
- `approve_merge({ escalationId, strategy: "no-ff", push: true, cleanupWorktree: true })`

---

## 5. Layer 3 — Control Plane UI (`affectUI Pro` Component Suite)

Install shadcn + `affectUI Pro` access key once in the webview/app folder ([affectUI Pro docs](https://www.affectui.com/docs/installation#pro)), keeping component CSS & Framer Motion animations untouched (dark mode supported out of the box).

---

### 5.1 View 1 — Live Agent Hierarchy & Context Budget Tree

![Live Agent Hierarchy Tree with Context Gauges](./images/01-agent-hierarchy-tree.png)

- **What it shows:** Full live tree (`Lead` → `Researcher` / `Coder` / `Reviewer` → sub-helpers `Web search`, `Linter`, `Test runner`, `Docs writer`) with status pills (`Working`, `Done`, `Idle`), tool badges, latest delegated line (`-> Researcher Root cause:...`), and context window fill bars (`58k / 200k`, `166k / 200k` warning amber before compaction!).
- **Data source:** `agents` + `spans` (`contextUsed / contextLimit`, latest `tool_start`/`summary`).

---

### 5.2 View 2 — Cross-Harness Lane & Worktree Flow Board

![Cross-Harness Agent Routing to Repos, Worktrees, and Outputs](./images/02-cross-harness-lane-flow.png)

- **What it shows:** Top row displays live harnesses/workers (`Claude Code`, `Codex`, `Antigravity/Hydrogen`, `Human Reviewer`) connected with colored wires into active **Worktrees / Repos / Lanes** (`D:\Vscode\HAV-assignment-flow`, `D:\Vscode\HAV-agent-hardening`, `billing-api`, `Design system`), showing activity heat strips and feeding down into concrete artifacts (**Pull requests**, **Test reports**, **Previews**, **Docs**).
- **Data source:** `agents` × `lanes` × recent `PostToolUse` commits/reports.

---

### 5.3 View 3 — Agent Flame Graph (`AgentFlameGraph`)

![Agent Flame Graph showing Orchestrator, Subagents, LLM and Tool timing](./images/03-agent-flame-graph.png)

- **Install:**

```bash
npx shadcn@latest add https://www.affectui.com/r/agent-flame-graph-clean.json
```

- **Mapping to Orchestrator Spans:**
  - Top bar = **Orchestrator** (`kind: "agent"`)
  - Middle bars = **Subagents** (`Planner`, `Researcher`, `Coder`, `Test Runner`, `Fixer`, `kind: "agent"`)
  - Leaf bars = **LLM Calls** (`kind: "llm"`, `tokens`, `cost`, `model`) & **Tool Calls** (`kind: "tool"`, `tool`, `status: "failed"`, `error`)
  - Toggle cleanly between **Time / Tokens / Cost** + search filter.
- **Usage & Live Adapter:**

```tsx
import { AgentFlameGraph, type FlameNode } from "@/components/ui/agent-flame-graph-clean";

const run: FlameNode = {
  id: "orchestrator",
  name: "Orchestrator",
  kind: "agent",
  model: "claude-opus-4.5",
  start: 0,
  end: 134_000,
  children: [
    {
      id: "coder",
      name: "Coder",
      kind: "agent",
      start: 52_500,
      end: 123_500,
      children: [
        {
          id: "c-1",
          name: "claude-sonnet-4.5",
          kind: "llm",
          start: 53_000,
          end: 64_000,
          tokens: 30_900,
          cost: 0.58,
          icon: <ClaudeLogo />,
          detail: "Write the patch for 9 files",
          children: [
            {
              id: "c-1a",
              name: "github.get_file",
              kind: "tool",
              tool: "GitHub",
              icon: <GitHubLogo />,
              start: 55_000,
              end: 56_400,
            },
          ],
        },
        {
          id: "t-1",
          name: "shell.run",
          kind: "tool",
          status: "failed",
          error: "3 tests failed",
          start: 73_000,
          end: 80_000,
        },
      ],
    },
  ],
};

export function RunFlameGraph({ root }: { root: FlameNode }) {
  return <AgentFlameGraph title="Ship v2.4" root={root} />;
}
```

- **Docs:** https://www.affectui.com/components/agent-flame-graph

---

### 5.4 View 4 — Agent Org Chart (`AgentOrgChart`)

![Agent Org Chart showing People owning Agents and Reporting Escalations](./images/04-agent-org-chart.png)

- **Install:**

```bash
npx shadcn@latest add https://www.affectui.com/r/agent-org-chart-clean.json
```

- **Mapping to Ownership & Escalation:**
  - `person` nodes = Human Owner / Engineering Lead
  - `agent` nodes = Long-standing subagents (`Hydrogen`, `Sonnet`, `Codex`, `Test runner`, `Docs writer`) with `status: "working" | "idle" | "waiting"` and bound MCP/CLI tools
  - Amber highlighted connector & `Waiting` pill = Escalation traveling up to the person who owns that agent (e.g., *"Approve merge `feat/assignment-flow`?"* or *"Blocked by `PreToolUse` lock conflict"*).
- **Usage & Live Adapter:**

```tsx
import { AgentOrgChart, type OrgNode } from "@/components/ui/agent-org-chart-clean";

const nodes: OrgNode[] = [
  { id: "lena", kind: "person", name: "Lena Hoffmann", role: "Head of Operations", avatar: "/avatars/lena.jpg" },
  { id: "noah", kind: "person", name: "Noah Bennett", role: "Support lead", avatar: "/avatars/noah.jpg", parent: "lena" },
  {
    id: "triage",
    kind: "agent",
    name: "Triage",
    model: "Haiku 4.5",
    logo: <ClaudeLogo />,
    status: "working",
    parent: "noah",
    tools: [{ name: "Linear", logo: <LinearLogo /> }, { name: "Slack", logo: <SlackLogo /> }],
  },
  {
    id: "refunds",
    kind: "agent",
    name: "Refunds",
    model: "Sonnet 4.5",
    logo: <ClaudeLogo />,
    status: "waiting",
    parent: "noah",
    tools: [{ name: "Stripe", logo: <StripeLogo /> }],
  },
];

export function TeamOrgChart({ items }: { items: OrgNode[] }) {
  return <AgentOrgChart title="Operations" nodes={items} />;
}
```

- **Docs:** https://www.affectui.com/components/agent-org-chart

---

### 5.5 View 5 — Agent Router (`AgentRouter`)

![Agent Router sorting incoming tasks to specialized agents or escalating to Human](./images/05-agent-router.png)

- **Install:**

```bash
npx shadcn@latest add https://www.affectui.com/r/agent-router-clean.json
```

- **Mapping to Task Triage & Confidence:**
  - Visualizes how incoming tasks / PRs / domain questions get scored across specialist lanes (`Billing / PersonLookup`, `Tech / Specialists`, `Human Reviewer`) with confidence percentages, queue depths, per-agent load bars, and automatic fallback to a human lead when confidence is below threshold (`< 0.70`) or when a write requires sign-off.
- **Usage & Live Adapter:**

```tsx
import { AgentRouter, type RouterAgent, type RouterRequest } from "@/components/ui/agent-router-clean";

const router: RouterAgent = {
  id: "router",
  name: "Router",
  model: "Claude Haiku",
  status: "active",
  activity: "Reading “Refund for order #4821”",
};

const agents: RouterAgent[] = [
  { id: "billing", name: "Billing", model: "Claude Sonnet", status: "active", activity: "Refunding order #4821", load: 0.45, queue: 2 },
  { id: "tech", name: "Tech support", model: "Claude Sonnet", status: "idle", load: 0.3, queue: 1 },
  { id: "human", name: "Support lead", model: "Human", human: true },
];

const requests: RouterRequest[] = [
  {
    id: "r1",
    title: "Refund for order #4821",
    from: "maria@northwind.io",
    channel: "email",
    preview: "I was charged twice…",
    status: "routed",
    to: "billing",
    confidence: 0.94,
    scores: { billing: 0.94, tech: 0.12 },
    reason: "A double charge – billing.",
  },
];

export function InboxRouter() {
  return <AgentRouter title="Support inbox" router={router} agents={agents} requests={requests} />;
}
```

- **Docs:** https://www.affectui.com/components/agent-router

---

### 5.6 View 6 — Agent State Machine (`AgentStateMachine`)

![Agent State Machine diagram showing states, transitions, loops, and approvals](./images/06-agent-state-machine.png)

- **Install:**

```bash
npx shadcn@latest add https://www.affectui.com/r/agent-state-machine-clean.json
```

- **Mapping to Orchestration Lifecycle:**
  - Click any agent node in the Org Chart or Hierarchy Tree to inspect its internal loop: `Planning` ↔ `Recalling memory` → `Calling tool` (with retry count badge `1×`, `2×`) → `Running tests` ↔ `Fixing error` → `Waiting for you` (`onApprove` button right inside the graph!) → `Done`.
- **Usage & Live Adapter:**

```tsx
import { AgentStateMachine, type MachineState, type MachineTransition } from "@/components/ui/agent-state-machine-clean";

const states: MachineState[] = [
  { id: "plan", label: "Planning", color: "#8b5cf6", tools: [{ name: "Linear", logo: <LinearLogo /> }], visits: 3, time: 6000 },
  { id: "tool", label: "Calling tool", color: "#0ea5e9", tools: [{ name: "GitHub", logo: <GitHubLogo /> }], visits: 2, time: 9000 },
  { id: "ask", label: "Waiting for you", kind: "waiting", col: 1, row: 1 },
  { id: "done", label: "Done", kind: "final" },
];

const transitions: MachineTransition[] = [
  { from: "plan", to: "tool", label: "needs data", count: 2 },
  { from: "tool", to: "tool", label: "timeout, retry", count: 1 },
  { from: "tool", to: "plan", label: "not enough", count: 1 },
  { from: "plan", to: "ask", label: "needs approval" },
  { from: "ask", to: "tool", label: "approved" },
  { from: "tool", to: "done", label: "answered" },
];

export function AgentRunState() {
  return (
    <AgentStateMachine
      agent={{ id: "atlas", name: "Atlas", model: "Claude Opus 5.5", logo: <ClaudeLogo /> }}
      states={states}
      transitions={transitions}
      current="tool"
      onApprove={() => api.approve()}
    />
  );
}
```

- **Docs:** https://www.affectui.com/components/agent-state-machine

---

### 5.7 View 7 — Assistant View / Agent Workbench (`AgentWorkbench`)

![Assistant View Workbench linking requester, agent steps, files, and connected tools](./images/07-agent-workbench.png)

- **Install:**

```bash
npx shadcn@latest add https://www.affectui.com/r/agent-workbench-clean.json
```

- **Mapping to Active Single-Worker Inspection:**
  - Displays the requester prompt (e.g. user task / brief), live running step inside the selected agent, attached context files/plans (e.g. `phase-assign-2-agent-fastpath-report-2026-12-06.md`, `contracts/openapi.json`), and every connected MCP/tool card (`Gmail`, `GitHub`, `Postgres`, `Preview Server`) with a glowing connector on whichever tool is executing right now.
- **Usage & Live Adapter:**

```tsx
import { AgentWorkbench, type WorkbenchStep, type WorkbenchTool } from "@/components/ui/agent-workbench-clean";

const tools: WorkbenchTool[] = [
  { id: "gmail", name: "Gmail", logo: <GmailLogo />, scope: "Read & send · ryan@lumen.co", last: "Sent the weekly digest", when: "2h ago" },
  { id: "calendar", name: "Google Calendar", logo: <CalendarLogo />, scope: "Read & book · Work" },
];

const steps: WorkbenchStep[] = [
  { id: "s1", text: "Reading Ryan's request", at: "user" },
  { id: "s2", text: "Checking Marc's calendar next week", at: "calendar", running: true },
];

export function AssistantWorkbench() {
  return (
    <AgentWorkbench
      user={{ name: "Ryan Brooks", photo: "/ryan.jpg", message: "Find 30 minutes with Marc next week." }}
      agent={{ id: "assistant", name: "Assistant", subtitle: "Works in your Google account" }}
      tools={tools}
      files={[{ id: "budget", name: "budget-q4.xlsx", logo: <ExcelLogo />, meta: "48 KB" }]}
      steps={steps}
    />
  );
}
```

- **Docs:** https://www.affectui.com/components/agent-workbench

---

### 5.8 View 8 — Code View (`CodeBlock`)

![Code Block viewer with filename, copy button, line numbers, and highlighted lines](./images/08-code-block.png)

- **Install:**

```bash
npx shadcn@latest add https://www.affectui.com/r/code-block-clean.json
```

- **Mapping to Prompt, Config, Diff & CLI Inspection:**
  - Inspect generated agent definitions, `hooks.json` rules, lane lock globs, highlighted changed lines from a worker patch, and exact copy-paste shell/CLI commands.
- **Usage:**

```tsx
import { CodeBlock } from "@/components/ui/code-block-clean";

export function ReviewerConfig() {
  return (
    <CodeBlock
      language="ts"
      filename="agents/reviewer.ts"
      showLineNumbers
      highlightLines={[8, 9]}
      code={`import { defineAgent } from "@acme/agents";

export const reviewer = defineAgent({
  name: "Code reviewer",
  model: "claude-opus",
  tools: ["github", "linear"],
  // Ask before anything leaves the repo
  approval: { required: true, timeout: "2h" },
  maxSteps: 24,
});`}
    />
  );
}
```

- **Docs:** https://www.affectui.com/components/code-block

---

### 5.9 View 9 — Parallel Dependencies & Join Barriers (`PetriNet`)

![Petri Net showing parallel API and UI lanes joining at Integrate and Release](./images/09-petri-net.png)

- **Install:**

```bash
npx shadcn@latest add https://www.affectui.com/r/petri-net-clean.json
```

- **Mapping to Parallel Branch Coordination:**
  - Directly models multi-branch synchronization! Look at how `HAV` phases map 1:1 to tokens and transitions:
    - Parallel branches (`Build API` in `feat/assignment-flow` + `Hardening` in `feat/agent-hardening`) fire concurrently while tokens sit in `api-ready` and `ui-ready`.
    - **`Integrate` (Join barrier)** cannot fire until **all** upstream tokens (`api-ready` AND `hardening-ready`) arrive and tests pass.
    - **Human Approval transition** fires only after `Review` + `Tests pass` tokens are present -> `Merged & Restarted`.
- **Usage & Live Adapter:**

```tsx
import { PetriNet, type PetriPlace, type PetriTransition } from "@/components/ui/petri-net-clean";

const places: PetriPlace[] = [
  { id: "api-todo", label: "API to build", col: 0, row: 0, tokens: 1 },
  { id: "ui-todo", label: "UI to build", col: 0, row: 1, tokens: 1 },
  { id: "api-ready", label: "API ready", col: 2, row: 0 },
  { id: "ui-ready", label: "UI ready", col: 2, row: 1 },
  { id: "tested", label: "Tests pass", col: 4, row: 0.5, kind: "end" },
];

const transitions: PetriTransition[] = [
  { id: "api", label: "Build API", col: 1, row: 0, inputs: ["api-todo"], outputs: ["api-ready"], agent: { id: "backend", name: "Backend agent" } },
  { id: "ui", label: "Build UI", col: 1, row: 1, inputs: ["ui-todo"], outputs: ["ui-ready"], agent: { id: "frontend", name: "Frontend agent" } },
  // A join — fires only once both API and UI tokens are ready
  { id: "integrate", label: "Integrate", col: 3, row: 0.5, inputs: ["api-ready", "ui-ready"], outputs: ["tested"], agent: { id: "qa", name: "QA agent" } },
];

export function ReleasePetriNet() {
  return <PetriNet name="Ship v2.4" places={places} transitions={transitions} run={[["api", "ui"], "integrate"]} />;
}
```

- **Docs:** https://www.affectui.com/components/petri-net

---

## 6. Phased Delivery Roadmap

### Phase 1 — Telemetry Daemon & Core Observability UI (MVP 1)
- Implement `orca-daemon` (Node/TS + SQLite + WebSocket `ws://127.0.0.1:4789/ws`) + HTTP `POST /events`.
- Write cross-harness hook shims (`hooks/antigravity.mjs`, `hooks/claude-code.mjs`, `hooks/codex-wrapper.mjs`).
- Scaffold the React + Vite Control Plane app, install `agent-flame-graph-clean`, `agent-org-chart-clean`, `agent-state-machine-clean`, and `code-block-clean` via `shadcn`, and verify live telemetry rendering with preserved styles/motion & dark mode.

### Phase 2 — Long-Standing Worker Registry & Coordinator MCP Server (MVP 2)
- Implement persistent worker sessions (resume via Antigravity Conversations API, `claude --resume`, `codex exec resume`).
- Implement MCP tools (`spawn_or_resume_worker`, `send_to_worker`, `list_workers`, `report_gate_and_wait`) so the Lead dispatches and receives structured completion reports without manual prompt pasting.

### Phase 3 — Hard File-Ownership Locks, Worktree/Port Allocator, Router & Petri Net (MVP 3)
- Enforce `PreToolUse` lane allowlist/denylist rules before any edit/write runs.
- Implement safe `git worktree` creator + NTFS junction-safe cleaner + dynamic preview port allocator respecting the live-port denylist.
- Install `agent-router-clean` and `petri-net-clean` to visualize multi-lane routing confidence and merge join barriers (`Human Approve` gate before `merge_and_push`).

### Phase 4 — Assistant Workbench View & Artifact Inspector (MVP 4)
- Install `agent-workbench-clean` to power the per-agent drilldown (user prompt, step timeline, attached markdown reports/diffs rendered with `CodeBlock`, and live tool status).
- Add one-click controls: **Pause Worker**, **Resume With Instructions**, **Open Preview (`:5173`/`:5174`)**, **Approve Merge**, **Request Changes**.

### Phase 5 — Package into IDE Extension + Antigravity MCP App (MVP 5)
- Bundle the Control Plane inside the installed **`Agent Orchestration`** VS Code / Antigravity extension Webview (`D:\Vscode\agent remote` / extension workspace) and optionally expose an Antigravity MCP App side-pane panel so orchestration, flame graphs, org charts, and approvals live side-by-side inside the editor.

---

## 7. Security & Verification Checklist

1. **Secrets hygiene:** Hook scripts redact `.env*` / Bearer tokens / API keys before persisting `detail` or `summary` to SQLite; never trace secrets into FlameGraph or CodeBlock views.
2. **Branch safety:** No worker is permitted to execute `git commit -a`, `git push --force`, or `git merge` into `main` without an explicit resolved human escalation token.
3. **Preview isolation:** Every worktree runs clean isolated frontend deps (never NTFS-linked to `main`'s `node_modules`) and uses daemon-allocated ports that never collide with live app ports.
4. **End-to-end verification tests:**
   - Simulated `PreToolUse` collision test (Worker A editing Worker B's locked file -> blocked cleanly, escalated in `AgentOrgChart`).
   - Simulated failed test + fix retry loop rendered in `AgentFlameGraph` (red failed bar) and `AgentStateMachine` (`retry count` badge).
   - Dual-lane `PetriNet` test confirming `Integrate` blocks until both upstream lanes emit `Tests pass`.
   - Windows NTFS reparse-point safety test confirming worktree teardown never touches `main/frontend/node_modules`.
