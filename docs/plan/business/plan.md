# Masar plan (Business entry)

**Updated:** 14 Dec 2026, by Claude Opus 5.5 (`claude-opus-5-5`), after D29, D31 and the round-3 expansion
**For:** the founder, the agents that build Masar, and external reviewers
**Status:** D29 and D31 are recorded (`docs/submissions/shared/founder-decisions.md`). Founder, 14 Dec: "just plan all, after build I will review", so the round-3 ideas below are planned in; everything is still a proposal until the founder reviews the build. Code-level plans live in the HAV repo (`Plan/plans/`).
**Labels:** **[Built]** in code today · **[Partly]** · **[New]** not built · **[Unverified]** not checked
**Sources:** round-3 expansions by Muse Max (`docs/reviews/masar-ideas-muse.md`), Astra 6.3 high with GPT-6.2 Sol (`docs/reviews/masar-ideas-sol.md`) and subq-savant-1.4 via OpenCode (`docs/reviews/masar-ideas-subq.md`); all removed after merge, kept in git history. Feature tags like (M#7), (S#1) or (Q#5) name the reviewer's feature number. The 11 Dec company-operations plan is a May option only: `git show ccb06b2:docs/plan/business/plan.md`.

---

## 0. One-page summary

**What Masar is:** an operations agent for a company that delivers from its own warehouses. The agent notices where deliveries are waiting, answers questions in English or Arabic with exact numbers, and proposes which van serves which stops. A manager approves. Warehouse staff stage the load, drivers run the day from their phone with proof of every delivery, and the manager watches the day live. Every change is a proposal a person approves, and every change is audited.

**Headline (D29): agentic composable SQL.** The model never writes SQL. It fills one strict form (a QuerySpec); a deterministic compiler builds the SQL from reviewed parts. The agent uses the same compiled numbers to **notice** problems and **propose** actions, not only to answer. A question outside the form gets an honest "I can't answer that yet" and joins a visible backlog that the `composable-sql` skill works through, one question family at a time.

**Driver app (D31):** today's deliveries, Start journey, Delivered with proof or Not delivered with a reason, location shared only during the journey.

**January spine (both reviewers agree):** compiled answer → checked plan approved by the manager → staged load → driver Start and Delivered with proof → the compiled count moves. Approval before any change, always.

**Category:** Best Business AI Agent. **Deadline:** 4 Jan 2027, 23:59 GST (prototype, deck, 2:00 demo, 6:00 pitch). Internal target: submit 1 Jan.

**Top risks:** 21 days for three build tracks next to two other entries; unfamiliar questions picking the wrong meaning; prior-use eligibility of the HAV code; code split between two machines.

---

## 1. Users and jobs

| User | Job Masar does | January |
|---|---|---|
| Operations manager | Sees the morning card, asks questions, approves plans and re-plans, marks a run Staged or Hold, watches the day | Yes, and acts as dispatcher (one persona) |
| Dispatcher | Imports jobs, prepares plans for a named manager to approve | March (separate role and reviewer grant, S#4) |
| Warehouse staff | Stage the load against the manifest; count returns | Manifest is read by the manager in January; staff role in March (S#5, S#7) |
| Driver | Today's run; Start journey; Delivered with proof; Not delivered with reason; End journey | Yes |
| Executive | Weekly brief from compiled numbers | March (M#8) |
| Customer | Delivery window and change request; doorstep card | March (S#6, M#10) |
| Analyst / viewer | Read-only, personal fields masked by role | Existing |

**What Masar is not (January):** not an ERP or telematics replacement; no customer messaging; never files, pays or registers anything; no bidding or quotes; no individual driver scoring or ranking; no personal-life memory; never another company's name or look ("last-mile delivery driver app" describes the pattern).

**Demo company (synthetic):** *Demo Water Co.*: bottled-water home delivery, 2 warehouses, about 18 vehicles. A `Synthetic data` badge is shown throughout. The fixture is built so the warehouse with the most open deliveries differs from the one with the most late ones, includes an excluded fleet, an empty permitted warehouse, ties, and a Dubai-midnight change (S, January test).

---

## 2. Current state (14 Dec, HAV repo, Windows clone)

| Area | State | Evidence and notes |
|---|---|---|
| Ask: router → 6 specialists → 44 tools → 110 parameterised SQL templates over masked `v_*` views | **[Built]** | HAV `agent/`, `backend/app/sql/`. Templates stay the default path and the rollback |
| QuerySpec stage 1: spec, dates, metric registry, compiler; **fines count and amount only**; not wired into the agent; no depot subject or delivery metric | **[Partly]** | `backend/app/queryspec/` |
| QuerySpec stage 2: executor, read-only adapter, base-table parity oracle | **Missing here** | Commits `92d8f49`, `a25b180` not in this clone; probably on the Mac |
| QuerySpec stage 3: planner (question → spec), `off / shadow / serve` | **[New]** | HAV `fleet_agent_architecture.md` §17.5 |
| `composable-sql` skill | **[Built]**, DB path untested | Contest `.claude/skills/composable-sql/`, 35 tests; its failure log dedupes by wording only (no question-family key yet) |
| Proposal → read-back → confirm, idempotent, fingerprinted; model cannot confirm | **[Built]** | `proposals/service.py` |
| Plan and proposal visibility | **[Built]**, creator/task-owned | `_visible_plan` (`routing/plans.py:818`), `_visible_proposal` (`proposals/service.py:943`): a second persona cannot approve another's draft without a new reviewer grant |
| Routing phase 02: depots, jobs, plans, runs; OSRM matrix; VROOM; checker; API | **[Partly]** | `create_draft` narrows to open jobs at one depot and date (`plans.py:703`); `cancel_plan` cancels a draft or a confirmed plan and reopens its jobs (`plans.py:1392`); `edit_plan` edits drafts only. **The independent checker is not called from `plans.py` or the route API** (tests only). Default matrix provider is `unconfigured_matrix` (`routing/providers.py:74`). `pyvroom` does not import on the Windows PC. Wiring commit `13e135b` missing here |
| Jobs intake | **[New]** | No API creates route jobs: nothing in `backend/app/api/v1/` touches `RouteJob`; jobs exist only from the seed (`routing/seed.py`). Verified 14 Dec (Q, gap 1) |
| Driver binding | **[Partly]** | `RouteRun.driver_beneficiary_id` exists (`models/routing.py:155`); **no driver role** (`authz/policy.py:17`) |
| Statuses | **[Built]** | jobs `open → planned → done / cancelled`; plans `draft → confirmed → cancelled / expired`. No per-stop progress, proof, manifest or positions |
| Stop redaction | **[Partly]** | `routing/redaction.py` treats passenger and VIP/staff-transport stops as private; ordinary residential delivery drops may fall outside it (S, gap 4) |
| Live ops (tracking, ETAs, alerts, re-plan) | **[New]** | Plan file `FLEET_LIVE_OPS_PHASE_03.md` only on the Mac |
| Phone access | **[Built]** | Web dashboard mobile layout over LAN HTTPS (PR #235). Native app dropped (D-78, D-82). A browser phone frame exists for demos (`frontend/src/routes/phone/PhoneFrame.tsx`) |
| Bilingual voice | **[Built] but blocked** | Arabic TTS reference is a real person's sample: scrub |
| `apps/masar/` in the monorepo | **Absent** | D28: import only after the HAV scrub |
| `application.md` copy | **Outdated** | Predates D29/D31; mixes proposed features with readiness and time-saving claims (S, gap 8) |

---

## 3. How it works

### 3.1 Notice: the morning card (M#7 + S#1)

Each morning a deterministic compiled check runs (a watch rule, not an LLM poll). January has one rule: **open deliveries by warehouse against eligible free vans**. It raises a card with numbers rendered by code: "Warehouse B: 14 open deliveries for today, 1 eligible standby van. Review a run?" The card shows the rule's definition, clock and `as_of`. The manager can open it, edit it or dismiss it. More rules (repeat-late stop, capacity crunch, fine cluster, week-over-week failure change) in March.

The same card carries a **driver and vehicle readiness** line (Q#10): each driver picked for today checked for licence validity on the date, reservation overlap and missing run assignment; each vehicle for its blocked reason. It reuses `_check_drivers` (`routing/plans.py:506`) and `availability()` / `blocked_reasons` (`routing/availability.py`), and states each reason and who owns it. January, small.

**"I noticed" chips after an answer (Q#7):** after a compiled answer, code (not the model) checks the result against the same fixed rules, for example idle vans while stops are waiting at that warehouse, and shows a chip with the exact numbers, period and definition plus **Propose a fix**, which drafts a plan action for approval. A noticed fact never changes a status.

### 3.2 Ask: question → QuerySpec → compiled SQL (D29)

1. The planner (local model in LM Studio) fills one strict form. It never sees tables, columns, SQL, ids or resolved dates.
2. A vague question gets up to 3 clarification options, each an already-valid form labelled by code and picked by index. Example: "Where are we behind today?" → "Open deliveries scheduled today, by warehouse" or "Late arrivals" (the second is outside January and says so).
3. Python resolves names, the period (frozen `as_of`, Dubai day) and scope; the compiler builds SQL over masked views, applies fleet scope and role masks on every source, and runs it read-only.
4. Numbers in the answer come from code. Ties are shown. "Change meaning" sits beside every answer.
5. Four different outcomes, never confused (S#1, S#9): **answer**; **zero** ("No open deliveries", only with known source coverage); **unsupported** (reason shown, question logged); **data error** ("Couldn't check deliveries. Retry." with no number and no action). Only an answer can lead to an action.
6. **Report wrong answer** freezes the disputed result and blocks any action built on it.
7. **Provenance panel and drill-down (Q#8, January):** under any number: metric definition, clock column, attribution rule, `as_of`, row count, read path and query hash; **Show rows** opens the matching filtered list, masked by role. "Why can't you answer?" shows the unsupported reason and the backlog id. A judge can test trust by clicking one number.

**January metrics (one family, done properly, S top-3 #1):** open deliveries (count of distinct job ids with current status open) by warehouse and day, with ranking; eligible free vans by warehouse (reconciled with `routing/availability.py`); delivered and not-delivered counts from driver events (for the closing refresh). **March:** on-time rate, planned vs actual km and minutes, capacity used, idle vehicles, failed-reason trends.

### 3.3 "Can't answer yet" list and question families (M#11, S#9)

Every unsupported, clarified or wrong-flagged question lands in a manager-visible list with its count and reason. Each shipped metric names the questions it unlocked, so coverage visibly grows. Triage per family: if a hand-filled valid form answers correctly, improve planner examples; if the form cannot express it, propose a reusable primitive through the `composable-sql` skill; if the hand-filled form gives a wrong number against the base-table oracle, disable that family until fixed. January: the list plus one manual skill review of one family. March: in-product queue; the skill's failure log gains a reviewer-confirmed **family key** (metric, scope, grouping, period, missing operation) and keeps each occurrence's status and execution path, wrong numbers first.

### 3.4 Plan: jobs in → warehouse → vehicles → routes (M#1, S#1, Q#1)

- **Jobs intake (January, thin; it is a blocker because orders exist only as seed data):** the manager pastes or uploads the day's delivery list (CSV), or tells the agent "add these 12 stops for tomorrow". Each row is parsed, its place resolved against known places (the agent asks when ambiguous), de-duplicated against that date's jobs, and flagged if its window can't be served from the warehouse, with the reason. Every row stays a draft until the manager submits the list (an explicit action). March adds the dispatcher role, row-level exception screens and a named reviewer (S#4).
- From the card or an answer, the manager taps **Review a run**. A second scoped read fetches the matching job references at the same snapshot; a changed count forces a refresh.
- The preview checks vehicles and named drivers, then runs the solver (OSRM matrix + VROOM). **The independent checker is wired into preview and confirmation** (today it runs only in tests).
- Read-back lists the run, ordered stops and unassigned jobs with reasons (capacity, window, unmapped warehouse). An unavailable van stays blocked; an eligible standby van is used.
- Confirm rechecks every job, version and constraint; a changed job set needs fresh evidence and approval. The open count drops, labelled **Assigned by approval**; delivery is proven later, separately.
- One warehouse per plan in January. The manager is also the dispatcher.

### 3.5 Departure manifest (M#2, S#2)

The confirmed run's manifest: vehicle, driver, quantities by unit, stop references **in reverse stop order** (the order they must be loaded, Q#3), bays used vs `depots.bays`, missing values flagged. In January the manager marks **Staged** or **Hold** after reviewing that exact run version; **Start journey** is blocked on Hold, with the reason shown to the driver. Warehouse-staff role, counted units and release/hold by staff in March (S#5).

### 3.6 Run the day: driver app (D31, M#3, S#3)

1. *My deliveries today*: the driver's own confirmed run(s), bound to `RouteRun.driver_beneficiary_id`. Exact locations for their own stops only; every other role keeps redaction, extended to cover residential delivery drops in API and exported evidence.
2. *Start journey*: names who can see the position and when sharing ends; foreground sharing with a "Location on" indicator; pauses when the page is hidden or the phone locks; the manager sees last fix and its age.
3. Per stop: *Arrived* (optional); *Delivered* previews the chosen proof (one method in January: photo or signature) and submits a stop event; *Not delivered* takes a reason.
4. Events carry an id: a retry reuses it, a conflicting payload fails. A failed upload stays **Pending upload** with Retry and the proof kept; the server receipt replaces it. The driver can End journey at any time, even with an event pending.
5. *End journey*: sharing stops, and the driver sees a run summary.
6. **Day close-out (Q#5, January thin):** the run summary shows delivered, not delivered by reason, items returned, planned vs actual km and minutes, and proof coverage. The manager reviews and closes the day; each job moves to `done` or `cancelled` exactly once, only from stop events plus that close. A saved close-out report is March.
7. **Report a problem (Q#4, March):** recipient absent, wrong address, no access, damaged items, accident with photo (linked to the existing accident and dashcam evidence); an offline tap queue with idempotent replay.

**Data:** stop status `planned → en_route → arrived → delivered / failed (reason)`, append-only events with actor and time; run status `confirmed → in_progress → completed`; positions keyed by run, written only while in progress; proof stored as evidence media. Retention: founder to set.

### 3.7 Watch the day and recover (M#4, M#5, S#8, S#11)

- **Live map:** active vans with last-fix freshness, stop-by-stop progress, proof thumbnails, and three deterministic, deduplicated alerts: stop past its window, delivery failed, no position for a set time. Each alert names its rule. ETAs are planned ETAs from the plan; live ETAs only if green by 22 Dec.
- **January recovery (honest with today's code):** a van fails its morning check before leaving. The manager cancels that plan; `cancel_plan` reopens its jobs; the morning card shows the backlog; the agent proposes a new checked run with the standby van; the manager approves. All before anyone has left.
- **May:** rescue of a run already on the road (keep served and in-flight stops, move only the remainder, custody handoff attested by both drivers), because partial reassignment of a confirmed plan does not exist yet (S#11, M#5).
- **March:** exception desk with an owner and a next step per card (S#8).

### 3.8 Proof gallery and failed-reason ledger (M#9)

Every Delivered keeps its proof; every Not delivered keeps its reason. The manager filters proofs by run, driver and day; reason counts come from events only, with denominators. January stretch; trends in March.

### 3.9 Rehearsal mode and deterministic demo day (M#12, Q#12)

One command resets the demo database to the seeded fixture. A scripted clock and a scripted driver actor can then advance the day (depart, drive, arrive, deliver, fail, break down) so the map, alerts and recovery show within two minutes. Every status change comes from a scripted tap labelled `Demo trigger`, never from the clock; replayed positions are labelled `Demo data`. The demo script runs twice with identical numbers before recording. For the video, the driver screen is either a real phone or the browser phone frame, labelled.

### 3.10 Rules that apply everywhere

- Delivered only from the driver's tap with proof; never GPS, AI text or a timer (rule 1). Staged/Hold, Received and every count come from a person's tap, dated and attributed.
- Every number has provenance and `as_of`; ETAs are estimates; synthetic data is labelled (rule 2).
- Location only between Start and End, only while the page is open; no background tracking (rule 8).
- Plans, re-plans, holds and messages change nothing until a person confirms (rule 6). Only registered actions execute (rule 7).
- Masar shares no code, data, identity or memory with Dubai-io or Majlis.

### 3.11 Lessons from the NewsFindr agent notebook (14 Dec)

Source: the founder's course project `Learner_Notebook_NewsFindr.ipynb` (Great Learning, module 04): a ReAct news agent with one SQL-toolkit lookup and four tools (query expansion, web search, credibility filter, summary). Read by Claude on 14 Dec. What Masar takes from it:

- **Deterministic first, agent second.** The notebook asks the SQL agent first and falls back to a direct query. Masar does the reverse: router fast paths and the 110 templates first; the planner only where they don't cover; fallback only to templates, recorded as the read path in the results envelope. Never fall back to free SQL.
- **Schema contract test.** The notebook sets `EMAIL_COL = "email_id"`, but the `customers` table's column is `email` (checked read-only on 14 Dec). Its SQL agent quietly worked around the wrong name, so the direct-query fallback was never exercised and would have crashed. Masar adds a test that checks every registry source view, clock column and compiler column against `information_schema` on the seeded test database, and a test that actually runs each fallback path.
- **Fail closed.** The notebook's credibility filter returns the unfiltered results when it can't parse the model output. In Masar an unparseable or invalid planner output after one repair is `unsupported`, never a default form, and nothing unscoped or unmasked is ever returned.
- **The model returns choices, code makes the content.** The notebook's filter returns index numbers and code fetches the URLs from its cache. Same principle here: clarification picks are indexes; numbers, labels and evidence come from code.
- **No large data through the model, no regex parsing of model text.** The notebook passes search results through the model and re-parses them with a non-greedy regex that breaks on a `]` inside text. Masar keeps results out of the model and uses strict JSON-schema output (`agent/providers_http.py`).
- **Untrusted text stays data.** The notebook pastes the user's email into the agent prompt. In Masar, job notes, customer names, addresses and driver notes enter prompts only as quoted data, and every value reaches SQL as a bound parameter.
- **Budgets in one config:** prompt tokens, repair limit, statements per answer, agent loop cap.
- **Cloud calls get bounded retry with jittered backoff** for rate limits, 5xx and timeouts (the skill's proposal call and the cloud provider). The local planner needs none, and the notebook's rolling 60-second token budget is not worth it here.
- **Evaluation the notebook lacks:** a labelled question set, fixed seeds and temperature, repeat runs, latency and tokens per answer. Covered by §4 and §5's gates.

---

## 4. Contest strategy

- **One story:** "From the warehouse to the doorstep: the agent notices, you approve, the driver proves it."
- **Why it is an agent:** it notices from its own exact numbers, decides what it can and cannot compute, uses tools (compiler, solver, checker, map) and acts only through approved proposals; drivers close the loop with real-world events.
- **Proof numbers (dated, repeatable, raw counts shown):**
  - **Paired planning time (S):** median time from release of the same job inputs to an independently checked, approved plan, Masar vs a spreadsheet procedure, alternating order; report valid pairs and failures; if pairs fall through, report the single-flow Masar time only.
  - **Question reliability (S):** correct / all answerable, answered / all answerable, wrong numeric / numeric answers given; clarifications and refusals scored separately; a sealed held-out set written by a different reviewer before tuning, English and Arabic internally.
  - Delivery evidence: 100% of Delivered events carry proof and actor; 0 positions outside a journey.
- **Real users:** one consenting-adult session (portfolio plan) with dispatcher/manager/driver roles on a short real route; synthetic rehearsal only, no operational use (D26).
- **Eligibility:** ask at the 17 Dec Q&A whether the founder's own pre-contest code is allowed; fallback: rebuild the January flow inside `apps/masar/` with HAV as a design reference.
- **Wording:** update `application.md` from the rehearsed flow; no other company's name; no "government fleet"; no tool or template counts; roadmap in future tense.

---

## 5. Delivery plan (14 Dec → 4 Jan)

| Dates | Work | Gate |
|---|---|---|
| 14–16 Dec | From the Mac: push QuerySpec stage 2, routing wiring, wizard, phase 03 plan. Start the HAV DB. Create the skill denylist. HAV scrub. Assign builders. Prove the matrix provider and solver on the recording machine | One machine has everything; scrub grep clean |
| 17 Dec | Q&A: pre-contest code, prototype format, edits after submit | Answers in `docs/Researches/contest.md` |
| 16–22 Dec, track A (agent) | Open-deliveries family + eligible vans in the registry; base-table oracles; planner shadow → serve for that family; morning card with readiness; "I noticed" chip; provenance panel; "can't answer yet" list; one skill review | Two identical cache-bypassed runs, 0 wrong numbers, no scope leak, no regression |
| 16–22 Dec, track B (driver) | Driver role and binding; driver page; stop events with ids and retry; proof (one method); positions only in journeys; residential redaction; run summary and day close-out | Happy- and failure-path tests; duplicate retry counted once |
| 16–22 Dec, track C (plan and watch) | Jobs intake (paste/CSV, drafts, submit); review a run from the card; checker wired into preview and confirm; manifest + Staged/Hold; live map + freshness + 3 alerts; cancel → reopen → re-plan recovery; rehearsal mode | Stale confirmation rejected; Hold blocks Start |
| 23–24 Dec | Freeze. Full script twice, identical numbers, incl. one stale confirmation and one repeated delivery retry | Every step passes twice |
| 25–28 Dec | Consenting-adult session; fixes; mentor (closes 29 Dec) | Notes saved |
| 29–31 Dec | Record 2:00 and 6:00; deck; update `application.md` | Every figure has saved output |
| 1 Jan / 2–4 Jan | Submit / buffer | Receipt saved |

**Cut order if behind on 22 Dec:** (1) proof gallery → roadmap; (2) live map alerts → freshness only; (3) real phone GPS → replayed drive labelled Demo data; (4) Arabic → text only; (5) "I noticed" chip → morning card only; (6) jobs intake → a labelled CSV import script; (7) morning card → ask-only entry. **Never cut:** compiled answer with honest refusal; checked plan approved; driver Start and Delivered with proof.

**Open:** import into `apps/masar/` before recording (D28) or after the deadline.

---

## 6. January videos

### 6.1 Demo (2:00)

| Time | Beat |
|---|---|
| 0:00–0:12 | Hook: "A van failed its morning check. Its 14 deliveries are back in the queue." Manager cancels that plan; the morning card appears |
| 0:12–0:35 | The card: "Warehouse B: 14 open, 1 standby van." Manager asks in words "Where are we behind today?" → clarification → compiled ranking with ties and `as_of` |
| 0:35–0:55 | Review a run: checked plan on the standby van, unassigned jobs with reasons → Confirm → receipt; count drops, labelled Assigned by approval |
| 0:55–1:05 | Manifest → Staged |
| 1:05–1:35 | Driver phone: Start journey → dot moves on the manager's map → Delivered with photo; one stop Not delivered with reason |
| 1:35–1:50 | Refresh: delivered / not delivered counts from events. An out-of-scope question → "I can't answer that yet", added to the list |
| 1:50–2:00 | Measured planning time and live vs next; "Masar · مسار" |

### 6.2 Pitch (6:00, includes the demo)

1. Problem (0:45): dispatch by spreadsheet and phone calls; managers can't trust AI numbers.
2. Solution in one sentence (0:15).
3. Demo (2:00).
4. How it works (1:00): notice → ask → plan → prove; compiler, solver, checker; the rules.
5. Validation (0:45): paired planning time; question reliability ratios; delivery evidence; tester session.
6. Market (0:30): UAE delivery SMEs first; price per vehicle per month (assumption).
7. Roadmap and ask (0:45).

---

## 7. March and May

**March (semi-final):**
- Dispatcher intake (CSV preview, row exceptions) and a named-manager reviewer grant (S#4).
- Warehouse role: counted units, Release/Hold, short-load proposals (S#5); return count and reattempt handoff (S#7, M#6).
- Exception desk with owner and next step (S#8).
- Customer delivery window and change request via a scoped, expiring link, approved sends only (S#6); a read-only customer delivery page with window and masked vehicle, never a live driver position, expiring at end of day (Q#9; needs the founder to lift "no customer-facing tracking"); doorstep card (M#10).
- Exception inbox with one proposed fix per exception (Q#6, S#8); driver "Report a problem" and offline queue (Q#4); saved close-out report (Q#5).
- Morning briefing per role: dispatcher, manager, driver, executive (Q#11). Executive weekly brief (M#8); more watch rules; more metrics (on-time, km, capacity, idle); in-product question-family queue (S#9).
- Arabic voice with a consented voice.

**May (final, fully working live):**
- Rescue the remaining stops of a run already on the road, with custody handoff (S#11, M#5).
- Overflow planning across warehouses (S#10).
- Guided day setup and traceable closeout; a judge supplies a bounded job set live (S#12).
- Telematics and fuel-card read-only adapters; more QuerySpec domains through the same gates; one real pilot route if eligibility allows.
- The company-operations direction only if the founder chooses it.

**Parked:** background tracking with the phone locked (rule 8); automatic re-routing or customer messages (rule 6); inferring Delivered from location (rule 1); individual driver scoring (surveillance, gameable); native driver app, business packs and general analytics in January (scope); customer live-tracking link (privacy); commercial pilot during the contest (D26); dynamic pooling, VIP pooling, trucks (phase 02 §11); payments, filing, registration (never); turn-by-turn navigation inside Masar (hand off to the phone's own maps app); cash on delivery (record the amount to collect, never show Paid); an AI judging delivery photos (a photo is evidence for a person, rule 1); driver gamification.

---

## 8. Risks

| # | Risk | Severity | Mitigation |
|---|---|---|---|
| R1 | 21 days, three tracks, three entries | High | Cut order (§5); freeze 23 Dec |
| R2 | Unfamiliar wording picks the wrong meaning of "free", "late", "today" | High | Clarification options; four distinct outcomes; sealed held-out set; Report wrong answer freezes the result |
| R3 | Prior use / "taken from an existing repository" | High | Ask 17 Dec; not deployed; fallback rebuild in `apps/masar/` |
| R4 | Code split across two machines | High | Push from the Mac first |
| R5 | Checker not wired; matrix provider unconfigured | High | Track C wires both and proves them on the recording machine |
| R6 | Phone browser stops location when locked | Med | Pause/stale semantics; replay fallback labelled |
| R7 | Driver privacy; residential stops not covered by redaction | Med | Own-run scope; extend redaction; retention set by founder |
| R8 | Scrub not finished | High | Gate before recording and import |
| R9 | Looks too complex (the client's earlier reason) | Med | One story; no tool counts |
| R10 | `application.md` overclaims | Med | Rewrite from the rehearsed flow |

---

## 9. Open founder questions

1. Builders for tracks A, B and C.
2. Import into `apps/masar/` before or after the deadline.
3. Proof method for January (photo or signature) and retention for proof and positions.
4. Real drive or replayed drive for the video.
5. Demo company name, and the per-vehicle price wording.
6. The 17 Dec Q&A answer on pre-contest code; does the fallback rebuild trigger?
7. Which watch rule comes second: repeat-late stop, capacity crunch or fine cluster?
8. Google APIs in the demo per HAV D-91 only, nothing persisted?
9. Which recurring failure seeds the first skill review: a misunderstood question, a missing combination or a wrong figure?
10. What counts as a ready load, and who may approve a return discrepancy (March)?
11. Who runs the timed spreadsheet procedure for the paired planning-time test?
12. Is the driver page part of the same dashboard or a separate installable page (changes auth and the demo)?
13. Does the demo company have a warehouse-staff persona in January, or does the manager do the loading check?
14. Which "I noticed" rules ship: idle vans while stops wait, week-over-week failure change, capacity near limit?
15. Real phone or the browser phone frame (`PhoneFrame.tsx`) in the video?
16. Is a read-only customer page allowed in March, given "no customer-facing tracking" in January?

---

## 10. Where details live

- HAV repo: `Plan/plans/fleet_agent_architecture.md` §0 and §17, `Plan/plans/FLEET_ROUTING_PHASE_02.md`, `FLEET_LIVE_OPS_PHASE_03.md` (Mac only), `STATUS.md`, `HANDOFF.md`.
- Contest repo: `.claude/skills/composable-sql/`, `docs/plan/business/application.md`, `docs/Researches/contest.md`, `docs/submissions/shared/founder-decisions.md` (D25–D31), `docs/plan/README.md` (portfolio playbook).
