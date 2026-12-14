# Masar plan (Business entry)

**Updated:** 14 Dec 2026, by Claude Opus 5.5 (`claude-opus-5-5`), after D29 and D31
**For:** the founder, the agents that build Masar, and external reviewers
**Status:** D29 and D31 are recorded (`docs/submissions/shared/founder-decisions.md`). Everything else here is a proposal until the founder confirms it. Code-level plans live in the HAV repo (`Plan/plans/`).
**Labels:** **[Built]** in code today · **[Partly]** · **[New]** not built · **[Unverified]** not checked
**Previous version:** the 11 Dec company-operations plan (packs, company memory, UAE obligations pack, pack factory) is kept as a May option: `git show ccb06b2:docs/plan/business/plan.md`.

---

## 0. One-page summary

**What Masar is:** an operations agent for a company that delivers from its own warehouses. A manager asks questions in English or Arabic and gets exact, sourced answers. The agent proposes which vehicles serve which deliveries from which warehouse. Drivers run the day from their phone: they start the journey, deliver with proof, and are tracked while driving. The manager watches the day live and re-plans when something breaks. Every change is a proposal that a person approves, and every change is audited.

**Headline (D29): agentic composable SQL.** The model never writes SQL. It fills one strict form (a QuerySpec); a deterministic compiler turns the form into SQL from reviewed parts. A question outside the form gets an honest "I can't answer that yet", never a guessed number. Coverage grows through a loop (the `composable-sql` skill) that adds general building blocks, not one-off answers.

**Driver app (D31):** drivers see today's deliveries, tap Start journey, mark each stop Delivered (with proof) or Not delivered (with a reason), and share location only while the journey is running.

**Category:** Best Business AI Agent ("transform how an organization works … delivers measurable value").

**Deadline:** 4 Jan 2027, 23:59 GST. Deliverables: working prototype, pitch deck, 2:00 demo video, 6:00 pitch video that includes the demo. Internal target: submit 1 Jan.

**Top risks:** 21 days for two large builds (composable SQL and driver app with live tracking) alongside two other entries; prior-use eligibility of the HAV code; code split between two machines; the planner (question → form) is not built yet.

---

## 1. Users and jobs

| User | Job Masar does |
|---|---|
| Operations manager | Asks about deliveries, vehicles, drivers, fines, routes. Approves route plans and re-plans. Watches the day live |
| Dispatcher | Picks the warehouse, available vehicles and the day's jobs; gets a proposed plan; adjusts and submits it for approval |
| Driver | Sees today's run on the phone; Start journey; Delivered with proof or Not delivered with reason; End journey |
| Executive | Asks summary questions ("on-time rate this week by warehouse") |
| Analyst / viewer | Read-only, with personal fields masked by role |

**What Masar is not (January):** not an ERP or telematics replacement; no customer-facing tracking or notifications; never files, pays or registers anything; no bidding or quotes; no personal-life memory; no unofficial messaging integrations; never another company's name or look in the product or the submission ("last-mile delivery driver app" describes the pattern).

**Demo company (synthetic):** *Demo Water Co.*: bottled-water home delivery, 2 warehouses, about 18 vehicles. A `Synthetic data` badge is shown throughout.

---

## 2. Current state (14 Dec, HAV repo, Windows clone)

| Area | State | Evidence and notes |
|---|---|---|
| Ask: router → 6 specialists → 44 tools → 110 parameterised SQL templates over masked `v_*` views | **[Built]** | HAV `agent/`, `backend/app/sql/`. Templates stay the default path and the rollback |
| QuerySpec stage 1: spec, dates, metric registry, compiler; **fines count and amount only**; not wired into the agent | **[Partly]** | `backend/app/queryspec/`, 76 tests reported at merge |
| QuerySpec stage 2: executor, read-only adapter, base-table parity oracle | **Missing here** | Commits `92d8f49`, `a25b180` are not in this clone; probably on the Mac. Last known run: 90 pass, 7 fail |
| QuerySpec stage 3: planner (question → spec), `off / shadow / serve` flag | **[New]** | HAV `fleet_agent_architecture.md` §17.5 |
| `composable-sql` skill (log failure → sanitized packet → cloud proposal → approval → implement → oracle test) | **[Built]**, DB path untested | Contest `.claude/skills/composable-sql/`, 35 tests pass; Postgres sampling never run (DB was down) |
| Proposal → read-back → confirm, idempotent, fingerprinted; model cannot confirm | **[Built]** | `proposals/service.py` |
| Audit log, turn log, event contract | **[Built]** | `models/workflow.py`, `contracts/agent-events.v1.json` |
| Roles executive / manager / analyst / viewer, field masks, fail-closed fleet scope | **[Built]**, demo personas only | `authz/policy.py`, `scope.py`. **No driver role** |
| Routing phase 02: depots, jobs, plans, runs; OSRM matrix; VROOM solver; checker; API | **[Partly]** 2A–2C merged | `pyvroom` does not import on the Windows PC; wiring commit `13e135b` missing here; wizard on remote branch `feat/routing-wizard` |
| Route job / plan statuses | **[Built]** | jobs `open → planned → done / cancelled`; plans `draft → confirmed → cancelled / expired`. No per-stop progress, no proof, no positions |
| Live ops (tracking, ETAs, alerts, re-plan) | **[New]** | Plan file `FLEET_LIVE_OPS_PHASE_03.md` exists only on the Mac (uncommitted) |
| Phone access | **[Built]** | Web dashboard mobile layout over LAN HTTPS (mkcert, PR #235). Native app dropped (D-78, D-82) |
| Bilingual voice | **[Built] but blocked** | Arabic TTS reference is a real person's sample; must be replaced or dropped (scrub) |
| `apps/masar/` in the monorepo | **Absent** | D28: import only after the HAV scrub |
| HAV scrub (real-person voice, royal / government wording, personal email) | **Not done** | Gate before any import or recording |

---

## 3. How it works

### 3.1 Ask: question → QuerySpec → compiled SQL (D29)

1. The planner (a local model in LM Studio) fills **one** strict JSON form: mode (`aggregate`, `rank`, `unsupported`), subject (fleet, a named driver / vehicle / depot, or a set), metrics, period, filters, grouping, ranking. It never sees tables, columns, SQL, ids or resolved dates.
2. Python resolves names to ids (exact → answer; fuzzy → user confirms; several → user picks; none → "not found"), resolves the period with a frozen `as_of`, and checks the form.
3. The compiler builds SQL from reviewed parts over the masked views, applies fleet scope and role masks on every source, and runs it in a read-only transaction.
4. Numbers in the answer are rendered by code from the result, never typed by the model. Zero rows render as "none in that period".
5. A vague question gets up to 3 clarification options; each option is an already-valid form, labelled by code, picked by index.
6. Outside the form → `unsupported` with a reason, and the question is logged for the `composable-sql` loop.

**January metrics to add (delivery and route domain), each with a definition, clock column, attribution rule and a base-table oracle:**
- deliveries done / failed / late, by warehouse, driver, vehicle or day;
- on-time rate;
- planned vs actual km and minutes per run;
- vehicles per warehouse; vehicles not assigned today (idle);
- capacity used vs capacity per run.

**Gates (HAV §17.5):** oracle over base tables plus template parity; two identical sequential runs with the cache bypassed; held-out paraphrases never used for tuning; coverage, accuracy-when-answered and wrong-number rate scored separately. Serve only after shadow mode passes.

### 3.2 Plan: warehouse → vehicles → routes

- The dispatcher picks the warehouse, the vehicles available that day and the day's delivery jobs.
- The solver (OSRM distance matrix + VROOM) proposes which vehicle serves which stops, in which order, within time windows and capacity. An independent checker re-validates the result.
- The plan is a **proposal**: the manager reviews it and confirms with a tap; confirmation is audited. One warehouse per plan in January.

### 3.3 Run the day: driver app (D31)

**Driver phone page (driver role, own runs only):**
1. *My deliveries today*: the confirmed run(s) for the signed-in driver: vehicle, warehouse, ordered stops with time windows, quantities and notes. The driver sees exact locations of their own stops only; every other role keeps the existing redaction.
2. *Start journey*: run becomes in progress; location sharing turns on with a visible "Location on" indicator.
3. Per stop: *Arrived* (optional); *Delivered* (requires proof: photo or the recipient's signature, reusing the approvals signature component); *Not delivered* with a reason (recipient absent, wrong address, refused, no access).
4. *End journey*: location sharing stops.

**Data (design against the real schema):** per-stop status `planned → en_route → arrived → delivered / failed (reason)`, each change an append-only event with actor and time; run status `confirmed → in_progress → completed`; positions keyed by run, written only while the run is in progress; proof stored as evidence media. Position retention: founder to set.

### 3.4 Watch and re-plan: live operations

- Manager live map: each active vehicle's last position and how fresh it is; stop-by-stop progress; ETA to the next stop (OSRM from the last position, labelled estimate); late and failed stops; delivery proof.
- Alerts are deterministic rules (for example a stop past its window, a failed delivery, no position for a set time), deduplicated, never LLM polling.
- Same-day re-plan (for example a vehicle breaks down): the solver proposes moving the remaining stops to other vehicles; the manager approves; drivers' pages update. Reconcile with the Mac's phase 03 plan before building.

### 3.5 Rules that apply everywhere

- **Delivered** only from the driver's own tap with proof; never from GPS, AI text or a timer (rule 1).
- Every number has provenance and `as_of`; ETAs are estimates; synthetic data shows `Synthetic data` / `Demo data` (rule 2).
- Location only between Start journey and End journey, only while the page is open; no background tracking (rule 8). Browsers suspend location when the phone locks, so the page must keep the screen awake and show when the last fix is stale.
- Plans, re-plans and assignments change nothing until a person confirms (rule 6). Only registered actions execute (rule 7).
- Masar shares no code, data, identity or memory with Dubai-io or Majlis.

---

## 4. Contest strategy

- **One story, one day:** "From the warehouse to the doorstep, every number exact and every change approved."
- **Why it is an agent, not a dashboard:** it understands a question, decides what to compute (or that it can't), uses tools (compiler, solver, map), and acts through approved proposals; the driver loop closes it with real-world events.
- **Measurable value (dated, repeatable runs, denominators stated):**
  - wrong numbers on the golden and held-out question sets (target 0), with coverage reported separately;
  - time from "jobs in" to an approved plan, vs a labelled manual estimate;
  - on-time rate and failed deliveries for the simulated or real test day;
  - 100% of Delivered events carry proof and actor; 0 positions recorded outside a journey.
- **Real users (Workshop 3, 16 Dec):** test with 3–5 people acting as dispatcher, manager and driver on a short real route; record task success, time and feedback for the pitch.
- **Originality and eligibility:** HAV was shown to a client who did not adopt it; it is not deployed (D26). T&C 10.4 says the agent "has not been used before in any way" and must not be "copied or taken from an existing repository". Ask at the 17 Dec Q&A whether the founder's own pre-contest code is allowed. Fallback: rebuild the January flow inside `apps/masar/` with HAV as a design reference.
- **Wording:** no other company's name; no "government fleet"; no tool or template counts in the video; roadmap items in future tense.

---

## 5. Delivery plan (14 Dec → 4 Jan)

| Dates | Work | Gate |
|---|---|---|
| 14–16 Dec | From the Mac: push QuerySpec stage 2, routing wiring, the wizard work and the phase 03 plan. Start the HAV DB. Create the `composable-sql` denylist. Run the HAV scrub. Assign builders | All commits visible on one machine; scrub grep clean |
| 17 Dec | Q&A: eligibility of pre-contest code, prototype format, edits after submit | Answers written into `docs/Researches/contest.md` |
| 16–22 Dec, track A | Stage 2 green; delivery and route metrics in the registry; planner (stage 3) in shadow, then serve for those metrics | Oracle + parity 100%; 0 wrong numbers on golden and held-out sets, twice |
| 16–22 Dec, track B | Driver role; driver page; stop events; proof of delivery; positions while journey runs | Happy-path and failure-path tests; no positions outside journeys (test) |
| 18–23 Dec, track C | Manager live map; ETAs; deterministic alerts; re-plan as a proposal | Re-plan changes nothing before confirm (test) |
| 23–24 Dec | Freeze. End-to-end rehearsal twice, identical numbers | Every demo step passes twice |
| 25–28 Dec | Real-user test on a short real route; fixes; mentor session (closes 29 Dec) | Test notes saved |
| 29–31 Dec | Record 2:00 demo and 6:00 pitch; deck; summary report if the Submission Guide requires it | Every figure on screen has saved command output |
| 1 Jan | Submit | Receipt saved |
| 2–4 Jan | Buffer only | — |

**Open question:** import into `apps/masar/` before recording (D28), or record from HAV and import after the deadline?

**Cut order if behind on 22 Dec:** (1) same-day re-plan → roadmap slide; (2) live ETAs → planned ETAs from the plan; (3) real phone GPS → replayed drive labelled Demo data; (4) Arabic voice → Arabic text. **Never cut:** question → QuerySpec → exact answer; driver Start journey and Delivered with proof; approval before any change.

---

## 6. January videos

### 6.1 Demo (2:00)

| Time | Beat |
|---|---|
| 0:00–0:10 | Hook: "60 deliveries, 2 warehouses, one van just broke down." |
| 0:10–0:35 | Manager asks "which vans are free at warehouse A tomorrow, and how many stops are waiting?" The QuerySpec form appears, then the compiled answer with `as_of` |
| 0:35–0:55 | Dispatcher gets a proposed plan (vehicles → ordered stops on the map); manager confirms; audit row |
| 0:55–1:25 | Driver phone: My deliveries → Start journey → the dot moves on the manager's map → Delivered with photo; one stop Not delivered with reason |
| 1:25–1:45 | Manager asks "how many deliveries are done and late at warehouse A today?" → exact answer. An out-of-scope question gets "I can't answer that yet" |
| 1:45–2:00 | What is live vs next; close: "Masar · مسار" |

### 6.2 Pitch (6:00, includes the demo)

1. Problem and who has it (0:45): dispatch by spreadsheet and phone calls; managers can't trust AI numbers.
2. Solution in one sentence (0:15).
3. Demo (2:00).
4. How it works (1:00): QuerySpec + compiler; solver + approvals; driver events; rules (no invented numbers, approval before change, location only during journeys).
5. Validation (0:45): wrong-number and coverage results; real-user test; planning time.
6. Market and model (0:30): UAE delivery SMEs first; price per vehicle per month (assumption, founder to confirm).
7. Roadmap and ask (0:45): March and May milestones; pilots.

---

## 7. March and May (proposed)

- **March semi-final:** more QuerySpec domains (fuel, accidents, maintenance) through the same gates; customer delivery notifications through an official channel; Arabic voice with a consented voice; one real pilot conversation.
- **May final (fully working, live):** a judge-supplied set of jobs → plan → approval → driver app on a real phone → live tracking → re-plan; real telematics option; the company-operations direction (packs, company memory) if the founder chooses it.

---

## 8. Risks

| # | Risk | Severity | Mitigation |
|---|---|---|---|
| R1 | 21 days, two big tracks, three entries | High | Cut order (§5); freeze 23 Dec |
| R2 | Prior use / "taken from an existing repository" | High | Ask organisers 17 Dec; not deployed; fallback rebuild in `apps/masar/` |
| R3 | Code split across two machines; missing commits | High | Push everything from the Mac first (14–16 Dec) |
| R4 | Planner gives a valid but wrong form | High | Clarify options; grounding guards; golden + held-out gates; numbers from code |
| R5 | Phone browser stops location when locked; LAN HTTPS needed | Med | Screen-awake; stale indicator; replay fallback labelled Demo |
| R6 | Driver privacy (employee location) | Med | Only during journeys; visible indicator; retention set by founder; masked for other roles |
| R7 | `pyvroom` on the Windows demo PC | Med | Docker or WSL, or record from the Mac |
| R8 | Scrub not finished (voice sample, names) | High | Gate before recording and import |
| R9 | Looks too complex (the client's earlier reason for not adopting) | Med | One day, one story; no tool counts |
| R10 | Entries bleed into each other | Med | No shared code, identity or memory |

---

## 9. Open founder decisions

1. Builders for tracks A, B and C.
2. Import into `apps/masar/` before or after the deadline.
3. Proof of delivery: photo, signature, or either.
4. Position retention period.
5. Real drive or replayed drive for the video.
6. Voice in January: consented voice or text only.
7. Demo company: *Demo Water Co.* or another synthetic company.
8. Price model wording in the pitch.

---

## 10. Where details live

- HAV repo: `Plan/plans/fleet_agent_architecture.md` §0 and §17 (QuerySpec), `Plan/plans/FLEET_ROUTING_PHASE_02.md` (routing), `FLEET_LIVE_OPS_PHASE_03.md` (Mac only), `STATUS.md`, `HANDOFF.md`.
- Contest repo: `.claude/skills/composable-sql/` (growth loop), `docs/plan/business/application.md` (submission copy), `docs/Researches/contest.md` (contest facts), `docs/submissions/shared/founder-decisions.md` (D25–D31).
