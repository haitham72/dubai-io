# Majlis (Societal) January 2027 contest plan review

**Entry** — Best Societal AI Agent
**Reviewed** — 10 Dec 2026
Commit reviewed: 1738724

## January verdict

**Not ready** as the six-job plan; **ready with fixes** if cut to three agent flows.

The platform is not the problem: verified identity, the memory bridge, FastAPI WebSocket chat, Postgres/SQLite, the moderation flag lane and a seeded 10-user demo already exist and pass ~234 targeted tests. The product objects are the problem: jobs 2, 5 and 6 have no code, job 3 only flags after publishing, job 1 cites official URLs instead of residents' posts, and job 4 is a keyword stub. Eleven days to 20 Dec cannot carry six jobs plus a scrub. Ship **job 3 (hold)**, **job 1 (answer + route)** and **job 5 (maker)**; keep job 2 only as route-and-open-chat if those three are green.

| Scope | January decision |
|---|---|
| **Must ship** | A pre-publish hold with a shown reason, a reviewer queue and release/upheld decisions (job 3). Answers retrieved from residents' posts with citation chips and a "not enough evidence" route to a group (job 1). One maker shop: template posts from the maker's own photos, a sourced licence confirmation, fixed prices, an order card that opens a chat request the maker confirms (job 5). Every flow: fixtures, a happy-path test and a failure-path test. |
| **Must ship (gates)** | D1 naming grep prints nothing; `git diff --quiet mobile-pwa-baseline-2026-10-23 HEAD -- apps/web`; every seeded number carries `Demo data`; no unearned Confirmed/Paid/Delivered; founder visual sign-off. |
| **Conditional in January** | Job 2 as "route + open chat" only (no scheduler follow-up) if jobs 1, 3 and 5 are green by ~18 Dec. The metrics panel only from real events, never hand-typed numbers. |
| **Explicitly later or out** | Video/voice calls (legacy `call_log` stays frozen, D3). An Erlang/OTP chat backend (Messenger realtime is FastAPI WS on `:8070`, shared contract §2.3). Full push infra (APNs/FCM, background push). E2EE. AI stickers or images (D7). Payments and any Paid/Delivered/Refunded state. WhatsApp linked device or automation (manual export only). P2P DMs inside Community (D3). Job 6 matching. Bidding, quotes or negotiation. Government integrations and ads. |

## Ranked risks and engineering gaps

| # | Severity | Risk | Evidence | Fix |
|---|---|---|---|---|
| 1 | blocker | Publishing has no hold. A post is written straight into `cm_posts`; moderation is flag-only and post-publish. | `apps/api/app/community/routes.py:614-630` (`_create_post`); `apps/api/app/community/moderation.py:1-4` ("FLAGS ONLY") | Add a held state before insert, a deterministic rule layer that fails closed, a model-written reason that cannot release, a reviewer queue, and a log. Test scam held, political upheld, screen unavailable fails closed, moderator release. |
| 2 | blocker | The maker job has no object at all: no maker profile, licence step, shop, order or confirm. | 9 Dec review: "Maker campaign, shop page, licence step, orders — Not found"; no maker/shop code in `apps/api/app/community` or `apps/api/app/messenger` | Build one thin vertical: one campaign template, licence checkbox with sourced wording, shop page with fixed prices, buyer order card listing exact items and price, chat request, maker confirm. No payment status. |
| 3 | major | Job 1 answers from an allowlist of official sites, not from residents' posts, and it has no route-to-group path. | `apps/api/app/community/agents.py:53-56,411-424` (`gov.ae`, `dubai.ae`, ...) | Retrieve over `cm_posts` (existing `/api/community/search` or FTS), attach citation chips with post IDs, return "not enough evidence" when thin, then propose a group and post only after approval. |
| 4 | major | Job 2's follow-up needs a scheduler that the community server does not mount. | `apps/api/app/community/server.py` mounts session, identity, community routes, shared status, memory bridge, media, moderation, agents, memory_routes, context_profile — no outbox/scheduler; `apps/api/app/proactive` is not included | Either copy the outbox pattern (`dedupe_key`, consent, quiet hours) into community, or cut the follow-up from the video and close on a human reply plus the requester's "resolved". |
| 5 | major | Job 4 is not a summary. It returns the conversation scope and citation IDs, with no text. | `apps/api/app/messenger/business.py:12-18` | Cut from the video. If kept, generate a short summary where every line cites a message ID. |
| 6 | major | The demo still contains mocks and third-party names that must not appear on video. | UAE PASS: `apps/messenger/src/esign/Document.tsx:25-28,108`; island: `apps/messenger/src/mobile/DynamicIsland.tsx:8,193-199`; Diwan/Nadi: `apps/messenger/agents/messenger_agents/config.py:87,105-114`, `skills/planner.py:493-510`, `mcp_client.py:1-8`; dead sticker generate: `apps/messenger/src/apiclient/agents.ts:115-118`, `chats/MediaPanel.tsx:142-158` | Scrub before recording (list below). |
| 7 | major | The gates are currently red. | 9 Dec review: community `npm install` ERESOLVE; `numpy` missing in `test_community_two_tower.py`; full API pytest collection errors (`python-multipart` missing) | Fix the environment, then rerun the touched suites and record the results with the commit. |
| 8 | minor | Memory toggles in the Community preview are UI-only. | `apps/community/README.md:22` | Don't show them as working memory; either wire them to the bridge or keep them off camera. |

## Job map (demo jobs 1-5)

| Job | Exists today | Net-new for January | 9 Dec gap |
|---|---|---|---|
| 1 Answer newcomers | Draft/approve routes in `agents.py`, discovery, `/api/community/search` | Retrieval over `cm_posts`, citation chips, no-evidence path, route to group | #3 |
| 2 Route help requests | Messenger WS chat, groups, Group Organizer proposals | Help-request object, routing, approval card, outbox follow-up, resolved state | #2 (`agents.py:22`: "No messenger: no DM endpoints") |
| 3 Keep it safe | `moderation.py` (flag-only, human resolve), Moderation Copilot, `sensitive.py` | Pre-publish hold, reason writer, queue, release, log | #1 |
| 4 Summarise threads | `business.py:12-18` (scope + IDs only), keyword decision stub | Real summary text with message citations | #8 (cut) |
| 5 Local makers | Publish flow, chat, templates | Maker profile, licence step, campaign, shop, order chat, maker confirm | #2 |
| 6 Friends and families | Two-tower recommender, memory bridge | Opt-in matching profile, mutual check, coarse area, "Because…" chip | Defer |

## Minimal library map

Default: add nothing. The slice needs no new framework.

| Area | Reuse or adopt |
|---|---|
| **Retrieval (job 1)** | SQLite FTS5 / Postgres `tsvector` over `cm_posts` (built into the engines already used), the existing search route and recommender encoder. No vector database. |
| **Chat (jobs 2, 5)** | The existing FastAPI WebSocket hub (`apps/api/app/messenger/hub.py`) with `cs_app_sessions` / `cs_ws_tickets`. Reject Matrix/Synapse, ejabberd, Rocket.Chat, Stream or Sendbird. |
| **Scheduler** | Copy the outbox pattern (`dedupe_key`, consent, quiet hours) from `app/proactive`. No Celery beat or APScheduler as a second scheduler. |
| **Safety (job 3)** | `apps/api/app/lab/sensitive.py` and `apps/api/app/community/moderation.py`. No third-party moderation API: rule 9, privacy, and a model never decides a verdict. |
| **Maker (job 5)** | Next.js templates and the existing photos pipeline. No image-generation library (D7). |
| **WhatsApp** | Manual export parsing only (already in `app/lab/parse.py`). Never Baileys or Evolution API. |
| **Payments** | None, so no Stripe or PayPal in January. |
| **Testing** | pytest, Playwright and vitest are already in-tree; no new test framework. |

## Two-week sprint

| Dates | Exit condition |
|---|---|
| **10-11 Dec** | Scrub the demo of UAE PASS, the island, Diwan/Nadi and the dead sticker call. Job 3 hold works end to end with reason, queue and release. |
| **12-15 Dec** | Job 1: a question answered from two resident posts with citation chips; a second question with no sources routes to a group after approval. Failure path: no invented answer. |
| **15-19 Dec** | Job 5: licence pending vs live, shop page, order card, chat request, maker confirm/decline. Failure path: no "Paid", no live shop without the licence tap. |
| **19-20 Dec** | Gates: touched suites green, D1 grep empty, `apps/web` diff empty, `Demo data` pills, founder sign-off. Optional job 2 route-and-chat only if the three are green. |
| **21-23 Dec** | Freeze the recording build and start capture inside the 22-26 Dec window. |

## Tests per flow (fixtures + happy + failure)

- **Job 3:** scam post held with reason (happy); political post held and upheld (happy); screening unavailable fails closed (failure); no silent ban and no publish on model text (failure); moderator release updates the count.
- **Job 1:** two resident posts → cited draft → approve → posted/routed (happy); no sources → "not enough evidence" → route to group (failure path handled honestly); unapproved destination rejected (failure).
- **Job 5:** licence unconfirmed → shop not live (failure); licence confirmed → live (happy); order card lists exact items and fixed price; maker confirm → "Confirmed by maker" (happy); decline/timeout → "Not accepted" (failure); no Paid/Delivered anywhere.

## Video cuts and scrub list

Must not appear on video or in shown UI frames:

- **UAE PASS e-sign mock** — `apps/messenger/src/esign/Document.tsx:25-28,108`; `DynamicIsland.tsx:199`.
- **Dynamic Island / Apple Pay-style island** — `apps/messenger/src/mobile/DynamicIsland.tsx:8,193-199`; `apps/messenger/README.md:10`.
- **Diwan/Nadi** — `config.py:87,105-114`; `.env.example:44-52`; `skills/planner.py:493-510` (`r.khalfan@nadi.ae`); `mcp_client.py:1-8`; `stt.py:62`; test fixtures; `ARCHITECTURE.md:87,97` (includes the Sheikh Rashid anniversary copy).
- **Dead sticker generate / "Messenger Builder"** — `apps/messenger/src/apiclient/agents.ts:115-118`; `chats/MediaPanel.tsx:142-158`.
- **Also:** the watermark-cleaner claims (`ARCHITECTURE.md:57`, `agents/README.md:17`, `README.md:29,74`); the retired Messenger name (D1 grep); Instagram or government marks; any "Paid", "Delivered" or unearned "Confirmed"; unlabelled seeded numbers; voice-mode and call chrome. Hide Stories/Feed chrome that reads as a WhatsApp/Meta clone so the agent, not the clone, is on screen.

If time slips, cut in this order: job 2, the metrics panel, the matching job (already out), then the maker campaign to a single shop page. Preserve one cited answer, one held post with a human release, and one order that stays "requested" until the maker confirms.

This review covered the docs and current source. I did not run the full test suites; the 9 Dec test results cited above are as reported in `docs/plan/societal/plan.md`.
