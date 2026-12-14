# Dubai-io (Personal entry) — Plan

Status: consolidated 9 Dec 2026 (D25); second external review batch (10 Dec) merged 11 Dec 2026. This is the single plan for Dubai-io.

Older docs live in git tag `archive/docs-2026-12-09` (`git show archive/docs-2026-12-09:<path>`). Paths are listed in the footer.

Authority order: root `CLAUDE.md` rules 1–10 → `PLAN.md` §0–§3 → `docs/submissions/shared/founder-decisions.md` (D25 > D24 > D23) → this file. Where this file says "designed" or "proposed", nothing is claimed as built. Build state lives in `docs/status.md`.

Related files:

- Submission pack (portal copy, deck, video script): [`application.md`](application.md)
- Founder's harness addendum and its 9 Dec review (§15): [`architecture.md`](architecture.md)
- Shared memory design (not consolidated here): [`../Memory/memory.md`](../Memory/memory.md)

## Round 3 (14 Dec): January scope, demo and new features

Merged from the round-3 expansion by Codex (`docs/reviews/dubai-io-ideas-codex.md`, removed after merge; in git history). Founder, 14 Dec: "just plan all, after build I will review." Proposals only; nothing here is claimed as built. Where this section conflicts with §2, §7 or §9, this section wins and the old line is marked `(superseded 14 Dec, see Round 3)`. Feature numbers (#1–#11) are the reviewer's. In new text the daily feed is "the daily feed (name pending: Dubai Daybook)"; "Today" stays the navigation label (D30 replaces "Dots").

### R3.1 January must-fix (verified by Claude in code, 14 Dec)

- **(a) One identity for tasks and Today.** `apps/api/app/tasks.py` takes its owner from the older cookie (imports `COOKIE` from `actions`), while Today uses the verified principal (`apps/api/app/today_feed.py:643`, `require_verified_owner`). Move the personal task path to the verified principal. Test reopen, sign-out, a second account and deletion.
- **(b) The phone app has no task save or approval call** (nothing in `apps/mobile/src` calls them). Add one approval screen and one task thread in `apps/mobile`, bound to the real endpoints, with failure paths: changed fields invalidate the approval, duplicate taps return the same task, missing adapter gives Draft/Blocked, an ambiguous response gives `UNKNOWN_STATUS`. This is also the portfolio review's single most valuable feature (ranked fix #1, #11).
- **(c) Demo mode skips the live Today fetch** (`apps/mobile/src/components/TodayView.tsx:40`) and a confirmation path in `apps/mobile/src/lib/api.ts` sets `demo: false`. Run the real computation on an isolated synthetic owner and carry the `Demo data` label through every screen and the reopened result.
- **(d) Two routes serve `GET /api/today`** (`apps/api/app/tasks.py:466` and `apps/api/app/today_feed.py:640`); the feed router is included first in `main.py`, so it wins silently. Retire the duplicate as part of (a) and keep one contract (found by the round-3b repo-fit review, verified by Claude 14 Dec).
- **(e) The desktop "Send to memory" button claims success without sending.** `sendSelected` in `apps/desktop/renderer/src/panels/SessionHistoryPanel.tsx` only rescans, then shows "Sent N selected sessions to memory". That breaks rule 1. Submit the selected ids and show "Sent" only after an ingest receipt; fix `apps/desktop/tests/renderer/sessionHistory.test.tsx` to require it (verified 14 Dec).
- **(f) The desktop owner hook passes the session token on the command line** (`apps/desktop/electron/main/ownerHook.ts`, `workerArgs` adds `--token <value>`), where other local processes can read it. Pass it through stdin or a pipe instead; logs already redact it (verified 14 Dec, from the round-3b safety review).

### R3.2 January demo case: lost item in a taxi, traced by the agent

Founder, 14 Dec: "lost my items in taxi, and dubai-io agentically trace it with rta". This is the must-survive case (C6). It replaces the §7 eight-step demo arc for the 2:00 video; the arc stays as the product tour and the 6:00 pitch outline.

Facts. RTA's lost-and-found team handled 104,162 taxi lost-property reports in 2025 ([Dubai Media Office, 19 Jan 2026](https://www.mediaoffice.ae/en/news/2026/january/19-01/rta-handles-over-104000-lost-property-reports-in-taxis-during-2025)). Reporting channels per consumer guides, **UNVERIFIED against an official RTA page**: RTA's own app (Feedback, then Lost and Found), 800 9090, ask@rta.ae. Details asked: trip time, pickup and drop-off, roof colour, plate. Follow-up by SMS. One guide mentions a 7-working-day window (UNVERIFIED).

Flow:

1. User: "I left my phone in a taxi." The agent finds the ride receipt in connected mail and shows trip time, pickup, drop-off and plate, each with its source and date.
2. Two rides that evening: the user taps the other one ("Use once" correction, feature #2) and the fields update. The agent asks only for what is missing (for example roof colour).
3. Exact report preview. The user approves ONE action: send it from their own mail account, or open the official channel with the details ready to paste.
4. Task thread "Waiting for RTA" with a follow-up reminder on a schedule the user chooses (scheduler/outbox, rule 8).
5. When RTA's reply arrives in mail, the agent attaches it as evidence and proposes the next step, quoting RTA's instructions. "Found" only when RTA's own message says so; "Not recovered" when the user closes it. Dubai-io never pays.

Limits. No RTA adapter exists, so rule 4 applies: draft plus official handoff, never "Reported to RTA ✓". Dubai-io cannot search RTA's system or locate the taxi. **Rehearsal and recording never send to RTA's real address**: use a synthetic test mailbox. A synthetic RTA reply in the video is labelled `Demo trigger`. No RTA logos or app look (rule 5).

2:00 beats:

| Time | Beat |
|---|---|
| 0:00–0:12 | Hook: "104,162 items were left in Dubai taxis last year. I just added one." |
| 0:12–0:35 | Find the trip, with sources |
| 0:35–0:55 | Correct the ride; one missing field |
| 0:55–1:20 | Approve the exact report and its one action; task "Waiting for RTA" |
| 1:20–1:45 | `Demo trigger`: reply arrives, attached as evidence, next step proposed |
| 1:45–2:00 | Reopen: thread intact; what is live vs what is next |

Out of the 2:00 video (kept in product and roadmap): the daily-feed tour, the desktop status bar, tool building. The 6:00 pitch may show the status bar briefly only if it works.

### R3.3 January stretch (cut first)

- Reviewer #1 "Which slot fits?" (compare offered times against the calendar).
- Reviewer #3 "Save the request I can actually use", as a second example of the same save path as R3.1(b).

### R3.4 Proof number

Median seconds saved per correct, reopened result versus doing it manually. Paired trials, alternate method order, log sample size and failed attempts. No claim without valid pairs, and none if the agent loses (reviewer §5). Never turn an estimate into time saved.

### R3.5 Daily feed name

Founder picked **Dubai Daybook** to check first (14 Dec); the reviewer's other candidates were My Next Move and Day Ahead. Checks: UAE Ministry of Economy IP portal, app stores, domain. Risk: a 2026 circular from the UAE branch of AIPPI says trademark applications containing "Dubai" may be referred to Dubai's Department of Economy and Tourism ([source](https://atblegal.com/?p=990152)); the same applies to "Dubai-io". Keep "Today" as the navigation label. Replace "Dots" in the deck, videos and `application.md` before recording (D30).

### R3.6 March

One line each, with rule notes from the review (rule numbers are the root `CLAUDE.md` rules):

- **#1 Which slot fits** (if not done in January): offered times against the calendar; confirmed inputs only, Asia/Dubai, no write; private constraints never reach public search (rules 2, 3, 4, 5).
- **#2 Durable correction edits:** "Remember for this trip" previews route, allowance and effective date before saving; cancel keeps the old fact (rules 2, 3, 5).
- **#5 First month from one pasted move-in note:** note is untrusted evidence, shown verbatim; never infer residency status or invent requirements (rules 1, 2, 3, 5, 6).
- **#6 Rent instalment dates and duplicates:** group by confirmed agreement and instalment reference; same amount alone never merges; no payments, no balances (rules 1, 2, 3, 5).
- **#7 Car at the workshop vs tomorrow's trips:** handback stays an estimate; no vehicle tracking or auto-booking (rules 1, 2, 3, 4).
- **#8 One stop on the way home:** dated estimates, unknown hours shown; no GPS, no background tracking (rules 2, 3, 4, 5).
- **#9 Desktop notice when a moved meeting breaks a plan (Windows):** only a verified revision triggers it; a missing event in a partial sync proves no cancellation; quiet hours; details hidden until opened (rules 1, 2, 3, 4).
- **#11 Prepare a government errand from a notice the user already has:** preparation works with no connector; MIRA portal, deep links and API access are UNVERIFIED, so without a verified route show "Online handoff unavailable" and keep the checklist; no private fields, no model-made links, no official branding (rules 1, 2, 3, 5, 6).

### R3.7 May

- **#4 A named helper covers a pickup (two phones):** recipient-bound, expiring invitation; each tap reports only its actor's action; silence proves nothing; no inferred relationships (rules 1, 3, 4, 5).
- **#10 Move-out evidence checklist:** separate user report, source document and verified response; no refund or legal-entitlement claims (rules 1, 2, 3, 5).
- **#11 Handoff only to a verified destination:** show the destination and ask before opening externally; opening a page leaves the task open.
- **#9 Second desktop platform:** only after a separately verified build.

### R3.8 Parked (review §7)

- A universal government transaction button: access is UNVERIFIED; reopen per transaction only with a supported route and evidence.
- Automatic "I'm running late" messages: sending unreviewed text would relax rule 3; prepare a draft instead.
- Learning parking delays from background journeys: would change rule 4; a dated, user-supplied allowance already works.
- Guessing who collects a child from chat history: would change rule 5; the user names the helper and the shared fields.
- A full personal tool studio or business dashboard in the pitch: D25 keeps tools secondary; neither is needed to prove the outcome.

### R3.9 Open founder questions

1. Review §8 Q1: which government errand have you personally wanted to start in Dubai-io (first #11 example)?
2. Review §8 Q2: is a reopened private request the right January finish, or an approved in-app check-back as the last shot if delivery is verified? (For the taxi case: the reopened "Waiting for RTA" thread.)
3. Review §8 Q4: for May, can a second consenting adult join a live handoff (#4), or does the solo move-out flow (#10) take priority?
4. Which mail account or test mailbox is used for the taxi demo?
5. Is the RTA reply in the video a labelled `Demo trigger`, or a real one from a real report?

Review §8 Q3 (feed name) is answered: Dubai Daybook, checks pending (R3.5).

## 1. What Dubai-io is

Dubai-io is a personal AI agent for people who live and work in Dubai. Entry: **Best Personal AI Agent**. The contest asks for agents that help "daily life, productivity, personal decision-making".

- It gets to know you from sources you connect (Gmail, Calendar, YouTube, chats you export). It shows what it learned as evidence you can confirm, edit or forget.
- Each day it brings a few things matched to where you are heading (the daily feed, name pending: Dubai Daybook; formerly "Dots", see Round 3).
- You can ask it anything in a chat that answers from your confirmed memory, with sources.
- A small desktop status bar (Windows and macOS) shows your next deadline, today's Dots and task status.
- It builds small personal tools from your memory. This is secondary (see §2).
- It complements MIRA, the UAE government concierge (live March 2027). MIRA handles official transactions. Dubai-io owns private life, daily work and personal context.
- Trust promise: it never claims what it cannot prove, never acts without your tap, and never infers what is sensitive.

Pillars: **Know** (memory, reveal, people map) · **Notice** (daily matched cards) · **Do** (task threads that stop at decisions that need you). Identity text: `PLAN.md` §1.

It is not a tourist app, not a DubaiNow clone, not a services shop and not a social network.

## 2. Scope for January and May

D25 (9 Dec 2026): the headline is **memory + chat + daily Dots + desktop status bar**. The harness is a secondary capability: "builds small personal tools from your memory".

| Item | January video and submission | By the May live final |
|---|---|---|
| Memory (`temporal_note`): connect, reveal, confirm, lower, Vault | Shown. Rehearsed on real data from the E0–E4 round; recorded on a synthetic owner with `Demo data` pills (§7). Gmail + Calendar carry the main journey | Polished; more sources |
| Chat grounded in memory, with "You told me" vs "I noticed" | Shown | More connectors; voice only if honest |
| Daily Dots feed (Today) | Shown, with "Because…" chips; any non-user trigger labelled `Demo trigger` (superseded 14 Dec, see Round 3: kept in product, out of the 2:00 video; name pending, Dubai Daybook) | Scheduled delivery; richer sources |
| Desktop status bar (Windows and macOS) | Windows pill first; shown only if working, otherwise a clearly labelled mock. No two-platform claim until both builds are verified (superseded 14 Dec, see Round 3: out of the 2:00 video; the 6:00 pitch may show it only if it works) | Working on both |
| Task thread to an honest terminal state | One thread (draft, Waiting, Blocked or `UNKNOWN_STATUS`). January case: lost item in a taxi, "Waiting for RTA" (Round 3) | More registered actions |
| Harness / personal tools | Shown only if ONE tool works end to end by about 20 Dec (§3.5) (superseded 14 Dec, see Round 3: out of the 2:00 video) | More tested assets, Workspace pane, preview |
| Skills for the user's own business (§4) | Not in the January video; may appear as one line | A small set built through the harness |
| Coding-session orchestration, shell library, parallel sessions | LATER (D25) | LATER unless the founder reopens it |

Finalists must show a fully working agent live, not an MVP (`PLAN.md` §5). Plan the May demo on real data, not fixtures.

Cut line: if 20 Dec passes without one tool working, the January video drops the harness and nothing else changes.

**Cut order if time slips** (10 Dec reviews):

1. Harness and Workspace.
2. Any unverified desktop shot or macOS claim.
3. Extra connector footage, the extended people-map tour, news, maps and secondary journeys.

Never cut the spine: one sourced Vault reveal and Lower action, one Dots card, one cited answer, one honest task outcome. If the approval UI slips, show a real saved draft or blocker only if that screen works, and narrow the narration to what it proves.

## 3. Surfaces

Four surfaces share one memory, one permission model and one task state. They are not four products.

### 3.1 Today and the Dots feed

The daily feed. Proposed design; headless first in `apps/api/app/lab/`.

**Card lifecycle** (one state per card, stored server-side): `new → seen → actioned → dismissed → resolved`

- `new`: created by the scheduler, not yet shown.
- `seen`: returned or delivered to the user. A card counts as seen only when actually shown, never when fetched.
- `actioned`: the user tapped an action on it. This starts the action's own approval flow; it does not mean the outcome happened.
- `dismissed`: the user closed it. A dismissal feeds "Less like this" and never silently broadens a topic.
- `resolved`: an authoritative event closed the underlying matter (rule 1). LLM text never moves a card to `resolved`.

**Reminders.** Until the scheduler and outbox deliver for real, a reminder card must say `reminder saved — delivery not yet enabled`. It never says "reminder set" or implies a push will arrive. Once delivery exists, each reminder is deduplicated (`dedupe_key`), consented and respects quiet hours (rule 8).

**Morning brief and news section** (condensed from the morning-brief design):

- Optional, opt-in, in-app. Default time 08:00 Asia/Dubai inside the 07:00–22:59 window, with a 30-day opt-in renewal.
- Up to five fresh, verified stories picked from the user's confirmed interests. A request such as "show me today's brief" uses the same pipeline and does not turn the routine on.
- Public news is cached and shared across users. Private profile, ranking, feedback and delivery history stay per user. No user identifiers, raw queries or memory rows go to a search provider. Gap: Today builds provider queries from a memory-derived label and an area hint (`apps/api/app/today_feed.py:548-557,706-716`). Send only public topic terms and keep private ranking local.
- Retrieval: subject filter + Postgres full-text + pgvector, merged by reciprocal rank fusion. Score: 35% relevance, 25% affinity, 20% freshness, 15% source quality, 5% novelty. Freshness, permission and evidence are eligibility checks first. A large profile weight cannot make an old or unverified story eligible.
- Providers proposed: Tavily (primary), SerpApi Google News (fallback), approved RSS. Provider terms and publisher rights are checked per source. Start with metadata and original short summaries only. Reuse the existing reading adapter (`apps/api/app/reading.py:180`). If RSS replaces custom parsing, use `feedparser` on a public feed allowlist. A news card earns time only after the spine works.
- Feedback: Follow topic, Save, Less like this, Hide this story. A single click never becomes "you like this".
- Honest empty states: "no verified updates" is different from "sources unavailable".
- Run key `morning-brief:{routine_id}:{local_date}`. A stale worker cannot commit private results.
- Every card shows `provenance` and `as_of`. Fixture cards show a visible `Demo data` pill (rule 2).

### 3.2 Assistant (chat)

- A familiar chat: plain AI text, tinted user box, white rounded action boxes, no shadows.
- Answers come from confirmed memory with inline sources. "You told me" facts look different from "I noticed" hypotheses.
- Task threads run a hand-off to an honest terminal state. They stop at every side effect for one explicit tap on an approval card that lists the exact fields shared (rule 6). There is no "yes to all".
- Only registered actions execute. The agent fills in data; it never writes executable payloads, HTML, SQL or URLs (rule 7).
- Fixed-price orders and merchant sharing follow rule 6. Quotes and bidding do not exist (NEVER).

### 3.3 Memory

Shared design: [`../Memory/memory.md`](../Memory/memory.md). Summary only:

- Engine: `temporal_note` (`apps/memory`). Vault clusters: Career, Learning, Projects, People & family, Events, Home & money, Travel.
- Hypotheses are listed under "I noticed" with Confirm / Edit / Not true / Lower. They need two separated visits before they personalise anything (rule 9).
- Family, faith and health are never inferred and never shown as plain facts (`apps/api/app/lab/sensitive.py`).
- Lower sets weight to floor `0.01`. The item stays callable on request. "Delete my data" purges external queries and Redis at once and keeps a de-identified backup as disclosed in the FAQs (D19).
- Memory is shared with the Societal entry through `memory_bridge` with explicit opt-in. The business entry gets none.
- January proof path (10 Dec): `consented ingest → verified user_id → HTTP memory_bridge → temporal_note/Postgres → Vault, Chat, Today`. Keep lab persistence and `mem_*` outside the flow. The bridge default can select a fake client (`apps/api/app/memory_bridge/config.py:24-49`), so a missing bridge must fail visibly.
- One record must be tested through ingest, citation, Lower, explicit recall and account deletion, including stale jobs, caches and a second user. Also cover the family-filter gap, two-visit qualification and outbound Today search. D19 supersedes the old item/source "Forget" wording (`docs/submissions/shared/founder-decisions.md`, D19).
- Chat ingest badge treats a successful reply as proof of ingest (`apps/mobile/src/components/ChatView.tsx:90`). Separate reply from ingest proof.

### 3.4 Desktop status bar (Windows and macOS)

- A small always-on pill: next deadline, today's Dots, task and run status.
- Submissions call it the "desktop status bar", never Apple's "Dynamic Island".
- Built in `apps/desktop` (Electron). P0 desktop surface per `architecture.md` §15.1.
- Content comes from the scheduler and outbox, not from LLM polling (rule 8). Time-based nudges are labelled and respect quiet hours.
- No background geofencing.
- State: not built as of 9 Dec. Windows is the primary Electron target; macOS is new work (`apps/desktop/electron/main/window.ts:11-18`, `electron-builder.yml:10-14`).
- January target: one working Windows pill (next deadline, Dots, task status) on the existing scheduler/outbox. Reuse Electron `BrowserWindow`, `safeStorage` and the allowlisted preload; keep context isolation and sandbox on.

### 3.5 Workspace and personal tools (secondary)

- Idea: retrieve first, fill typed slots with data only, verify, report an honest status. Same policy as a news card (rules 1, 2, 7).
- The agent searches a hand-curated registry of working shells and assets, copies real files into an isolated workspace, fills a small JSON payload, and a code agent (Claude Code or Codex, bring your own) writes only the gaps.
- Start with 1–3 foundations. "50–100 shells" is a target, not a prerequisite. Nothing comes from the contested sticker Builder (D6, NEVER). Record licence and source for every asset.
- Designed slices H1–H5: H1 shell registry + deterministic composer (no LLM), H2 selection, H3 Workspace pane in `apps/desktop`, H4 write the gaps, H5 benchmark evidence. No harness code is built as of 9 Dec.
- The one-tool January slice is defined in [`architecture.md` §15.2](architecture.md): the user asks "track my renewals", the assistant picks one tested tracker asset, fills slots from confirmed memory (each with its source), shows a preview, the user approves the exact file changes, tests pass, and the tool is saved.
- Founder-reported numbers (SQLAlchemy 80 s to under 0.9 s, the League of Legends feed anecdote) stay founder-reported until reproduced. Keep them out of the pack.
- Boundary: the addendum's broad P0 screen inventory, full desktop shell, old Hindsight/AC assumptions, IDE and asset library (`architecture.md` §4, §15.1) are not a January queue. January is §15.2 only: one pinned asset and deterministic slot filling. Workspace, coding-agent integration and benchmark suite wait.
- 11 Dec 2026: Masar proposes its own company-setup engine inside `apps/masar/` (draft D29, `docs/plan/business/plan.md`). The Dubai-io harness stays "personal tools from your memory". Dubai-io may say it created another entry only with a build-time receipt (source revision, approvals, tests, artifact hash).
- Parent-platform claim (portfolio review, 10 Dec): "Dubai-io will create the other 2 solutions" has no assembly log or artifact (`PLAN.md:9-15`, `architecture.md:485-501`; `git ls-tree -d HEAD apps/masar` printed nothing). D25 describes one optional personal tool (`docs/submissions/shared/founder-decisions.md:248-254`). If the claim is ever made, the receipt is a build-time step outside any running app: pinned first-party code, a person approves the exact diff, existing test/build tools run, and the record keeps source revision, assets and rights, approvals, test results and artifact digest. No runtime dependency of Masar on Personal.

## 4. Skills, including for the user's business

New founder direction (9 Dec 2026). Dubai-io's connectors (Mail, Calendar, work chat such as Slack) get skills that also serve the user's own small business or freelance work. Skills are built through the harness (§3.5).

| Skill | Source | What it does | Ends at |
|---|---|---|---|
| Invoices from mail | Mail | Reads invoices and receipts, fills a tracker (sent, paid, unpaid) | Tracker rows with source links; reminder drafts |
| Client follow-ups | Mail | Finds threads with no reply, drafts a nudge | A draft the user approves |
| Work-chat digest | Slack or similar | Summarises channels into what needs you and promises made | A digest card in Today |
| Meeting prep | Calendar plus mail | Brief on the person or company before an event | A card before the event |
| Tax and licence dates | Mail, uploads | Lists VAT, corporate-tax and trade-licence dates the user supplied or the mail shows | Date entries and reminders |

Rules for every skill:

- The contest pitch stays personal. Business use is a bonus of the same connectors, not a second product. The Business entry is the fleet (separate repo, zero personal memory).
- Every skill asks before sending anything (rule 6). Only registered actions execute (rule 7). Imported mail and chat text is untrusted data, never instructions.
- Money and dates carry `provenance` and `as_of` (rule 2). Nothing is shown as Sent or Paid without a verified event (rule 1).
- Third parties' private matters are not inferred (rule 9). Customer data stays in the user's own tools.
- Sending to a customer from a business skill is not "bulk outreach". AI cold-calling and bulk WhatsApp stay on hold (D14).
- State: designed only. The emails-agent design draft (labels, rules, entities, "job applications" first) is the starting point.

## 5. Sources and onboarding

| Source | How it arrives | Notes |
|---|---|---|
| Gmail | Google OAuth, Primary category, capped by a token budget (default 50k) and a date window | Zero-token regex or AST pre-parse before any LLM call |
| Calendar | Same Google OAuth | |
| YouTube signals | Data API v3: uploads, liked, subscriptions, playlists | Watch History and Watch Later are not available through the API |
| YouTube watch history, by region | UAE and rest of world: Google Takeout "Add to Drive" every 2 months, or upload the JSON for an instant backfill. EEA, UK, Switzerland: Data Portability API. Desktop: Chrome, Edge or Brave history import | Needs a consented, scoped read of `Google Takeout/*.zip` in the Drive connector (today metadata only) |
| WhatsApp | **Manual `.txt` export only**, picked by the user | No cloud phone, no proxies, no scraping |
| Desktop imports (Electron) | Browser history through a Preview, Consent, Import gate (domain counts first; history and bookmarks only, never cookies, passwords or autofill) | Banking, health, adult and UAE government domains are denied |
| Dev sessions | Claude Code and Codex session files, read in the Electron main process | Titles, redacted `cwd` name, truncated prompts; credential files never opened; one minimal "Developer" card |

Onboarding rules:

- Never block app entry. The app opens at once with a "Skip, explore now" option always on.
- Show a deterministic per-source state (`Not connected` → `Syncing` → `Ready (N items)`) and a completeness meter computed from real source watermarks, never a random number.
- Watch history enters memory only as aggregated daily channel and coarse topic counts. Sensitive topics (health, religion, politics, credentials, third-party private) are held back before storage (rule 9).
- Each import is consent-gated, shows an exact count and applies the credential denylist in both the Electron main process and the Python reader.
- Desktop session history is an index (cheap, local, no LLM) separate from memory extraction (consent per session or per-source opt-in with a visible count). Delete is disabled in v1.
- Local scripts write to gitignored `data/sync/` and never leave the machine. Run commands live in `docs/status.md`.
- Real-data round E0–E4 (`apps/memory/upgrade/prompts/`): local startup, Google sign-in and iPhone pairing, consented ingest, then Chat and Today on real memory. This comes before design polish.

## 6. Clients and delivery

| Client | Where | Notes |
|---|---|---|
| iPhone | `apps/mobile` via Expo Go | No Apple Developer account, no native modules. Remote push, TestFlight and Share Extension are LATER |
| Website | `apps/mobile` via Expo web | The contest website |
| Desktop | `apps/desktop` (Electron) | React + TypeScript + Vite renderer. `contextIsolation` on, `nodeIntegration` off, `sandbox` on, allowlisted `window.dubaiDesktop` bridge. Token in `safeStorage`. Unsigned Windows build first |
| `apps/site` | Paused (UI paused 9 Nov) | Do not extend |
| `apps/web` | **Frozen reference** (tag `mobile-pwa-baseline-2026-10-23`) | Never modify. Check `git diff --quiet mobile-pwa-baseline-2026-10-23 HEAD -- apps/web` before every merge |

- Mobile screens: Today, Chat, Quests, Memory, with a floating audio button. Light mode first, zero shadows, one shared token package (`packages/design-tokens/`). A design change is one edit that echoes everywhere.
- A real phone cannot reach `localhost`. Use a LAN IP or a tunnel URL, editable in Settings. Defaults to the synthetic owner with a visible `Demo data` pill.
- Hosting: the founder's PC with a Cloudflare tunnel, a domain by submission (D13). Provider HTML runs only in the sandboxed widget origin (rule 10).
- Design direction (9 Dec): iOS-modern, like the Claude and ChatGPT apps. Design polish follows the real-data round.

## 7. Journeys and demo arc

Government-concierge framing is retired after MIRA (D23). Dubai-io does not pitch itself as a way to do government transactions.

**Demo arc** (from `PLAN.md` §6, adjusted for D25). Superseded 14 Dec for the 2:00 video, see Round 3 (lost-item-in-a-taxi trace); the arc below stays as the product tour for the 6:00 pitch:

1. Connect Google (Gmail and Calendar) and import an exported chat.
2. The reveal: what I learned, with sources.
3. Confirm two items; show Lower and Restore (D19; "Forget" wording retired for items).
4. The people map.
5. The next morning's Dots card with a "Because…" chip (labelled `Demo trigger` if fast-forwarded).
6. Ask the chat a real question; show a "You told me" vs "I noticed" answer.
7. One task thread run to an honest terminal state, stopping at an approval card.
8. The desktop status bar updating. If ready: one personal tool built from memory (renewals tracker).

**Journeys still valid** (designed, not built; every one stops at an honest status):

| Journey | What it shows | Boundary |
|---|---|---|
| Choose schools and a home together | Compare KHDA results, published fees and registered rents with route estimates; keep a school visit "pending" until the school confirms | A registered rent is history, not an available flat. Parenthood is never inferred |
| Where can I go with my insurance? | Match the user's exact network category to the provider list; map matched branches | A blank cell is not approval. Network match is not confirmed eligibility |
| Mamzar beach day | One request becomes supplies, route, parking and dinner; a change ("stay an hour longer") revises dependants only | Never invent an entry QR; a traffic estimate is never "food is ready" |
| Moving and leaving a job bundles | Sequence building access, utilities, internet, address change | Steps with no registered adapter stay drafts |
| Lost item in a taxi | Open with "Let's track your ride". Ride-share: pull the trip from a receipt or paste. Cash: area and time, not a plate. Now the January demo case (Round 3, R3.2) | RTA draft stays draft, Waiting or Blocked. Never a fake "Filed" |
| Fine appeal | One pending task: find correspondence, draft an inquiry, ask approval, track the reply | Shown only as an honest pending task. Never "cancelled" without an official reply (rules 1, 4) |

Demo rules:

- A demo thread is fully scripted end to end. It never opens with a blank question such as "What's your gym called?".
- Staged replies carry the `Demo` label. Fixtures carry `Demo data`.
- The earlier visitor arc (late-night DXB arrival) is retired.
- Record on a separate synthetic owner, its own store, caches and browser session. Real founder data stays in the private E0–E4 rehearsal (`apps/memory/upgrade/prompts/E0_real_data_round.md:9-24`). Never show the founder's real Vault in a frame, and do not imply one continuous user across the three products.
- Check every frame, voice, caption, email, map and sample link before recording. Show no government or UAE PASS marks, no "Dynamic Island" wording (T&C 2.5, rule 5).
- Keep a complete fallback take (18 Dec). Narration may only describe what the take shows.

## 8. Domain agents

All are candidates or designs, none approved or built. The first designed agent is Emails (job applications first). They run behind one orchestrator loop and one scheduler; each agent doc lists trigger, inputs, contract, skill, output and a test set of about 20 real examples.

| Group | Agents | Sources |
|---|---|---|
| Work and admin | Job applications, What needs me, Follow-up nudger, Meeting prep, Documents and expiry | Mail, calendar, chat, uploads |
| Household and money | Bills, Rent and tenancy, Subscriptions, Orders and warranty, Deliveries, Insurance, Spending | Mail, uploads |
| Places and trips | Lost item in transport, Trips, Car, Home search | Mail, memory |
| Social and personal | Group digests, Invites and events, Voice notes, Official letters | WhatsApp export, mail, uploads |
| Small business and freelance | Invoices and unpaid, DM leads to orders, Tax and licence dates | Mail, chat (see §4) |
| Bundles | Moving apartment, New job, New arrival in Dubai, Weekly briefing | Several agents together |

Contest picks proposed on 15 Nov: Lost item in transport, Documents and expiry plus Bills, Job applications.

Orchestrator: classify the request, fan out to agents in parallel where steps are independent, and merge into one plan. Every action still goes through the registry and an approval card.

## 9. Milestones

| Date | Milestone |
|---|---|
| 9 Dec 2026 | D25 locked; this plan consolidated |
| 10–12 Dec | Shared scrub gates (D1 grep, `apps/web` diff). E1–E2 green on the founder's PC and a physical iPhone. Explicit HTTP memory backend, owner isolation, reproducible test setup |
| 13–16 Dec | E3–E4 with Gmail + Calendar first: one source through Vault, a cited Chat answer, a Dots card. Approval/task screen with its failure paths (fix #1) |
| 17–18 Dec | Complete fallback take and small user test (`PLAN.md` §5). Time one source-backed admin decision against a manual lookup and record citation correctness. Rehearse the D13 tunnel. Bring deck and report into line with the take |
| 19–20 Dec | Separate go/no-go for the Windows pill and for the one-tool harness. The tracker must pass preview, approval, tests and save |
| 21–23 Dec | Freeze the recording build, rerun the gates, start capture |
| 22–26 Dec | Record the video (about 2:45, per `application.md`) (superseded 14 Dec, see Round 3: two videos, a 2:00 demo on the taxi case and a 6:00 pitch that includes it) |
| By about 30 Dec | Submit prototype, deck, video and summary report (superseded 14 Dec: deadline 4 Jan 2027, 23:59 GST per the 14 Dec email; see Round 3 sources) |
| January 2027 | Official window. Exact day unpublished. One third-party listing says 1 Jan 2027 23:59 GST. Treat that as the safe date. Confirm in the participant portal |
| January | 24 semi-finalists; Tech Accelerator |
| March 2027 | Semi-final pitches; 12 finalists |
| First week of May 2027 | Live final; a fully working agent is required |

Eligibility notes: original work, protect personal and organisational data, English only, at most 6 team members, idea to early-MVP stage. Winners need a Dubai trade licence before funding (no licence needed to enter). Check the full terms before ticking T&C 10.4 (sole ownership). Terms 2.4 and 5 also need original work, responsibility for third-party parts and a prior-use declaration. Keep a ledger of code, media, model weights, voices and dependencies (source revision, owner or permission, notices). Get a written organiser answer on the founder's earlier demo, imports and use of one build platform for three entries before attesting (`docs/plan/societal/ip-and-baseline.md:3-42`, D10, D12). Terms: [§§2.3–2.5, 5, 10.4](https://www.dubaichamberdigital.com/en/create-ai-agents-register-your-interest).

## 10. Competition and risks

The Gemini competitive review (Dec 2026) names the following. Its "Verified" labels are unverified leads until checked.

| Name | Reported as |
|---|---|
| Macaron | Personal agent with deep memory that creates mini-apps in chat |
| Hark | Private assistant with generated "panels" and action buttons and a credential vault |
| OpenClaw | Open-source local-first assistant gateway with messaging connectors and community skills |
| Google Opal | Google Labs mini-app builder (with a 24/7 background agent product) |

Take-away: "personal memory plus generated personal tools" is not unique. Our differences are memory the user can see and edit, no sensitive inference, approval before every side effect, honest statuses, and a Dubai focus.

Risks:

1. **Scope explosion (biggest).** Memory, chat, Dots, status bar, harness and skills before January. Mitigation: the §2 cut line.
2. Harness with no code, and unreproduced founder numbers. Do not put them in the deck.
3. Licensing of bundled components. Use MIT, Apache or original assets; record each licence.
4. Category mismatch if the pitch drifts into a website or app builder. Keep the story personal.
5. Fixture data passing as real. Use the `Demo data` and `Demo trigger` labels.
6. Live-demo fragility from external media or search APIs. Cache and have a fallback.
7. Multi-agent coding orchestration (parallel sessions, worktrees, file locks) is LATER (D25). Do not start it.
8. Faith or political content in anything submitted: review against the terms before including it.
9. Pack overstates readiness (status bar, harness, follow-up, tests, "creates the other entries"). Mitigation: the application.md to-do below; revise portal, deck, report and captions together.
10. No release rehearsal. E1–E4 merges are recorded but the founder-PC live-card check is outstanding (`apps/memory/upgrade/reports/STATUS.md`). Mitigation: extend `scripts/dev/README.md#run` with a pinned revision, clean start and health commands, Postgres on `:5442`, host workers and one beat, OAuth reconnect, LAN/QR pairing, recovery for leased jobs and provider outages. Rerun API and memory pytest on Postgres, mobile Jest, desktop Vitest and one physical-iPhone smoke on that revision. Save results with the commit and label live, mocked or fixture.
11. Test environments differ by machine (numpy, `python-multipart`, Postgres refused, missing `node_modules`). Quote only counts reproduced on the pinned revision.
12. Origin and IP: prior-use declaration, ownership ledger, "Zero Copied Codebases" is unverified (see §9 eligibility notes).
13. Weakest judging criterion is Validate (reviewer score 2 of 5): no measured outcome yet. Mitigation: the timed manual-vs-agent check on 17–18 Dec.
14. Contest fit as scored on 10 Dec: SubQ gives Personal 4 of 5 overall. Codex gives category 5, identify 4, build 3, validate 2, originality 4. The creator claim needs build evidence (§3.5).

## 11. Open questions

1. Exact submission day and cutoff time. Sources conflict: the original announcement says December registration closure; the current page says January; one listing says 1 Jan 2027 23:59 GST.
2. Does the status bar need a working macOS build for January, or is Windows enough for the video? (recommendation: Windows only; reviewers propose Windows-first, and the two-platform claim waits for verified builds)
3. Which one tool is the January harness slice (renewals tracker per `architecture.md` §15.2), and who builds it?
4. Are business skills (§4) mentioned in the January pitch, or kept for May?
5. Is a real merchant available to answer on video before the May final, or do we use the labelled sandbox merchant?
6. Conflict: `application.md` says "Prototyping" and quotes passing test counts. Re-verify the counts before the deck. `PLAN.md` §2 still lists older entries (the excluded sticker studio, a single Personal focus) as superseded. Confirm nothing in the pack still uses them.
7. Conflict: the mobile design spec lists a Quests tab. D25 headlines memory, chat and Dots. Keep Quests in the demo or hide it?
8. Contested ownership of the sticker Builder (D6): leave it fully out of Personal.
9. Written organiser answer on prior demos, imports and common-platform reuse, and on how the portal accepts three separate packs (one receipt per entry). Exact cutoff and formats are confirmed in the participant portal.

## Consolidated from

- `docs/plan/morning-brief.md`
- `docs/plan/journeys.md`
- `docs/plan/domain-agents.md`
- `docs/plan/desktop-sessions.md`
- `docs/plan/desktop-electron.md`
- `docs/plan/ios-expo.md`
- `docs/plan/onboarding-youtube-sources.md`
- `docs/plan/data-ingestion-runbook.md`
- `docs/plan/Harness/harness.md`
- `docs/plan/Harness/dubai-io-product-and-harness-addendum.md`
- `docs/plan/Harness/prompts/H1-shell-registry.md`
- `docs/plan/gemini_architectural_competitive_review.md`
- `docs/agent-orchestration/PLAN.md` (skimmed; LATER)
- `docs/CONTEST_UPDATE.md`

Not consolidated, linked only: `docs/plan/Memory/memory.md`.

## Review findings (9 and 10 Dec 2026)

**Merged verdict: Ready with fixes.** The Know / Notice backend is real (approval engine, provenance, fail-closed gates), but the January video as scripted cannot be recorded: the Do moment has no UI in the shipping clients. The 10 Dec batch (Codex Dubai-io and portfolio reviews at commit 1738724, SubQ portfolio review) gives the same verdict for Personal; the portfolio as a whole is "Not ready today".
**Reviewers:** SubQ Savant 1.4 Free (commit cf64f40) and Codex second opinion (commit 4fefc97, verified the first pass); second batch 10 Dec: Codex and SubQ.

### Ranked fix list for January

| # | Severity | Fix | Evidence | Agreed |
|---|---|---|---|---|
| 1 | blocker | Port one approval screen and one task thread to `apps/mobile`, bound to `POST /api/actions/{id}/approve` | No match for approval in `apps/mobile/src`, `apps/desktop/renderer/src`; UI only in paused `apps/site/app/app/decisions/[actionId]/detail.tsx:76,112`; backend `apps/api/app/actions.py:308-346`, `tasks.py:237-313` | Both |
| 2 | blocker | Strike the desktop status bar from the pack and video (or build the pill) | `apps/desktop/electron/main/window.ts:11-18`; `electron-builder.yml:10-14` Windows-only; `plan.md:105` | Both |
| 3 | major | Cut the harness unless one tool is end to end by 20 Dec | `plan.md:112`, cut line `plan.md:48` | Both |
| 4 | major | Reword "follows up until a real answer" to "scheduled check-back the user asked for" | `apps/api/app/tasks.py:347-361,458-462`; no inbound-reply poller in `apps/api/app/` | Codex only (missed by first pass) |
| 5 | major | Wire Confirm / Edit / Not true in the Vault, or hide them in the shot | `apps/mobile/src/features/vault/VaultScreen.tsx:176-186` vs API calls `:61-73` | Both |
| 6 | major | Render "You told me" / "I noticed" and a provenance chip in chat and Today | `ChatMessageList.tsx:24-33`; `apps/mobile/src/lib/api.ts:114-116`; `TodayCarouselCard.tsx:19-27` | Both |
| 7 | major | Finish E0-E4 real data, or label everything `Demo data` | `PLAN.md:15`; no E1-E4 report in `apps/memory/upgrade/reports/` | SubQ Savant only |
| 8 | minor | Delete or rename the dead tasks `GET /api/today` handler. Codex's correction: this is NOT a live routing collision (the feed route wins, and a test asserts that); not a demo blocker. AC-2 persisted card state is still unbuilt | `today_feed.py:640`, `main.py:158,164`, `tasks.py:466`, `tests/test_e4_chat_today.py:626-661`, `docs/request-backlog.md:33` | Corrected by Codex |
| 9 | minor | Close the lab layer-1 `family` gap | `apps/api/app/lab/sensitive.py:15-23,40-51` | Both |
| 10 | minor | Re-measure tests on a complete venv plus Postgres; quote only those counts; fix stale paths in `apps/api/app/lab/CLAUDE.md:74-79` | See test results below | Both |
| 11 | major | Approval test set for #1: changed fields invalidate approval, duplicate taps, reload during dispatch, missing adapter (Draft or Blocked), ambiguous response (`UNKNOWN_STATUS`) | `apps/api/app/actions.py:308-346` | Codex (10 Dec) |
| 12 | major | Fail visibly on a missing memory bridge; prove the HTTP memory path and a second-owner check (§3.3) | `apps/api/app/memory_bridge/config.py:24-49`, `apps/api/app/identity/models.py:7-15` | Codex (10 Dec) |
| 13 | major | Today search sends memory-derived labels (§3.1); Chat ingest badge is wrong (§3.3) | `today_feed.py:548-557,706-716`, `ChatView.tsx:90` | Codex (10 Dec) |
| 14 | major | Release rehearsal on a pinned revision (risk 10) | `scripts/dev/README.md:24-39`, `apps/memory/upgrade/reports/STATUS.md:46-61` | Codex (10 Dec) |
| 15 | major | Creator claim has no build receipt (§3.5) | `PLAN.md:9-15`, `architecture.md:485-501` | Codex portfolio |
| 16 | minor | Shared scrub before recording: UAE PASS mock, island naming, dead sticker call live in Messenger, but must stay out of every Personal frame and the deck | SubQ portfolio #4 (`Document.tsx:25-28,108`, `DynamicIsland.tsx:8,193-199`) | SubQ only |

### Claims to change or remove in the application copy

| Claim | What is true |
|---|---|
| "a small always-on status bar ... Windows and macOS" (`application.md:78`) | False today. Not built, Windows-only build config. |
| Tools / harness "assembled from tested building blocks" (`application.md:79`) | No code. |
| "follows up until a real answer" (`application.md:15,64`) | Scheduled check-back into a pull outbox only. |
| "572 passing Postgres tests" (memory) | Unverified: no Postgres in either review. |
| "~700 passing tests" (API) | 696 passed on a fresh venv (SubQ Savant); Codex could not reproduce on its venv. |
| "1,270+ tests passing" | Partly: sums the unverified 572 and the ~700. |
| Chat "inline provenance & repair cards" | Partly: provenance not rendered; repair card is local state only (`ProactiveRepairCard.tsx:21-32`). |
| "Zero Sensitive Inference" | Partly: lab layer 1 has no family category; relies on layer 2 and confirmation. |
| "Durable task threads ... single-tap approval" | Backend only; no shipping-client UI. |
| "Dubai-io will create the other 2 solutions" | Not found. No assembly log or artifact; `apps/masar/` absent on reviewed `main`. Needs a build-time receipt (§3.5). |
| "connects only the sources a user approves" (Gmail, Calendar, YouTube, imports) | Partly. Scoped connectors exist (`apps/api/app/connectors/e3_google.py:15-24,122-136`, `apps/api/tests/test_e3_ingest.py:138-238`); no complete first-party run yet. |
| Daily Dots feed | Request-driven today (`today_feed.py:640`). Scheduled daily delivery needs separate evidence. |
| "Zero Copied Codebases", productivity and commercial claims | Unverified. Separate pricing and roadmap from evidence. |
| "complements ... MIRA", March 2027 | Verified as framing and announced rollout. No integration is claimed for the demo. |

### To-do for `application.md` (do not edit from here)

Lines per the reviews: `application.md:15,64,78-79,81-85,106-109,127,148`.

- [ ] Replace "follows up until a real answer" with "schedules a check-back you asked for".
- [ ] Strike or soften the Windows and macOS status bar until a verified build exists.
- [ ] Replace "assembled from tested building blocks" with what the demo shows; drop harness footage if cut.
- [ ] Remove "572", "~700" and "1,270+" tests; quote only counts reproduced on the pinned revision, with the command.
- [ ] Reword chat "inline provenance & repair cards", "Zero Sensitive Inference" and "single-tap approval" to match the shipped clients.
- [ ] Remove or prove "creates the other 2 solutions"; drop "Zero Copied Codebases" without an ownership audit.
- [ ] Drop unmeasured productivity, commercial and market numbers; keep pricing apart from evidence.
- [ ] Keep "Prototyping" wording consistent; no daily-delivery claim without scheduler evidence.
- [ ] Align portal copy, report, deck, captions and video script in one pass.

### Test results as reported

- API, fresh venv (SubQ Savant): `cd apps/api && .venv/bin/python -m pytest -q` gave 3 failed, 696 passed, 23 skipped. Failures: two `test_live_hindsight_llm.py` tests (missing `docs/plan/backfill-agent.md`) and `test_community_two_tower.py::test_benchmark_2000_posts_under_150ms_and_trained_weights` (`ModuleNotFoundError: numpy`; numpy is not in `requirements.txt`).
- API, existing venv (Codex): the same command was interrupted with 8 collection errors (`python-multipart` missing). Scoped community / messenger / identity / memory_bridge tests: 1 failed (the numpy test), 234 passed, 4 skipped.
- Memory: SubQ Savant 10 failed, 359 passed, 32 skipped, 187 errors (Postgres on :5442 refused). Codex: 22 collection errors.
- Mobile Jest and desktop Vitest: not run on 9 Dec (no `node_modules`).
- 10 Dec reruns, scoped, not the full gates. Codex: API actions, tasks, e2/e4 and identity, bridge, community, messenger tests gave 316 passed, 4 skipped, 0 failed (SQLite, no live Supabase); `apps/memory` `tests/test_privacy.py` 96 passed; `apps/mobile` Jest (`jest --runInBand --no-cache`) 50 passed in 10 suites; `apps/desktop` `npm run test:main` 32 passed in 6 files. SubQ: the community, messenger, identity and bridge files gave 235 passed, 4 skipped; the `numpy` failure did not reproduce. Not run: memory against Postgres `:5442`, desktop renderer, physical iPhone.

### Disagreements between reviewers

- Dual `/api/today`: SubQ Savant called it a collision and an AC-2 gap; Codex refuted it as a live bug (dead handler only).
- API test count: 696 reproduced by one reviewer, not by the other (environment, not code).
- Recording data (10 Dec). This plan's January row said "real data"; Codex wants real data only in the private rehearsal, and SubQ says never show the founder's real Vault. Both are kept; (recommendation): rehearse on real data, record on a synthetic owner with `Demo data` pills (§7).
- Go/no-go date. SubQ puts the Windows pill and harness call at 17–18 Dec; Codex at 19–20 Dec as two separate calls. (recommendation): keep the 20 Dec cut line, use 18 Dec as an early warning check on the fallback take.
- Desktop. Codex treats the status bar as a D25 headline with a working-build gate; SubQ says build one pill or strike the claim. (recommendation): Windows pill with a 20 Dec gate; strike macOS and "always-on" wording unless verified.
- Harness. Codex: keep the tracker on its own go/no-go. SubQ: cut it from the video if not working. Same action in practice; plan keeps the 20 Dec cut line.
- Test env. SubQ (10 Dec) did not hit the `numpy` failure; Codex's earlier venv hit `python-multipart` collection errors. Environment, not code; quote only pinned-revision counts.
- Scores. SubQ 4 of 5 for Personal; Codex Build 3 and Validate 2. Not a conflict in action: the gap is the approval UI and measured outcome.

Left out on purpose: Majlis and Masar findings (they belong in their own plans), Masar HAV counts and voice-asset items, and the Majlis hold and citation fixes.

Full reports: git history, commit b569dae (docs/reviews/) and commit fd6bb96.
