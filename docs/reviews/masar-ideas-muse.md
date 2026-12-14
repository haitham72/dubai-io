# Masar expansion — Muse Max (header fixed by Claude) — 14 Dec 2026
## 1. Verdict
Build with changes. The one-day story fits the Business category well: exact compiled answers, an approved route plan, and a driver loop closed with proof show an agent that understands, decides, uses tools and acts, with numbers a judge can check.
The biggest weakness is two large January builds on split code: this clone lacks QuerySpec stage 2, the routing wiring, the wizard branch and the live-ops plan (all on the Mac), while eligibility (T&C 10.4 prior use) and the scrub stay open.
The 21-day plan is realistic only if the Mac push lands 14–16 Dec and the cut order holds: question-to-exact-answer, driver Start plus Delivered-with-proof, and approval before any change are the spine.
## 2. Gaps (what is missing), ranked
| # | Severity (blocker / major / minor) | Gap | Who notices it (user role / judge) | What to add |
|---|---|---|---|---|
| 1 | blocker | The planner is not built and zero delivery or route metrics exist, so the headline cannot demo | manager, judge | two January metrics served end to end: free vehicles, stops waiting/done/late (features 1, 7) |
| 2 | blocker | No driver role in authz and no stop events, proof or positions anywhere | driver | driver role plus day page plus append-only stop events (feature 3) |
| 3 | major | Warehouse staff are invisible: no loading check, bay list or return intake | warehouse staff | loading check before departure, intake on return (features 2, 6) |
| 4 | major | No failure playbook: breakdown, failed stop and stale-position handling are unwritten here | dispatcher, manager | breakdown re-plan as an approved proposal (feature 5) |
| 5 | major | Ask answers but never notices: the agent proposes nothing from its own compiled numbers | manager, executive | compiled watch rules that raise proposal cards (feature 7) |
| 6 | major | No one-page executive brief from compiled numbers | executive | weekly brief, every number compiled with `as_of` (feature 8) |
| 7 | minor | The customer at the door has nothing (rightly out of January scope) | customer | doorstep card on the driver's phone now, notifications in March (feature 10) |
| 8 | minor | Arabic voice is blocked by the scrub (real-person sample) | driver, field teams | Arabic text first, consented voice later (see §7) |
| 9 | minor | Eligibility answer (17 Dec Q&A) and the scrub gate are still open | founder, judge | gates before recording (§8) |
## 3. New features (12)
### 1. Dispatcher morning board
- **Who and what:** the dispatcher opens one board: today's jobs in, vehicles free at the chosen warehouse, the solver's proposed plan per vehicle, and Confirm. Unassigned jobs list their reasons (capacity, window, unmapped depot). One warehouse per plan in January.
- **Why it matters:** planning becomes a visible agent proposal instead of a form. The judge sees jobs-to-plan in minutes with honest leftovers.
- **Builds on:** routing 2A–2C (`HAV/backend/app/routing/plans.py`, `availability.py`, `capacity.py`, `checker.py`), proposal confirm pattern (`HAV/backend/app/proposals/service.py`), wizard UI pattern (`HAV/frontend/src/features/assign/AssignWizard.tsx`, `wizardState.ts`), phase-02 §1 four steps.
- **Effort:** M. **When:** before 4 Jan.
- **Rules:** nothing books before the manager's tap (rule 3); unassigned-with-reason beats silent drops (rule 1); synthetic data badged (rule 2).
### 2. Warehouse loading check
- **Who and what:** warehouse staff open the run's bay list: ordered stops, quantities, and capacity used vs the vehicle (kg, m3, pallets). They tap Loaded per vehicle; a quantity or capacity mismatch flags the run before it leaves.
- **Why it matters:** covers the warehouse side the plan skips and prevents failed stops caused at the bay, not the door.
- **Builds on:** capacity units (`HAV/backend/app/routing/capacity.py`), phase-02 §4 depot/run model, proposal read-back pattern for the Loaded tap.
- **Effort:** S. **When:** before 4 Jan (thin: list + Loaded tap + mismatch flag).
- **Rules:** Loaded only from the staffer's tap (rule 1); quantities carry source and date (rule 2).
### 3. Driver day page
- **Who and what:** the driver signs in and sees only their own runs: vehicle, warehouse, ordered stops with windows and notes. Start journey shows a visible Location-on indicator; per stop Arrived (optional), Delivered (photo or signature proof required), Not delivered with a reason; End journey stops sharing. A stale-fix indicator shows when the last position ages.
- **Why it matters:** real-world events close the agent loop. The judge watches a stop turn Delivered with proof on one phone and the manager's count move on another screen.
- **Builds on:** LAN-HTTPS dashboard layout (PR #235 per `HAV/STATUS.md`); new driver role extends `HAV/backend/app/authz/policy.py:17` (`ROLES`, no driver today); new stop-event log mirrors append-only audit style; approvals signature component for proof.
- **Effort:** L. **When:** before 4 Jan (thin slice: Start, Delivered-with-proof, Not-delivered-with-reason, End).
- **Rules:** Delivered only from the driver's tap with proof, never GPS or timers (rule 1); location only between Start and End while the page is open, never background (rule 4); driver sees own stops only, others stay redacted (rule 2 + scope).
### 4. Live day map with deterministic alerts
- **Who and what:** the manager watches active vehicles with position freshness, per-stop progress, proof thumbnails, and alerts: stop past window, failed delivery, no position for N minutes. Each alert is a deduplicated rule firing, with the rule name shown.
- **Why it matters:** "tracks the day live" becomes checkable: every alert traces to a rule and an event, never to model prose.
- **Builds on:** OSRM matrix + trip replay (`HAV/backend/app/routing/matrix.py`, map replay per `HAV/STATUS.md`), run/stop events from feature 3, deterministic alert rules (no LLM polling).
- **Effort:** M. **When:** before 4 Jan (map + freshness + 3 alert rules; ETAs planned-first, live only if green).
- **Rules:** ETAs labelled estimates (rule 2); alerts deterministic and deduplicated (rule 4); positions only exist inside journeys (rule 4).
### 5. Breakdown re-plan proposal
- **Who and what:** when a vehicle breaks down (dispatcher taps Breakdown with the vehicle and location), the solver proposes moving its remaining stops to other vehicles. The manager approves one tap; affected drivers' pages update with new stops. Rejected proposals leave the audit trail.
- **Why it matters:** the demo hook ("one van just broke down") pays off as the wow moment: failure in, approved fix out, drivers updated.
- **Builds on:** solver + checker (`HAV/backend/app/routing/solver.py`, `checker.py`), proposal service (409 idempotency, scope re-check), driver page updates (feature 3), phase-02 tiers (logistics rules).
- **Effort:** M. **When:** before 4 Jan (one scenario: breakdown only; other re-plans in March).
- **Rules:** re-plan changes nothing before confirm (rule 3); solver output re-validated by the checker (rule 1 spirit); audit every decision.
### 6. Return-to-warehouse intake
- **Who and what:** after End journey the driver gets a return checklist: undelivered goods count, vehicle issues (free text + photo), odometer reading. Warehouse staff tap Received; the run completes and the vehicle frees for tomorrow's board.
- **Why it matters:** closes the day honestly: leftovers and issues are recorded, not forgotten, and tomorrow's availability is real data.
- **Builds on:** run lifecycle (`confirmed → in_progress → completed`), availability input for feature 1, photo evidence pattern from feature 3.
- **Effort:** S. **When:** March (January: End journey only; intake is the first March slice).
- **Rules:** Received only from the staffer's tap (rule 1); counts carry source and date (rule 2).
### 7. Agent notices and proposes (compiled watch rules)
- **Who and what:** each morning the agent runs compiled checks and raises proposal cards with numbers rendered by code: idle vehicles Thursday (move 12 stops?), a stop late 3 days running (widen its window?), fines clustering on one vehicle (inspect?). The manager approves, edits or dismisses each card.
- **Why it matters:** this makes composable SQL visibly agentic: the agent notices from its own exact numbers and proposes action. The judge sees the loop from number to proposal to tap.
- **Builds on:** QuerySpec compiler + metric registry (`HAV/backend/app/queryspec/compiler.py`, `metrics.py`), January metrics (deliveries done/failed/late, on-time rate, idle vehicles, capacity used), proposal service, oracle pattern (`HAV/backend/tests/analytics/oracles/`).
- **Effort:** M. **When:** before 4 Jan (one rule: idle vehicles; more in March).
- **Rules:** numbers from code over compiled SQL, never model-typed (rule 2); proposal changes nothing before confirm (rule 3); each rule shows its definition and clock (rule 2).
### 8. Executive brief
- **Who and what:** the executive opens one page each Monday: on-time rate, planned vs actual km and minutes, failed deliveries with reasons, idle-vehicle days, week trend. Every number links to the compiled query and `as_of`.
- **Why it matters:** gives the executive role a reason to exist in January and proves the numbers survive a second audience.
- **Builds on:** same January metrics as feature 7, masked `v_*` views plus role masks (`HAV/backend/app/authz/policy.py`, `scope.py`), report pattern (`HAV/backend/app/reports/`).
- **Effort:** S. **When:** March.
- **Rules:** no adjectives without numbers; every figure traceable (rule 2); role-masked fields stay masked (rule 2).
### 9. Proof gallery and failed-reason ledger
- **Who and what:** every Delivered event keeps its photo or signature; the manager filters proofs by run, driver and day. Every Not-delivered keeps its reason; the ledger counts reasons per week (absent, wrong address, refused, no access) from events only.
- **Why it matters:** proof turns "Delivered" from a claim into evidence, and the ledger turns failures into next week's fixes.
- **Builds on:** stop events (feature 3), existing media/report patterns, `Synthetic data` badges on demo proofs.
- **Effort:** S. **When:** before 4 Jan (gallery + counts; trends in March).
- **Rules:** 100% of Delivered events carry proof and actor (rule 1); counts from events, denominators stated (rule 2).
### 10. Doorstep card
- **Who and what:** at handover the driver shows the recipient a card on their own phone: company name, item count, and a Delivered confirmation the driver taps after handover. No customer app, no tracking link in January.
- **Why it matters:** covers the customer role minimally without opening customer-facing scope: the doorstep moment is visible on camera.
- **Builds on:** driver page (feature 3), order quantities from the run.
- **Effort:** S. **When:** March for anything beyond the on-phone card.
- **Rules:** recipient sees only their own stop (rule 2 + scope); tap by the driver only (rule 1).
### 11. "Can't answer yet" list
- **Who and what:** every unsupported or clarified question lands in a manager-visible list with its count and the reason the form cannot express it. The list is the backlog the `composable-sql` loop works through; each shipped metric names the questions it unlocked.
- **Why it matters:** turns the honesty beat into a product feature and shows coverage growing by construction, which is exactly the headline claim.
- **Builds on:** `unsupported` mode (`HAV/backend/app/queryspec/spec.py`), skill loop (`.claude/skills/composable-sql/SKILL.md`), golden + held-out gates (§17.5: off/shadow/serve, templates stay rollback).
- **Effort:** S. **When:** before 4 Jan.
- **Rules:** refusals logged with reasons, never silent (rule 1); coverage, accuracy-when-answered and wrong-number rate scored separately (rule 2).
### 12. Rehearsal mode
- **Who and what:** one command resets the demo database to seed 42 and replays the demo drive on fixed positions, every frame labelled Demo data. The full demo script runs twice with identical numbers before recording day.
- **Why it matters:** de-risks the 2-minute video and the real-GPS fallback: if the drive cannot run live, the replayed take is honest and ready.
- **Builds on:** deterministic seed pattern, demo-reset precedent (`HAV/STATUS.md` investor demo reset), phase-02 fake transports for OSRM/Google.
- **Effort:** S. **When:** before 4 Jan.
- **Rules:** replayed positions always labelled Demo data, never presented as live GPS (rule 2); numbers identical across two runs (rule 1).
## 4. Top 3 to add before 4 Jan
Pick the driver loop (3), the breakdown re-plan (5) and one watch rule with two served metrics (7: idle vehicles + stops waiting/done/late). The driver loop supplies the real-world events everything else counts; the re-plan is the demo's wow and the "when things go wrong" answer; the watch rule proves the headline (composable SQL that notices and proposes) with the smallest planner surface. They push out: live ETAs (ship planned ETAs), Arabic voice (ship Arabic text), return intake and executive brief (March), doorstep card beyond the on-phone card (March). The 2-minute demo changes from ask-then-plan-then-drive into a loop: compiled proposal opens the ask half, the driver closes stops with proof mid-video, and the breakdown at 0:00 resolves into an approved re-plan at 1:25.
## 5. Pitch ideas
Opening hook (keep the plan's): "60 deliveries, 2 warehouses, one van just broke down." Wow moment: the driver taps Delivered with a photo and the manager's compiled count moves within the same minute — then the breakdown re-plan approval updates two drivers' pages live. One number: 0 wrong numbers on the golden plus held-out question sets with coverage stated separately (UNVERIFIED until the planner runs; quote only measured runs, twice, cache bypassed).
## 6. Bigger bets for March and May
Customer notifications through an official channel (no tracking links until privacy-cleared); telematics and fuel-card integrations as read-only adapters; more QuerySpec domains (fuel, maintenance, accidents) through the same off/shadow/serve gates; multi-warehouse plans; one real pilot route feeding the May live final (judge-supplied jobs → plan → approval → real phone → re-plan). The company-operations direction stays a May option only if the founder chooses it.
## 7. Ideas considered and parked, with the reason
Customer live-tracking link: opens recipient privacy and scope; the doorstep card replaces it. Auto-dispatch without approval: banned by rule 3; the solver proposes, people dispose. Individual driver scoring or ranking: surveillance risk and easy to game; team-level on-time and failure-reason counts replace it. Dynamic pooling, VIP pooling, trucks: out of phase-02 scope (`FLEET_ROUTING_PHASE_02.md` §11). In-app payment, filing or registration: Masar never files, pays or registers; drafts stay drafts. Arabic voice in January: blocked on a consented voice sample (scrub); Arabic text ships first.
## 8. Questions for the founder
1. Builders for tracks A (planner + metrics), B (driver page) and C (live map + re-plan)?
2. Import into `apps/masar/` before recording, or record from HAV and import after the deadline?
3. Proof of delivery: photo, signature, or either — and position retention period?
4. Real drive or replayed drive for the video (rehearsal mode covers the fallback either way)?
5. Demo company: Demo Water Co. or another synthetic company — and confirm the per-vehicle price wording?
6. What did the 17 Dec Q&A answer on pre-contest code, and does the fallback (rebuild January flow in `apps/masar/`) trigger?
7. Which watch rule after idle vehicles: repeat-late stop, fine cluster, or capacity crunch?
8. Are Google APIs in the demo per D-91 only, with nothing persisted (phase-02 2D gate)?
