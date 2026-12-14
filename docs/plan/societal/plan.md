# Majlis (Societal entry) — Plan

**Status:** locked 9 Dec 2026 (D27); January cut and review findings merged 11 Dec (two review batches, last section)
**Track:** Best Societal AI Agent (`docs/Researches/contest.md`)
**Older docs:** live in git tag `archive/docs-2026-12-09`. Read one with `git show archive/docs-2026-12-09:<path>`.

Related files:

- `application.md`: registration answers, portal copy, summary report, deck outline and video script for Majlis.
- `ip-and-baseline.md`: evidence for the Messenger's IP and import baseline.
- Shared memory contract: `../../submissions/shared/SHARED_MEMORY_CROSS_APP_CONTRACT.md`.

---

## Round 3 (14 Dec): January scope, demo and new features

Founder, 14 Dec: "just plan all, after build I will review." The round-3 expansion is merged here as a proposal. `PLAN.md` and the ledger still say what is IN. Where a line below conflicts with an older section, this section wins and the older line is marked `(superseded 14 Dec, see Round 3)`.

**Reviewer verdict:** Build with changes. The biggest weakness is cold start: jobs 1, 2 and 6 need posts, volunteers and groups that do not exist yet.

### January must-have (reviewer's top 3)

| # | Feature | Job | What it is | Rules and code |
|---|---|---|---|---|
| 3 | Moderator review queue | 3 | Held posts with reason, rule name and author appeal text; three buttons: uphold, release, ask author. Every decision logs who and when. Releasing a false positive live is the demo moment. | The model writes reason text only, never the verdict. Nothing is silently banned. Demo holds are labelled. Builds on `moderation.py`, `apps/community/src/components/SafetyPanel.tsx`. |
| 1 | Newcomer starter path | 1 | Four steps: district, languages, need this week, one question posted. The agent turns step 4 into a posted question and suggests two groups. Fixes cold start. | District only, user-stated. Group join needs the user's tap. Seeded groups wear `Demo data`. Builds on `apps/community/src/app/signin`, `communities`, profile in `routes.py`, `demo_10_users.py`. |
| 10 | Impact strip | all | One strip on the community home: answered with sources, routed, held and released, maker orders confirmed. Each number opens the events behind it. Seeded numbers wear `Demo data`. Honesty counters (no answer, released) sit beside the wins. | Every number has provenance and `as_of`; nothing hand-typed (rules 1, 2). Builds on the community event tables, `DemoPill.tsx`, section 5. |

### January stretch (cut from the bottom)

Order: 5, 6, 4, 2. This sits after the must-haves and the existing cut in section 3.

1. **#5 Helper record (job 1).** Profile counts from events (answers cited, questions resolved, thanks received) and a thanks button that writes one event. No scores, no levels, no leaderboard. Seeded counts wear `Demo data`. Builds on the citation path in `agents.py`, reactions in `routes.py`, `apps/community/src/app/profile`.
2. **#6 Thread catch-up (job 4).** On threads over 20 messages, "Catch me up" returns 3 to 5 lines, each linked to its message. Decision detection stays cut. Builds on the `business.py` summarise stub and `store.py` message IDs.
3. **#4 Maker order inbox, thin (job 5).** This is job 5's core and matches the maker order states in 3a: one template, an order card, confirm or decline with a reason. No payment states. The licence badge only means "maker tapped confirm". The "regulars" list is May. Builds on `routes_chat.py`, `hub.py`, the community publish flow.
4. **#2 Volunteer on-call board, thin (job 2).** Match, request card, needed-by date and expiry. Handover is March. The requester approves exactly who is contacted; no "matched" without the volunteer's reply. Builds on Group Organizer, `routes_chat.py`, the outbox pattern.

### Demo (2:00) change

Keep the four-story arc in section 4. Close on the impact strip with `Demo data` pills, and show the moderator releasing a held innocent post live so the count moves.

- Pitch hook: "I moved to Dubai and nearly got into trouble because nobody told me the rules. Majlis is the neighbour who tells you."
- Proof number: the share of newcomer questions answered with cited resident posts, measured only from the tester round. Never a projected percent. Until the tester round runs, show the `Demo data` count and label it so.

### March

- **#2 Volunteer handover (job 2).** Hand a request to another volunteer. Reminders come from the scheduler with quiet hours (rule 8).
- **#7 Group meetup proposer (job 2).** Agent drafts title, three time options and a public venue; members vote; the organiser picks. The venue is one the organiser confirms, never an address the agent invents. Posts only after approval. Builds on Group Organizer, polls in `routes.py`.
- **#8 Scam-pattern nudge (job 3).** On reply or contact for a post matching a scam pattern (advance payment, off-app transfer, too-good price), an advisory card appears; the user can proceed. Never a verdict or block; generic patterns, no accusation of a named person. Builds on the deterministic layer in 3a and `moderation.py`.
- **#9 Newcomer buddy match (job 6, thin slice).** Mutual opt-in, languages and district only; both tap accept before any chat; either side can end it silently. Community of origin only by explicit mutual opt-in, never inferred. Builds on `recommender.py` (proposer only), `memory_bridge/consent.py`, `identity/models.py`.
- **#12 Recommender honesty upgrades.** "I noticed" cards with Confirm / Edit / Lower; "Show less like this" lowers a topic and never deletes (D19); Why-this chips on every card; meetup proposals become a candidate channel. Unconfirmed affinities re-rank only, with a visible chip. Sensitive topics stay suppressed (`is_sensitive_topic`). Builds on `context_profile.py`, `recommender.py:469-473, 963-1026, 768-774`, `UsageProfilePanel.tsx`.

### May

**#11 Swipe-style Connect / Pass discovery deck (job 6, people matching).** An opted-in adult sees one card at a time: handle, district, shared-interest chips, languages and a "Because..." line. Tap Connect or Pass. A mutual Connect shows an approval card naming both sides; chat opens only after both taps. Report and block sit on the card. Guardrails:

- Friends, family and community only. Never dating positioning (T&C 2.5).
- District only. Never distance or addresses.
- Foreground opt-in per facet. No background location (rule 8 and the PWA note).
- Community of origin is a mutual filter, never a ranking signal (proposed; founder question 7).
- Photos are display-only; nothing is inferred from them.
- Chat only after both taps.
- Daily connect cap and Pass cooldown values are set by the founder.

Code (proposed): a new `encode_person_vector` mirroring `encode_item_vector` (`recommender.py:360-384`); the viewer side reuses `encode_user_context_vector` (`:387-492`); Stage-2 fences (`:653-724`) gain discoverability, already-connected and cooldown checks; Stage-4 diversity (`:776-846`) gains a 1-in-5 "someone different" card; report and block reuse `cm_reports`, `cm_user_blocks`. Code finding: profiles today carry only area and interests (`apps/api/app/community/routes.py`), so people matching needs new profile fields (languages, life stage, discoverability flags).

**Matching roadmap on the deck:**

- Family-to-family: life stage, languages, district and mutual community opt-in. The chip "You both chose X" shows only on mutual matches. No children's details are ever requested.
- Group: extend `_interest_matched_groups` (`agents.py:309-333`) with district overlap and activity counts.
- Volunteer-skill: rank helpers by skill overlap and district.
- Maker-neighbour: buyers who opt into "local makers near me" (district and category); the order flow is unchanged.
- Rank is tower similarity plus a district boost (same above adjacent, via `DUBAI_AREAS` centroids, district-level only).
- Proposed tables: `cm_discovery_prefs`, `cm_connect_actions`, `cm_matches`.
- Matching metrics join the impact strip: opt-ins, connects, mutual rate, chats opened, 7-day retained conversations.

**Bigger bets** (all reuse the January objects: questions, requests, shops):

- Neighbourhood circles: one shared space per district with its own volunteer board and maker shelf.
- Maker seasons: monthly campaign themes with templates and a repeat-buyer reminder through the scheduler.
- Resident knowledge base: best cited answers graduate into a per-group guide the group owns and edits.

### Parked

- Auto-translation of posts: needs a second safety pass on translated text; park to May.
- In-app payments for makers: needs a registered adapter with provider evidence (rule 1); out for January per D27.
- Public leaderboard of helpers: conflicts with no ranking and risks gaming; the helper record without ranks replaces it.
- Background "nearby neighbours" alerts: banned (no background location); the foreground district match replaces it.

### Open founder questions (round 3)

1. Licence wording: which exact home-business licence does the maker confirm, and what is the sourced sentence for the demo?
2. Should the volunteer board and buddy match share one opt-in list or two?
3. May the "no answer" routed question name a specific group on camera, or only after that group's moderator approves?
4. Which district list is canonical for coarse area (reuse `DUBAI_AREAS` in `context_profile.py`)?
5. Can the tester round (5+ consenting adults) start before 20 Dec so the impact strip shows at least one real event?
6. Matching framing: confirm friends, family and community only, never dating or romance positioning?
7. May community of origin rank the deck, or stay a mutual filter only (proposed)?
8. Daily connect cap and Pass cooldown values, and same-district only or nearby districts too?
9. Do languages and life stage live on `cm_profiles` or a separate matching-profile table?

Merged from the round-3 expansion (`docs/reviews/majlis-ideas-muse.md`, written by Muse Max; removed after merge; in git history).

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

Listed in build order. Status is from the 10 Dec reviews (commit 1738724).

| Job | January | Status (10 Dec) | Build | Reuses |
|---|---|---|---|---|
| 3 | Must ship, first | Partly. Reports, flags and human resolve exist, but a post is written straight to `cm_posts`. `apps/api/app/community/routes.py:614-630`; `moderation.py:1-4` ("FLAGS ONLY"). | Safety pass before publish with a visible reason, held state, reviewer queue and log. One visible false positive handled well. | `moderation.py`, `sensitive.py` |
| 1 | Must ship | Not found. Drafts cite an official-site allowlist, not residents' posts. `agents.py:53-56,411-424`. | Retrieval over residents' posts, citation chips with post IDs, "not enough evidence" path, route the open question to a group after approval. | Community Answer, Discovery, `/api/community/search` |
| 5 | Must ship, third; thin slice | Not found. No maker, licence, shop or order code in `apps/api/app/community` or `apps/api/app/messenger`. | One maker template, licence tap with sourced wording, shop page with fixed prices, order card listing exact items and price, chat request, maker confirm or decline. No payment status. | Community publish flow, Messenger chat |
| 2 | Conditional: route and open chat only | Not found. `agents.py:22` ("No messenger: no DM endpoints"); no help-request object; the community server mounts no scheduler or outbox (`apps/api/app/community/server.py`; `app/proactive` is not included). | Help-request object, routing to a group or opt-in volunteers, approval card, chat opens from the post, closes on a human reply plus the requester's "resolved". Scheduler follow-up only if the outbox pattern is copied in. | Group Organizer, Messenger chat, `app/proactive` pattern |
| 4 | Cut from the video | Stub. Returns scope and citation IDs, no text. `apps/api/app/messenger/business.py:12-18`; decision keeper is a keyword stub. | If kept: a short summary where every line cites a message ID. | Messenger Decision Keeper |
| 6 | Deferred to May | Not found. | Opt-in matching profile (interests, neighbourhood, life stage, languages, "community you'd like to connect with"), mutual-opt-in check, coarse area only, "Because…" chip. No inference from names, photos, language or messages. | Two-tower recommender, memory bridge |
| All | Conditional | Not built. | Metrics panel fed by real events, never hand-typed; `Demo data` on every seeded number. | Community API |

**January cut (all reviewers, 10 Dec).** Build 3, then 1, then 5. (Round 3, 14 Dec, adds the starter path, review queue and impact strip as must-haves and a stretch list; the metrics panel line "Conditional" in the table above is superseded 14 Dec, see Round 3: the impact strip is must-have.) Job 2 (route and open chat) only if all three are green at 19 Dec. Not in January: job 6, job 4 on video, voice and video calls (legacy `call_log` stays frozen, D3), an Erlang/OTP chat backend (Messenger realtime stays FastAPI WebSocket, shared contract §2.3), push infrastructure, E2EE, AI stickers or images (D7), payments, P2P DMs in Community (D3), WhatsApp automation (manual export only), bidding, government integrations, ads.

If time slips, cut in this order: job 2, the metrics panel, then the maker campaign down to one shop page. (superseded 14 Dec, see Round 3: the impact strip is must-have; cut the stretch list from the bottom, #2, #4, #6, #5, before it.) Always keep one cited answer, one held post with a human release, and one order that stays "Order requested" until the maker confirms.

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
5. Direct posts and the agent's approved post (`agents.py:501-539`) go through one server-side hold decision. A held item stays out of the feed, search and source retrieval until a human releases it. If the screen is unavailable, it fails closed.
6. Show it as a rule check with an appeal, never as a judiciary.

### Answer path (job 1)

- Retrieve permission-checked residents' posts by ID. Cite those IDs.
- Post the draft only after approval of one named destination. Reuse the existing approved-draft action.
- Private memory is not needed to answer a public question, so this path can be built while the memory proof runs.

### Libraries (add nothing)

- Retrieval: SQLite FTS5 or Postgres `tsvector` over `cm_posts`. No vector database.
- Chat: the existing FastAPI WebSocket hub, `apps/api/app/messenger/hub.py`. No Matrix, ejabberd, Rocket.Chat, Stream or Sendbird.
- Scheduler: copy the outbox pattern from `app/proactive` (`dedupe_key`, consent, quiet hours). No second scheduler.
- Safety: `sensitive.py` and `moderation.py`. No third-party moderation API; a model never decides a verdict.
- Maker: Next.js templates and the existing photo pipeline. No image generation, no payments.
- Tests: pytest, Playwright and vitest, already in the tree.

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
- The touched suites are re-run on the recording commit. Quote only counts reproduced there (reviewers' counts differ, see the last section).
- The scrub list (last section) is clear on the recorded commit, including frames, captions, voices, sample links and the deck.
- Adult access is enforced in the backend on every demo surface, Messenger chat included, not only in memory (`apps/api/app/messenger/routes_chat.py:30-68`).
- Demo isolation: a separate synthetic owner and database; never the founder's real vault; the video must not imply one continuous user across Dubai-io, Majlis and Masar. The bridge may default to a fake client (`apps/api/app/memory_bridge/config.py:24-49`). If cross-app consent is shown, run the HTTP bridge on Postgres with a consent and a revocation check. If not, keep Majlis off personal memory.
- Internal checkpoint 18 Dec: footage of jobs 3 and 1 and a small tester run.
- The organisers' written answer on earlier code is in hand, or the 10.4 declaration is held (open question 7).

## 4. January demo script

One end-to-end story. Synthetic users only. Every seeded item wears `Demo data`; any trigger the user did not cause wears `Demo trigger`.

1. **Job 1.** A synthetic newcomer asks, "How do I find a good family doctor near Dubai Marina?" Majlis answers from two residents' posts with citation chips. A second question has no good source. Majlis says so and routes it to the right group.
2. **Job 2 (conditional, route and chat only).** The newcomer asks for help moving house. Majlis proposes a group and two opt-in volunteers, shows the approval card with the exact fields shared, and opens a chat on approval. The request closes only when a human replies and the requester marks it resolved. The next-day follow-up reminder is shown only if the outbox is built (`Demo trigger`); skip the chat hand-off if it is incomplete.
3. **Job 5.** A synthetic home baker uploads her own photos. Majlis writes three campaign posts and a shop page with fixed prices. It asks her to confirm she holds a valid home-business licence before the shop goes live. A neighbour sends an order as a chat request. The status reads "Order requested" until the baker confirms. Nothing says "Paid".
4. **Job 3.** A synthetic scam-pattern post and an innocuous post that trips a rule are held before publishing, each with its reason. A moderator releases the false positive. The count updates. No political or religious content on camera (T&C 2.5); political cases are tested, not shown (recommendation).

Close on the metrics panel (only if it runs on real events) and the architecture card (superseded 14 Dec, see Round 3: close on the impact strip after a live moderator release of a held innocent post; keep the architecture card if time allows) (approval, provenance, visible memory). Hide Stories and Feed chrome that reads as a WhatsApp or Meta clone, and voice and call chrome, so the agent is on screen.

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

Validation to record on synthetic cases (Codex): citation correct or honest abstention, time to route, held false positives and moderator releases. These are targets, not outcomes, until measured.

## 6. Rules

| Rule | What it means for Majlis |
|---|---|
| T&C 2.4 | No copying or imitating third-party products. Independent look, names and copy. No third-party marks. |
| T&C 2.5 | No political, religious or immoral content, and UAE law applies. Demo content stays neutral; a hold can be shown with an innocuous policy test. The safety pass is a core job, never shown as a judiciary. |
| T&C 10.4 | Sole ownership. No office-owned code, brand or assets (D1) and nothing from the contested sticker Builder (D6). Keep a ledger of code, media, model weights, voices and dependencies (source revision, owner or permission, notices). Get the organisers' written answer on the pre-contest Messenger snapshot and on one shared platform behind three entries before attesting. |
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
| Isolation | Majlis recordings use synthetic posts and a synthetic owner, even with cross-app consent off. Masar never reads `cs_*` or `temporal_note`; there is no Masar app id (`apps/api/app/identity/models.py:7-15`). |

## 7. May roadmap

March and May additions from round 3 (matching deck, buddy match, handover, meetup proposer, bigger bets) are listed in Round 3 above.

- AI campaign images, only if the founder lifts D7 and the NEVER line for May.
- Payments through a real registered adapter with provider evidence (rules 4 and 6).
- More maker tools: templates, simple order tracking, repeat-customer lists.
- A live resident pilot, then a fully working agent on stage (the Grand Final is not an MVP round).

## 8. Timeline

| When | What |
|---|---|
| 10 to 11 Dec | Scrub (last section). Job 3 hold works end to end: reason, queue, release. |
| 12 to 15 Dec | Job 1: one question answered from two resident posts; a second with no source routes to a group after approval. Failure path: no invented answer. |
| 15 to 19 Dec | Job 5: licence pending vs live, shop page, order card, chat request, maker confirm or decline. Failure path: no "Paid", no live shop without the licence tap. |
| 18 Dec | Internal checkpoint: footage of jobs 3 and 1, small tester run. |
| 19 to 20 Dec | Job 2 route-and-chat only if 3, 1 and 5 are green (decide on 19 Dec after job 5, recommendation). Gates (3b) on the exact recorded commit. About 20 Dec is the cut line. |
| 21 to 23 Dec | Freeze the recording build. |
| 22 to 26 Dec | Record the video (prototype, pitch deck and demo video; English only). Keep a clean fallback take. |
| About 30 Dec | Internal submit target. Submissions are due in January 2027 (day not stated). Verify the portal's cutoff, formats and multi-entry mechanics; keep one receipt per entry. |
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
7. **Earlier code:** has the organisers' answer on reusing pre-contest code been asked (D10, D12)? T&C 2.4 and 10.4 apply (`ip-and-baseline.md`). Ask in writing, and include the pre-contest Messenger snapshot and the shared platform behind three entries.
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

## Second review batch (10 Dec 2026, commit 1738724)

**Reviewers:** a Majlis plan review, a portfolio review (both "subq"), and a portfolio review by Codex. All three keep **Not ready** for the six-job plan and **ready with fixes** if cut to jobs 3, 1, 5. Codex fit scores: category 5, identify 4, build 2, validate 2, originality 3. Subq overall: 3 of 5 ("only 2 of 6 jobs have working agent code"). The cut and schedule are merged into sections 3, 3b, 4 and 8. New fixes beyond the 9 Dec list:

| # | Severity | Fix | Evidence | Source |
|---|---|---|---|---|
| 11 | blocker | One server-side hold for direct and agent publishing; held items hidden from feed, search and source retrieval until release | `agents.py:501-539`; `moderation.py:1-14`; `routes.py:614-630` | Codex |
| 12 | major | Community mounts no scheduler: copy the outbox pattern or cut the follow-up | `apps/api/app/community/server.py` (no `app/proactive`) | Majlis review |
| 13 | major | Adult gate in the backend on chat and post surfaces, not only memory (extends item 6) | `routes_chat.py:30-68`; `apps/api/app/identity/models.py:60-74` | Codex |
| 14 | major | Keep demo rows out of recommendations outside demo mode; resident retrieval permission-checked | `apps/api/app/memory_bridge/bridge.py:1625-1641` | Codex |
| 15 | major | Bridge may default to a fake client; Majlis demo must not write to the founder's vault | `memory_bridge/config.py:24-49` | Codex, subq |
| 16 | minor | Community memory toggles are UI-only: keep them off camera or wire them to the bridge | `apps/community/README.md:22` | Majlis review |

**Also scrub before recording (adds to items 4, 5, 7, 9):** `config.py:87,105-116`; `.env.example:44-52`; `stt.py:62`; test fixtures; `DynamicIsland.tsx:199`; `ARCHITECTURE.md:87,97` (Sheikh Rashid anniversary copy). All paths under `apps/messenger/` except `ARCHITECTURE.md`. Also off camera: Stories and Feed chrome that reads as a WhatsApp or Meta clone, voice and call chrome, Instagram or government marks, unlabelled seeded numbers.

### To-do in other files (not edited here)

`docs/plan/societal/application.md`:

- Lines 20-25, 95-97: six jobs read as completed. State what is built in January and what is May.
- Lines 73-78, 99-108: maker campaign, shop, licence, orders. Keep only if the thin slice runs; otherwise move to May.
- Lines 74-75, 110-111: "before a post goes live", reason, human decides. Keep only once the hold works.
- Lines 89-97: "10 synthetic users and 7 groups" are fixture design, label them so.
- Lines 113-122: metrics are targets, not outcomes.
- Reword "Adults only (18+)", "no live government integration", "no AI-generated images" until the scrub and backend gate land. Drop the thread-summary claim. Never describe the safety pass as a judiciary.

`docs/plan/societal/ip-and-baseline.md`:

- The table rows for the Diwan client and Nadi say "keep"; the 23 Nov founder section says drop. Make the table match the section, then record that the code is still in the tree (paths above).
- Add rows for the UAE PASS e-sign mock, the island component, the dead sticker generate call and the "Messenger Builder" UI, and the watermark-cleaner doc rows (`ARCHITECTURE.md:57`, `agents/README.md:17`, `README.md:29,74`).
- Add the written organiser question (earlier demos and imports, one shared platform) and the ownership ledger from section 6.
- Keep this file and `founder-decisions.md` out of the public pack and video (they discuss the retired name).

### Where reviewers disagree

| Point | Views | Call |
|---|---|---|
| Job 5 in January | Majlis review: must ship. Codex: May roadmap unless the whole flow (licence, fixed price, buyer approval, maker confirm) works. | Build it third. Film it only if every step passes by 19 Dec; else one shop page, then drop (recommendation). |
| Job 2 | Majlis review: route and chat only, if 1, 3, 5 are green. Codex: skip the chat hand-off if incomplete. Subq: "answer + route" only. | Routing to a group stays inside job 1. Job 2 is conditional as in section 3 (recommendation). |
| Hold on video | Subq: scam post held. Codex: one innocuous synthetic hold. Majlis review: tests include a political post upheld. | Scam pattern and an innocuous false positive on video; political only in tests (recommendation). |
| Test counts | 9 Dec: 234 passed, 1 failed (`numpy`). Subq 10 Dec: 235 passed, 4 skipped, `numpy` did not reproduce. Codex 10 Dec: 316 passed, 4 skipped on a wider file set (adds `tests/test_actions.py`, `test_tasks.py`, E2/E4 files). | Different file sets, same 4 live-Supabase skips. Re-run on the recording commit and quote only that (recommendation). |
| Gates "red" | Majlis review calls them red (ERESOLVE, `numpy`, `python-multipart`), citing 9 Dec. Both 10 Dec runs passed community `npm test` (58, 8 files; Codex used an existing install). | Fresh `npm install` ERESOLVE and full-suite `python-multipart` errors are not re-checked; fix the environment and record it (recommendation). |
| Checkpoint timing | Codex: initial footage on 18 Dec. Majlis review: job 5 runs to 19 Dec. | 18 Dec checkpoint shows jobs 3 and 1 only (recommendation). |

### Tests as reported (10 Dec)

- `apps/api` community, messenger, identity and memory_bridge files: 235 passed, 4 skipped (subq); 316 passed, 4 skipped with actions, tasks and E2/E4 files added (Codex).
- `cd apps/community && npm test`: 58 passed (both). `cd apps/messenger && npm run test:store && npm run test:photo-window`: all passed (subq).
- `git grep -n -i -e "m[i]rsal" -- apps/messenger apps/api/app/messenger`: no output (both), but it does not catch the Diwan, Nadi, UAE PASS or Builder references. `git diff --quiet mobile-pwa-baseline-2026-10-23 HEAD -- apps/web`: unchanged (subq).
- Not run: memory tests on Postgres, Messenger agents tests, live Supabase tests, the live three-server stack, the founder PC and tunnel (D13).

Full reports: git history, commits b569dae and fd6bb96 (docs/reviews/).
