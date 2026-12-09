# Dubai-io (Personal entry) — Plan

Status: consolidated 9 Dec 2026 (D25)

Older docs live in git tag `archive/docs-2026-12-09` (`git show archive/docs-2026-12-09:<path>`). Paths are listed in the footer.

Authority order: root `CLAUDE.md` rules 1–10 → `PLAN.md` §0–§3 → `docs/submissions/shared/founder-decisions.md` (D25 > D24 > D23) → this file. Where this file says "designed" or "proposed", nothing is claimed as built. Build state lives in `docs/status.md`.

Related files:

- Submission pack (portal copy, deck, video script): [`application.md`](application.md)
- Founder's harness addendum and its 9 Dec review (§15): [`architecture.md`](architecture.md)
- Shared memory design (not consolidated here): [`../Memory/memory.md`](../Memory/memory.md)

## 1. What Dubai-io is

Dubai-io is a personal AI agent for people who live and work in Dubai. Entry: **Best Personal AI Agent**. The contest asks for agents that help "daily life, productivity, personal decision-making".

- It gets to know you from sources you connect (Gmail, Calendar, YouTube, chats you export). It shows what it learned as evidence you can confirm, edit or forget.
- Each day it brings a few things matched to where you are heading (the "Dots" feed).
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
| Memory (`temporal_note`): connect, reveal, confirm, forget, Vault | Shown, on real data from the E0–E4 round | Polished; more sources |
| Chat grounded in memory, with "You told me" vs "I noticed" | Shown | More connectors; voice only if honest |
| Daily Dots feed (Today) | Shown, with "Because…" chips; any non-user trigger labelled `Demo trigger` | Scheduled delivery; richer sources |
| Desktop status bar (Windows and macOS) | Shown only if working; otherwise a clearly labelled mock | Working on both |
| Task thread to an honest terminal state | One thread (draft, Waiting, Blocked or `UNKNOWN_STATUS`) | More registered actions |
| Harness / personal tools | Shown only if ONE tool works end to end by about 20 Dec (§3.5) | More tested assets, Workspace pane, preview |
| Skills for the user's own business (§4) | Not in the January video; may appear as one line | A small set built through the harness |
| Coding-session orchestration, shell library, parallel sessions | LATER (D25) | LATER unless the founder reopens it |

Finalists must show a fully working agent live, not an MVP (`PLAN.md` §5). Plan the May demo on real data, not fixtures.

Cut line: if 20 Dec passes without one tool working, the January video drops the harness and nothing else changes.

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
- Public news is cached and shared across users. Private profile, ranking, feedback and delivery history stay per user. No user identifiers, raw queries or memory rows go to a search provider.
- Retrieval: subject filter + Postgres full-text + pgvector, merged by reciprocal rank fusion. Score: 35% relevance, 25% affinity, 20% freshness, 15% source quality, 5% novelty. Freshness, permission and evidence are eligibility checks first. A large profile weight cannot make an old or unverified story eligible.
- Providers proposed: Tavily (primary), SerpApi Google News (fallback), approved RSS. Provider terms and publisher rights are checked per source. Start with metadata and original short summaries only.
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

### 3.4 Desktop status bar (Windows and macOS)

- A small always-on pill: next deadline, today's Dots, task and run status.
- Submissions call it the "desktop status bar", never Apple's "Dynamic Island".
- Built in `apps/desktop` (Electron). P0 desktop surface per `architecture.md` §15.1.
- Content comes from the scheduler and outbox, not from LLM polling (rule 8). Time-based nudges are labelled and respect quiet hours.
- No background geofencing.
- State: not built as of 9 Dec. Windows is the primary Electron target; macOS is new work.

### 3.5 Workspace and personal tools (secondary)

- Idea: retrieve first, fill typed slots with data only, verify, report an honest status. Same policy as a news card (rules 1, 2, 7).
- The agent searches a hand-curated registry of working shells and assets, copies real files into an isolated workspace, fills a small JSON payload, and a code agent (Claude Code or Codex, bring your own) writes only the gaps.
- Start with 1–3 foundations. "50–100 shells" is a target, not a prerequisite. Nothing comes from the contested sticker Builder (D6, NEVER). Record licence and source for every asset.
- Designed slices H1–H5: H1 shell registry + deterministic composer (no LLM), H2 selection, H3 Workspace pane in `apps/desktop`, H4 write the gaps, H5 benchmark evidence. No harness code is built as of 9 Dec.
- The one-tool January slice is defined in [`architecture.md` §15.2](architecture.md): the user asks "track my renewals", the assistant picks one tested tracker asset, fills slots from confirmed memory (each with its source), shows a preview, the user approves the exact file changes, tests pass, and the tool is saved.
- Founder-reported numbers (SQLAlchemy 80 s to under 0.9 s, the League of Legends feed anecdote) stay founder-reported until reproduced.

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

**Demo arc** (from `PLAN.md` §6, adjusted for D25):

1. Connect Google (Gmail and Calendar) and import an exported chat.
2. The reveal: what I learned, with sources.
3. Confirm two items; show Lower and Forget.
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
| Lost item in a taxi | Open with "Let's track your ride". Ride-share: pull the trip from a receipt or paste. Cash: area and time, not a plate | RTA draft stays draft, Waiting or Blocked. Never a fake "Filed" |
| Fine appeal | One pending task: find correspondence, draft an inquiry, ask approval, track the reply | Shown only as an honest pending task. Never "cancelled" without an official reply (rules 1, 4) |

Demo rules:

- A demo thread is fully scripted end to end. It never opens with a blank question such as "What's your gym called?".
- Staged replies carry the `Demo` label. Fixtures carry `Demo data`.
- The earlier visitor arc (late-night DXB arrival) is retired.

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
| 9 Dec 2026 (today) | D25 locked; this plan consolidated |
| By about 20 Dec | Decide whether the one-tool harness slice works. If not, the January video omits it |
| 18 Dec | Internal target for deck, video, hosting or tunnel and a small user test (`PLAN.md` §5) |
| 22–26 Dec | Record the video (about 2:45, per `application.md`) |
| By about 30 Dec | Submit prototype, deck, video and summary report |
| January 2027 | Official window. Exact day unpublished. One third-party listing says 1 Jan 2027 23:59 GST. Treat that as the safe date. Confirm in the participant portal |
| January | 24 semi-finalists; Tech Accelerator |
| March 2027 | Semi-final pitches; 12 finalists |
| First week of May 2027 | Live final; a fully working agent is required |

Eligibility notes: original work, protect personal and organisational data, English only, at most 6 team members, idea to early-MVP stage. Winners need a Dubai trade licence before funding (no licence needed to enter). Check the full terms before ticking T&C 10.4 (sole ownership).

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

## 11. Open questions

1. Exact submission day and cutoff time. Sources conflict: the original announcement says December registration closure; the current page says January; one listing says 1 Jan 2027 23:59 GST.
2. Does the status bar need a working macOS build for January, or is Windows enough for the video?
3. Which one tool is the January harness slice (renewals tracker per `architecture.md` §15.2), and who builds it?
4. Are business skills (§4) mentioned in the January pitch, or kept for May?
5. Is a real merchant available to answer on video before the May final, or do we use the labelled sandbox merchant?
6. Conflict: `application.md` says "Prototyping" and quotes passing test counts. Re-verify the counts before the deck. `PLAN.md` §2 still lists older entries (the excluded sticker studio, a single Personal focus) as superseded. Confirm nothing in the pack still uses them.
7. Conflict: the mobile design spec lists a Quests tab. D25 headlines memory, chat and Dots. Keep Quests in the demo or hide it?
8. Contested ownership of the sticker Builder (D6): leave it fully out of Personal.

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

## Review findings (9 Dec 2026)

**Merged verdict: Ready with fixes.** The Know / Notice backend is real (approval engine, provenance, fail-closed gates), but the January video as scripted cannot be recorded: the Do moment has no UI in the shipping clients.
**Reviewers:** SubQ Savant 1.4 Free (commit cf64f40) and Codex second opinion (commit 4fefc97, verified the first pass).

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

### Test results as reported

- API, fresh venv (SubQ Savant): `cd apps/api && .venv/bin/python -m pytest -q` gave 3 failed, 696 passed, 23 skipped. Failures: two `test_live_hindsight_llm.py` tests (missing `docs/plan/backfill-agent.md`) and `test_community_two_tower.py::test_benchmark_2000_posts_under_150ms_and_trained_weights` (`ModuleNotFoundError: numpy`; numpy is not in `requirements.txt`).
- API, existing venv (Codex): the same command was interrupted with 8 collection errors (`python-multipart` missing). Scoped community / messenger / identity / memory_bridge tests: 1 failed (the numpy test), 234 passed, 4 skipped.
- Memory: SubQ Savant 10 failed, 359 passed, 32 skipped, 187 errors (Postgres on :5442 refused). Codex: 22 collection errors.
- Mobile Jest and desktop Vitest: not run (no `node_modules`).

### Disagreements between reviewers

- Dual `/api/today`: SubQ Savant called it a collision and an AC-2 gap; Codex refuted it as a live bug (dead handler only).
- API test count: 696 reproduced by one reviewer, not by the other (environment, not code).

Full reports: git history, commit b569dae (docs/reviews/).
