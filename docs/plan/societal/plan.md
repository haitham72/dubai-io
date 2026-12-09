# Societal entry: planning base ("/dubai")

**Status:** direction open (D25, 9 Dec 2026)
**Track:** Best Societal AI Agent (`docs/Researches/contest.md`)
**Older docs:** live in git tag `archive/docs-2026-12-09`. Read one with `git show archive/docs-2026-12-09:<path>`.

Related files in this folder:

- `application.md`: the earlier January pack (Community + Messenger merge). Marked "don't paste yet". Rewrite it after the decision.
- `ip-and-baseline.md`: evidence for the Messenger's IP and import baseline.
- Shared memory contract: `docs/submissions/shared/SHARED_MEMORY_CROSS_APP_CONTRACT.md` (link only).

---

## 1. The decision to make

The founder must pick the agent for the Societal entry. Two options are on the table (D25): **A**, a /dubai community agent, and **B**, a social content-creation agent. The founder said the choice stays open "a couple of sessions".

The test the founder accepted for any option: **"Where is the agent?"**

- The agent must do real work for people: answer, route, follow up, protect, create.
- A feed with a chat box, or a feed with an AI label, fails the test.
- The December build is judged by a demo video. May needs a fully working agent on stage (not an MVP), so the pick must survive five more months of build.

## 2. The story: "/dubai"

Founder's words: "blog + chat, like reddit+telegram, twitter+whatsapp or facebook+signal, but the story is /dubai." In plain terms: posts and chat for people who live in Dubai.

Why it fits the category: the official wording asks for agents that improve communities and everyday life in Dubai. The earlier pack tied this to newcomers and social isolation, with cited figures (see `application.md`).

Risks to handle in the design:

| Risk | What to do |
|---|---|
| "/dubai" hints at Reddit's subreddit naming (`r/dubai`). D9 already said to strip "r/dubai"-style naming. | Keep "/dubai" as the story and tagline only. Use an original look, layout names and copy. Do not copy Reddit, Meta or WhatsApp marks (`PLAN.md` NEVER list). |
| It could read as an official city platform. | Rule 5: no government emblems or official layouts. Say "built by a resident for residents". Never claim a live government integration (rule 4). |
| Two-app idea (posts and chat) doubles the surface. | The demo must show one agent doing one loop end to end, not two apps side by side. |

## 3. What is already built

D16 (24 Nov) put everything on `main`. Status below comes from the founder log, the READMEs and the folder contents. Tests were run on the dates the logs give. Nothing here has had a founder visual sign-off.

| Area | What exists | Where |
|---|---|---|
| **Community web app** | Next.js app (port 3060): Feed, Communities, Create, Inbox, Profile, Search, Sign-in. `Demo data` pill on seeded content. Honest notices when the API is down. Inbox is notifications only. Light mode, no shadows. Panels for memory, safety and usage profile. 9 Vitest tests and a clean build (24 Nov log). | `apps/community/src/` |
| **Community API** | FastAPI server (port 8060): profiles, follows, reactions, bookmarks, groups, notifications, media, moderation (reports, hide), publish flow, social-parity routes. | `apps/api/app/community/` |
| **Community agents** | Registered, approval-gated agents: Community Answer (allowlisted public sources, cited drafts, user approves exact text and destination), Discovery with a "Why this?" chip, Group Organizer (proposals only), Moderation Copilot. Two-tower recommender and context profile (foreground only). | `apps/api/app/community/agents.py`, `recommender.py`, `context_profile.py`, `moderation.py` |
| **Community tests** | 16 `test_community_*.py` files (core, groups, agents, moderation, notifications, media, memory, identity, two-tower, demo scenes, 10-user demo). | `apps/api/tests/` |
| **Community shells** | iPhone shell (Expo Go + WebView) and Electron desktop shell with hardened settings. 8 mobile and 11 desktop tests (24 Nov). Unsigned Windows `.exe` built. Live screenshots for sign-off still open. | `apps/community/mobile/`, `apps/community/desktop/` |
| **Messenger web app** | Vite app with chat, AI workspace, voice mode, utility screens (calendar, files, flights, mail, research, stocks, weather), founder-made sticker packs and a local cut-out sticker flow. Python agents suite (158 passed, 1 skipped, 24 Nov log). | `apps/messenger/src/`, `apps/messenger/agents/` |
| **Messenger API** | FastAPI server (port 8070): real two-user chat over WebSocket, memory routes, stickers, business agents (Decision Keeper, Action Tracker, project brief), capability registry. 28 offline tests passed, 6 live two-browser E2E tests passed (24 Nov log). | `apps/api/app/messenger/`, `apps/api/tests/test_messenger_*.py` |
| **Messenger shells** | iPhone (Expo Go) and Electron desktop shells. Portable `.exe` built. | `apps/messenger/mobile/`, `apps/messenger/desktop/` |
| **Shared identity + memory bridge** | Verified `user_id`, Google sign-in, JWT, app sessions, WebSocket tickets, memory device tokens. Bridge to `temporal_note` with consent, audit, Forget cascade and the Rule 9 sensitive filter. 107 contract tests passed (24 Nov log). | `apps/api/app/identity/`, `apps/api/app/memory_bridge/` |
| **Demo seed** | 10 synthetic users, 7 demo groups (Dubai Developers, Design & Creators, Dubai Weekends, New in Dubai, Learning Circle, Dubai Gamers, Small Business UAE), 14-day activity, labelled `Demo account` / `Demo data`. Guard test for `demo_fixture` is queued. | `apps/api/app/community/demo_10_users.py`, `scripts/seed_community_10_users.py`, `docs/plan/02A_COMMUNITY_10_USER_AGENT_ORCHESTRATION.md` |

Known gaps from the sources (as of the 24 Nov logs; re-check before relying on them):

- Community Connected Memory toggles were UI-only in the preview.
- Messenger was run on the founder's PC only; no hosting (D13).
- The Messenger's product name was never finalised (D1, D11). The merged product needs a name that is not the retired one.
- Original Messenger cloud features (OpenAI-based replies, research) need keys and were not re-verified after the rebrand.
- The recorded gate result for the whole API suite had one failure, from a Windows symlink permission (not product code).

## 4. Option A: /dubai community agent

**One line:** an agent that lives inside /dubai, answers newcomers from residents' own posts, routes help requests, keeps the place safe and summarises long threads.

**What it does (the "where is the agent" answer):**

| Job | How it works |
|---|---|
| Answer newcomers | Retrieves from residents' posts and group threads, drafts a reply with citations to the posts used. Says "no good answer yet" and opens a question to the right group when sources are thin. |
| Route help requests | Reads a request ("I need a plumber in Marina", "who can help move this weekend"), picks the right group or person from public group topics and opt-in volunteer lists, asks the person for approval, then follows up with a deterministic reminder if nobody replies. |
| Keep it safe | Screens posts and replies for political, religious or hateful content and for scams, before and after publishing. Flags for human moderators, never silently bans. |
| Summarise threads | "What did we decide?" summary of a long thread, with links to the exact messages. |

**Already close to this:** Community Answer, Discovery, Group Organizer and Moderation Copilot exist (section 3). Messenger's Decision Keeper and Action Tracker already summarise chats into decisions and tasks.

**What must be built for a January demo:**

1. Retrieval over residents' posts (not only allowlisted official pages): index, citation chips, "not enough evidence" path.
2. A help-request object: created from a post or chat, routed to a group or person, approval card (rule 6), follow-up through the scheduler (rule 8, dedupe key, quiet hours).
3. A safety classifier pass with a visible blocked or held state, a reviewer queue and a log. Reuse `moderation.py` and the fail-closed filter in `apps/api/app/lab/sensitive.py`.
4. Thread summary with message-level citations.
5. One merged demo path: post in the feed, agent answers or routes, chat opens with the helper, follow-up lands. Needs the person-to-person chat reachable from a post (now allowed, see section 6).
6. A metrics page or panel, fed by real events.

**Measurable impact (to show in the pack and video):**

| Metric | Meaning |
|---|---|
| Questions answered with citations | Count and share of newcomer questions answered from residents' posts |
| Help requests met | Requests that got a human reply or a completed match |
| Median response time | Time from request to first helpful reply, with and without the agent |
| Harmful posts blocked or held | Count held by the filter, and how many a human upheld |
| Honesty counters | "No answer" cases and approval rejections |

Numbers from the seed are `demo_fixture` and must wear the `Demo data` pill (rule 2). Real numbers need the 5+ adult tester round (D10).

**Risks:** seeded content is thin, so answer quality may look staged. Safety filtering has false positives; the demo needs one visible false positive handled well. Routing people to strangers raises privacy and scam risk, so default to groups and opt-in helpers.

## 5. Option B: social content-creation agent

**One line:** an agent that helps community groups and organisers make posts, emojis and stickers, check what comparable groups do, and produce short films, organised as nested skills.

**What it would do:**

| Skill | Output |
|---|---|
| Post writer | Drafts posts and replies in the group's voice, for the user to edit and approve |
| Emoji and sticker maker | Group packs and stickers |
| Competitor check | Reads public pages of comparable groups or channels and reports what works |
| Short film | Short clips made through the Higgsfield CLI |
| Nested skills | A parent "content" skill that calls child skills (write, visual, film, check) |

**What must be built:** a skill registry with nesting, approval cards for each output, the Higgsfield CLI wrapper (it was removed from the Messenger in D8), a public-page reader for competitor checks, asset storage, and a demo that goes from a brief to a posted piece.

**Risks:**

- **Reads as marketing.** Judges may see a creator tool, which sits closer to the Business track. It only fits Societal if aimed at community groups, volunteers and non-profits, with a measurable community result (for example: attendance, volunteer sign-ups).
- **Founder decisions needed.** Option B touches D6 (the sticker Builder's ownership is contested; D25 says the founder states they own everything, but D6 stays until the founder decides to use it) and D7 (no AI image or sticker generation). The `PLAN.md` NEVER list bans code, prompts, design or data from the sticker Builder and AI image or sticker generation. Choosing B needs an **explicit founder decision to lift those items**. Do not build a smaller version first (root `CLAUDE.md` gate).
- **Contest copy risk.** AI-generated media must not copy third-party works (T&C 2.4). Generated films need a provenance label.
- **Cost and speed.** Film generation is slow and paid. A live demo is fragile.

## 6. Rules that apply to either option

| Rule | What it means here |
|---|---|
| T&C 2.4 | Entry must not infringe or imitate third-party works. No Reddit, Meta or WhatsApp look or marks. No copied code or content. Own the media you ship. |
| T&C 2.5 | No political, religious or immoral content. The filter and the demo content must respect this. Sample content stays neutral. |
| T&C 10.4 | Sole ownership. Everything shipped is the founder's own (D25 states this). D1 and D6 mark the exceptions: no office-owned code, brand or assets, and nothing from the contested Builder. |
| Rule 1 and 2 | No fake "Delivered" or "Matched". Counts carry provenance and `as_of`. Seed data wears `Demo data`. |
| Rule 5 | No official branding. |
| Rule 6 | Every post, send or share needs an approval card listing exact fields. Agents fill data only (rule 7). |
| Rule 8 | Follow-ups come from the scheduler, deduplicated, with quiet hours. Demo triggers are labelled `Demo trigger`. |
| Rule 9 | Memory is user-given or visibly inferred. Family, faith and health are never inferred or shown as plain facts. |
| D1 naming gate | The retired Messenger product name must not appear in the UI, code, packages, routes, skills, deck or video. Gate: `git grep -n -i -e "m[i]rsal" -- apps/messenger apps/api/app/messenger` prints nothing. Also check images, because grep cannot see a logo in a picture (D8). |
| D11 | Adults only (18+) for demo and launch. Keep the fail-closed `is_minor_protected` flag. Teens only after legal advice and an approved age-verification method (a new founder decision). |
| D14 | Visual direction: a native social app, not a website. Light mode, no shadows. Layout and look from the v3 Community frames in `design/references/v3-higgsfield/` (`l01`, `l05`, `l08`, `l09`, `m02`, `m04`, `m08`, `m09`). No serif editorial look, no Stories rail. |
| D3 | Superseded by D23 and D25. Community no longer has to avoid person-to-person messaging. Chat may live in the merged app. Its bans on a second memory engine and on extending the parked `chat_*` tables still stand. |
| D7 (stickers) | Built-in packs are made by the founder. User stickers are image plus background removal only. No AI generation (unless the founder lifts it, section 5). |
| Memory | `temporal_note` through `memory_bridge`; Lower to `0.01`; "Delete my data" per D19. |

## 7. Timeline

Dates for the decision, recording and submission come from the planning brief, not from the contest page (which says only "January 2027").

| When | What |
|---|---|
| About 13 Dec | Decide A or B. Later than this leaves too little build time. |
| 13 to 21 Dec | Build the demo path for the chosen option. Verify with the gates. |
| 22 to 26 Dec | Record the video (portal asks for prototype, pitch deck and demo video, English only). |
| About 30 Dec | Submit. Registration closes and submissions are due in January 2027. |
| Jan to Mar 2027 | 24 semi-finalists, then 12 finalists. March: semi-final pitch day. |
| First week of May 2027 | Grand Final. The agent must be **fully working on stage, not an MVP**. |

Multiple applications are allowed (`contest.md` FAQ), so the Societal entry can be submitted alongside the Personal and Business ones.

## 8. Open questions

1. **A or B?** Which option, or a hybrid (A's safety and routing as the core, B's post drafting as one skill)?
2. **If B:** does the founder lift the PLAN NEVER items on the sticker Builder and AI sticker generation, and settle D6 ownership? Is Higgsfield allowed back in a shipped product (D8 and D9 said never)?
3. **Name:** what is the merged product called? The working name `Dubai-io Social` is a placeholder, and the Messenger name is retired (D1). Is "/dubai" a tagline or a product name?
4. **Conflict:** D3 (no messaging in Community) and D9/D14 notes say the Community private-chat frame (`m04`) is a hand-off to Messenger. D23/D25 merge the two. Should the merged app show one chat screen in place of the hand-off?
5. **Conflict:** `application.md` and D23 cite "cited fact-checking from allowlisted official pages". Option A uses residents' posts as sources. Is the official-source answer kept, dropped or merged?
6. **Ages:** D11 says 18+ only. Is that final for the May stage, given the legal question on under-15s (Cabinet Resolution 106 of 2026, to be confirmed with legal advice)?
7. **Reuse of pre-contest code:** D10/D12 suggest asking the organisers whether the founder's own earlier prototype may be reused. Has this been asked? T&C 2.4 and 10.4 apply to the Messenger snapshot (`ip-and-baseline.md`).
8. **Testers and hosting:** D10 wants 5+ consenting adult testers and a tunnel from the founder's PC (D13). Is that still the plan for the December evidence, and who recruits the testers?

---

**Consolidated from:** `docs/submissions/community/*.md` (audit, gap matrix, roadmap, child-safety, identity-memory-needs, demo-script, sources, open-questions, shells, recommender plan, log); `docs/submissions/messenger/*.md` (audit, gap matrix, roadmap, identity-memory-needs, demo-script, sources, open-questions, shells, log); `docs/submissions/shared/THREE_ENTRIES_OVERVIEW.md`, `cross-check.md`, `shared-slices.md`, `log.md`, `founder-decisions.md`; `docs/submissions/CLAUDE.md`, `docs/submissions/README.md`; `docs/plan/02A_COMMUNITY_10_USER_AGENT_ORCHESTRATION.md`; `docs/Researches/contest.md`; `apps/community/README.md`, `apps/messenger/README.md`.
