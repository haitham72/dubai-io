# Majlis expansion — Muse Max (header fixed by Claude) — 14 Dec 2026
## 1. Verdict
Build with changes. The six-job story fits the Societal category well: a newcomer helped by residents' own words, a maker selling to neighbours, and a held scam are all visible agent work a judge can follow.
The biggest weakness is cold start: jobs 1, 2 and 6 need residents' posts, volunteers and groups that do not exist yet, so the demo risks answering from an empty room.
The 21-day cut (jobs 3, 1, 5, job 2 only if green) is realistic if the new work stays thin and reuses the built feed, chat and approval code.
## 2. Gaps (what is missing), ranked
| # | Severity (blocker / major / minor) | Gap | Who notices it (user role / judge) | What to add |
|---|---|---|---|---|
| 1 | blocker | Cold start: with few posts there is nothing to answer from, so job 1 says "no evidence" every time | newcomer, judge | newcomer starter path + starter questions that seed answerable content (features 1, 10) |
| 2 | blocker | Nobody is rewarded for answering, so volunteers burn out and questions rot | long-time resident, volunteer | visible helper record: thanks and cited answers (feature 5) |
| 3 | major | Held-post queue has no triage: moderators face a raw list with no urgency or one-tap actions | moderator | review queue with reason, one-tap uphold/release, appeal view (feature 3) |
| 4 | major | Help requests have no urgency, expiry or handover, so "follow up until resolved" is a promise without a shape | volunteer, newcomer | request card with needed-by, expiry, handover to another volunteer (feature 2) |
| 5 | major | Makers have no trust surface: licence is self-tapped, no reviews, no repeat buyers | home maker, buyer | order inbox + buyer thanks + repeat-buyer list, no payment states (feature 4) |
| 6 | major | No measurable result exists on day one, so the judge sees a story but no number | judge | event-fed impact strip: answered, routed, held, confirmed (feature 10) |
| 7 | minor | Families who want to connect get nothing in January (job 6 deferred), yet "families" is in the pitch | family looking to connect | thin buddy match: newcomer family to opt-in volunteer buddy (feature 9) |
| 8 | minor | Long threads stay unreadable in January (job 4 cut from video) although groups produce them from day one | group member | one-tap "catch me up" summary with message links (feature 6) |
| 9 | major | No people-matching fields exist: profiles carry only area + interests, no languages, life stage or discoverability flags | family looking to connect, newcomer | matching profile + Connect/Pass deck reusing the user tower (features 11, 12) |
| 10 | major | A people deck without rails invites spam and scams: no connect caps, cooldowns or card-level report | moderator, judge | deck safety rails as features (feature 11) |
## 3. New features (10)
### 1. Newcomer starter path
- **Who and what:** a newcomer opens Majlis and sees a 4-step path: where you live (district only), languages, what you need this week, one question to ask. The agent turns step 4 into a posted question and suggests two groups. Each completed step ticks visibly.
- **Why it matters:** the first session ends with a real question and two joins instead of an empty feed. The judge sees onboarding that produces measurable joins.
- **Builds on:** `apps/community/src/app/signin`, `apps/community/src/app/communities`, profile interests/area in `apps/api/app/community/routes.py`, demo groups in `apps/api/app/community/demo_10_users.py`.
- **Effort:** S. **When:** before 4 Jan.
- **Rules:** area is district-only and user-stated (rule 5 in Block A); group join needs the user's tap (rule 3); seeded groups wear Demo data (rule 2).
### 2. Volunteer on-call board
- **Who and what:** a volunteer opts in with skills (moving, forms, language help), district and days. A help request shows matching volunteers to the requester, who approves exactly who is contacted. Each request card shows needed-by date, status (open, waiting on reply, resolved, expired), and handover to another volunteer.
- **Why it matters:** routing becomes a visible decision with a named human at the end. The judge sees request-to-human matching plus honest expiry.
- **Builds on:** Group Organizer proposals in `apps/api/app/community/agents.py`, chat open in `apps/api/app/messenger/routes_chat.py`, scheduler/outbox pattern for expiry reminders.
- **Effort:** M. **When:** before 4 Jan (thin: match + card + expiry; handover in March).
- **Rules:** approval card lists exact fields shared (rule 3); no "matched" status without the volunteer's reply (rule 1); reminders from scheduler with quiet hours (rule 4).
### 3. Moderator review queue
- **Who and what:** a moderator opens one queue: held posts with reason, rule name, author appeal text, and three buttons: uphold, release, ask author. Every decision logs who decided and when. A false positive released in one tap is the demo moment.
- **Why it matters:** safety stops being a hidden filter and becomes accountable human work the judge can audit.
- **Builds on:** `apps/api/app/community/moderation.py` (reports, flag events, human resolve), `apps/community/src/components/SafetyPanel.tsx`, reason-writer plan in `docs/plan/societal/plan.md` §3a.
- **Effort:** M. **When:** before 4 Jan.
- **Rules:** model writes reason text only, never the verdict (rule 1); nothing silently banned; demo holds labelled (rule 2).
### 4. Maker order inbox
- **Who and what:** a home maker sees orders as chat requests: item, quantity, fixed price, pickup note. One tap confirms or declines with a reason. A "regulars" list shows repeat buyers by handle. The shop page shows fixed prices and a licence-confirmed badge that means only "maker tapped confirm".
- **Why it matters:** the maker story becomes a real workday: shop, order, decision. The judge sees commerce without fake money.
- **Builds on:** Messenger chat in `apps/api/app/messenger/routes_chat.py` + `apps/api/app/messenger/hub.py`, community publish flow in `apps/api/app/community/routes.py`, maker states in `docs/plan/societal/plan.md` §3a.
- **Effort:** M. **When:** before 4 Jan (thin: one template, order card, confirm/decline).
- **Rules:** statuses only from taps (rule 1); no Paid/Delivered states at all; buyer approves exact items and price (rule 3); licence badge never claims a verified licence.
### 5. Helper record
- **Who and what:** every profile shows counts fed by events: answers cited, questions resolved, thanks received. A "thank" button on each answer writes one event. No scores, no levels, no leaderboard.
- **Why it matters:** answerers get visible credit, which is the cheapest retention feature. The judge sees a number that proves residents help each other.
- **Builds on:** citation path in `apps/api/app/community/agents.py`, reactions in `apps/api/app/community/routes.py`, profile page `apps/community/src/app/profile`.
- **Effort:** S. **When:** before 4 Jan.
- **Rules:** counts carry provenance and date, seeded counts wear Demo data (rule 2); thanks is a tap, not agent text (rule 1).
### 6. Thread catch-up
- **Who and what:** any thread longer than 20 messages shows "Catch me up". One tap returns 3–5 bullet lines, each linked to the exact message it came from.
- **Why it matters:** makes groups readable for newcomers and gives job 4 a January shape without promising decisions.
- **Builds on:** `apps/api/app/messenger/business.py` summarise stub (citations exist, add short text), message IDs in `apps/api/app/messenger/store.py`.
- **Effort:** S. **When:** before 4 Jan (text + citations; decision detection stays cut).
- **Rules:** every line cites a message (rule 2); summary is agent text, never a status (rule 1).
### 7. Group meetup proposer
- **Who and what:** a member taps "Plan a meetup": the agent drafts title, three time options and a public meeting place from the thread, posts it as a proposal, and counts votes. The organiser picks the winner with one tap.
- **Why it matters:** the agent visibly organises people, not just text. The judge sees online help turning into offline community.
- **Builds on:** Group Organizer proposals in `apps/api/app/community/agents.py` (proposals only today), polls as post type in `apps/api/app/community/routes.py`.
- **Effort:** M. **When:** March.
- **Rules:** proposal posts only after approval (rule 3); meeting place is a public venue the organiser confirms, never an address the agent invents (rules 1, 5).
### 8. Scam-pattern nudge
- **Who and what:** when a user taps reply or contact on a post matching a scam pattern (advance payment, off-app transfer, too-good price), a card appears: "This looks like a known scam pattern. Keep chat inside Majlis." The user can still proceed.
- **Why it matters:** safety protects the buyer at the moment of risk, not only the feed. The judge sees prevention, not just moderation.
- **Builds on:** deterministic pattern layer from plan §3a, `apps/api/app/community/moderation.py`, approval-card UI pattern.
- **Effort:** S. **When:** March.
- **Rules:** nudge is advisory, never a verdict or block (rule 1); patterns stay generic, no accusations against a named person.
### 9. Newcomer buddy match
- **Who and what:** a newcomer family opts in with languages and district. The agent proposes one volunteer buddy family that opted into the same languages and district. Both sides tap accept before any chat opens. Either side can end the match silently.
- **Why it matters:** a thin, safe slice of job 6 that works with ten users and proves mutual opt-in matching on stage.
- **Builds on:** two-tower candidate code in `apps/api/app/community/recommender.py` used only as a proposer, consent in `apps/api/app/memory_bridge/consent.py`, identity in `apps/api/app/identity/models.py`.
- **Effort:** M. **When:** March (pilot thin slice; full job 6 in May).
- **Rules:** every field user-stated and shown as told-by-you; mutual opt-in; district only; community-of-origin only by explicit mutual opt-in, never inferred (rule 5); no chat without both taps (rule 3).
### 10. Impact strip
- **Who and what:** one strip on the community home, fed only by counted events: questions answered with sources, help requests resolved, posts held and released, maker orders confirmed. Each number opens the list of events behind it. Seeded numbers wear Demo data.
- **Why it matters:** the judge sees measurable value even with few users, and every number survives the question "where did this come from?".
- **Builds on:** community API event tables, `apps/community/src/components/DemoPill.tsx`, metrics list in `docs/plan/societal/plan.md` §5.
- **Effort:** S. **When:** before 4 Jan.
- **Rules:** every number carries source and date (rule 2); nothing hand-typed; honesty counters (no-answer, released) shown beside wins (rule 1).
### 11. Connect / Pass discovery deck (people matching)
- **Who and what:** an adult who opts into discovery sees one card at a time: handle, district, shared-interest chips, languages, and a "Because…" line ("3 shared interests · Same district"). They tap Connect or Pass. A mutual Connect shows an approval card naming both sides, and chat opens only after both taps. Pass sets a cooldown; report and block sit on the card.
- **Why it matters:** this is the Tinder-style mechanic rebuilt for neighbours: mutual, explainable, and safe. The judge sees two synthetic users match live, then the chat open with a safety notice.
- **Builds on:** viewer side reuses `encode_user_context_vector` unchanged (`apps/api/app/community/recommender.py:387-492`); new `encode_person_vector` mirrors `encode_item_vector` (`recommender.py:360-384`) over interests + bio + area + group names; Stage-2 fences (`recommender.py:653-724`, blocks both ways) gain discoverability + already-connected + cooldown checks; Stage-4 diversity (`recommender.py:776-846`) gains a 1-in-5 "someone different" card against filter bubbles; chat open reuses `apps/api/app/messenger/routes_chat.py`; report/block reuse `cm_reports`, `cm_user_blocks`.
- **Effort:** L. **When:** May (thin buddy slice: March, feature 9).
- **Rules:** friends/family/community matching only, never dating positioning (rule 5 in Block A spirit + T&C 2.5); district only, never km distance or addresses (rule 5); foreground opt-in per facet, no background location (rule 4); community-of-origin is a mutual filter, never a ranking signal; photos are user-chosen display, nothing inferred from them (rule 5); mutual chat needs both taps (rule 3); daily connect cap + cooldown values set by founder.
### 12. Recommender honesty upgrades (visible inference + new channels)
- **Who and what:** the user sees "I noticed you read #walks" cards with Confirm / Edit / Lower for usage affinities before they personalise anything; "Show less like this" on any card lowers that topic (never deletes); meetup proposals become a candidate channel beside follow/trending; every deck card keeps its "Why this?" chip.
- **Why it matters:** turns the two-tower from a black box into the trust story: the judge can tap any card and read exactly why it appeared.
- **Builds on:** qualified usage entries (`list_usage_profile`, weight ≥ 0.10) and Lower/recall in `apps/api/app/community/context_profile.py`; negative tower weights already in `recommender.py:469-473`; channels pattern in `recommender.py:963-1026`; `why_this` chips in `recommender.py:768-774,1201-1203`; `apps/community/src/components/UsageProfilePanel.tsx`.
- **Effort:** M. **When:** March.
- **Rules:** unconfirmed affinities re-rank only with a visible chip (rule 5); Lower drops below 0.10 but stays explicitly callable (D19/D19b); sensitive topics stay suppressed (`is_sensitive_topic`).
## 4. Top 3 to add before 4 Jan
Pick the queue (3), the starter path (1) and the impact strip (10). The queue makes safety demonstrable instead of claimed; the starter path fixes cold start so jobs 1 and 2 have content; the strip turns all four demo jobs into numbers a judge can quote. They push out the full volunteer board (ship match + card only, handover slips to March) and the meetup proposer (March). The 2-minute demo changes from "watch four stories" to "watch four stories, then one strip that counts them": the closing shot is the strip with Demo data pills, and the moderator releases the false positive live.
## 5. Pitch ideas
Opening hook: "I moved to Dubai and nearly got into trouble because nobody told me the rules. Majlis is the neighbour who tells you." Wow moment: the moderator releases the held innocent post live and the impact strip count moves. One number: share of newcomer questions answered with cited resident posts (UNVERIFIED target until tester round; show the Demo data count on stage, never a projected percent).
## 6. Bigger bets for March and May
Neighbourhood circles: one shared space per district with its own volunteer board and maker shelf, reusing groups in `apps/api/app/community/routes.py` and coarse area in `apps/api/app/community/context_profile.py`. Maker seasons: monthly campaign themes with templates and a repeat-buyer reminder through the scheduler. Resident knowledge base: best cited answers graduate into a per-group guide the group owns and edits. All three reuse the January objects (questions, requests, shops) rather than adding new ones.
Matching roadmap on the deck (feature 11): family-to-family matching by life stage + languages + district + mutual community opt-in (chip "You both chose X" only on mutual matches; no children's details ever requested); group matching that extends `_interest_matched_groups` (`agents.py:309-333`) with district overlap and activity counts; volunteer-skill matching ranking helpers by skill overlap + district; maker-neighbour matching for buyers opting into "local makers near me" (district + category, order flow unchanged). Rank = tower similarity + district boost (same > adjacent via `DUBAI_AREAS` centroids, district-level only), reusing the ContextFit area pattern (`recommender.py:1140-1152`). New tables: `cm_discovery_prefs`, `cm_connect_actions`, `cm_matches`. Matching metrics join the impact strip: opt-ins, connects, mutual rate, chats opened, 7-day retained conversations.
## 7. Ideas considered and parked, with the reason
Auto-translation of posts: real need in Dubai, but quality and moderation of translated text need a second safety pass; park to May. In-app payments for makers: needs a registered adapter with provider evidence (rule 1); explicitly out for January per D27. Public leaderboard of helpers: conflicts with the no-ranking spirit of rule 5 and risks gaming; the helper record without ranks replaces it. Background "nearby neighbours" alerts: banned by rule 4 (no background location); the foreground district match replaces it.
## 8. Questions for the founder
1. Licence wording: which exact home-business licence does the maker confirm, and what is the sourced sentence for the demo?
2. Should the volunteer board and buddy match share one opt-in list or two?
3. Is the "no answer" routed question allowed to name a specific group on camera, or only after that group's moderator approves?
4. Which district list is canonical for coarse area (reuse `DUBAI_AREAS` in `context_profile.py`)?
5. Can the tester round (5+ consenting adults) start before 20 Dec so the impact strip shows at least one real event?
6. Matching framing: confirm friends/family/community only, never dating or romance positioning?
7. May community-of-origin rank the deck, or stay a mutual filter only (proposed)?
8. Daily connect cap and Pass cooldown values, and same-district only or nearby districts too?
9. Do languages/life-stage live on `cm_profiles` or a separate matching-profile table?
