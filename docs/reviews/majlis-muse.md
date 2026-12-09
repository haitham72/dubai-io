# Majlis review — Muse — 9 Dec 2026
Commit reviewed: cf64f40
## 1. Verdict
Not ready.
- Four of the six jobs have no code (help requests, pre-publish safety hold, maker shop, matching), so the demo script cannot run today.
- The pack is honest about this ("in build for the December demo"), but 11 days to 20 Dec is short for four flows plus video.
- A cut demo (answer thin slice, safety hold, maker thin slice) is achievable; the rest should be honesty cards, not fake UI.
## 2. Top issues (max 8, ranked)
| # | Severity | Issue | Evidence (file:line or command + output) | Fix |
| 1 | blocker | Jobs 2, 5, 6 have no code: no help-request object, routing, volunteers, maker shop, licence step, orders, or matching endpoints. | `grep -ri "help.request\|volunteer\|maker\|shop\|match" apps/api/app/community apps/api/app/messenger` (backend hits: seed text only, e.g. demo_10_users.py:40); agents.py:22 "No messenger: no DM endpoints, no outbound contact" | Cut to one thin slice each for jobs 2 and 5; defer job 6 (see §7). |
| 2 | blocker | No pre-publish safety hold: posts go live immediately, then may be flagged. The pack promises checks "before a post goes live". | routes.py:614-630 `_create_post` inserts with no screen call; moderation.py:1-21 "FLAGS ONLY... never auto-hides" | Add deterministic screen plus `held` state in `_create_post`, with reason and reviewer queue. |
| 3 | major | Community Answer cites only allowlisted official URLs, not residents' posts. No retrieval, no "not enough evidence" path, no route-to-group. | agents.py:412-424 (sources required, host allowlist); allowlist agents.py:56 | Add post retrieval with citation chips and a route-open-question action. |
| 4 | major | Thread summary has no summary text; Decision Keeper is a keyword stub ("agree", "deadline"). | business.py:12-18 `summarise` returns scope plus citations only; business.py:21-34 | Wire model-drafted text with approval, or cut job 4 from the video. |
| 5 | major | Dropped connectors live on: planner files leave "in Nadi", DIWAN and NADI env config, MCP client names Diwan and "Messenger Builder", frontend calls dead `/stickers/generate` ("New pack from Messenger Builder"). | planner.py:493-510, config.py:87-114, mcp_client.py:1-8, agents.ts:115-118, MediaPanel.tsx:142-158; `grep -rn "stickers/generate" apps/messenger/agents/messenger_agents/` prints nothing | Remove Nadi and Diwan code paths, rename or remove Builder UI, point stickers at on-disk packs before the video. |
| 6 | major | Docs still present dropped `remove-ai-watermarks` cleaner as "built", against the D8 drop and provenance rules. | ARCHITECTURE.md:57 "built on app-ai-removal"; agents/README.md:17; README.md:74; requirements.txt has no watermark entry | Rewrite the three doc rows as "dropped per D8". |
| 7 | major | 18+ gate is self-declared at community profile creation only. Identity admits teen and under-13 bands; messenger backend has no age check. | routes.py:497-500; identity/router.py:30-32; `grep -rn -i -e "age_band\|is_minor\|adult\|18" apps/api/app/messenger/*.py` prints nothing | Require adult band for demo messenger sessions; keep `is_minor_protected` fail-closed. |
| 8 | minor | Community frontend `npm install` fails clean (ERESOLVE vitest vs @types/node); tests needed `--legacy-peer-deps`. | `npm install` output: "ERESOLVE could not resolve ... While resolving: vitest@5.1.1" | Pin compatible `@types/node` or vitest versions. |
## 3. Claims check
Founder-story sentences (moving to Dubai, learning rules the hard way) are narrative, not falsifiable from the repo, so they are excluded.
| Claim (quote) | Verified / Partly / Not found / False | Evidence |
| Stage: Prototyping | Verified | Matches observed state: core apps run, agent jobs incomplete. |
| "The community app, chat, agents, identity and memory layer are built" | Partly | Built: Next.js app (feed, communities, create, inbox, profile, search, sign-in in apps/community/src/app), community API (routes.py), chat HTTP plus WS (routes_chat.py), answer and discovery and organizer and copilot agents (agents.py), identity plus bridge (service.py, bridge.py); thin: decision stub (business.py:21-34), memory toggles UI-only (apps/community/README.md:22). |
| "the maker shop flow and the help-request flow are in build" | Verified | Absent from code, honestly listed as in build (issue 1). |
| "answers from what residents have already posted, with links" | Not found | Only allowlisted URL citations exist (agents.py:412-424). |
| "sends the question to the right group" | Not found | No route-open-question path. |
| "finds the right group or volunteers, opens the chat after the user approves, and follows up until resolved" | Not found | No help-request object, routing, approval card, chat-open, or scheduler. |
| "checks for political, religious or hateful content and for scams" before publishing, "shows the reason" | Partly | Post-publish reports, flags, human resolve, and log exist (moderation.py:329-429); pre-publish hold and reason-writer do not; only duplicate-text spam check exists (moderation.py:172-180), no scam patterns. |
| "summarise long threads" with links to exact messages | Partly | Citations exist, no summary text (business.py:12-18). |
| "campaign and a shop page with fixed prices, using their own photos", "Orders arrive as chat requests the maker confirms" | Not found | No maker, campaign, shop, or order code. |
| "asks each maker to confirm a valid home-business licence first" | Not found | No licence step; no invented licence names found either. |
| "No payments", never "Paid" | Verified | No pay states; only chat delivery receipts (store.py:302, routes_chat.py:133). |
| Introductions by interests, area, life stage, languages, mutual opt-in, never inferred | Not found | No matching endpoints; discovery ranks posts and groups only (agents.py:336-407). |
| "Every send, share and order request waits for the user's approval" | Partly | Answer drafts (agents.py:505-540) and task drafts need approval; plain posts publish by design; order flow absent. |
| "Every number shows its source and date" | Partly | `provenance` plus `as_of` on posts, drafts, discovery; DemoPill.tsx used on pages; no metrics panel. |
| "Only registered actions run" | Verified | `community.answer.publish` (agents.py:53) and `workspace.task.create` (capabilities.py:5-16, adapter None with honest message); unregistered rejected (agents.py:416,515). |
| "Truth in status", nothing "Confirmed" or "Delivered" without an event | Verified | No such order states; removed-post filtering wired into feed lists (routes.py:958,1380,1397,1491). |
| "Users can lower, export or delete their data" | Partly | Lower plus recall verified (context_profile.py:875-1005); account purge verified (context_profile.py:445-461); export UI UNVERIFIED. |
| "Family, faith and health are never inferred" | Verified | Two-layer screen (lab/sensitive.py:15-80), `pre_write` gates (memory_bridge/sensitive.py:169, context_profile.py:260-296), sensitive tokens skipped in ranking (recommender.py:331-337), no matching code to misuse. |
| "Adults only (18+)" | Partly | Self-declared gate at profile creation (routes.py:497-500, profile/page.tsx:13-18); not enforced in identity or messenger (issue 7). |
| "Shared verified identity and a consented, auditable memory bridge" | Partly | Identity service, JWT, sessions, consent.py, audit.py present and tested; live Google plus Supabase paths UNVERIFIED (tests skipped, §4). |
| "A seeded demo with 10 synthetic users and 7 groups, labelled Demo data" | Verified | 10 `sim-` users (demo_10_users.py:32-41), 7 `GROUPS` keys (demo_10_users.py:44-54), DemoPill.tsx, "demo account" labels. |
| In build: retrieval, help-request flow, safety hold, summaries, maker flow, matching, metrics panel | Verified | All absent from code, matching the "in build" list. |
| Safety: fixed rule layer fails closed, model writes reason only, moderator reviews, appeal, logged | Partly | Human resolve plus author restore plus log exist; deterministic pre-layer, hold state, and reason-writer missing. |
| "No statistics about Dubai's population", "No live integration with any government service", "No real people's data" | Verified | None in the pack; no gov integration in code; seeds are synthetic. |
| "No AI-generated images" | Partly | No generation endpoint in the agents service; image ideas write prompts only (image_ideas.py); but Builder UI advertises generation against a dead endpoint (issue 5). |
| "Coarse area only", never an address | Verified | Heartbeat takes `area_coarse` only, extras forbidden (context_profile.py:1016-1024); SQL persists "unknown" (context_profile.py:682-683,718). |
| iPhone and desktop shells for community and messenger | Partly | mobile plus desktop dirs exist in both apps; messenger typecheck clean and community build passes (§4); Windows exe and on-device runs UNVERIFIED. |
## 4. Tests run
- `cd apps/api && /Users/haithammohamedibrahim/VsCode/dubai-io/apps/api/.venv/bin/python -m pytest -q tests/test_community_*.py tests/test_messenger_*.py tests/test_identity_*.py tests/test_memory_bridge_*.py` (worktree has no `.venv`; used the main checkout venv read-only; system python lacks `redis`): **234 passed, 4 skipped, 1 failed** in ~8s. Skips: 4 Supabase-live tests (SUPABASE_LOCAL_URL unset, no local Supabase running). Failure: `test_community_two_tower.py::test_benchmark_2000_posts_under_150ms_and_trained_weights` — `ModuleNotFoundError: No module named 'numpy'` from `scripts/train_community_two_tower.py:24` (environmental, missing package in that venv, not a code failure).
- `cd apps/community && npm install` fails (ERESOLVE, issue 8); with `--legacy-peer-deps`: `npm test` (vitest run) **58 passed, 8 files**; `npm run build` passes (static plus dynamic routes emitted).
- `cd apps/messenger && npm install` ok (71 packages); `npm run typecheck` clean; `npm run test:store` ALL PASSED; `npm run test:photo-window` ALL PASSED; `npm run test:memory` MEMORY-UI OK (10 checks), DOM part skipped (MEMDOM-SKIP: no Edge or Chrome binary); `npm run agents:test` **159 passed** (offline, agents `.venv` created on first run).
## 5. Contest fit (score 1–5 each, one line why)
Category definition: 4 — a community agent with safety plus makers fits "improve communities" well, and the gathering-place story is clear.
Real problem (Identify): 5 — the newcomer story is specific and founder-lived, with three concrete gaps.
Agent behaviour: plans, uses tools, acts (Build): 2 — today it is mostly CRUD plus ranking plus approval-gated drafts; cited answers and follow-ups are not built.
Measurable impact (Validate): 2 — metrics are well defined with honesty counters, but no metrics panel or resolved-request flow exists to count.
Originality: 3 — cited answers plus approval-gated actions plus visible memory is a real combination, while the social patterns are deliberately familiar.
## 6. Rules, IP and legal risks
- D1 naming gate passes: `git grep -n -i -e "m[i]rsal" -- apps/messenger apps/api/app/messenger` prints nothing (exit 1), and no untracked files sit under those paths. Images-by-eye check (D8) UNVERIFIED.
- Nadi and Diwan remnants contradict the D8 drop and weaken the T&C 10.4 story: leave filed "in Nadi" with a default `r.khalfan@nadi.ae` approver (planner.py:493-510), `DIWAN_*` and `NADI_*` config (config.py:87-114), `.env.example:44-52` (with a Sheikh Rashid demo date), Diwan plus Builder in mcp_client.py:1-8, and `getDiwanEvents` in the frontend (src/api.ts:23). Remove before the video.
- "Messenger Builder" naming plus a dead `/stickers/generate` call (agents.ts:115-118, MediaPanel.tsx:142-158) sits next to the D6 contested-Builder exclusion; rename or remove the UI even though the Python side is clean ("No generation" in skills/stickers.py:1, routes/stickers.py:1).
- Docs describe the dropped watermark-removal cleaner as built (issue 6); that feature also conflicts with provenance rules, so the doc rows must go.
- T&C 2.4 copy risk is low: no Meta or official marks found, no hotlinks (`grep -rn "unsplash\|pravatar\|fonts.g" apps/community/src apps/messenger/src apps/messenger/index.html` prints nothing), original "Messenger" branding (manifest.webmanifest, index.html:10-13). Scrub demo copy that names Instagram (ai/data.ts:16-45, history/data.ts:24-25) before recording.
- Maker legal flags: no licence wording exists yet (nothing to violate), but the demo must use sourced, non-invented wording (plan open question 2); no-payments and fixed-prices-only hold in code today. Matching keeps its own legal-review flag (plan open question 1); deferring job 6 also defers that risk.
- T&C 10.4 pre-contest reuse (founder's Mirsal-redesign import) still awaits the organisers' answer (D10, D12); the pack does not mention it. Trademark and domain checks for Majlis are open (D27).
## 7. The January demo
Six-job status and rough build effort from today:
| Job | Exists | Missing | Effort to demo |
| 1 Answer | Draft plus approval plus allowlist citations (agents.py:411-540), discovery with Why this (agents.py:336-407) | Post retrieval, evidence-no path, route-to-group | 3-4 days |
| 2 Help requests | Chat open and send work (routes_chat.py) | Request object, routing, approval card, chat-from-post, scheduler follow-ups | 5-7 days full; 3 days thin (route plus open chat, manual nudge, no scheduler) |
| 3 Safety | Reports, flags, human resolve, log, removed-filtering (moderation.py, routes.py:958-1491) | Pre-publish screen, held state, reason text | 2-3 days |
| 4 Summaries | Message citations (business.py:12-18) | Summary text, message links UI | 2 days; cut from video |
| 5 Makers | Nothing | Profile, licence step, campaign composer, shop page, order-as-chat, order states | 5-7 days full; 4 days thin (one template, licence checkbox with sourced wording, order chat, maker confirm) |
| 6 Matching | Nothing (opt-in context profile patterns reusable) | Opt-in profile, mutual check, coarse area, Because chip | 3-4 days; cut (also defers legal review) |
Recommended cut: build jobs 1-thin, 3, 5-thin, 2-thin (~12 days, tight); cut jobs 4 and 6 to honesty cards. If time slips, cut job 2-thin next and keep makers, since the video's longest segment is the maker story.
The 2-3 minute flow to record:
1. Newcomer asks "Where do I start with a family doctor near Marina?" — Majlis answers from two seeded residents' posts with citation chips that open the posts. A second question with no source shows "no good answer yet" and routes to New in Dubai (Demo).
2. A scam post and a political post are held before publishing, each with its shown reason; a moderator releases one as a false positive and the count updates.
3. A demo baker uploads her own photos; Majlis drafts three campaign posts and a shop page with fixed prices; she confirms her home-business licence; a neighbour's order arrives as chat ("Order requested"); she confirms. Nothing says "Paid".
4. A help request is routed to a group, the approval card lists exact shared fields, and the chat opens on approval.
What must be fixed by 22 Dec: retrieval plus route-to-group (job 1); pre-publish hold plus reason plus queue (job 3); maker thin slice plus sourced licence wording (job 5); request routing plus approval card plus chat-from-post (job 2); remove Nadi, Diwan, and Builder UI; fix issues 6 and 8; label every seeded number `Demo data`.
## 8. The one change that matters most
Build the pre-publish safety hold (job 3): it is the smallest delta on the strongest existing base (reports, flags, resolve, queue, log), it is the T&C 2.5 core of the entry, and without it the headline claim "safe before it publishes" is false on stage.
## 9. What you could not check
- Anything on the founder's PC or tunnel (D13): live runs, videos, staged previews, the claimed Windows exe.
- Live Supabase and Google paths (4 API tests skipped; DOM memory test skipped for no browser).
- Images and frames by eye for the old name or logo (D8), and the `design/references/v3-higgsfield/` frames against the built UI.
- Data export UI, real-device mobile shells, load or timing behaviour, and the demo video or deck (not yet made).
- Legal answers: licence wording, community-matching wording, Majlis trademark and domain, organisers' pre-contest-code reply.
