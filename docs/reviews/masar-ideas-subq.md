# Masar expansion — subq-savant-1.4-free via OpenCode (filename fixed by Claude) — 14 Dec 2026

## 1. Verdict

**Build with changes.**

Masar is the strongest fit for its category of the three: a real operations domain, a real solver, a real approval engine, and a compiled-query base that no judge can dismiss as a chatbot. The biggest weakness is that the headline is not yet real: QuerySpec covers fines count/amount only (`backend/app/queryspec/metrics.py:36`), there is no planner, and nothing in the agent calls it. Second weakness: the D31 driver app needs a new role and new tables that do not exist (`authz/policy.py:17` has four roles; `models/routing.py:163` has no per-stop status or positions). The 21-day plan is realistic only if the demo is one seeded day and the only additions are the three in §4; otherwise the first cut in `plan.md` §5 comes immediately.

## 2. Gaps (what is missing), ranked

| # | Severity | Gap | Who notices it | What to add |
|---|---|---|---|---|
| 1 | blocker | No jobs intake: `route_jobs` only come from the seed; no API creates them (no route in `backend/app/api/v1/` touches `RouteJob`) | Dispatcher, judge ("where do orders come from?") | Intake + validation + dedupe (feature 1) |
| 2 | blocker | No driver role: `ROLES` has executive/manager/analyst/viewer (`authz/policy.py:17`) and no driver persona exists (`backend/alembic/versions/0001_baseline.py:22`) | Driver, judge (privacy), founder (R6) | A `driver` role whose row scope is "own runs only" (feature 2) |
| 3 | blocker | The QuerySpec headline is not wired: no planner, no delivery/route metrics, `ask_queryspec_mode` does not exist in the code | Judge, manager | Planner (stage 3) plus delivery/route metrics per `plan.md` §3.1 |
| 4 | major | No per-stop progress, proof or positions: `RunStop` has no status, `RouteRun` no run status, there is no positions table (`models/routing.py:147-171`) | Driver, manager | One migration: stop status events, run status, positions keyed by run (feature 2) |
| 5 | major | The day never ends: no return-to-depot, no close-out, so `route_jobs.status` stays `planned` | Manager, dispatcher, executive | End-of-run reconciliation and day close-out (feature 5) |
| 6 | major | Warehouse staff have no surface at all: no load sheet, no departure check, no bay use | Warehouse staff | Loading list in reverse stop order, departure check (feature 3) |
| 7 | major | Exceptions exist only as alerts; nothing owns them, nothing proposes a fix per exception | Manager | Exception inbox with one proposed action each (feature 6) |
| 8 | major | The customer receiving the delivery is missing by design ("no customer-facing tracking or notifications", `plan.md` §1) | Judge, customer | A decision; a read-only page is in feature 10 |
| 9 | major | The measurable value is stated but not instrumented: no benchmark script produces the numbers the video will quote | Judge | One repeatable bench run per claim (feature 7's evidence, §5) |
| 10 | minor | Provenance lives in the design (`fleet_agent_architecture.md` §17.3) but is not visible in the UI; no drill-down from a number to its rows | Manager, executive, judge | Provenance panel + filtered-list navigation (feature 8) |
| 11 | minor | Driver page has no offline handling, though LAN HTTPS and screen-lock are already known risks (`plan.md` §3.5, R5) | Driver | Local queue with idempotent replay (feature 4) |
| 12 | minor | Driver readiness (licence expiry, reservation overlap) is checked at plan time (`routing/plans.py:506`) but never shown before the day | Dispatcher | Readiness card in the morning briefing (feature 11) |

## 3. New features (8–12)

### 1. Jobs Intake and Feasibility Check
- **Who and what:** The dispatcher pastes or uploads the day's delivery list, or tells the agent "add these 12 stops for tomorrow". The agent parses each line, resolves each address to a known place (asking when it is ambiguous), de-duplicates against that date's jobs, and flags rows whose window cannot be served from the depot. Every row is a draft; nothing is planned until the dispatcher submits.
- **Why it matters:** Without it the day only exists in seed data, and the first question from a business judge has no answer. It also shows the agent handling noisy input and refusing a bad row with a reason instead of guessing.
- **Builds on:** `RouteJob` (`backend/app/models/routing.py:105`), entity resolution (`backend/app/agent/person_lookup.py`, `fleet_agent_architecture.md` §17.3), `create_draft` (`backend/app/routing/plans.py:703`), the unassigned-with-reason list (`FLEET_ROUTING_PHASE_02.md` §5 step 3).
- **Effort:** M. **When:** before 4 Jan.
- **Rules:** Rule 2 (each row keeps its source), rule 3 (submitting the list is an explicit action), rule 7 (only registered actions execute).

### 2. Driver Role, Run Page and Stop Events
- **Who and what:** A new `driver` role scoped to the driver's own runs. On the phone: today's stops in order with windows and quantities; Start journey; Arrived; Delivered (photo or signature); Not delivered (reason); End journey. Each tap writes an append-only event with actor and time; the manager's map and progress read those events.
- **Why it matters:** It closes the loop between the plan and the street, and it is where a judge sees "the agent acts in the real world". It also proves the privacy story: the driver sees only their own run.
- **Builds on:** `RouteRun` / `RunStop` (`models/routing.py:147`), the signature component (`frontend/src/features/approvals/signatures.tsx`), signed media URLs for proof photos (`backend/app/dashcam/signing.py:55`), the proposal receipt pattern (`backend/app/proposals/service.py:1365`), `AssignWizard.tsx` as the UI pattern.
- **Effort:** L. **When:** before 4 Jan (this is D31).
- **Rules:** Rule 1 (Delivered only from the driver's own tap with proof), rule 8 (location only between Start and End journey, page open), rule 2 (ETAs labelled estimates).

### 3. Load Sheet and Departure Check
- **Who and what:** A warehouse page per run: items in reverse stop order (the order they must be loaded), quantities and notes; a checklist the loader ticks; odometer and a short pre-trip check by the driver; a "van departed" event with depot, vehicle, driver and time. Bays used vs bays available come from `depots.bays`.
- **Why it matters:** The plan starts at the solver and ends at the driver, with nothing in between. This makes the warehouse a real participant, and the departure event is what starts the run cleanly.
- **Builds on:** `run_stops`, `route_jobs.demand` (`models/routing.py:105`), `depots.bays` (`models/routing.py:46`), `RouteRun.during` (`:156`).
- **Effort:** M. **When:** before 4 Jan if 2 is done early, otherwise March.
- **Rules:** Rule 1 (departed is an event, not a status the agent writes), rule 2 (odometer is user-supplied and labelled so).

### 4. Driver Exceptions and Offline Queue
- **Who and what:** A "Report a problem" sheet from any stop: recipient absent, wrong address, no access, damaged items, accident (with photo). Taps are stored locally when the phone loses the page and replayed when it reconnects; each becomes one event (idempotent by a client event id) and one item in the manager's exception inbox.
- **Why it matters:** The day breaks in exactly these places, and the plan's failure path stops at "Not delivered with a reason". An accident path also connects the run to the existing accident and dashcam evidence.
- **Builds on:** `ProposalReceipt` idempotency (`models/workflow.py:167`), `AuditEvent` (`:181`), `dashcam/service.py` accident lookup (`:246`), `routing/plans.py` error handling.
- **Effort:** M. **When:** before 4 Jan for the online case; the offline queue can slip to March.
- **Rules:** Rule 1 (no status from the agent), rule 8 (no background location; the queue holds taps only), rule 9 (an accident photo is evidence, not a diagnosis).

### 5. Return to Depot and Day Close-Out
- **Who and what:** End journey → a run summary: stops delivered, failed by reason, items returned, planned vs actual km and minutes, proof coverage. The manager reviews and closes the day; jobs move to `done` / `cancelled` exactly once, and a close-out report is saved.
- **Why it matters:** It is the only way to prove the day's value (on-time, failures, km) with numbers a manager can check, and it completes the state machine.
- **Builds on:** `RouteJob.status` (`models/routing.py:122`), `RouteRun` totals (`:157-159`), the report service (`backend/app/reports/service.py`), `plan_totals` (`routing/plans.py:375`).
- **Effort:** M. **When:** before 4 Jan.
- **Rules:** Rule 1 (job done only from events plus a manager's close), rule 2 (actual vs planned, each labelled), rule 3 (close is an explicit action).

### 6. Exception Inbox with One Proposed Fix Each
- **Who and what:** Every deterministic alert (window missed, failed stop, no position, breakdown, accident) becomes an inbox item with the evidence and one drafted action: move the stop to another run, extend the window, cancel with reason, or assign a replacement driver. The manager taps approve; the plan gets a new version; drivers' pages update.
- **Why it matters:** This is the "agent decides and acts" moment, and it is safe: the fix is always a proposal. It is also the best live-demo beat when something goes wrong.
- **Builds on:** `edit_plan` (`routing/plans.py:1001`), `confirm_plan` (`:1188`), the proposal service (`proposals/service.py:1012`), `checker.py` (re-validation), `redaction.py` (labels, not addresses).
- **Effort:** L. **When:** March, unless the January plan drops ETAs.
- **Rules:** Rules 3 and 6 (approval before any change), rule 8 (alerts are deterministic and deduplicated), rule 2 (each proposed change states its expected effect as an estimate).

### 7. "I Noticed" Insights from Compiled Numbers
- **Who and what:** After an exact answer, code (not the model) checks the compiled result against fixed rules: week-over-week change, idle vehicles while stops are late, a warehouse whose failure rate is above its own baseline, capacity near the limit. It shows a short chip with the exact numbers, the period and the definition, plus a "propose a fix" button that drafts an action.
- **Why it matters:** This is what makes composable SQL *visibly* agentic rather than a form. The noticing is deterministic and explainable, and the action still waits for approval.
- **Builds on:** `compile_spec` (`queryspec/compiler.py:84`), `REGISTRY` (`queryspec/metrics.py:36`), the planner/compiler split (`fleet_agent_architecture.md` §17.1), `create_draft` (`routing/plans.py:703`).
- **Effort:** M. **When:** before 4 Jan (it is the demo's differentiator).
- **Rules:** Rules 2 and 3 (numbers from the result, action approved), rule 1 (a noticed fact never changes a status).

### 8. Provenance Panel and Drill-Down
- **Who and what:** Under any number: metric definition, clock column, attribution rule, `as_of`, row count, read path and the query's hash; and "show rows" opens the matching filtered list (masked by role). "Why can't you answer" shows the unsupported reason and the logged backlog id.
- **Why it matters:** Trust is the product's claim; a judge can test it by clicking one number. It also turns the honest refusal into a visible feature.
- **Builds on:** the results envelope (`fleet_agent_architecture.md` §17.3), `navigation_proposed` (`agent/loop_fast.py:198`), role masks (`authz/policy.py:77`), the `composable-sql` backlog (`G:\Haitham\lab-data\composable-sql\masar\`, outside the repo).
- **Effort:** S–M. **When:** before 4 Jan.
- **Rules:** Rule 2 (provenance and `as_of`), rule 9 (masks by role; the raw question never leaves to another user).

### 9. Customer Delivery Page (read-only)
- **Who and what:** The recipient opens a signed, expiring link (sent by whatever channel the founder allows): today's window, the driver's first name, a masked vehicle, and status text while the journey runs. No exact driver location after delivery, no chat, expires at end of day.
- **Why it matters:** The role list in the brief includes the customer, and a judge will ask. A read-only page avoids every messaging integration.
- **Builds on:** `dashcam/signing.py` (signed URLs, `:18`), `redaction.py` (`stop_label`, `:36`), run events from feature 2.
- **Effort:** M. **When:** March, unless the founder wants a January-lite version.
- **Rules:** Rule 8 (no background tracking), rule 9 (minimise personal data). It needs the founder to lift "no customer-facing tracking in January" (`plan.md` §1); the page must never show a live driver position to the customer.

### 10. Driver Readiness Card
- **Who and what:** Before the day: each picked driver checked for licence validity on the date, reservation overlap and missing run assignment; each vehicle for a blocked reason. Results in the morning briefing, with the reason and the responsible person.
- **Why it matters:** It prevents the most embarrassing demo failure (a run that cannot start), and it uses rules that already exist.
- **Builds on:** `_check_drivers` (`routing/plans.py:506`), `availability()` and `blocked_reasons` (`routing/availability.py:313`, `:232`).
- **Effort:** S. **When:** before 4 Jan.
- **Rules:** Rule 2 (each block reason is stated), rule 9 (never infer driver suitability from anything but credentials).

### 11. Morning Briefing per Role
- **Who and what:** One page at the start of the day, per role: the dispatcher's open jobs and blockers, the manager's at-risk windows and exceptions, the driver's first window and load list, the executive's three headline numbers with their comparison.
- **Why it matters:** It gives every role a reason to open Masar first, and it makes a 2-minute demo possible without hunting through screens.
- **Builds on:** `depot_availability` (`routing/availability.py:513`), the plan API (`api/v1/routes_route_plans.py`), the home dashboard (`frontend/src/features/home/`).
- **Effort:** M. **When:** before 4 Jan.
- **Rules:** Rule 2 (numbers with period and source), rule 8 (only deterministic rules).

### 12. Deterministic Demo Day
- **Who and what:** A scripted clock and a scripted driver actor advance the seeded day (depart, drive, arrive, deliver, fail, break down) so the map, ETAs, alerts and re-plan can be shown in two minutes. Everything is labelled `Demo data` / `Demo trigger`, and every status change comes from a scripted tap, never from the clock.
- **Why it matters:** Without it the video depends on real driving and real waiting. It also makes the demo repeatable, which the plan's "every demo step passes twice" gate needs.
- **Builds on:** `routing/seed.py`, `scripts/reset_demo.py`, `scripts/seed_investor_demo.py`, the run events from feature 2.
- **Effort:** M. **When:** before 4 Jan.
- **Rules:** Rule 1 (a scripted actor performs the tap; the clock sets no status), rule 2 (visible `Demo data`), rule 8 (`Demo trigger` label).

## 4. Top 3 to add before 4 Jan

1. **Feature 1, Jobs Intake.** Without it the demo only proves the seeded day. It is also small relative to its effect on the pitch.
2. **Feature 7, "I noticed" insights.** It is the only addition that makes the D29 headline *visible as agency* rather than as a form. It needs at least two delivery/route metrics live, so it also forces the metric work to be real.
3. **Feature 12, Deterministic Demo Day.** It protects the video and the rehearsal gate; the alternative is depending on a real drive.

What they push out: feature 6 (exception inbox) and feature 9 (customer page) move to March; live ETAs stay the first cut if the 22 Dec gate slips; the Google comparison is dropped from January. The driver track (feature 2) is not pushed out: it is D31, and features 7 and 12 depend on its events.

How the 2-minute demo changes: jobs come in live (1), the plan is approved, the scripted day runs (12), the driver delivers and fails one stop with proof, the manager asks a question, gets an exact answer, and the agent says "I noticed three idle vans at Al Quoz while 12 stops are late; want me to move two?" (7). Same length, one more decision shown.

## 5. Pitch ideas

- **Opening hook:** "It is 6 a.m. Sixty deliveries, two warehouses, eighteen vans, one driver called in sick." Then, on screen: the manager asks one question and gets one exact number.
- **"Wow" moment:** the "I noticed" chip turning into an approved re-plan while the driver's phone already shows the new order. Second-best: an out-of-scope question answered "I can't answer that yet" with the backlog id, and then the same question answered after the loop adds the metric (if the founder records it as a later clip, labelled as such).
- **The one number:** the wrong-number rate (target 0) on the golden and held-out sets, always printed next to coverage. Fallback: minutes from "jobs in" to an approved plan, against a measured manual baseline, both dated and repeatable.

## 6. Bigger bets for March and May

- **March:** customer notifications through an official channel; Arabic driver UI (text first, voice after a consented voice); real telematics or a longer simulated day; exception inbox with learned priorities (still deterministic rules); multi-warehouse plans; driver credentials and rosters so auto-assignment is finally safe.
- **May:** a judge-supplied job set solved live on stage; pooled shuttles with per-passenger ride time (OR-Tools, `FLEET_ROUTING_PHASE_02.md` §6.2); weather advisories with a licensed source; a real pilot conversation; the operations-agent direction from the 11 Dec plan as a second pack, if the founder chooses it.

## 7. Ideas considered and parked, with the reason

- **Turn-by-turn navigation inside Masar:** map-provider limits and a large build; hand off to the phone's own maps app instead.
- **Driver ↔ customer chat:** no unofficial messaging integrations in January (`plan.md` §1); the official channel is a March item.
- **Cash on delivery / payments:** needs a real payment adapter with evidence (rules 1 and 4); record "amount to collect" but never show Paid.
- **Driver scoring or discipline:** punitive, and it would turn the agent into a judge of people; keep it to facts a manager reads.
- **AI judging of delivery photos:** an LLM must never decide that a delivery happened (rule 1); a photo is evidence for a human.
- **Live customer map:** contradicts "no customer-facing tracking" and risks showing a driver's position after the journey (rule 8).
- **Arabic voice for drivers:** blocked by the voice-sample scrub (`plan.md` §2); text-only until a consented voice exists.
- **Truck and low-bed routing:** HAV's own D-09 decision.
- **Gamification for drivers:** pressure and privacy concerns; not the agent's role.

## 8. Questions for the founder

1. Is the driver app a separate page in the same dashboard, or a separate installable page? It changes the auth and the demo.
2. Proof: photo, signature, or either? And what is the position retention period?
3. Is a customer page allowed in January, or does the "no customer-facing tracking" line stand?
4. Does the demo company include a warehouse-staff persona, or does the dispatcher do the loading check?
5. Which three "I noticed" rules should ship? They must be deterministic; I suggest idle-vs-late, week-over-week failure change, and capacity near limit.
6. Is the driver's phone a real phone in the video, or the browser device frame (`frontend/src/routes/phone/PhoneFrame.tsx`) with `Demo data`?
7. Should the video show the Google comparison at all, given the storage-terms caveat (D-91)?
8. Import into `apps/masar/` before recording, or record from HAV and import after the deadline (`plan.md` §5 open question)?
