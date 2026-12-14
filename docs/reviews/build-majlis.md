# Majlis January Build Report (`build/majlis-jan`)

- **Model:** Gemini 4 Neon
- **Date:** 2026-12-14
- **Branch:** `build/majlis-jan` (branched from `main` at `0e57c11`)
- **Spec:** `docs/plan/societal/plan.md` (section "Round 3" + jobs 1–5), `docs/plan/README.md` §6, `docs/submissions/shared/founder-decisions.md` D22 & D27, `CLAUDE.md` rules 1–10.

---

## Queue Status

| # | Queue Item | Status | Summary |
|---|---|---|---|
| 1 | Moderator review queue (Job 3) | **done** | Pre-publish safety pass (`screen_post_safety`) wired into single server-side gate `create_checked_post` across direct posts, group posts, reposts, and agent `approve_draft`. Fail-closed on checker exception or unparseable output; optional `reason_writer` supplies reason text only (never verdict). Held/upheld posts are hidden from feed, post GET, search, groups, notifications, and two-tower recommender until human `release`. Queue exposes rule name, reason, author appeal text, `Uphold` / `Release` / `Ask author` buttons, and `cm_moderation_decisions` audit log (`who`, `when`, `note`). Live release restores visibility immediately and writes `post_released` impact event. |
| 2 | Newcomer starter path (Job 1) | **done** | 4-step intake (`district` validated against canonical `DUBAI_AREAS`, `languages`, `weekly_need`, `question`). Bounded query expansion + judge-then-dedupe retrieval over permission-checked published resident posts returns post-ID citations or honest `"Not enough evidence"`. Suggests up to 2 public groups (join requires explicit tap). Posting question requires explicit approval tap (`approved: true` + `snapshot_hash`). |
| 3 | Impact strip | **done** | Pure SQL aggregation over `cm_impact_events` (no hand-typed numbers). Wins (`answered_with_sources`, `question_routed`, `post_held`, `maker_order_confirmed`) sit beside honesty counters (`no_answer`, `post_released`, `post_upheld`). Seeded counts display `Demo data` pills; clicking any metric opens `/api/community/impact/events?metric=...`. |
| 4(a) | Stretch: Helper record (Job 1) | **done** | `cm_helper_citations`, `cm_question_resolutions`, and `cm_helper_thanks` event tables feed `/api/community/profiles/{handle}/helper-record`. Added `HelperRecordCard` on `/profile` and `/u/[handle]` plus `Thanks` button on `RealPostCard`. Zero scores, ranks, levels, or leaderboards. |
| 4(b) | Stretch: Thread catch-up (Job 4) | **done** | `POST /api/messenger/conversations/{id}/catch-up` (and `business.catch_up`) selects 3–5 chronological lines over 20+ messages, each verified against `mg_messages` IDs; returns `"No evidence"` when empty/unsupported and `eligible: False` under 20 messages. Decision detection stays cut (`decision_written: False`). Added fail-closed 18+ `is_minor_protected` backend gate on Messenger HTTP routes and WebSocket. Added `catchUpConversation` + `CatchUpCard` in `apps/messenger/`. |
| 4(c) | Stretch: Maker order inbox, thin (Job 5) | **done** | Single template `home_maker_v1` (maker's own local photo path only; no AI images). Shop starts `licence_pending` until maker taps confirm (`"Maker tapped confirm"` badge). Fixed-price items only; buyer order approval verifies exact total and creates `order_requested`. Maker can `confirm` (`confirmed_by_maker` + `maker_order_confirmed` impact event) or `decline` (reason required). Zero payment states (`Paid`/`Delivered`/`Refunded` rejected with 422). |
| 4(d) | Stretch: Volunteer on-call board, thin (Job 2) | **done** | `cm_volunteers` opt-in + `cm_help_requests` with `needed_by` and `expires_at` (district-only). Requester approves exact matched volunteers before any notification fires (`contacted` ≠ `accepted`). Resolves only after a contacted volunteer accepts and requester taps resolve. Lazy expiry enforced. Handover stays in March. |
| 5 | Demo seed (`Demo data`) | **done** | Deterministic, idempotent seed module `demo_majlis_jan.py` (`majlis-jan-demo-v1`) + CLI `scripts/seed_majlis_jan.py` seeding 6 synthetic 18+ residents, 3 public groups, 5 published posts (incl. 2 Marina family doctor citations), 2 held posts (1 scam + 1 false positive with appeal text), 1 live maker shop + 1 `order_requested` order, 2 opt-in volunteers + 1 help request, and event-backed Impact Strip & Helper Record rows — all `provenance='demo_fixture'`. |

---

## Files Changed (55 files vs `main` at `0e57c11`)

### Backend (`apps/api/`)
- `apps/api/app/community/store.py` (modified: `publish_state` on `cm_posts`, `languages` & `weekly_need` on `cm_profiles` + idempotent `ALTER TABLE` upgrades)
- `apps/api/app/community/moderation.py` (modified: `screen_post_safety`, `record_prepublish_hold`, `cm_moderation_decisions`, `cm_moderators`, `/appeal`, `/decisions`, `uphold`/`release`/`ask_author` resolution)
- `apps/api/app/community/routes.py` (modified: `create_checked_post`, hidden `held`/`upheld` posts across feed/get/search/groups/repost, profile `languages`/`weekly_need`)
- `apps/api/app/community/agents.py` (modified: `approve_draft` routed through `create_checked_post`, bridge post filter skips held/upheld)
- `apps/api/app/community/recommender.py` (modified: policy fences and SQL candidate queries exclude `held`/`upheld` posts)
- `apps/api/app/community/impact.py` (added: `cm_impact_events`, `validate_district`, `/api/community/impact/summary`, `/api/community/impact/events`)
- `apps/api/app/community/starter.py` (added: `cm_starter_drafts`, `/api/community/starter/plan`, `/api/community/starter/post`, `/api/community/questions/ask`)
- `apps/api/app/community/helpers.py` (added: `cm_helper_citations`, `cm_helper_thanks`, `cm_question_resolutions`, `/thanks`, `/resolve-question`, `/helper-record`)
- `apps/api/app/community/makers.py` (added: `cm_maker_shops`, `cm_maker_items`, `cm_maker_orders`, `/makers/shops`, `/confirm-licence`, `/orders`, `/decide`)
- `apps/api/app/community/volunteers.py` (added: `cm_volunteers`, `cm_help_requests`, `/volunteers/me`, `/help-requests`, `/approve-contact`, `/respond`, `/resolve`)
- `apps/api/app/community/demo_majlis_jan.py` (added: deterministic `majlis-jan-demo-v1` seed + verify + scoped reset)
- `apps/api/app/community/server.py` (modified: mounted `impact`, `starter`, `helpers`, `makers`, `volunteers` routers)
- `apps/api/app/messenger/business.py` (modified: `catch_up`)
- `apps/api/app/messenger/routes_chat.py` (modified: fail-closed 18+ `is_minor_protected` gate on HTTP & WS + `/conversations/{id}/catch-up`)

### Frontend (`apps/community/` & `apps/messenger/`)
- `apps/community/src/lib/types.ts`, `apps/community/src/lib/api.ts` (modified: typed clients for moderation queue/appeal, impact strip, starter, helper record, maker inbox, volunteer board)
- `apps/community/src/components/ModeratorQueuePanel.tsx`, `apps/community/src/app/moderation/page.tsx`, `apps/community/src/components/SafetyPanel.tsx`, `apps/community/src/app/communities/[id]/page.tsx`, `apps/community/src/app/create/page.tsx`
- `apps/community/src/components/ImpactStrip.tsx`, `apps/community/src/components/feed/FeedScreen.tsx`
- `apps/community/src/components/NewcomerStarter.tsx`, `apps/community/src/app/starter/page.tsx`
- `apps/community/src/components/HelperRecordCard.tsx`, `apps/community/src/components/RealPostCard.tsx`, `apps/community/src/app/profile/page.tsx`, `apps/community/src/app/u/[handle]/page.tsx`
- `apps/community/src/components/MakerInbox.tsx`, `apps/community/src/app/makers/page.tsx`
- `apps/community/src/components/VolunteerBoard.tsx`, `apps/community/src/app/volunteers/page.tsx`
- `apps/messenger/src/apiclient/chatCore.ts`, `apps/messenger/src/api.ts`, `apps/messenger/src/chats/CatchUpCard.tsx`

### Scripts, Fixtures & Tests
- `scripts/seed_majlis_jan.py`
- `apps/api/tests/fixtures/majlis/`: `moderation_cases.json`, `starter_cases.json`, `thread_24_msgs.json`, `maker_shop.json`, `volunteer_cases.json`
- `apps/api/tests/`: `test_majlis_moderation_queue.py`, `test_majlis_starter_and_impact.py`, `test_majlis_helper_record.py`, `test_majlis_thread_catchup.py`, `test_majlis_maker_inbox.py`, `test_majlis_volunteers.py`, `test_majlis_demo_seed.py`
- `apps/community/tests/unit/`: `moderatorqueue.test.tsx`, `impactstrip.test.tsx`, `newcomerstarter.test.tsx`, `helperrecord.test.tsx`, `makerinbox.test.tsx`, `volunteerboard.test.tsx`

---

## Verification & Gates (Exact Reproduced Counts)

| Check | Command | Result |
|---|---|---|
| API pytest (all Majlis, Community, Messenger, Identity, Memory Bridge) | `pytest -q tests/test_community_*.py tests/test_messenger_*.py tests/test_identity_*.py tests/test_memory_bridge_*.py tests/test_majlis_*.py` | **249 passed, 4 skipped** (4 live-Supabase skips, env unset) |
| API pytest (new Majlis tests only) | `pytest -q tests/test_majlis_*.py` | **14 passed** (7 files, happy + failure paths) |
| Community Vitest | `cd apps/community && npm test -- --run` | **14 test files passed, 70 tests passed** |
| Community Next.js production build | `cd apps/community && npm run build` | **Passed** (TypeScript clean; 15 routes built) |
| Messenger TypeScript check | `cd apps/messenger && npm run typecheck` | **Passed** |
| Messenger store wiring | `cd apps/messenger && npm run test:store` | **10/10 checks passed** |
| Frozen `apps/web/` gate | `git diff --quiet mobile-pwa-baseline-2026-10-23 HEAD -- apps/web` | **Exit 0** (untouched) |
| D1 naming gate | `git grep -n -i -e "m[i]rsal" -- apps/messenger apps/api/app/messenger` | **Exit 1** (0 matches) |
| Shared `identity` / `memory_bridge` contract diff | `git diff --name-only main..HEAD -- apps/api/app/identity apps/api/app/memory_bridge` | **0 files changed** |

---

## Deviations & Backward-Compatibility Notes

1. **Isolated worktree:** Built in `g:\Haitham\VsCode\contest-majlis-jan` on `build/majlis-jan` so `g:\Haitham\VsCode\contest` (`build/dubai-io-jan`) remained undisturbed. `apps/community/node_modules` was copied locally (`robocopy`) because Next.js 16 Turbopack rejects NTFS directory junctions pointing outside the workspace root.
2. **Shared contracts (`identity` / `memory_bridge`):** Zero edits made to `apps/api/app/identity` or `apps/api/app/memory_bridge`; Dubai-io compatibility is completely preserved.
3. **Messenger 18+ backend gate:** Existing Messenger tests in `test_messenger_*` already authenticated as `adult_18_plus`, so enforcing fail-closed `is_minor_protected` 403 in `routes_chat.py` broke zero existing tests while closing Round 3 item #6/#13.
4. **Community `createPost` backward compatibility:** Kept `api.createPost()` returning `Post` for existing callers/tests and added `api.createPostWithModeration()` for `create/page.tsx` to inspect `held` and `moderation_event`.
5. **Pre-publish safety checker:** Implemented deterministic rules (`scam_pattern`, `political_campaign`, `religious_campaign`, `hate_speech`, `credential_leak`) + pluggable fail-closed `safety_checker` and reason-only `reason_writer` hooks so offline tests and cold start never depend on an external LLM being up, and fail closed if one is wired and fails.

---

## Open Founder Questions

1. **Home-business licence wording (Round 3 Q1):** Currently the confirmed badge reads `"Maker tapped confirm"` and the UI asks the maker to confirm they hold a valid home-business licence without naming a specific licence. Confirm the exact sourced licence wording if you want a specific licence name displayed before recording.
2. **Volunteer vs buddy opt-in list (Round 3 Q2):** `cm_volunteers` is currently dedicated to the Volunteer On-Call Board; confirm whether March's newcomer buddy match should reuse this opt-in table or use a separate one.
3. **"No answer" routed group on camera (Round 3 Q3):** Currently `starter/post` posts to a user-selected suggested group only after the user taps Join + Tap to post; confirm whether naming a specific group in the demo video requires that group's moderator sign-off.
4. **Canonical district list (Round 3 Q4):** `validate_district` enforces the 11 canonical `DUBAI_AREAS` in `context_profile.py`; confirm if additional Dubai districts should be added before the tester round.
5. **Tester round timing (Round 3 Q5):** All Impact Strip counts currently come from `cm_impact_events` (seeded rows marked `Demo data`); confirm when the 5+ consenting-adult tester round will run so live `user_supplied` events appear alongside or ahead of seeded counts.
