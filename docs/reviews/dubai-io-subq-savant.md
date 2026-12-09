# Dubai-io review — SubQ Savant 1.4 Free — 9 Dec 2026
Commit reviewed: cf64f40

## 1. Verdict
**Ready with fixes.**
The engine and backend are real and well tested: memory (`apps/memory`) with provenance, supersession and a fail-closed privacy gate; an approval/action engine that cannot be talked into a fake success (`apps/api/app/actions.py`); 696 API tests passing.
The video is not recordable as scripted today: the "Do" moment (approval card, task thread) has no UI in the shipping clients (mobile/desktop); it exists only in the paused `apps/site`.
The desktop status bar and the harness are claimed in the pack but have no code; both must be built or cut before 22 Dec.

## 2. Top issues (max 8, ranked)

| # | Severity | Issue | Evidence | Fix |
|---|---|---|---|---|
| 1 | blocker | No approval card or task-thread UI in the clients that will be demoed. `application.md` Part 4 (0:55–1:40) shows "a white approval card showing exact fields", but mobile/desktop have none. | `grep -rln "Approve\|approval" apps/mobile/src apps/desktop/renderer/src` → no matches. Only UI: `apps/site/app/app/decisions/[actionId]/detail.tsx:76,112` (paused app). Backend is ready: `apps/api/app/actions.py:308-346`, `apps/api/app/tasks.py:237-313`. | Port one approval screen to `apps/mobile` bound to `POST /api/actions/{id}/approve` (Idempotency-Key) plus one task-thread view. This is the demo's spine. |
| 2 | blocker | Desktop status bar is not built, yet `application.md:78` states it present-tense ("a small always-on status bar … shows your next deadline"). | `apps/desktop/electron/main/window.ts:11-18,41-49` — no `alwaysOnTop`, `frame`, `transparent` or `skipTaskbar`; no tray/status component anywhere; `apps/desktop/renderer/src/panels/AppShell.tsx:44-50` renders Today/Chat/Quests/Memory as placeholders; `apps/desktop/electron-builder.yml:10-14` is Windows-only. `docs/plan/personal/plan.md:105` itself says "not built as of 9 Dec". | Either build a small always-on-top pill + a `/api/status-bar` feed from the outbox/Today/tasks, or strike the claim from the pack and the video and say nothing about it. |
| 3 | major | Harness / personal tools have zero code; `application.md:79` describes them as existing ability. | `docs/plan/personal/plan.md:112` "No harness code is built as of 9 Dec"; repo-wide grep for shell registry / asset manifest / workspace pane finds only design prompts (`scripts/higgsfield_harness_designs.py:44`) and design PNGs. | Apply the plan's own cut line (`plan.md:48`): drop the harness from January unless one tool is end to end by 20 Dec. |
| 4 | major | The real-data round E0–E4 is open, so "on real data" in the video is not currently backed. | `PLAN.md:15` calls E0–E4 the immediate milestone; `apps/memory/upgrade/reports/` has no E1–E4 report (only E10, E13a, E13b, E14). | Finish E0–E4 on the founder's devices, or record the video on clearly labelled `Demo data` and say so. |
| 5 | major | Memory controls are static in mobile: Confirm / Edit / Not true on facts are plain text, the reveal card and repair ping only mutate local state. | `apps/mobile/src/features/vault/VaultScreen.tsx:176-180`; `apps/mobile/src/features/connect/InitialRevealCard.tsx:20-36`; `apps/mobile/src/components/ProactiveRepairCard.tsx:21-32`. Only Lower and suggestion-Confirm call the API (`VaultScreen.tsx:57-73`). | Wire the four controls to the vault endpoints (or hide them); show a visible failure state. |
| 6 | major | Chat does not show the fact/guess distinction the pitch leans on, and provenance/as_of are parsed but not rendered. | `apps/mobile/src/components/ChatMessageList.tsx:24-33` renders only `fact_id` + text; provenance is parsed at `apps/mobile/src/lib/api.ts:114-116`; Today cards render the demo pill/source/asOf but not provenance (`apps/mobile/src/components/TodayCarouselCard.tsx:19-27`). "You told me / I noticed" appears only in Vault (`VaultScreen.tsx:137,198`). | Render a "You told me" vs "I noticed" label and a provenance chip in chat and on cards. |
| 7 | major | AC-2 card lifecycle is not implemented in production; two `/api/today` routes collide. | `docs/request-backlog.md:33` still lists AC-2 pending; cards are stateless dicts (`apps/api/app/today_feed.py:640,753-762`); lifecycle exists only in a test (`apps/api/tests/test_live_hindsight_llm.py:75-79`). `main.py:158` includes the feed router before `main.py:164` includes the tasks router, and `apps/api/tests/test_e4_chat_today.py:626-661` asserts the shadowing. | Implement the persisted card state or stop claiming the lifecycle; rename one Today route. |
| 8 | minor | Test-count claims are not reproducible from the documented command, and `lab/CLAUDE.md` points at archived docs. | API: 696 passed / 3 failed / 23 skipped (below). Memory "572" needs Postgres (offline: 359 passed, 187 errors). `apps/api/app/lab/CLAUDE.md:74-79` references `docs/Researches/…`, `docs/plan/personal/plan.md` §8 etc. that left `main` under the archive tag. | Re-measure on Postgres before the deck; quote only the verified counts; update the guide's paths. |

## 3. Claims check

| Claim (quote) | Verified / Partly / Not found / False | Evidence |
|---|---|---|
| `temporal_note` … `PostgreSQL 17 + pgvector + tsvector` | Verified | `apps/memory/docker-compose.yml:9` (`pgvector/pgvector:pg17`); tsvector + vector migrations under `apps/memory/src/temporal_memory/db/migrations/` |
| `1024-d BAAI/bge-m3` … HNSW | Verified | `apps/memory/src/temporal_memory/core/embed.py:17-21`; `db/migrations/0004_semantic_embeddings.sql:13-14`; `core/retrieval.py:672` |
| "`572` passing Postgres tests" (memory) | UNVERIFIED | No Postgres here. Offline: 359 passed, 32 skipped, 10 failed, 187 errors, all "connection … 127.0.0.1:5442 refused" |
| "`~700` passing tests" (API) | Verified | 696 passed, 23 skipped, 3 failed |
| "`1,270+` tests passing" (video close) | Partly | 696 verified + 572 unverified |
| contradiction/supersession tracking (end-dating) | Verified | `apps/memory/src/temporal_memory/models.py:144-147` (`valid_to`, `superseded_by`, `provenance`) |
| hybrid RRF search | Verified | `apps/memory/src/temporal_memory/core/retrieval.py:672` (semantic + keyword), fused by RRF |
| Lower drops weight to floor `0.01`; explicit recall stays callable | Verified | `apps/memory/src/temporal_memory/privacy/controls.py:16,142-162`; mobile Lower `apps/mobile/src/features/vault/VaultScreen.tsx:61-73,182-186` |
| two-visit hypothesis qualification | Verified | `apps/api/app/memory_bridge/bridge.py:889`; `apps/api/app/recommendations.py:244-257`; `apps/memory/src/temporal_memory/live/topics.py:57-66` |
| FastAPI + LangGraph backend; deterministic capability registry (`actions.py`) | Verified | `apps/api/requirements.txt`; `apps/api/app/actions.py:84-103,232-239`; `apps/api/app/luna/graph.py:219-233` |
| Google OAuth (Gmail/Calendar/YouTube), manual chat exports, desktop local reader | Verified | `apps/mobile/src/features/connect/ingestApi.ts:8-12`; `apps/mobile/src/features/connect/WhatsappImportCard.tsx:12-37`; `apps/desktop/tests/main/localReader.test.ts` |
| Expo mobile/web shell | Verified | `apps/mobile/app/_layout.tsx:54-60` (5 routes) |
| Electron desktop client with encrypted token storage | Verified | `apps/desktop/electron/main/index.ts:32`; `apps/desktop/electron/main/ownerHook.ts:122-144` (`safeStorage`, ciphertext only) |
| MCP server (`temporal_memory`) | Verified | `apps/memory/src/temporal_memory/mcp/` |
| Today 3:4 cards | Verified | `apps/mobile/src/components/TodayCarouselCard.tsx:15-35`; `apps/mobile/__tests__/tokens.test.ts` |
| Chat with "inline provenance & repair cards" | Partly | Sources shown `ChatMessageList.tsx:24-33`; provenance/as_of not rendered; repair card is local-only `ProactiveRepairCard.tsx:21-32` |
| Memory Vault constellations | Verified | `apps/mobile/src/features/vault/PeoplePlacesConstellation.tsx:10-15`; `VaultScreen.tsx:94-105` |
| Durable task threads pause at single-tap approval before any real-world side effect | Partly | Backend verified `apps/api/app/actions.py:308-346`; no approval UI in mobile/desktop (issue 1) |
| "On your desktop: a small always-on status bar … Windows and macOS" | False today | Not built: `apps/desktop/electron/main/window.ts:11-18`; Windows-only `electron-builder.yml:10-14` |
| "Tools when you need them … assembles it from tested building blocks" | Not found | No code; `docs/plan/personal/plan.md:112` |
| "Zero Sensitive Inference" for family, faith, health | Partly | Robust in `apps/api/app/memory_bridge/sensitive.py:25-26,158-293` and `apps/memory/src/temporal_memory/privacy/sensitive.py`; the lab gate's layer 1 has no family category (`apps/api/app/lab/sensitive.py:15-23`, family is "none" at `:51`) and relies on layer 2 + confirmation |
| "Connectors default to off"; instant "Delete my data" | Partly | Consent default off `apps/api/app/memory_bridge/consent.py:1`; deletion endpoints `apps/memory/src/temporal_memory/api/app.py:394`, `apps/api/app/memory_bridge/client.py:457`, `apps/api/app/identity/router.py:230`; full Redis/external purge could not be run here |
| "Zero Copied Codebases" … clean-room synthetic fixtures (Karim) | Partly | Synthetic fixtures exist (`apps/mobile/src/lib/fixtures.ts:13-127`); no third-party code was found in the reviewed paths, but originality is a git-history claim I cannot fully verify |
| Complements UAE MIRA | Not verifiable here | External claim about MIRA's March 2027 launch; positioning only, no integration in the repo |

## 4. Tests run

- `cd apps/api && .venv/bin/python -m pytest -q` (fresh local venv from `requirements.txt`, Python 3.12.9):
  **3 failed, 696 passed, 23 skipped** in 41.28s.
  Failures:
  - `tests/test_live_hindsight_llm.py::test_ac5_mem01_decision_and_strategic_records_present` — known: missing `docs/plan/backfill-agent.md`.
  - `tests/test_live_hindsight_llm.py::test_acl1_acl2_acl5_honest_labeling_playbook_and_mem01_separation` — same known cause.
  - `tests/test_community_two_tower.py::test_benchmark_2000_posts_under_150ms_and_trained_weights` — **not** one of the two known failures: `ModuleNotFoundError: No module named 'numpy'` from `scripts/train_community_two_tower.py:24`; numpy is not in `requirements.txt`, so the documented command fails on a clean dev venv.
- `cd apps/memory && ../api/.venv/bin/python -m pytest -q` (after installing `json-repair` and `mcp` into the local venv):
  **10 failed, 359 passed, 32 skipped, 187 errors** in 6.22s. Every failure/error inspected is the missing Postgres (`connection to server at "127.0.0.1", port 5442 failed: Connection refused`, `apps/memory/tests/test_migrations.py`); no database was started, per the review rules.
- Not run: mobile Jest and desktop Vitest suites (`node_modules` is not installed in this worktree) and the Postgres acceptance harness.

## 5. Contest fit (score 1–5 each, one line why)

- **Category definition: 4** — it is unmistakably a personal agent for Dubai residents (memory, chat, daily brief), not a business or social product.
- **Real problem (Identify): 3** — fragmented personal context and opaque memory are plausible and documented, but there is no user research or customer evidence in the repo, only the founder's story.
- **Agent behaviour: plans, uses tools, acts (Build): 3** — the backend plans, routes registered actions and records honest outcomes (`actions.py`, `tasks.py`, connectors), but the demoed clients cannot show an approval or a task thread yet.
- **Measurable impact (Validate): 2** — no metric of saved time, no user test, no task-success measurement; the only numbers are test counts (and one is unverified).
- **Originality: 3** — visible/editable memory, no sensitive inference and evidence-bound statuses are a real trust angle, but memory assistants with personal tools are a crowded space (the plan itself lists Macaron, Hark, OpenClaw, Opal at `plan.md:245-248`).

## 6. Rules, IP and legal risks

- **Rules 1, 6, 7 are respected in code.** Only registry capabilities can execute (`apps/api/app/actions.py:84-103,232-239`); approval is bound to the exact snapshot hash + revision and re-checks provider terms (`actions.py:308-325`); an unverified adapter response becomes `UNKNOWN_STATUS`, never `SUBMITTED` (`actions.py:330-339`); no second dispatch after an ambiguous failure (`actions.py:318-319`). The LLM layer never acts (`apps/api/app/luna/graph.py:13-14`).
- **Rule 9:** the memory engine and memory bridge gates are two-layer and fail-closed (`apps/api/app/memory_bridge/sensitive.py:267-293`; `apps/memory/src/temporal_memory/privacy/sensitive.py`). The lab gate's layer 1 has no family category (`apps/api/app/lab/sensitive.py:15-23`); family relies on layer 2 and the confirmation path. Worth closing for the "never infer family" rule.
- **Rule 8:** proactive messages are deterministic templates, consent-gated, deduped and quiet-hour aware (`apps/api/app/proactive.py:81-101,104-124`); task check-backs reuse the same outbox (`apps/api/app/tasks.py:347-362`). There is no scheduler process: delivery is pull-based (`proactive.py:226-244`).
- **Rule 2 (provenance):** stored in connectors and memory; not shown on Today cards or chat citations in mobile (issue 6).
- **IP / T&C 2.4:** the repo is the founder's own work; `apps/web` is the frozen founder baseline. Quest/Grok/Dots are used as concept references only; the locked Quest files are benchmarks. No office-owned branding was found in the Dubai-io clients.
- **T&C 10.4 (sole ownership):** no third-party code found in the reviewed paths; the frozen baseline and the monorepo are the founder's. The use of third-party LLM providers is a tool dependency, not ownership, but the declaration should be read carefully before ticking.
- **Data protection:** only `.env.example` files are tracked (`git ls-files | grep .env`); `.env` is gitignored (`.gitignore:2-4`). The E0 round runs on the founder's own data; for the video and deck, `architecture.md:515` already requires the synthetic persona, and that must be enforced (no real names, faces or calendar items).
- **Design references:** the concept boards contain rule violations already flagged in `architecture.md:507-513` (Amazon/NVIDIA marks, "Affinity 84%", health/faith node, RTA "Fine waived"). None of those may reach the submission.

## 7. The January demo

The flow I would record today (what actually runs), in order:

1. **0:00–0:15** Title: "Dubai-io — a personal agent that remembers you, with your permission."
2. **0:15–0:40** Mobile (Expo Go): Today feed, 3:4 cards, "Because…" chip, `as_of`, `Demo data` pill.
3. **0:40–1:10** Chat: ask a question answered from memory, with source chips; show a failure/empty state honestly.
4. **1:10–1:40** Memory Vault: Subjects graph + People constellation with T1 ring; an "I noticed" suggestion → Confirm; Lower one fact; open "Why".
5. **1:40–2:00** Connect screen: Gmail/Calendar source status (real if E0–E4 is done, otherwise labelled demo); optional WhatsApp manual export.
6. **2:00–2:20** Quests: milestone states where "Done" requires evidence.
7. **2:20–2:45** Close on the trust architecture; no desktop shot.

Gaps that must be fixed by 22 Dec to record even this:
- The Do-pillar approval card + one task thread in mobile (issue 1) if the video is to keep its 0:55–1:40 act as written.
- The "You told me" vs "I noticed" label in chat (issue 6).
- Working Confirm / Edit / Not true, or remove those buttons from the shot (issue 5).
- One Dots card driven by the outbox (labelled `Demo trigger`) rather than a purely static feed.
- Desktop status bar: cut it from January, or build the pill (issue 2).
- E0–E4 real data, or explicit `Demo data` throughout.

## 8. The one change that matters most

Put the **Do** pillar in the shipping client: one approval card and one task thread, end to end (draft → exact approval → dispatch through a registered adapter → honest `SUBMITTED`/`UNKNOWN_STATUS` → check-back), in `apps/mobile`. It is the one thing that turns "memory chatbot" into the agent the judges score, the backend already supports it, and it is currently the only claimed moment that cannot be recorded.

## 9. What you could not check

- The Postgres-backed memory suite and the `572` count (no Postgres running; I did not start one).
- The real-data round E0–E4 and the founder's private data/environment.
- Mobile Jest and desktop Vitest suites (no `node_modules` in this worktree).
- Live Google OAuth, YouTube, Gmail and model-provider runs (no keys; keys are server-side and were not read).
- The gold-month e2e acceptance run (corpus is not in the repo).
- MIRA's public pages and the contest portal (external facts taken from the docs).
- The actual pitch deck, video and design PNGs; this review covers the repo text and code.
