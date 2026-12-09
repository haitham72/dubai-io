# Majlis (Societal entry) — Plan

**Status:** locked 9 Dec 2026 (D27)
**Track:** Best Societal AI Agent (`docs/Researches/contest.md`)
**Older docs:** live in git tag `archive/docs-2026-12-09`. Read one with `git show archive/docs-2026-12-09:<path>`.

Related files:

- `application.md`: registration answers, portal copy, summary report, deck outline and video script for Majlis.
- `ip-and-baseline.md`: evidence for the Messenger's IP and import baseline.
- Shared memory contract: `../../submissions/shared/SHARED_MEMORY_CROSS_APP_CONTRACT.md`.

---

## 1. What Majlis is

Majlis (مجلس, a gathering place) is a community agent for people who live in Dubai. It replaces the working names "Dubai-io Social" and "/dubai".

The founder's story is the story of every newcomer. He moved to Dubai and did not know where to start. Not knowing the rules nearly got him into trouble. Not finding the right information cost him opportunities.

Majlis is the agent that would have helped. It answers from what residents have already said, sends a request to the people who can help, keeps the place safe, and helps local families and home businesses reach their neighbours.

The test the founder set: "Where is the agent?" Majlis passes it only if the agent does real work in every job below. A feed with a chat box fails.

It is built on `apps/community` and `apps/messenger`, and shares one verified `user_id` and `temporal_note` memory with Dubai-io (D23, D25).

## 2. The six jobs

| # | Job | What the user sees | What the agent does | Rules that apply |
|---|---|---|---|---|
| 1 | **Answer newcomers** | A question gets a short answer with links to the residents' posts used. If there is no good answer, it says so and the question goes to the right group. | Retrieves from residents' posts and threads, drafts a cited reply, shows "not enough evidence" when sources are thin, then routes the open question. | Rule 2 (provenance), rule 6 (approve the exact text and destination), rule 7 |
| 2 | **Route help requests** | "I need a plumber in Marina" becomes a help request. The agent proposes a group or volunteers, opens the chat on approval, and follows up until resolved. | Picks from public group topics and opt-in volunteer lists, creates the request, schedules follow-ups, closes only on a human reply or the requester's own "resolved". | Rule 1 (no "matched" without an event), rule 6, rule 8 (scheduler, `dedupe_key`, quiet hours) |
| 3 | **Keep it safe** | A post that looks political, religious, hateful or like a scam is held before it publishes. The reason is shown. A human can uphold or release it. | Runs a safety pass before publish, writes the reason, queues it for a moderator. Never silently bans. | T&C 2.5, rule 9 sensitive filter (`apps/api/app/lab/sensitive.py`) |
| 4 | **Summarise long threads** | "What did we decide?" gives a short summary with links to the exact messages. | Summarises the thread and cites message by message. | Rule 2 |
| 5 | **Local makers** | A family or home business gets a campaign (posts laid out with their own photos and templates) and a shop page with fixed prices. Orders arrive as chat requests the maker confirms. | Writes the posts, fills the templates, asks the maker to confirm a valid home-business licence before the shop goes live, turns each order into a chat request. | Rule 1 (never "Paid" or "Delivered"), rule 6, NEVER list (no bidding, quotes or negotiation), D7 (no AI images), D27 |
| 6 | **Friends and families matching** | Introductions with a "Because…" chip. The user lists interests, neighbourhood, life stage, languages and, if they wish, a "community you'd like to connect with". Every group stays open to join. | Suggests only people who also chose to be discoverable for the same thing (mutual opt-in). Area is coarse (district, never an address). Family details only when the user states them. | Rule 9. Community is user-supplied, shown as "You told me", editable and removable. **Never inferred** from names, photos, language or messages. Used only for the introduction, never for feed ranking or ads. Nobody is excluded from any group or feature because of it. |

Job 6 note (founder clarification, 9 Dec): the founder asked for matching based on ethnicity and interests, and D27 first proposed dropping ethnicity. The clarified rule: people may connect with their own community of origin only by their own explicit opt-in choice, mutual on both sides, never inferred, coarse area only, and used for nothing else. User-facing text says "community you'd like to connect with", not "ethnicity". D27 in `founder-decisions.md` records this rule.

## 3. What is already built vs what to build by about 20 Dec

Built status comes from the earlier plan, the READMEs and the founder logs (24 Nov). Nothing here has had a founder visual sign-off. Re-check before relying on any line.

### Already built

| Area | What exists | Where |
|---|---|---|
| Community web app | Next.js app: feed, communities, create, inbox, profile, search, sign-in. `Demo data` pill on seeded content. Light mode, no shadows. | `apps/community/src/` |
| Community API | Profiles, follows, reactions, groups, notifications, media, moderation (reports, hide), publish flow. | `apps/api/app/community/` |
| Community agents | Approval-gated Community Answer (allowlisted public sources, cited drafts), Discovery with a "Why this?" chip, Group Organizer (proposals only), Moderation Copilot. Recommender and context profile (foreground only). | `apps/api/app/community/agents.py`, `recommender.py`, `context_profile.py`, `moderation.py` |
| Community shells | iPhone shell (Expo Go) and Electron desktop shell. Unsigned Windows `.exe` built. | `apps/community/mobile/`, `apps/community/desktop/` |
| Messenger | Web app with chat and AI workspace; real two-user chat over WebSocket; Decision Keeper and Action Tracker agents; iPhone and desktop shells. | `apps/messenger/`, `apps/api/app/messenger/` |
| Shared identity and memory | Verified `user_id`, sign-in, app sessions, consent, audit, Forget cascade, rule 9 sensitive filter. | `apps/api/app/identity/`, `apps/api/app/memory_bridge/` |
| Demo seed | 10 synthetic users, 7 demo groups, 14 days of activity, labelled `Demo account` / `Demo data`. | `apps/api/app/community/demo_10_users.py`, `scripts/seed_community_10_users.py` |

### To build by about 20 Dec

| Job | Build | Reuses |
|---|---|---|
| 1 | Retrieval over residents' posts, citation chips, "not enough evidence" path, route the open question to a group. | Community Answer, Discovery |
| 2 | Help-request object created from a post or chat; routing to a group or opt-in volunteers; approval card; chat opens from the post; scheduler follow-up. | Group Organizer, Messenger chat, scheduler/outbox |
| 3 | Safety pass before publish with a visible reason, held state, reviewer queue and log. One visible false positive handled well. | `moderation.py`, `sensitive.py` |
| 4 | Thread summary with message-level citations. | Messenger Decision Keeper |
| 5 | Maker profile, licence confirmation step, campaign posts from the maker's own photos and templates, shop page with fixed prices, order request as a chat the maker confirms. | Community publish flow, Messenger chat |
| 6 | Opt-in matching profile (interests, neighbourhood, life stage, languages, "community you'd like to connect with"), mutual-opt-in check, coarse area only, "Because…" chip. No inference from names, photos, language or messages. | Two-tower recommender, memory bridge |
| All | Metrics panel fed by real events; `Demo data` on every seeded number. | Community API |

Known gaps from the sources: Community memory toggles were UI-only in the preview; Messenger was run on the founder's PC only (D13); the Messenger product name was never finalised and its retired name must not ship (D1); live cloud features were not re-verified after the rebrand.

## 3a. Design notes for the new jobs

### Maker order states (job 5)

Statuses come only from events (rule 1). The agent's text never changes a status.

| State | Event that sets it | What the maker and buyer see |
|---|---|---|
| Draft shop | Maker is editing | "Draft". Not visible to others. |
| Licence pending | Shop ready, licence not yet confirmed | "Confirm your home-business licence to go live." |
| Live | Maker confirmed the licence on screen | Shop page with fixed prices and a `Demo data` pill in the demo |
| Order requested | Buyer sends the order card (approval card lists exact items and price) | Chat request in the maker's inbox |
| Confirmed by maker | Maker taps confirm in the chat | "Confirmed by maker". This is not a payment status. |
| Declined or expired | Maker declines, or the scheduler's timeout fires | "Not accepted" with the reason the maker gave |

There is no "Paid", "Delivered" or "Refunded" state in January. Handover and payment happen outside the app, and the app does not claim them.

### Safety pass (job 3)

1. A deterministic layer (word lists and patterns for scams, hate and political or religious campaigning) runs first and fails closed.
2. A model layer reads the post only to give the reason text. It cannot release a held post.
3. A held post goes to the reviewer queue with the reason, the rule and the author's right to appeal.
4. Every decision is logged. The metrics panel counts held, upheld and released.

### Matching safeguards (job 6)

- Every matching field is user-stated, shown as "You told me", editable and removable.
- Introductions are mutual: both sides must have chosen to be discoverable for the same thing.
- Area is a district only. Never an address or an exact location. Both sides opt in to area matching.
- The agent never infers community, nationality or family from names, photos, language or messages.
- The fields are used only for the introduction. Never for feed ranking, ads or access.

## 3b. Gates before the demo is recorded

- Tests for the touched areas pass (folder guides). Each new flow has fixtures, a happy-path test and a failure-path test.
- The D1 naming grep (section 6) prints nothing.
- `git diff --quiet mobile-pwa-baseline-2026-10-23 HEAD -- apps/web` passes: the original mobile app is not touched.
- No screen shows "Paid", "Delivered" or an unearned "Confirmed". Every seeded number shows `Demo data`.
- Founder visual sign-off on the demo screens (still open).

## 4. January demo script

One end-to-end story. Synthetic users only. Every seeded item wears `Demo data`; any trigger the user did not cause wears `Demo trigger`.

1. **Job 1.** A synthetic newcomer asks, "How do I find a good family doctor near Dubai Marina?" Majlis answers from two residents' posts with citation chips. A second question has no good source. Majlis says so and routes it to the right group.
2. **Job 2.** The newcomer asks for help moving house. Majlis proposes a group and two opt-in volunteers, shows the approval card with the exact fields shared, and opens a chat on approval. The next day a follow-up reminder lands in the chat. The request closes only when a human replies and the requester marks it resolved.
3. **Job 5.** A synthetic home baker uploads her own photos. Majlis writes three campaign posts and a shop page with fixed prices. It asks her to confirm she holds a valid home-business licence before the shop goes live. A neighbour sends an order as a chat request. The status reads "Order requested" until the baker confirms. Nothing says "Paid".
4. **Job 3.** A scam post and a political post are held before publishing, each with its reason. A moderator releases one false positive. The count updates.

Close on the metrics panel and the architecture card (approval, provenance, visible memory).

## 5. Measurable impact

All numbers carry `provenance` and `as_of`. Seed numbers are `demo_fixture` and show the `Demo data` pill (rules 1, 2). Real numbers need the consenting adult tester round (D10).

| Metric | Meaning |
|---|---|
| Questions answered with sources | Count and share of newcomer questions answered with citations |
| Help requests resolved | Requests that ended with a human reply and the requester's "resolved" |
| Time to first answer | Request to first helpful reply |
| Harmful posts and scams blocked | Held by the filter, and how many a moderator upheld |
| Makers launched | Shops that went live after the licence confirmation |
| Order requests confirmed by makers | Orders the maker confirmed in chat (not payments) |
| Newcomers connected to a group | Newcomers who joined a group after a suggestion |
| Families introduced to a community they chose | Mutual opt-in introductions that led to a chat |
| Honesty counters | "No answer" cases, approval rejections, released false positives |

## 6. Rules

| Rule | What it means for Majlis |
|---|---|
| T&C 2.4 | No copying or imitating third-party products. Independent look, names and copy. No third-party marks. |
| T&C 2.5 | No political, religious or immoral content, and UAE law applies. Demo content stays neutral. The safety pass is a core job. |
| T&C 10.4 | Sole ownership. No office-owned code, brand or assets (D1) and nothing from the contested sticker Builder (D6). |
| Rule 1, 2 | No "Confirmed", "Paid" or "Delivered" without an authoritative event. Every number has provenance. Fixtures show `Demo data`. |
| Rule 5 | Must never look official: independent identity, no government marks, no claim of a government integration. Say "built by a resident for residents". |
| Rule 6, 7 | Every post, send, share or order request needs an approval card listing the exact fields. The agent fills data only. |
| Rule 8 | Follow-ups come from the scheduler, deduplicated, consented, with quiet hours. |
| Rule 9 | Memory is user-given or visibly inferred. Family, faith and health are never inferred. Community is user-stated, mutual opt-in, never inferred, never used for ranking. |
| D1 naming gate | The retired Messenger name must not appear in UI, code, packages, routes, deck or video. Gate: `git grep -n -i -e "m[i]rsal" -- apps/messenger apps/api/app/messenger` prints nothing. Also check images by eye (D8). |
| D7 | No AI image or sticker generation in January. Campaigns use the maker's own photos and templates. |
| D11 | Adults only (18+) for demo and launch. Keep the fail-closed `is_minor_protected` flag. |
| Payments | None in January. No "Paid" state. Fixed prices only: no bidding, quotes or negotiation (NEVER list). |
| Licence check | The agent asks each maker to confirm a valid home-business licence before the shop goes live. It never invents licence names or requirements. |
| D14 | Native social-app look, light mode, no shadows. |

## 7. May roadmap

- AI campaign images, only if the founder lifts D7 and the NEVER line for May.
- Payments through a real registered adapter with provider evidence (rules 4 and 6).
- More maker tools: templates, simple order tracking, repeat-customer lists.
- A live resident pilot, then a fully working agent on stage (the Grand Final is not an MVP round).

## 8. Timeline

| When | What |
|---|---|
| By about 20 Dec | Demo path built; gates verified. |
| 22 to 26 Dec | Record the video (prototype, pitch deck and demo video; English only). |
| About 30 Dec | Submit. Submissions are due in January 2027 (day not stated). |
| Jan to Mar 2027 | 24 semi-finalists, then 12 finalists. March: semi-final pitch day. |
| First week of May 2027 | Grand Final, live. |

Dates for build, recording and submission come from the planning brief, not from the contest page.

## 9. Open questions

1. **Community matching:** the rule is set (D27: mutual opt-in, user-stated, never inferred, coarse area); get a legal review of the user-facing wording before a real launch.
2. **Licence wording:** which exact home-business licence does the maker confirm? Needs a sourced, non-invented answer before the demo copy is final.
3. **Name check:** trademark and domain check for Majlis before the final submission (D27).
4. **Chat hand-off:** one chat screen inside the merged app, in place of the hand-off frame in the Community design (D3 is superseded).
5. **Sources:** keep the allowlisted official-page answers beside residents' posts, or drop them?
6. **Ages:** is 18+ final for May?
7. **Earlier code:** has the organisers' answer on reusing pre-contest code been asked (D10, D12)? T&C 2.4 and 10.4 apply (`ip-and-baseline.md`).
8. **Testers and hosting:** who recruits 5+ consenting adult testers, and is the tunnel from the founder's PC still the plan (D10, D13)?

## Review findings (9 Dec 2026)

**Merged verdict: Not ready.** Jobs 2, 5 and 6 have no code, job 3 flags after publishing, and job 1 cites official URLs instead of residents' posts. The pack is honest ("in build"), but 11 days to 20 Dec cannot carry six jobs plus a scrub. Cut to: answer thin slice, pre-publish hold, maker thin slice.
**Reviewers:** Muse (commit cf64f40) and Codex second opinion (commit 4fefc97; confirmed the first pass, added two findings, corrected one).

### Ranked fix list for January

| # | Severity | Fix | Evidence | Agreed |
|---|---|---|---|---|
| 1 | blocker | Add a pre-publish hold state with shown reason and reviewer queue (the one change that matters most) | `apps/api/app/community/routes.py:614-630` (`_create_post`, no screen); `moderation.py:1-4` "FLAGS ONLY" | Both |
| 2 | blocker | Build thin slices for jobs 2 and 5 (route plus open chat; one maker template, licence checkbox with sourced wording, order as chat); defer job 6 matching | `agents.py:22` "No messenger: no DM endpoints"; no help-request, maker or matching code | Both |
| 3 | major | Retrieve residents' posts with citation chips and a "not enough evidence" route-to-group path | `agents.py:53-56,411-424` (allowlist `gov.ae`, `dubai.ae`, ...) | Both |
| 4 | major | Remove the UAE PASS e-sign mock and the Apple Pay-style island from the demo and UI | `apps/messenger/src/esign/Document.tsx:25-28,108`; `DynamicIsland.tsx:8,193-199`; README:10 | Codex only (missed by Muse) |
| 5 | major | Remove Diwan, Nadi, Builder and Sheikh Rashid remnants (config, env, docs, planner, MCP client) | `config.py:87-116`; `.env.example:44-52`; `planner.py:493-510` (`r.khalfan@nadi.ae`); `mcp_client.py:1-8`; `ARCHITECTURE.md:87,97` | Both; Codex corrected (below) |
| 6 | major | Require adult band for messenger demo sessions; add an age check in the messenger backend | `routes.py:497-500`; `identity/router.py:32` (allows `under_13`, `teen_13_17`) | Both |
| 7 | major | Rewrite doc rows that present the dropped watermark cleaner as built (D8) | `ARCHITECTURE.md:57`; `agents/README.md:17`; `README.md:29,74`; no `ai_cleaner.py` tracked | Both |
| 8 | major | Cut job 4 (summaries) from the video: summarise returns scope plus citations, no text | `apps/api/app/messenger/business.py:12-18` | Both |
| 9 | minor | Point the dead `/stickers/generate` call and "Messenger Builder" UI at on-disk packs or remove | `agents.ts:115-118`; `MediaPanel.tsx:142-158` | Both |
| 10 | minor | Fix community `npm install` ERESOLVE (vitest vs `@types/node`); label all seeded numbers `Demo data`; no Instagram or government marks in frame | Muse §2 issue 8; `src/ai/data.ts:16-45` | Muse (marks: both) |

Codex correction on item 5: Muse cited `diwan.py:1-8`, but that file is not in `git ls-files`; the other evidence stands.

### Claims to change or remove in the application copy

| Claim | What is true |
|---|---|
| "answers from what residents have already posted, with links" | Not found; only allowlisted official URLs. |
| "sends the question to the right group" | Not found. |
| "finds the right group or volunteers ... follows up until resolved" | Not found; no help-request object, routing, approval card or scheduler. |
| "checks for political, religious or hateful content and for scams" before publishing | Partly: post-publish reports, flags and human resolve exist; no hold, no scam patterns, no reason-writer. |
| "summarise long threads" | Partly: citations only. |
| Maker campaign, shop page, licence step, orders | Not found. |
| Introductions by interests, area, life stage (matching) | Not found. |
| "Adults only (18+)" | Partly: self-declared at community profile creation only. |
| "No live integration with any government service" / "No AI-generated images" | Partly: no live call or generator, but Diwan and UAE PASS names and mock UI remain, and the Builder UI calls a dead generate endpoint. |
| "The community app, chat, agents, identity and memory layer are built" | Partly: decision keeper is a keyword stub; memory toggles are UI-only (`apps/community/README.md:22`). |

### Test results as reported

- `cd apps/api && pytest -q tests/test_community_*.py tests/test_messenger_*.py tests/test_identity_*.py tests/test_memory_bridge_*.py`: 1 failed, 234 passed, 4 skipped (both). Failure: `test_community_two_tower.py::test_benchmark_2000_posts_under_150ms_and_trained_weights`, `ModuleNotFoundError: numpy` (environmental). Skips: 4 Supabase-live tests (env unset).
- Full API pytest (Codex): collection errors, `python-multipart` missing.
- Community: `npm install` fails (ERESOLVE); with `--legacy-peer-deps`, `npm test` 58 passed (8 files) and `npm run build` passes (Muse; Codex confirmed).
- Messenger (Muse only): typecheck clean; `test:store` and `test:photo-window` all passed; `test:memory` OK (10 checks, DOM part skipped, no browser); `agents:test` 159 passed. Codex did not re-run these.
- The retired-name grep on `apps/messenger` and `apps/api/app/messenger` printed nothing (both).

### Disagreements between reviewers

- Only the `diwan.py` file reference (untracked). Codex added the UAE PASS mock and the "Sheikh Rashid bin Saeed Al Maktoum death anniversary" copy at `ARCHITECTURE.md:97`. Codex also notes docs still discuss the retired name (`docs/submissions/shared/founder-decisions.md`, `ip-and-baseline.md`): keep them out of the video and public pack. The pre-contest import still awaits the organisers' answer (D10, D12).

Full reports: git history, commit b569dae (docs/reviews/).
