# External reviews — 9 Dec 2026

Purpose: independent reviews of the three contest entries before the January submission (videos 22–26 Dec, submit by ~30 Dec). Each agent reviews **a project, not a branch** (all branches are identical at the time of writing). Two different models per project; where they agree is signal.

| Project | Repo | Reviewer 1 | Reviewer 2 |
|---|---|---|---|
| `dubai-io` (Personal) | `github.com/haitham72/dubai-io` (`main`): `apps/api`, `apps/memory`, `apps/mobile`, `apps/desktop` | Gemini | Codex |
| `masar` (Business) | `github.com/haitham72/dubai-io` (`main`): `apps/masar/` (imported from HAV after its rebrand and scrub) | Codex | Devin |
| `majlis` (Societal) | `github.com/haitham72/dubai-io` (`main`): `apps/community`, `apps/messenger` | Gemini | Devin |

**Reports land here:** `docs/reviews/<project>-<llm>.md`, e.g. `dubai-io-gemini.md`, `masar-codex.md`, `majlis-devin.md`. `<llm>` is your model name in lowercase (gemini, codex, devin, claude, gpt, deepseek, grok…).

After the reports arrive, Claude synthesises each project's reports into its `docs/plan/<entry>/plan.md` and removes the reports from `main` (git history keeps them), so `docs/` stays small.

---

## Common rules (part of every prompt below)

```text
RULES FOR THIS REVIEW
- You are an independent, read-only reviewer. The repo is a monorepo: `main` is the only long-lived branch. Work on your own short-lived branch `review/<project>-<llm>` made from `main` (local agents: in a separate worktree, `git worktree add ../review-<project>-<llm> -b review/<project>-<llm> origin/main`). Do not edit, move or delete any file except creating your ONE report file. Commit only that file and push only your `review/...` branch; Claude merges the report and deletes the branch. Never push to `main`.
- Never read or print .env files, keys or credentials. Never touch apps/web/ (frozen reference app).
- Running tests and read-only commands is allowed. Do not start long-running services, change databases, or install global packages.
- Every finding needs evidence: a file path with line number, or a command and its output. Mark anything you could not verify as UNVERIFIED. Do not invent facts, numbers or features.
- Plain English. Max 300 lines.

CONTEST FACTS (Dubai Chambers "Create AI Agents Championship", official pages re-checked 9 Dec 2026)
- January 2027: submit a working prototype + pitch deck + demo video + summary report (English). Exact day unpublished; plan for ~30 Dec.
- March 2027 semi-final pitch (24 teams); first week of May 2027: Grand Final with a fully working agent live on stage, "not an MVP".
- "An AI Agent is more than a chatbot. It can understand a goal, make decisions, use tools and take action." Stages judges hint at: Identify a real challenge → Build (reason, plan, use tools, act) → Validate (customer need, business potential, measurable impact).
- T&C 2.4: original work, no imitation of third-party works. T&C 2.5: no political, religious or immoral content; comply with UAE law. T&C 10.4: participant is sole owner; agent "has not been used before in any way and is not owned by any entity or individual". "The AI Agent must not be copied or taken from an existing repository." Fully commercialised solutions are not eligible.

REPORT FORMAT (write exactly these sections)
# <Project> review — <your model name> — <date>
Commit reviewed: <output of `git rev-parse --short HEAD`>
## 1. Verdict
One of: Ready for January / Ready with fixes / Not ready. Then 3 lines why.
## 2. Top issues (max 8, ranked)
| # | Severity (blocker / major / minor) | Issue | Evidence (file:line or command + output) | Fix |
## 3. Claims check
Every factual claim in the entry's application.md: | Claim (quote) | Verified / Partly / Not found / False | Evidence |
## 4. Tests run
Exact commands, pass/fail/skip counts, names of failures. If you could not run them, say why.
## 5. Contest fit (score 1–5 each, one line why)
Category definition · Real problem (Identify) · Agent behaviour: plans, uses tools, acts (Build) · Measurable impact (Validate) · Originality.
## 6. Rules, IP and legal risks
## 7. The January demo
The single 2–3 minute flow you would record, step by step, and what must be fixed to record it by 22 Dec.
## 8. The one change that matters most
## 9. What you could not check
```

---

## Prompt 1 — Dubai-io (Personal) → `docs/reviews/dubai-io-<llm>.md`

```text
You are reviewing "Dubai-io", the Best Personal AI Agent entry, in the repo github.com/haitham72/dubai-io (branch main). Work in the repo root.

[Paste the COMMON RULES block from docs/reviews/README.md here, or read it from that file.]

WHAT DUBAI-IO CLAIMS TO BE (decision D25/D26)
A personal AI assistant for people who live in Dubai: user-approved sources (email, calendar, exported chats) → a memory the user can see and edit ("You told me" facts vs "I noticed" guesses with Confirm / Edit / Not true / Lower) → a daily "Dots" brief with the reason and source for each card → tasks that show exactly what will be sent, wait for one tap of approval, then follow up until a real answer. Secondary: a desktop status bar (Windows/macOS) and "personal tools" built through a harness. Rules in root CLAUDE.md (rules 1–10) are binding: no fake success statuses, provenance on every number, approval before side effects, sensitive categories never inferred.

READ
- CLAUDE.md (rules 1–10), PLAN.md §0–§3, docs/status.md
- docs/plan/personal/plan.md, architecture.md (see §15 review), application.md (the claims you must check)
- docs/plan/Memory/memory.md (skim §17–§18)
- Code: apps/api/app/luna/, apps/api/app/lab/ (incl. sensitive.py), apps/api/app/connectors/, apps/api/app/memory_bridge/, apps/memory/, apps/mobile/, apps/desktop/

CHECK
1. Claims vs code: every claim in application.md, including the test counts quoted in its summary report. Is the desktop status bar built? Are personal tools/harness built? Is there working code for "follows up until a real answer"?
2. Run tests: `cd apps/api && .venv/bin/python -m pytest -q` (or the repo's documented command) and the apps/memory tests. Report counts. Two failures in tests/test_live_hindsight_llm.py are known (missing docs/plan/backfill-agent.md); confirm and list any others.
3. Rule compliance in code paths: rule 1 (no success status without evidence), rule 6 (approval before side effects), rule 7 (only registered actions), rule 9 (sensitive filter fail-closed; guesses never pre-fill or trigger actions).
4. The January demo: can a 2–3 minute video be recorded by 22 Dec with what runs today, on synthetic data ("Demo data" labelled)? Give the exact flow and the gaps.
5. Scope risk: is the one-tool harness slice (architecture.md §15.2) realistic for January, or should it be cut?
6. Differentiation vs other memory assistants; contest fit for "help people live better every day".

Write your report to docs/reviews/dubai-io-<your-model-name-lowercase>.md using the REPORT FORMAT.
```

---

## Prompt 2 — Masar (Business) → `docs/reviews/masar-<llm>.md`

```text
You are reviewing "Masar", the Best Business AI Agent entry, in the repo github.com/haitham72/dubai-io (main). Its code is at apps/masar/ (imported from the founder's own repo github.com/haitham72/HAV after a rebrand and scrub). Its submission copy is at docs/plan/business/application.md.

[Paste the COMMON RULES block from docs/reviews/README.md here, or read it from that file.]

WHAT MASAR CLAIMS TO BE
A bilingual (English/Arabic, voice or text) fleet-operations agent: questions routed to small specialists, only pre-approved parameterised queries over privacy-masked views, answers with numbers, charts, maps and dashcam clips; route planning (warehouse → available vehicles → jobs → solver proposes vehicle-to-route); every change is a proposal the manager confirms with a tap, fingerprinted against live data, written to an audit log; synthetic data only. Next phase (proposed, not built): live tracking, ETAs, alerts, same-day re-planning (Plan/plans/FLEET_LIVE_OPS_PHASE_03.md).

READ (paths under apps/masar/; follow apps/masar/AGENTS.md)
- README.md, ARCHITECTURE.md, STATUS.md, AGENTS.md, CLAUDE.md
- Plan/plans/FLEET_ROUTING_PHASE_02.md, Plan/plans/FLEET_LIVE_OPS_PHASE_03.md, Plan/plans/fleet_agent_architecture.md, Plan/plans/DECISIONS.md (skim)
- Code: backend/app/ (agent/, routing/, proposals/, authz/, api/v1/), frontend/src/
- docs/plan/business/application.md (the claims you must check)

CHECK
1. Claims vs code: "44 typed tools", "6 domain specialists", "111 SQL templates", PostGIS/OSRM, Whisper + EN/AR TTS, dashcam strips, LangGraph interrupt/resume, fingerprinted proposals, RBAC + PII-masked views, synthetic seed 42, 316,953 trips, "runs on local models with a cloud fallback", route planning status (phase 02: 2A–2C merged, wizard in progress?).
2. Run backend tests (see HAV START.md / AGENTS.md for the command, e.g. `cd backend && uv run pytest -q`). Report counts; if a database is required and not running, say so and run what you can offline.
3. Eligibility and data hygiene (T&C 10.4 and data protection): search apps/masar/ for real client, employer or government-entity names, real people's names, real plates or personal data, and "office" or royal names (`git grep -n -i` for likely terms). README.md describes it as "for a UAE government fleet": flag every wording that suggests it was built for or owned by a specific organisation. List hits with file:line.
4. Simplicity: an earlier client found it "too complex". Propose the ONE simplest 2–3 minute demo flow that shows measurable value, and what to hide from the video.
5. Feasibility of the phase 03 January slice (simulated live day + breakdown → re-plan → tap confirm) by ~20 Dec.
6. Contest fit for "transform how an organization works … measurable value".

Write your report to docs/reviews/masar-<your-model-name-lowercase>.md using the REPORT FORMAT.
```

---

## Prompt 3 — Majlis (Societal) → `docs/reviews/majlis-<llm>.md`

```text
You are reviewing "Majlis", the Best Societal AI Agent entry, in the repo github.com/haitham72/dubai-io (branch main). Work in the repo root.

[Paste the COMMON RULES block from docs/reviews/README.md here, or read it from that file.]

WHAT MAJLIS CLAIMS TO BE (decision D27)
A community agent for people who live in Dubai, built on the existing Community (feed, groups, recommender) and Messenger (chat) apps. Six jobs: (1) answer newcomers from residents' posts with citations, or route the question to the right group; (2) route help requests to groups/volunteers, open a chat, follow up until resolved; (3) safety: catch political, religious and hateful posts and scams before publishing, with the reason shown; (4) summarise threads; (5) local makers: campaigns from the maker's own photos (no AI images in January) and a shop page with fixed prices where orders arrive as chat requests the maker confirms (no payments, never "Paid"); makers confirm a home-business licence; (6) matching by interests, area, life stage and a community the user chooses (opt-in, mutual, never inferred, area only).

READ
- docs/submissions/shared/founder-decisions.md: D1, D3, D7, D11, D14, D22, D23, D27
- CLAUDE.md (rules 1–10), PLAN.md §3 (NEVER list)
- docs/plan/societal/plan.md, application.md (the claims you must check), ip-and-baseline.md
- Code: apps/community/, apps/messenger/, apps/api/app/community/, apps/api/app/messenger/, apps/api/app/identity/, apps/api/app/memory_bridge/

CHECK
1. For each of the six jobs: what exists in code today (file paths), what is missing, and a rough effort estimate for a January demo by ~20 Dec. Recommend the cut if the scope is too big.
2. Claims vs code: every claim in application.md.
3. Run tests: `cd apps/api && .venv/bin/python -m pytest -q tests/test_community_*.py tests/test_messenger_*.py tests/test_identity_*.py tests/test_memory_bridge_*.py` and the apps/community / apps/messenger test commands from their READMEs. Report counts.
4. Safety and rule 9: is there moderation for T&C 2.5 content and scams? Could any code path (recommender, context profile, matching) infer sensitive traits such as ethnicity, religion, health or family? Is the 18+ gate (D11) enforced?
5. IP and imitation: run `git grep -n -i -e "m[i]rsal" -- apps/messenger apps/api/app/messenger` (must print nothing) and report the output; look for office-origin assets; does the UI copy another platform's look closely enough to risk T&C 2.4?
6. Makers: legal and consumer-protection flags (home-business licence wording, no payments, fixed prices, order confirmation by the maker).
7. Contest fit for "improve communities, society or everyday life".

Write your report to docs/reviews/majlis-<your-model-name-lowercase>.md using the REPORT FORMAT.
```
