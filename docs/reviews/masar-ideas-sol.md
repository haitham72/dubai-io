# Masar expansion — Astra 6.3 high, drafted by GPT-6.2 Sol medium — 14 Dec 2026

## 1. Verdict

Build with changes
Masar fits Business when a dispatcher can see a delivery problem, act on it with a manager’s approval, and follow it through to driver evidence.
Its biggest gap is that unfamiliar questions often fail. A technically valid form can still choose the wrong meaning of “free,” “late” or “today.” The demo must show how Masar recovers from that gap and how a verified answer leads to a specific action.
Twenty-one days across three entries is realistic for one depot recovering a small backlog if the early code and eligibility gates clear. Full same-day reassignment, delivery reconciliation and customer messaging belong on the expansion roadmap.
The official rubric is unavailable. I assume a judge will value an observed operational improvement and a decision the prototype can explain.

## 2. Gaps (what is missing), ranked

| # | Severity (blocker / major / minor) | Gap | Who notices it (user role / judge) | What to add |
|---|---|---|---|---|
| 1 | blocker | New wording and combinations fail in different ways. The planner may choose the wrong meaning, the form may lack a primitive, or execution may fail. A correct answer can still dead-end at the chat. | Dispatcher / executive / judge | Clarify ambiguity in the moment, distinguish missing coverage from a data error, then plan from verified facts. Grow question families through a reviewed skill workflow (#1, #9). |
| 2 | blocker | Existing code reuse and scrub gates are open. The inspected Windows checkout has the fines-only compiler. Executor, planner, delivery metrics and the live operating path were not verified here. | Founder / judge | Resolve eligibility at the 17 Dec Q&A. Bring missing work to one checkout and prove the narrow flow or use an eligible original rebuild. |
| 3 | blocker | Current plan visibility follows creator/task ownership. The dispatcher cannot assume another persona can open their draft and approve it. | Dispatcher / operations manager | January manager does dispatch and approval in one persona. Add an explicit scoped reviewer grant for the two-person flow in March (#4). |
| 4 | blocker | Driver identity and run events are new. Existing stop redaction treats private transport as sensitive, with ordinary residential logistics drops potentially outside that classification. | Driver / customer | Driver-to-beneficiary binding, own-run authorization, residential stop classification and a minimal event path (#3). |
| 5 | major | Booking a run says little about whether the right stock is staged or which van can leave. | Warehouse staff / dispatcher | A departure manifest in January and quantity-level loading and holds in March (#2, #5). |
| 6 | major | A stale phone position, a failed stop and a disabled vehicle need different responses. Existing edit and cancel APIs act on drafts or whole plans. | Driver / operations manager | Explain each exception and its permitted next step, then build scoped atomic reassignment of remaining stops (#8, #11). |
| 7 | major | Failed and partial deliveries leave inventory and customer expectations unresolved. | Warehouse staff / customer | Count units back, resolve discrepancies and approve the precise customer update (#6, #7). |
| 8 | major | The application copy predates the warehouse refocus and mixes proposed capabilities with readiness and time savings claims. | Executive / judge | Update it from the rehearsed January flow. Preserve measured timing, eligibility evidence and a checklist of demonstrated features (§4–5). |

## 3. New features (8–12)

Paths beginning with `backend/` or `frontend/` refer to the separate HAV checkout. Skill paths refer to the contest repo. This is a source review. No live results or failure rates were measured. All January surfaces use English and a persistent **Synthetic data** label. Show the source and time of each value, including counts, and label estimates. Effort estimates are for one developer with AI coding agents.

### 1. Turn an unfamiliar question into a checked dispatch plan

- **Who and what:** The ops manager asks “Where are we behind today?” The agent asks what they mean, presenting a code-labelled, valid **Open deliveries scheduled today** form and identifying late arrivals as a separate measure outside this January slice. The manager chooses open deliveries. The compiler counts distinct delivery job IDs with current status `open`, grouped by permitted depot, for the resolved Dubai day. Code ranks by count, shows ties and the evidence time, and asks the manager to pick one warehouse if tied. Call this “most unassigned deliveries”. A high count alone does not establish lateness. The agent offers **Review a run for these jobs**. A second scoped read fetches the matching job references at the same snapshot. A changed count forces a refresh. The preview checks vehicles and named drivers before running the solver. Read-back lists the exact run, planned stops and unassigned jobs. The manager taps to acknowledge and confirm.
- **Why it matters:** The result determines what the agent proposes. Show a genuine alternative: an unavailable vehicle stays blocked and the checked plan uses an eligible standby vehicle. If there is no feasible run, the agent shows the blockers and leaves the jobs open.
- **Builds on:** The typed form in `backend/app/queryspec/spec.py` lacks a depot reference and rank key. `backend/app/queryspec/compiler.py` currently compiles fines. Adding a metric label alone cannot extend that path. Add a scoped delivery view, open-delivery count, depot subject and ranking, and read-only execution. Count once per job before joining evidence. Constrain every source by fleet. Use `backend/app/routing/availability.py`, `backend/app/api/v1/routes_route_plans.py` and the plan service. `create_draft` already narrows to open jobs at the selected depot and date. Wire the independent `backend/app/routing/checker.py` into the production preview and confirmation gate. Test wiring is insufficient.
- **Effort:** L. **When:** before 4 Jan.
- **Rules:** 1, 2, 3, 6. Code renders the number and definition. For a supported valid form whose execution fails, keep the normalized form available for retry and show a data error. An unsupported measure can offer a supported question with its own definition for the manager to choose. A successful zero with known source coverage yields “No open deliveries.” Empty scope, unresolved ambiguity, unsupported queries and data errors yield no action candidate. Bind the action evidence to the job set and recheck every job, version and current constraint on confirmation. A changed job set requires fresh evidence and approval.

### 2. Departure manifest

- **Who and what:** The dispatcher opens the confirmed run and sees a compact manifest with vehicle, driver, load quantities by packaging unit, ordered stop references and any missing values. Warehouse staff compare it with the staged goods and tell the dispatcher when there is a mismatch. In January the manager records **Staged** or **Hold** after reviewing that exact run version. Start journey checks the current handoff and blocks a held run, with the reason shown to the driver.
- **Why it matters:** Dispatch can distinguish “reserved” from “physically ready.” This adds a visible warehouse action before the driver’s first tap. If time is tight, keep the one-screen manifest as a read-only preparation check and defer the staged/hold write to #5.
- **Builds on:** Confirmed plan version, run, stop order and job demand in `backend/app/models/routing.py`. Add a separate manifest quantity field and event. Capacity units in `backend/app/routing/capacity.py` need a verified packaging conversion before they can represent case counts.
- **Effort:** S for one manifest and one run-level handoff. **When:** before 4 Jan.
- **Rules:** 1, 2, 3. Staged and Hold come from a human tap, dated and attributed. Keep the warehouse view on stop references and quantities and reserve addresses for roles with an operational need. A revised run requires a fresh handoff.

### 3. Driver receipt and recoverable stop event

- **Who and what:** The signed-in driver sees only their confirmed run. **Start journey** names who can see the position and when sharing ends. The driver taps to start foreground sharing. Pause on hide or lock and stop on End. The manager sees the last fix and its age. **Delivered** previews the chosen proof, then the driver submits that stop event. **Not delivered** takes a reason. A failed upload stays “Pending upload,” with a Retry button and the chosen proof intact during the open session. Server acknowledgement replaces the local state with a receipt. The driver can end tracking immediately, even while an event remains pending.
- **Why it matters:** Phone retries preserve evidence and a real delivery is counted once. A judge can see the recorded stop and its evidence immediately. If a stale run version makes submission invalid, the UI lets the driver retain and show the evidence to dispatch for reconciliation.
- **Builds on:** New driver principal bound to `RouteRun.driver_beneficiary_id` in `backend/app/models/routing.py`. Extend `backend/app/authz/policy.py`, `scope.py` in that directory and `backend/app/routing/redaction.py`. Reuse receipt ideas in `backend/app/models/workflow.py`. Add run/stop events, evidence storage and ownership controls. If signature is selected, extract only the draw control from `frontend/src/features/approvals/signatures.tsx`, which otherwise uses saved approval signature records.
- **Effort:** M beyond the core D31 page. **When:** before 4 Jan.
- **Rules:** 1, 2, 3, 4. Server validates driver, current run, stop, proof and event ID. Event retry reuses the same ID and conflicting payloads fail. Accept fixes only inside an active journey and only with the current session. On connection loss, stop collecting locally when the driver taps End and show stale remotely until the stop receipt lands. Residential delivery redaction must cover API and exported/query evidence in each role.

### 4. Dispatcher intake and assigned reviewer

- **Who and what:** The dispatcher imports today’s jobs into a preview. Duplicate order references, missing address matches and invalid windows show as row-level exceptions. The agent explains each rejection and proposes an explicit include/exclude set for review. After the dispatcher confirms that import, they prepare a route draft for a named manager. That manager sees the exact version and what changed since the prior review.
- **Why it matters:** Bad rows stop at intake instead of becoming missed deliveries, and a real company can hand work across two roles.
- **Builds on:** `RouteJob` and proposal versions in `backend/app/models/routing.py` and `backend/app/models/workflow.py`. `_visible_proposal` in `backend/app/proposals/service.py` and `_visible_plan` in `backend/app/routing/plans.py` currently enforce creator/task visibility. Add an explicit reviewer record scoped to proposal, depot and version.
- **Effort:** M. **When:** March.
- **Rules:** 1, 2, 3. A dispatcher approves the precise import rows and a permitted manager confirms the plan. Show source file time and row counts. Keep external address lookups behind approval of the exact fields to be sent. On reassignment or a newer draft, invalidate the old review grant and read-back.

### 5. Load verification and departure holds

- **Who and what:** Warehouse staff open a run’s staging list, record counted units, review the difference from planned units and tap **Release** or **Hold**. A short load triggers a proposed dispatch action. The action includes the known affected stops and suggests reducing or delaying a stop only if the revised demand, service window and inventory availability are checked.
- **Why it matters:** The shortage surfaces while the van is still at the warehouse. Measure how many manifest mismatches the rehearsal detects before departure, against the fixture’s known mismatches.
- **Builds on:** #2, plus demand, window and run/stop association in `backend/app/models/routing.py`. Add a depot-scoped warehouse role and actual counted units. Recheck affected route capacity and reservations in the plan service before approving a revision.
- **Effort:** M. **When:** March.
- **Rules:** 1, 2, 3. Inventory quantities are staff attestations with unit and date. Release is explicit and tied to a run version. A partial delivery needs its own record and explicit treatment. A short load never silently changes the promised quantity.

### 6. Customer delivery window and change request

- **Who and what:** The dispatcher approves the exact recipient, message and current window. The customer opens a one-order link, sees the window and last update, and can **Request a new window**. The agent checks candidate windows against depot hours and capacity. It proposes one feasible change for manager approval and shows the request as pending until the approved booking event.
- **Why it matters:** Customers get a useful answer during a delay and dispatch has a structured request instead of a phone note. Track time from request to authoritative decision and the share of requests with a disposition.
- **Builds on:** Job windows, route versions and stop evidence from #3. `backend/app/notifications/email.py` is an internal assignment notifier. Add a customer-specific sender and delivery receipts. The customer view and request flow are new.
- **Effort:** M. **When:** March.
- **Rules:** 1, 2, 3, 4. An approved send stores the message and recipient and a provider receipt shows what actually sent. Label the window as planned or estimated. Use a scoped, expiring link, omit proof and vehicle location, and ask again when the recipient, content or window changes.

### 7. Return count and reattempt handoff

- **Who and what:** At the warehouse, staff open the ended run, count returned goods by stop reference and unit, and record a disposition such as **Restock**, **Damaged** or **Keep for reattempt**. Code compares loaded, accepted and returned units. When quantities disagree, the agent cites the unmatched lines and proposes a specific reconciliation or a reattempt slot. The manager approves the exact correction or replacement job.
- **Why it matters:** Failed drops stop disappearing into paper notes. Warehouse staff know what physically came back, and dispatch gets a queue of eligible reattempts. Show unresolved items and their age.
- **Builds on:** #3 and #5, `RouteJob` demand and run/stop linkage in `backend/app/models/routing.py`, and the receipt/audit pattern in `backend/app/models/workflow.py`. Add return and reconciliation events. Keep a failed attempt linked to its succeeding job.
- **Effort:** M. **When:** March.
- **Rules:** 1, 2, 3. Counted stock, delivery proof and custody transitions are separately dated. Duplicate returns replay by ID. A discrepancy stays open until resolved with evidence. No inventory or order-system write happens without the exact approval.

### 8. Exception desk with an owner and next step

- **Who and what:** The operations manager sees a queue with **Location stale**, **Stop outside window**, **Delivery failed** or **Vehicle unavailable**. Each card shows the source, time, affected stops and a proposed next step: check in with a driver, evaluate a new window, send the job to the return queue or prepare a rescue preview. An operator can acknowledge a card and assign a named owner before any outreach.
- **Why it matters:** Dispatch can triage before acting and distinguish stale telemetry from an actual vehicle incident. Measure time from first recorded exception to an acknowledged or approved response.
- **Builds on:** #1 and #3, `backend/app/routing/availability.py` reason codes, and the event/audit records in `backend/app/models/workflow.py`. Add deterministic triggers keyed by run, class and incident, plus an evidence model and a policy-driven menu of actions.
- **Effort:** M. **When:** March.
- **Rules:** 1, 2, 3, 4. Trigger on accepted events and deterministic deadlines. The model explains allowed options. A stale fix says “last location” with its age and cannot label a breakdown. Operator approval is required for an assignment, message, stop change or replan.

### 9. Fix a family of questions when one fails

- **Who and what:** An executive who asks “Which warehouses have deliveries waiting and vans free this afternoon?” sees which part Masar can answer and the definition of “free” before choosing a supported question. They can flag the coverage gap or correct a result. The founder sees a local queue clustered by meaning with counts, wording variants and disposition. Triage with a valid hand-filled spec: if that spec answers correctly, improve planner examples or clarification. If the spec cannot express the question, propose a reusable primitive, such as availability by depot and time range. If the hand-filled spec gives the wrong number against an independent calculation from base tables (the oracle), disable that answer family and isolate the compiler, metric or source error.
- **Why it matters:** A reusable eligibility rule helps answer “How many vans are eligible at this depot?” and “Rank depots by eligible vans.” “Which depots have none?” additionally needs an authorized depot list with zero counts retained. “Tomorrow morning” needs a defined future interval. Keep each unsupported combination visible until that capability passes its own tests. The founder can prioritize by frequency and verify coverage on paraphrases that were withheld. The executive gets a dated aggregate with the availability rule and cannot mistake an unassigned van with missing inspection data for an eligible van.
- **Builds on:** `.claude/skills/composable-sql/SKILL.md` already describes intake, sanitized packets, approval and oracle review. Add in-product feedback and meaning-level triage around it. Keep the registry definition in `backend/app/queryspec/metrics.py` and the date logic in `backend/app/queryspec/dates.py`. Reconcile availability against `backend/app/routing/availability.py` and an independently written base-table oracle with a reserved van, a blocked van, an unknown capacity and a Dubai day boundary. Define how time-range availability differs from the current vehicle day prefilter before serving it.
- **Effort:** S for one manual review using the existing skill, M for the in-product queue. **When:** before 4 Jan for the review, March for the queue.
- **Rules:** 1, 2, 3, 5. Store raw examples only in the skill’s access-controlled local queue, with an explicit save action. The review packet uses the sanitized question, allowlisted sample values and definitions. Require a leak check on the exact payload, explicit approval of that send and an isolated tool-less recipient. Approval to implement is separate. Measure correct answers, coverage and wrong answers separately, preserve old meanings, and shadow replay held-out questions before serving. A failed family stays disabled while reliable families continue.

**How #9 diagnoses a new question.** The examples below are proposed tests. Record the path that actually ran, such as template, cache, planner or compiler. The founder reports failures on new questions. The cause is UNVERIFIED until a local replay. The inspected checkout cannot establish a stage 3 planner failure.

| Question or symptom | What the operator sees | What the builder does |
|---|---|---|
| “What still needs a van?” | “Do you mean open deliveries, or assigned runs that cannot leave?” Only supported readings are selectable. | Mark `vague` or `clarify`. Keep the chosen reading. If a hand-filled form works, improve interpretation and test a fresh paraphrase. |
| “Which depot has the most open deliveries today?” | Show metric, date, depot scope and ranking before **Plan these jobs**. Offer **Change meaning** beside the answer. | If inexpressible, mark `unsupported`. Add the reusable count and grouping from #1. On correction invalidate the old result and proposal. |
| “Which jobs were open yesterday at noon?” | Explain the missing historical snapshot. Offer current open jobs scheduled for yesterday only as an explicitly different question. | Current `RouteJob.status` and `plan_date` do not reconstruct past status. Require event history before enabling this reading. |
| Correct-looking count, wrong depot or day | **Report wrong answer** freezes the disputed result and blocks dispatch from it. | Mark `wrong`. Replay the same scope and clock without cache. Compare intended form, selected form and base-table result separately. |
| Query timeout or unavailable source | “Couldn’t check deliveries. Retry.” No number, no action. | Mark `error`. Inspect execution and connectivity before proposing any schema expansion. |

**Keep the skill useful as failures accumulate.** `.claude/skills/composable-sql/scripts/failed_queries.py` currently counts matching sanitized wording after case and whitespace normalization. Add a local, reviewer-confirmed family key for metric, scope type, grouping, period and missing operation. Preserve each occurrence’s status and execution path, so a later wrong answer cannot disappear under an older refusal. Show the founder **Affected phrasings**, **Proposed fix** and **Retest**. Review wrong numbers first, then recurring gaps by frequency. Never publish raw queries to a shared dashboard.

**Approval boundary.** Use `sample_packet.py` and `propose.py` from that scripts directory only after review. Stop on a missing denylist or a leak. Preview the sanitized schema and allowlisted sample packet, approve that exact outbound payload and recheck it at send time. Review the proposed definition, sibling cases, risks and independent oracle before separately approving implementation. No runtime code generation or automatic rollout.

### 10. Overflow planning across depots

- **Who and what:** A manager asks where to dispatch a backlog that the home depot cannot take. Masar compiles counts by allowed depot, checks vehicle and driver availability, verifies stock already staged at each depot, and gives feasible scenarios plus rejected ones with specific reasons. A manager previews each changed job, new depot, window and run before approving a scenario.
- **Why it matters:** Managers can use spare capacity across depots without silently queuing stock that does not exist there. Measure how many eligible stops each scenario covers under the same demand and policy inputs.
- **Builds on:** `Depot`, `RouteJob` and reservations in `backend/app/models/routing.py`, `backend/app/routing/availability.py`, #5 and #9. The current plan service selects by one depot. Add grouped per-depot previews and an atomic approval across changed depots.
- **Effort:** L. **When:** May.
- **Rules:** 1, 2, 3. Require current stock and role scope at each source and destination. Recheck scope, job and reservation versions atomically. An expired scenario gets a new preview. Start with orders physically serviceable from either depot and defer stock transfers.

### 11. Rescue the remaining stops

- **Who and what:** A driver explicitly reports a disabled vehicle. The manager opens a rescue preview showing already-served stops, the untouched remainder, the proposed replacement run, custody handoff, capacity and estimated windows. After review the manager approves that transfer. A driver and warehouse/operator each attest to any physical handoff they perform. When feasible, the replacement driver sees the new run and can start only after the handoff is recorded.
- **Why it matters:** Recovery saves the remaining work without rewriting the first driver’s history. If no vehicle or driver meets the constraints, show which stops have no checked replacement and leave them in the exception queue.
- **Builds on:** #5, #7 and #8. `backend/app/routing/plans.py` currently edits drafts and can cancel a confirmed plan wholesale. Add a separate partial reassignment kind using reservation locks, receipt and audit primitives from `backend/app/models/routing.py` and `backend/app/models/workflow.py`. Preserve completed and in-flight stops and version the remaining stops atomically.
- **Effort:** L. **When:** May.
- **Rules:** 1, 2, 3, 4. A driver confirmation or trusted event establishes the vehicle state. In one transaction, recheck remaining stops, reservations, capacity, current route version and handoff conditions before applying the approved diff. Competing stop events or handoffs stale the proposal. Client retries resolve to the original receipt or a new review. Estimated ETA stays labelled.

### 12. Guided day setup and traceable closeout

- **Who and what:** A new operator creates a depot with operating hours and units, reviews a CSV preview of jobs, vehicles and drivers, assigns roles, and sees a list of missing values blocking real dispatch. For the finale, a judge can supply a bounded set of jobs in the same schema. The manager closes a run by reviewing counts of completed, failed and unaccounted stops and any return discrepancies, with each row linked to the approved event.
- **Why it matters:** A new customer can get to the first run using their own inputs, and a judge can pick a bounded scenario live. The executive receives a traceable daily record while the operator still sees unfinished work.
- **Builds on:** #4, #7 and #9, `backend/app/authz/scope.py`, `backend/app/routing/seed.py` for a labelled practice workspace, and data versions in `backend/app/models/workflow.py`. Add reviewed onboarding inputs and tenant-scoped closeout projections.
- **Effort:** L. **When:** May.
- **Rules:** 1, 2, 3, 4, 6. Practice data stays labelled and isolated. Import, role grant, closeout and export each identify the exact action for approval. Unknown quantities and incomplete evidence stay visible. Customer access stays scoped to one order.

## 4. Top 3 to add before 4 Jan

1. **#1 Open jobs to approved recovery run.** Make one delivery metric, one depot grouping and one grounded action work end to end. Push general idle/capacity/km metrics, cross-depot planning and general replan out of January. Use the composable-sql skill for one reviewed gap in this family. Keep a tiny held-out set covering alternative wording, wrong date/depot, date rollover, ties, zero rows and a missing measure. Track correct answers, coverage and wrong results separately. Reserve a scored unsupported turn and a sibling-question check for the 6-minute pitch if the 2-minute edit is tight.
2. **#2 Departure manifest.** Use one confirmed run, a single preparation screen and the quantities already in the fixture. The January dispatch persona is the manager acting as dispatcher. Push warehouse role, scan-based loading, packaging conversion and stock actions to March. The driver opens a run that the warehouse has reviewed.
3. **#3 Driver receipt.** Keep D31’s Start journey, foreground tracking and estimated ETA in the January build. Use one proof method, retry in the open session and one grounded Not delivered reason. Push durable offline queues and multiple proof methods out. Rehearse foreground HTTPS; if phone location is unreliable, label replay on screen and retain fresh/stale semantics.

**January test for unfamiliar questions.** Give the builder a development case such as “Count open deliveries for this depot today.” Have a different reviewer seal unseen wording and combinations before tuning. Test both English and Arabic internally. Keep contest footage in English. Use a dated synthetic fixture where the warehouse with the most open jobs differs from the one with the most late jobs. Include a planned job with several evidence rows, an excluded fleet, an empty permitted warehouse and a Dubai midnight change. A wrong interpretation must be able to produce a visibly different result.

- Pin the Dubai clock, role, data revision and expected interpretation. `.claude/skills/composable-sql/scripts/adapters/masar.py` has a fixed demo clock. Align it with `backend/app/analytics/runner.py` and the route fixture. `backend/app/queryspec/dates.py` has no “tomorrow” preset today. Never silently fall back to today.
- Start with hand-filled forms. Compare compiled results with independent base-table queries in `backend/tests/analytics/oracles/` on an isolated seeded test database and check template parity where an equivalent exists. Then run natural-language questions in shadow mode. Log the chosen form, scoped result and refusal reason locally. Keep unsupported and intentionally ambiguous controls separate from answerable questions.
- Report **correct answers / all answerable questions**, **answers given / all answerable questions** and **wrong numeric answers / numeric answers given** with raw counts. An empty denominator means “unmeasured”. Score correct clarifications and refusals separately. A system that refuses everything cannot pass. Show before and after on the same held-out set, then retire any item exposed during debugging.
- Require the promised family to answer every clear in-scope case correctly on two identical cache-bypassed runs, with zero wrong figures, no scope leak and no regression in older cases. Retest with warm caches after a depot change, a date change and a plan confirmation. Include registry version and execution path in the cache key alongside scope and data revision. Keep failed families off. Label any fallback template honestly. See HAV `Plan/plans/fleet_agent_architecture.md` §17.5 and `backend/app/agent/loop.py`.

**Delivery sequence.** By 17 Dec, resolve eligibility with the organisers and locate the missing code; apply the D28 scrub gate before import and recording. By 22 Dec, integrate the single ranked metric, availability check, checked draft and driver event path at one depot. The default matrix in `backend/app/routing/providers.py` is unconfigured in this checkout. Prove the provider and solver on the recording machine. Use a labelled, checked fixture preview on failure, with live approval disabled for that preview. If the query path or real approval loop is missing, fix it before recording and show only verified capabilities. Freeze 23–24 Dec and run the same fixture twice, including one stale confirmation and repeated delivery retry. Keep the 25–28 Dec test period for a permitted rehearsal, avoid operational use under D26, then record by 31 Dec for the 1 Jan internal submission target.

**Two-minute cut.** 0:00–0:12 show the missed loading slot and ask “Where are we behind today?” 0:12–0:35 clarify open deliveries, show the compiled ranking and select the suggested depot. 0:35–0:55 ask a differently worded, depot-specific count. Show the matching total and **Review a run**. 0:55–1:15 show the checked draft, approval and booking receipt. 1:15–1:43 show the manifest, Start, foreground map, Delivered with proof and End. 1:43–2:00 refresh the same count, show what remains and the measured planning time. Label the drop in open jobs **Assigned by approval**. The later proof establishes delivery separately. Use the same order references throughout. A rehearsed paraphrase demonstrates behavior and stays outside the unseen benchmark.

## 5. Pitch ideas

- **Opening hook:** “A loading slot was missed. Which warehouse still has deliveries waiting, and which van can leave?” Open on the dispatcher’s decision with a visible Synthetic data badge.
- **Wow moment:** The compiled answer points to one depot and leads to a checked standby run. The proposal shows the order references, capacity and excluded jobs. The manager’s tap commits the booking. A driver’s proof closes the same stop in the manager view.
- **One number:** Median time saved from release of the same job inputs to an independently checked and approved plan in a paired rehearsal. Use the same jobs, constraints, ready states and eligibility checks in the timed spreadsheet and Masar flows. Alternate method order and log date, paired trial count, platform, both raw timing sets and failed attempts. Report the signed median across valid pairs only alongside failures. Label synthetic trials and claim no operational savings until measured. If the comparison falls through, report the observed Masar time as a single-flow rehearsal result.

## 6. Bigger bets for March and May

- **March:** Ship a complete two-role dispatch and warehouse day. Connect #4 intake and reviewer handoff to #5 release, then the #8 exception desk to #7 returns and the #6 customer change request. Demonstrate one ambiguous address left pending, one approved run, one failed stop returned with its quantity reconciled, and one approved customer update. Use #9 to release the next question family executives and dispatchers ask repeatedly. Seek pilot feedback within the eligibility boundary.
- **May:** Build #12 onboarding for a judge-provided fixture, #11 live rescue and #10 overflow on top of stable custody, reservations and scoped approvals. Rehearse on a real phone with a mid-run disconnection, a stop-event race and a backup receiver. Live demo a checked plan, approved change, driver proof and reconciled return from the same workday. Treat broader operations packs and telematics as future options unless this loop is fully working.

## 7. Ideas considered and parked, with the reason

- Background tracking with the phone locked. It would require changing Block A rule 4 and D31’s foreground-only decision. Use last-fix age and a visible reconnect path.
- Automatic rerouting or customer messages when a predicted window slips. It would require changing rule 3. A deterministic alert can prepare a proposal and show the exact action for approval.
- Inferring Delivered from presence at the address would require changing rule 1. GPS is useful for an ETA estimate. Delivery requires the driver event and proof.
- Native driver app, general fleet analytics and business packs in January. They compete with the single warehouse-to-doorstep workflow. March can add reusable delivery metrics using the composable-SQL review and oracle process.
- Commercial pilot during the contest. D26 keeps the system undeployed. Contest permission for a specific pre-final exercise is UNVERIFIED. Use synthetic rehearsals and non-operational interviews pending a documented answer.

## 8. Questions for the founder

1. Which recurring failure should seed the first skill review, a misunderstood question, a missing combination or a wrong figure? I would start with a wrong figure if one is reproducible.
2. Which original code or rebuild path will the organisers permit under the prior-use terms? Can the planned short-route exercise run as a synthetic rehearsal while D26 remains in effect?
3. Can the January manager act as dispatcher for this rehearsal, with distinct staff roles deferred until March?
4. Which proof method should January use, and what retention period should govern photo evidence and foreground positions?
5. What constitutes a ready load and when can it be released with exceptions? Who can approve a discrepancy at return?
6. Which staff member can supply and run the timed manual planning procedure under the same freight, service windows and eligibility constraints?
