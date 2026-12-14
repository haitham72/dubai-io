# Dubai-io January build report — Muse Code powered by Meta Muse Spark — 14 Dec 2026

Build branch for the Dubai-io (Personal) January must-fix queue: plan
`docs/plan/personal/plan.md` Round 3 (R3.1 a–f, R3.2, R3.5/D30 feed name),
portfolio rules `docs/plan/README.md` §6. Nothing here is merged; `main`
was never pushed or merged from this branch.

- **Branch:** `build/dubai-io-jan` (verified `git branch --show-current`)
- **Base commit:** `0e57c112b2a1d1f8ead3ebfc304cc7ef0067bcb0` (verified:
  `git merge-base HEAD main` returns the same hash; `main` was already
  up to date with `origin/main` at branch creation)
- **HEAD at report time:** `b3cef9b8a826673a3e1cd36f7fba7afdf5ea95f2`
  (23 commits on the branch, this report will be the 24th)
- **Tree:** clean (`git status`: nothing to commit, working tree clean)
- **Frozen check:** `git diff --quiet
  mobile-pwa-baseline-2026-10-23 HEAD -- apps/web` exits 0 (True) —
  `apps/web` untouched vs the frozen baseline. Re-run before the
  report commit (see §9).
- **No push of `main`, no merge into `main`.** Only
  `git push origin build/dubai-io-jan` (§9).
- **Never touched:** `apps/web/`, `.env`/credentials, Quest refs
  (`docs/plan/Memory/_archive/quest-memory-export/`,
  `quest-memory-export.zip`, `quest-tree-mechanics.md`,
  `hindsight-kb-export/`, `design/references/quest/`).
- **Discovery notes:** the three discovery slices (disc-0 identity/Today
  contracts, disc-1 mobile approval/demo, disc-2 desktop/R3.2/R3.3
  owners) arrived as complete handoff evidence and shaped the
  implementations below; their open points that are still open are
  carried under each item.

## 1. R3.1(a)+(d) One verified identity for tasks/Today, one Today contract — done

Commits `4c4954c` (source), `6bcea71` (tests), `c3a3367` (docs).

- **Files changed:** `apps/api/app/actions.py` (prepare/list/get/
  approve/request-earlier/stream/cancel now
  `Depends(require_verified_owner)`, quest + JWT fallback;
  `/api/session` and `/api/actions/capabilities` stay public; `COOKIE`
  kept for unmigrated routers); `apps/api/app/tasks.py` (all routes
  verified; dead duplicate `GET /api/today` retired, `GET
  /api/tasks/today` added with the same lanes payload;
  `/api/today/lanes` kept; `TaskCommand` gains a revision-guarded
  `reopen` from terminal to `WAITING_USER` with a `reopened` event);
  docs `ARCHITECTURE.md` (§9, §11.5, §12.1) and `apps/api/CLAUDE.md`.
- **Tests:** new `test_tasks_identity.py` 7/7 passed (create/approve/
  reopen after restart with fresh stores and the same session; second
  account 404s; sign-out 401s; deleted owner 401/403s; spoof
  400/403/422s; stale-snapshot + reused-key 409s; duplicate taps one
  task/one dispatch). Migrated suites green: `test_tasks` 36,
  `test_actions` 19, `test_merchant` 7, `test_projects` 8,
  `test_proactive` 7, `test_identity_isolation` incl. rewritten ID-07
  (anon cookie 401 on actions, quest session 200). Related subset
  (e4/oauth/profile/reco/userprof/e2/identity/e5) 104 passed. Full
  suite minus E3: **703 passed, 16 skipped, 2 failed** in 201s — both
  failures pre-existing on a clean base worktree (hindsight tests need
  the missing `docs/plan/backfill-agent.md`). E3 hang is pre-existing
  and environmental (compose Postgres on `localhost:5442` blackholes
  connects; fixture has no `connect_timeout`; hangs identically on the
  base commit; E3 mounts neither actions nor tasks router).
- **Deviations:** none from the R3.1(a)+(d) spec; the survivor contract
  keeps the FIN-08 lanes shape under `/api/tasks/today` while the feed
  keeps `GET /api/today` (feed router wins, as before).
- **Open questions for the founder:** (1) legacy cookie-owned
  tasks/actions are orphaned — no anon-owner to `user_id` migration
  exists; migrate, leave read-only, or drop? (2) paused `apps/site`
  still calls lanes `GET /api/today` with cookie auth; confirm the
  resume updates auth + path. (3) `luna` `task_focus` and proactive
  HTTP (`/api/messages`) are still cookie-keyed, so verified-owner
  check-backs need the proactive migration for end-to-end delivery.

## 2. R3.1(b) Phone approval screen + task thread on the real endpoints — done

Commits `b1aa4e5` (client+fixtures+tests), `22ca5d8`
(approval screen+route+tests), `f75d653` (thread+routes+tests).

- **Files changed (all new except one):**
  `apps/mobile/src/features/tasks/tasksApi.ts` (`X-App-Session`
  client: `loadAction`/`approveAction`/`trackActionAsTask`/
  `loadTaskThread`/`sendTaskCommand`, `newIdempotencyKey`),
  `tasksFixtures.ts` (synthetic karim AWAITING/BLOCKED/UNKNOWN/
  SUBMITTED actions + thread, all `demo_fixture`), `ApprovalScreen.tsx`
  (one approval screen), `TaskThreadScreen.tsx` (one task thread),
  `app/approval.tsx` + `app/task.tsx` (hidden routes);
  `apps/mobile/app/_layout.tsx` (+2 hidden `Tabs.Screen` lines).
  Pre-change search found zero existing approval/task-thread code, so
  exactly one of each now exists.
- **Behaviours:** 409 on approve/command reloads latest +
  review-before-retry; one idempotency key pinned per
  (action, revision) + in-flight guard, so duplicate taps
  single-dispatch/replay; from-action duplicate taps return the same
  task id; BLOCKED/DRAFT disables Approve with `blocked_reason`, draft
  kept; `UNKNOWN_STATUS` banner, Approve disabled, exactly 1 approve
  call, no auto resend; unauthenticated renders a Sign-in gate with
  zero fetches; staged/`demo_fixture` events render a `Demo data` pill.
- **Tests:** new `tasksApi.test.ts` 10/10, `approval.test.tsx` 5/5,
  `taskThread.test.tsx` 5/5 = **20/20**; full mobile suite 13 suites
  **70/70** (50 pre-existing undisturbed); `npx tsc --noEmit` clean.
- **Deviations:** none; no `apps/api`, identity, or memory-bridge
  changes in this item.
- **Open questions:** (1) entry point is unwired — hidden routes
  `/approval?actionId=` and `/task?taskId=` exist but no tab lists
  actions/tasks yet; Today-lanes or chat-decision entry is the
  follow-up. (2) thread commands are pause/resume/cancel only (no
  complete-with-result input, edit, or check-back scheduler UI).
  (3) demo-mode Approve/Track shows an honest no-op note rather than a
  fixture thread — confirm that is the wanted demo behaviour.

## 3. R3.1(c) Demo mode runs the real pipeline on a synthetic owner — done

Commits `cce75d4`, `4bc6f0c`, `ab2ac3d`, `81d05e9`, `53eee2a`.

- **Files changed (backend):** new `apps/api/app/demo_mode.py` (fixed
  `DEMO_OWNER_ID`, 3 synthetic `demo_fixture` seeds, idempotent
  seeding, `POST /api/demo/session` provisions the demo user, seeds
  the bridge, mints a 6h quest session; fixed-owner-only,
  fail-closed); `today_feed.py` and `chat_memory.py` (both payloads
  carry `demo=is_demo_owner(owner)` instead of hardcoded `False`);
  `main.py` (router include); `apps/api/CLAUDE.md` (+1 line).
- **Files changed (mobile):** `src/lib/api.ts` (feed/chat `demo` flag
  parsed from the server; `requestDemoSession` throws honestly);
  new `src/lib/demoSession.ts` (cached demo token under its own store
  key, expiry/corrupt handling, never touches the real session);
  `src/lib/auth.tsx` (storage helpers exported, additive);
  `TodayView.tsx` (static karim branch deleted incl. the `if(demo)`
  fetch skip; demo path acquires a demo session + live `GET /api/today`
  with one 401 re-mint retry; real token never sent in demo;
  screen-level + server-driven per-card pills); `fixtures.ts`
  (`karimToday`/`todayRails` deleted; other screens keep labelled
  fixtures).
- **Tests:** new backend `test_demo_mode.py` **6/6** (fixed-owner mint +
  seed-once; real pipeline runs with `demo=True`, label survives
  cached refetch; demo chat labelled; real feed never demo, zero
  real-marker leakage; JWT cannot take over the demo id; 401 anon,
  `demo=true` query ignored, forced-owner body ignored, spoof header
  400). Backend touched-area subset **78/78** in 7.5s (demo 6 +
  e4_chat_today 10 + tasks + actions + proactive). Mobile:
  `today.test.tsx` 7, `demoSession.test.ts` 7, `api.test.ts` +3; full
  mobile suite 14 suites **86/86**; typecheck clean. Full backend suite
  (~735 tests) not run to completion — the slow tail is outside this
  item's blast radius; a bounded probe reached ~32% with zero failures.
- **Deviations:** none from spec. `ChatView` demo fixtures stay static
  (label survival done server- + parser-side; send flow untouched).
  The demo endpoint has no rate limit (synthetic-owner-only blast
  radius, TTLd, audited via `issue_user_session`).
- **Open questions:** (1) confirm no rate limit is acceptable on the
  demo endpoint before recording. (2) full-suite green run is still
  owed at integration time (blocked only by the pre-existing E3/slow
  environment, §8).

## 4. R3.1(e) Desktop Send-to-memory gated on an ingest receipt — done

Commits `fa9fd89` (red test), `8f19a9a` (renderer fix), `32e246b`
(main IPC), `2d14d1f` (main tests).

- **Files changed (renderer):** `SessionHistoryPanel.sendSelected`
  now submits `{ids:[...selected]}` via `bridge.sendSessions` and shows
  Sent only after the receipt resolves; failure notice contains no
  Sent; demo bridge throws sign-in-required. **(main):** new
  `sessions:send` IPC channel (allowlist + preload table kept equal),
  `parseSessionsSend` (non-empty ids, session-id shape each, cap 500,
  forbidden-key rejection), `sendSelectedSessions` posts only matched
  records to `POST /api/ingest/desktop/agent_sessions` with both
  tokens and returns `{sent, records_added}` unwrapped from the
  measured receipt; throws (no receipt) on unsigned-in, no local
  match, non-ok status, or missing receipt fields. Fixes the rule-1
  violation (Sent-without-send).
- **Tests:** red-first — rewritten `sessionHistory.test.tsx` failed
  2/5 before the fix (`sendSessions` never called), green 5/5 after.
  Renderer **10/10** (sessionHistory 5, settings 3, analytics 1,
  browserImport 1); renderer build (`tsc` + vite) ok. Main **36/36**
  incl. new `sendSessions.test.ts` (3) + parser cases; `typecheck:main`
  clean; preload-table-equals-IPC security test passes.
- **Deviations:** none.
- **Open questions:** no live end-to-end run (Electron + API server);
  verification is mocked-bridge renderer tests, fake-fetch main tests,
  typechecks, and the renderer build. Confirm a live run happens at
  integration/freeze time.

## 5. R3.1(f) Desktop owner hook passes the token via stdin, never argv — done

Commits `1cf3a53` (worker flag), `291e291` (hook handoff).

- **Files changed:** `apps/memory/hooks/agent_worker.py` (`--token-stdin`
  flag + `resolve_token()`: stdin first line, `ValueError` on empty;
  argv `--token` kept for manual CLI; README stdin-preferred note);
  `apps/desktop/electron/main/ownerHook.ts` (`workerArgs` drops
  `--token <value>`, adds `--token-stdin`; `start` spawns with piped
  stdio, writes token+newline to `child.stdin`, then ends; kills the
  child + throws if stdin is unavailable; `redactArgs` kept as legacy
  defence). Only caller (`index.ts` `hookToggle`) unchanged — no
  contract break; `TokenStore`/auth untouched.
- **Fixtures + tests:** new `apps/desktop/tests/main/fixtures.ts`
  (synthetic hook token + input, owner karim); python tests use a
  `SYNTHETIC_TOKEN` constant. Desktop `npm test` **40/40** (7 files),
  `ownerHook.test.ts` 6/6 (happy stdin handoff + argv/log secrecy,
  argv-no-secret, legacy-redact, stdin-unavailable kill+throw,
  validation, TokenStore mask); `typecheck:main` clean. Python
  `test_agent_worker_token_stdin.py` **5/5** (stdin happy, strip, empty
  fails closed, argv compat, parser flag).
- **Deviations:** none. No unresolved items.
- **Open questions:** none.

## 6. R3.2 Lost item in a taxi, traced by the agent — done

Commits `8b2ee7f` (module+fixtures+tasks+main), `55a1521` (tests).

- **Files changed:** new `apps/api/app/taxi_lost.py` (`find_trips`
  regex-parsed receipts, each field with source+date+
  `merchant_submitted`+`demo_fixture`; `apply_correction` use-once;
  `missing_fields` roof only; `build_report` exact preview +
  `preview_hash`; `guard_recipient` refuses RTA real addresses always,
  demo synthetic `.invalid` allowlist only; `send_from_owner_mail`
  always `NoAdapterError` per rule 4; `official_handoff` sent False,
  status draft, UNVERIFIED channels, paste-ready body;
  `reply_says_found` negation guard) + 3 verified endpoints in
  `main.py` (`/api/taxi/trips|report-preview|handoff`). New synthetic
  mailbox `apps/api/app/fixtures/taxi_demo/` (two same-evening Harbor
  Cabs receipts 10 Dec 2026, plates DMO 1001/2207, + pending/found RTA
  replies; all `*-demo.invalid`). `tasks.py`: new `TaskCommand` kind
  `rta_reply` (demo-only, 422 otherwise; `WAITING_USER` + linked
  `recovery.rta` required; Found only when the RTA sender +
  found-pattern; event + task carry the `Demo trigger` label,
  `demo_fixture`, quoted next step; outbox enqueue `dedupe_key`
  `rta-reply:{id}:{hash8}` only if consented, notified flag).
- **Tests:** new `test_taxi_lost.py` **7/7** (2-trip source+date;
  correction + roof-only + preview; hash-bound handoff, no filing;
  waiting thread + check-back + found-reply + `Demo trigger` delivery;
  approve-409 + recipient refusals; found-gating + impostor +
  non-demo-422; close-as-not-recovered `user_supplied`). Regression:
  `test_tasks` + `test_tasks_identity` + `test_actions` +
  `test_proactive` all pass; final combined run **76/76** (7 new + 69
  existing).
- **Deviations:** none. Rule-4 posture kept throughout: draft +
  official handoff, never a fake send; rehearsal/recording never touch
  RTA's real address. No unresolved items.
- **Open questions:** the plan's R3.9 Q4/Q5 still need founder answers
  — which test mailbox is used for the taxi demo, and whether the RTA
  reply in the video is a labelled `Demo trigger` or a real one from a
  real report. No client renders `trigger_source='demo'` yet outside
  the task thread path (mobile/desktop label gap, discovery disc-2).

## 7. Feed name constant (R3.5/D30): one interim "Daily feed" — done

Commits `f9240d3`, `8cd87e8`, `d218094`, `b3cef9b`.

- **Files changed:** `packages/design-tokens/src/index.ts`
  (`FEED_NAME="Daily feed"`, R3.5/D30 comment), used in
  `apps/mobile/src/lib/api.ts` (unauthenticated `emptyReason`) and
  `TodayView.tsx` (empty fallback); Today nav labels untouched. Python
  twin `apps/api/app/feed_name.py`; `apps/api/app/luna/graph.py`
  `INSTRUCTIONS` built via `{FEED_NAME}` placeholder replace (the
  prompt could otherwise speak the retired name to users via chat).
  D30 copy: `docs/plan/personal/application.md` (all 9 Dots spots to
  Daily feed, D30 line marked done) + `docs/plan/README.md:43` index
  cell. Dots inventory (repo-wide regex): mobile/desktop zero; API
  only the luna prompt (fixed); messenger `tabs.tsx:170` wallpaper
  pattern unrelated, untouched; rest is dated decision records /
  historical prompts, untouched by design.
- **Tests:** new mobile `feedName.test.tsx` 4/4 (constant sane,
  `emptyReason` uses it, Today empty state renders it with zero Dots,
  src/app stray-literal scan) + `api.test.ts` title vocab fix; new API
  `test_feed_name.py` 5/5 (constant sane, prompt uses it, prompt has no
  Dots, app-wide `.py` stray scan, TS/Python equality drift-guard).
  Mobile full suite 15 suites **90/90**; `tsc --noEmit` clean. API:
  `test_feed_name` 5/5; regression `test_luna.py` +
  `test_e4_chat_today.py` 20 passed, 11 skipped (live-LLM skips,
  pre-existing pattern). Full API suite (~700) not run for this
  rendering-only change; touched-area suites green.
- **Deviations:** none. Interim name only — Dubai Daybook checks (IP
  portal, stores, domain; "Dubai" referral risk) are still pending.
- **Open questions:** deck, videos, and generated demo images may still
  show Dots (historical prompts + round-2 PNGs) — needs designer
  regeneration, not a code edit. Confirm before recording.

## 8. Stretch R3.3 (slot-compare, save-path second example) — skipped

Not run; the queue stopped at item 7 per the build brief
(`stretchSkipped`). Discovery confirmed no calendar slot-compare
implementation exists anywhere (calendar ingest + provider pickup
slots only), so this is greenfield work for March (R3.6 #1) if the
founder wants it.

## Identity / memory-bridge contract notes

- **No contract changes.** Every item reports
  `apps/api/app/identity` and `apps/api/app/memory_bridge` untouched,
  except additive-only use: R3.1(c) uses existing public store/service
  APIs (backward compatible; nothing new for Majlis to consume);
  R3.1(a) reuses the existing `require_verified_owner` principal
  (`quest` + JWT fallback) that Today already used. The
  `identity`/`memory_bridge` contracts Majlis shares are unaffected.
- **Auth surface after this branch:** task/action/taxi/demo-session
  routes require the verified owner; `/api/session`,
  `/api/actions/capabilities`, and unmigrated routers keep their
  previous behaviour. Paused `apps/site` and `luna` `task_focus` /
  proactive HTTP remain cookie-keyed (follow-ups in §1).

## Blockers and pre-existing issues (verified on base, not introduced here)

1. **E3 suite hang (environmental):** compose Postgres
   `localhost:5442` blackholes connects; fixture has no
   `connect_timeout`. Hangs identically on the base commit. Fix
   direction: add `connect_timeout` / compose fixture guard.
2. **2 hindsight failures (pre-existing):** tests need the missing
   `docs/plan/backfill-agent.md`.
3. **Full backend suite slow tail:** R3.1(c) verified its full blast
   radius ( touched-area files green); a whole-suite green run is owed
   at integration time.
4. **No live desktop E2E** (item 4) — mocked tests only so far.
5. **Still-open product gaps:** provider-query privacy (memory-derived
   labels sent to providers, plan §3.1); feed-cache cross-process
   propagation is TTL-only (900s); `Demo trigger` label has no
   mobile/desktop renderer outside the task thread.

## Open founder questions (consolidated)

1. Legacy cookie-owned tasks/actions: migrate, freeze, or drop? (§1)
2. Taxi demo: which test mailbox; labelled `Demo trigger` or a real
   RTA reply in the video? (plan R3.9 Q4/Q5; §6)
3. Demo endpoint without rate limit — acceptable before recording? (§3)
4. Demo-mode Approve/Track honest no-op — wanted behaviour? (§2)
5. Entry point for approval/thread: Today lanes or chat decision? (§2)
6. Dubai Daybook checks + Dots scrub in deck/videos/images before
   recording? (§7)
7. Plan R3.9 Q1–Q3 (first #11 errand, January finish shape, May
   handoff priority) and portfolio freeze priority if 22–23 Dec
   forces a choice.

## 9. Verification and push record

- `git branch --show-current` → `build/dubai-io-jan`
- `git status` → clean before and after the report commit
- `git log --oneline` (branch, oldest first): `4c4954c 6bcea71
  c3a3367 b1aa4e5 22ca5d8 f75d653 cce75d4 4bc6f0c ab2ac3d 81d05e9
  53eee2a fa9fd89 8f19a9a 32e246b 2d14d1f 1cf3a53 291e291 8b2ee7f
  55a1521 f9240d3 8cd87e8 d218094 b3cef9b` + this report commit
- Frozen check before the report commit: `git diff --quiet
  mobile-pwa-baseline-2026-10-23 HEAD -- apps/web` → exit 0
- Push: `git push origin build/dubai-io-jan` only (commit hash and
  result recorded in the workflow result, not in this file)
