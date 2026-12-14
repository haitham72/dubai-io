# Dubai-io coding orchestrator (Runtime) expansion — GPT-6 (Codex) — 14 Dec 2026

## 1. Verdict

Build with changes

A developer should be able to delegate a change to a personal tool, see which agents contributed and resume interrupted work without sending the project twice.
The largest gap is the assumption that a signed-in CLI with hooks is a controllable worker. Authentication, permission to automate, live progress and verified completion each need different evidence.
March is realistic for a local supervisor, one verified adapter running independent sessions and a second adapter if its account terms and runtime tests pass. Four interchangeable subscriptions are UNVERIFIED.
Keep orchestration LATER throughout the January window. D25 and Round 3b preserve the taxi recovery demo in `docs/plan/personal/plan.md` R3.2. The March build is separate from the single tracker asset in `architecture.md` §15.2.

## 2. Gaps (what is missing), ranked

| # | Severity (blocker / major / minor) | Gap | Who notices it (user role / judge) | What to add |
|---|---|---|---|---|
| 1 | blocker | A CLI can be installed and signed in while the selected account cannot serve this workflow. | Developer, founder | Separate installation, authentication, service availability and allowed use. Gate each adapter by version and account mode (#1–2). |
| 2 | blocker | The existing desktop resume handler returns arguments. No managed process is attached to that response. | Developer reopening the editor | Give one local supervisor ownership of child processes, persisted attempts and reconnects (#3, #7). |
| 3 | blocker | A status snapshot may belong to another session in the same folder. A stopped hook can leave a plausible old reading. | Developer with parallel sessions | Correlate every event to an attempt. Let only execution and verification evidence advance the run (#5–6). |
| 4 | major | The single-adapter request in §5.3 cannot represent dependencies, overlapping edits, partial failures or a retry of one part. | Orchestrator, reviewer | Persist a small dependency graph and schedule only eligible nodes (#4). |
| 5 | major | The design does not say what survives if a worker stops mid-write or the editor disappears. | Developer, support | Stop receipts, an unknown state and recovery by exact session and revision (#7). |
| 6 | major | Context used, subscription quota, token usage and actual charges can be mistaken for each other or counted twice. | Account owner | Normalize usage with source-specific counting rules and shared reservations (#8). |
| 7 | major | Individual successes can still produce a broken combined patch. | Reviewer, judge | Rehearse the combined change away from the user's branch and retest its exact digest (#9). |
| 8 | minor | A provider update can invalidate event parsing without a visible failure. | Maintainer | A repeatable compatibility check and per-capability downgrade (#10). |

## 3. New features (8–12)

These are proposals. File references are relative to the contest repo unless prefixed `ide-companio/`, the separate read-only sibling checkout. Rule numbers refer to Block A. S, M and L estimate effort for one developer with coding agents. Provider names below identify engineering dependencies only. Use neutral labels such as **Builder**, **Test writer** and **Reviewer** in contest material.

### 1. Check what each local agent can do

- **Who and what:** The developer selects **Check agents**. Resolve each approved executable outside the repository search path. From a neutral directory, run its documented version probe and inspect supported commands without loading project plugins. Return separate fields for installed version, sign-in evidence, permitted mode, streaming, interruption, exact resume and metering. Show the reason a control is disabled.
- **Why it matters:** “Installed · Sign-in unknown” is actionable. A judge can disconnect one adapter while the others stay available.
- **Builds on:** `docs/plan/personal/architecture.md` §§5.1 and 7.1. Extend the descriptor registry. `apps/desktop/electron/main/ipcAllowlist.ts` currently limits session tools to two. Its app sign-in and token channels cannot establish provider login.
- **Effort:** M. **When:** March.
- **Rules:** 1, 2, 3, 5. Keep only the status, coarse auth method, version and observation time. Discard account identifiers and raw stdout. Never inspect credential files, environment secrets, browser storage or login caches. The user signs in inside the provider's own CLI. Unknown sign-in needs a native check or a separately approved, minimal non-project request where permitted. No silent paid test.

### 2. Give every CLI a tested operating mode

- **Who and what:** The developer sees **Managed**, **Observe only**, **Manual handoff** or **Unavailable** for the chosen executable, service and account type. Managed means the runtime can start and observe an authorized attempt, stop its owned work and isolate the workspace. A missing resume capability removes Resume, while a missing automation right removes Launch.
- **Why it matters:** The same project can keep working when an account changes or a provider retires an interface. A user can see which sessions the supervisor actually controls.
- **Builds on:** The official references below and the adapter contract in `architecture.md` §7.1. Implement `probe → start → events → interrupt → inspect → resume` with explicit unsupported responses. Each row describes a design target, not a successful local test.
- **Effort:** L across all adapters. **When:** March for the first verified path and all availability states, May for additional qualified modes.
- **Rules:** 1, 3, 6. Do not infer distribution, automation or billing rights from a successful login. Record the reviewed terms URL, review date, deployment model and account class. Recheck on a material change. An unverified mode cannot send project data. If a CLI cannot pause before a proposed write, restrict it to read-only patch suggestions and let the approved workspace runner apply the exact diff.

**Adapter decisions from official documentation reviewed for 14 Dec 2026.** Local versions, plan entitlements, account-specific permissions and successful end-to-end tests are UNVERIFIED. Use each executable's version and help output to qualify the exact installed build. Commands below are interface references only.

| CLI | Detect and launch | Events, cancel and resume | Terms and March decision |
|---|---|---|---|
| Codex | Check `codex --version` and [`codex login status`](https://developers.openai.com/codex/auth/). Start `codex app-server` over private stdio. Initialize, acknowledge initialization, then `account/read` with refresh disabled, `thread/start` and `turn/start`. Keep thread and turn IDs local. | Map item events and `thread/tokenUsage/updated`. Send `turn/interrupt` and wait for `turn/completed` with interrupted status. Reopen by `thread/resume` with the saved ID, then explicitly start a new turn if needed. [Protocol](https://developers.openai.com/codex/app-server/) and [hooks](https://developers.openai.com/codex/hooks/). | First candidate. [Official integration guidance](https://openai.com/index/unlocking-the-codex-harness/) describes embedding with native sign-in. [Consumer terms](https://openai.com/policies/terms-of-use/) restrict programmatic extraction. Verify the selected agreement for independent multi-agent automation and forwarding results. Unattended consumer-plan use here is UNVERIFIED. Use an authorized developer or organization mode if needed. |
| Claude Code | Check `claude --version` and `claude auth status` by exit status. In an authorized mode use `claude -p --output-format stream-json --verbose` with approved input. [CLI reference](https://code.claude.com/docs/en/cli-reference). | Parse the session ID, stream and final result. [SessionStart and PostToolUse](https://code.claude.com/docs/en/hooks) supplement progress. Interrupt the owned process and confirm exit. Native headless cancel acknowledgement is UNVERIFIED. Use `--resume <session-id>` only for the same approved workspace. | [Commercial and OAuth conditions](https://code.claude.com/docs/en/legal-and-compliance) distinguish running the unmodified CLI under commercial conditions from offering login or routing consumer-plan requests for users. Keep all native auth options intact. No credential intermediary. Default to user-run handoff until the integration qualifies. Prefer a permitted CLI-managed API or supported cloud configuration for automation. |
| Gemini CLI | Check `gemini --version`. A reliable non-secret login-status command is UNVERIFIED. Native [authentication](https://geminicli.com/docs/get-started/authentication/) can be cached. Only for an eligible configuration, verify [headless mode](https://geminicli.com/docs/cli/headless/) with `-p` and [`--output-format stream-json`](https://geminicli.com/docs/cli/cli-reference/). | Parse init, tool, error and result statistics. [AfterAgent](https://geminicli.com/docs/hooks/reference/) is a progress hint. Interrupt the owned process and check exit. [`--resume <session-id>`](https://geminicli.com/docs/cli/session-management/) is documented. Combined headless resume and cancel semantics need a version test. | [Google's transition notice](https://developers.googleblog.com/an-important-update-transitioning-gemini-cli-to-antigravity-cli/) ended free individual, Pro and Ultra request access on 18 June 2026. It describes continuing organizational and paid API paths. Check [current availability](https://geminicli.com/) again before March. [Service terms](https://geminicli.com/docs/resources/tos-privacy/) prohibit direct third-party access to the underlying service via CLI OAuth. Individual mode unavailable. Wrapper permission for remaining accounts is UNVERIFIED. No silent substitution. |
| OpenCode | Check the version and [`opencode auth list`](https://opencode.ai/docs/cli/commands/) for the chosen provider. A listed configuration can come from the environment and does not prove a working login. Pin the approved provider and model, then use `opencode run --format json` with approved input. | Read JSON events and the session ID where supported. A [versioned plugin hook](https://opencode.ai/docs/build/plugins/migrate-v1) may add tool activity. Interrupt an owned local run, verify termination and use `run --session <id>` for continuation. Attached-server cancellation and exact usage fields are UNVERIFIED. | Second candidate with an independently permitted backend. [Provider configuration](https://opencode.ai/docs/cli/providers/) does not authorize every upstream subscription. [Hosted terms](https://opencode.ai/legal/terms-of-service) limit use on behalf of others. Require permission for the chosen backend and deployment. Default to manual if unknown. |

### 3. One local supervisor per active workspace

- **Who and what:** When the user opens the coding menu, the editor reconnects to a local supervisor by opaque workspace ID. A second window attaches to the same run. **Start** submits an approved attempt key. Duplicate starts return the existing handle. The supervisor launches a fixed executable with an argument array and private pipes, owns the process tree and records its start identity before declaring it live.
- **Why it matters:** Closing an editor tab cannot cause a second paid launch. The developer can distinguish “editor disconnected” from “worker exited”.
- **Builds on:** `apps/desktop/electron/main/index.ts:39–47` returns `buildResumeArgs` from `localReader.ts`. Keep that as a manual fallback. Extend the typed validation pattern from `ipcAllowlist.ts`. `window.ts` keeps the remote renderer bridge-free. Use a user-scoped local channel between the extension and the supervisor. Electron can be another observer.
- **Effort:** M. **When:** March.
- **Rules:** 1, 3. Resolve approved workspace IDs and executable paths inside the supervisor. The editor cannot submit arbitrary shell strings or process IDs. Write a launch intent before spawning. If the supervisor dies between launch and receipt, reconcile or mark unknown before any retry.

### 4. Split a goal only where parallel work helps

- **Who and what:** A developer asks to add a due-date filter to a personal renewals tracker. Classify the goal as answer, inspect, change, verify or unsupported. For a change, retrieve an existing asset first. Propose one acceptance contract and separate jobs for the filter and boundary tests. After each dispatch is approved, independent nodes can run together. A review node waits for both outputs.
- **Why it matters:** The test writer can work from an agreed date rule while the builder implements it. If both need to edit the same file, the developer sees why one waits. Simple questions incur no extra worker.
- **Builds on:** `architecture.md` §§4.5, 5.2, 6.2 and 7.2. Add dependencies, read/write scopes, base revision, expected artifacts, checks, compatible adapters and budget to each node. Reject cycles and missing prerequisites. A deterministic scheduler admits ready jobs only when the lease, consent, cost reservation and provider slot are all valid.
- **Effort:** M. **When:** March.
- **Rules:** 1, 3, 4, 5. Default to local classification without project disclosure. Each remote planner or worker sees only its approved input. Return a typed result with artifact references, unmet checks and blockers. Reject paths or actions outside the node contract. Do not dispatch to a substitute account automatically. A blocked parent holds dependent work while unrelated approved nodes may finish. Recompute only the affected descendants after a changed contract.

### 5. A status channel that survives missing hooks

- **Who and what:** The developer sees **Started**, **Using a tool**, **Needs your input** or **Activity stale**, with source and timestamp. A version-specific hook shim forwards only a permitted event kind, run binding, provider event reference and time. If hooks are unavailable, use the native structured stream. If both vanish, show the last observation and check the owned process without asking a model.
- **Why it matters:** A delayed hook from yesterday cannot light up today's task. Two agents in one directory never borrow each other's quota or progress.
- **Builds on:** `ide-companio/bin/hook.js` is a status-line reader with optional command chaining. Reuse the field filtering and atomic replacement pattern from `ide-companio/src/live.js`. Do not inherit shell chaining, shared usage-file reads or the fallback to the freshest unrelated session. `src/scan.js` reads historical Claude activity. The sibling `codex-activity.js`, `antigravity-activity.js` and `cursor-activity.js` are separate readers. They do not demonstrate Gemini CLI or OpenCode control.
- **Effort:** M. **When:** March.
- **Rules:** 1, 2, 3, 4. Hook installation needs approval of the exact configuration change and a reversible removal. Preserve existing hooks. No hook can sign in, authorize tools or prove a successful build. Drop prompts, paths, arguments, responses and reasoning at ingestion. Treat unknown sessions as unbound.

### 6. A replayable run timeline

- **Who and what:** After a reload, **Reconnect** requests events since the last acknowledged sequence. The supervisor reconstructs the exact node and attempt, including unanswered approval requests. A gap triggers a snapshot check. Repeated hook and stream reports appear once, with the native stream taking precedence for the worker outcome.
- **Why it matters:** A judge can refresh during a test and see the same run continue. A successful tool event followed by a failing turn still ends in failure.
- **Builds on:** Extend `architecture.md` §5.3 with the envelope in §9. Give each run a locally ordered sequence and each attempt its own source cursor. Deduplicate by provider event ID and attempt. Without a stable ID, use a source-specific monotonic counter or mark the hook advisory. Never count observations as independent work.
- **Effort:** M. **When:** March.
- **Rules:** 1, 2, 4. Track worker outcome separately from validation and parent task status. A final successful turn or structured result with clean one-shot exit permits validation. An empty exit, a missing terminal record or an unexplained protocol change yields **Outcome unknown**. A late hook cannot reopen a terminal attempt.

### 7. Stop one worker and recover only its unfinished work

- **Who and what:** **Stop worker** freezes its dependents and cancels its exact turn or owned process. **Stop run** also blocks queued launches. The UI shows **Stopping** until the native acknowledgement or process-tree exit. A timeout escalates only within the owned process group. If remote execution may continue, show **Stop unconfirmed**. After restart offer **Reconnect**, **Continue from checkpoint** or **Review partial changes** according to evidence.
- **Why it matters:** A developer can keep the completed tests when a builder times out. Stopping the editor is never advertised as cancelling remote usage.
- **Builds on:** `architecture.md` §§5.2 and 7.2, plus #3 and #6. Compare recorded start identity, session and turn, workspace lease, approved base and current diff. A live worker gets an observer. A verified terminated worker may receive a new attempt ID. A lost worker keeps its workspace quarantined. On Windows, use an owned Job Object for local subprocess cleanup where supported. On other hosts qualify equivalent process-group handling. Never kill an unrelated process by name. Never resume “latest”.
- **Effort:** M. **When:** March.
- **Rules:** 1, 3, 4. A stop request cannot undo an existing write. Preserve partial artifacts and reconcile outstanding effects before restarting. Changed context, provider or budget requires fresh approval. When native resume is unsupported, preview a minimal handoff and request a new run. Never forward a transcript automatically.

### 8. One usage receipt per attempt

- **Who and what:** The owner opens **Usage** to see planner, builder, test writer, reviewer and retry rows. Each shows model, time, input, output, cache reads and writes where available, and whether each value is reported, estimated or unknown. Keep plan quota, context occupancy, estimated API cost and actual billed amount in separate columns.
- **Why it matters:** The user can identify an expensive retry and see missing data. Replaying progress events leaves the total unchanged.
- **Builds on:** `ide-companio/src/scan.js:220–248` handles repeated message blocks and growing output counts. Adapt that logic per provider. For cumulative readings, charge only the increase over the last accepted high-water mark for that session and counter epoch. On resume subtract the starting baseline. For per-turn readings count each final turn once. Never add a parent total to child usage it already includes. Keep account windows from `src/live.js` outside the run ledger.
- **Effort:** M. **When:** March for usage and estimates, May for invoice reconciliation where supported.
- **Rules:** 1, 2, 3, 4. Tag every amount with currency, provider, model, effective rate date and source. Multiply non-overlapping billable units by the applicable rate for each class. If rates or units are incomplete, show a known subtotal and missing rows. Subscription access never implies zero cost. [Provider cost guidance](https://code.claude.com/docs/en/costs) distinguishes estimates from billing. Reserve capacity atomically before parallel launches. Reconcile usage and release unused reservations on verified completion. Hold unknown spend on disconnect. Pause further dispatch at the approved limit. A local estimate cannot promise a hard spending ceiling.

### 9. Combine results before asking to merge

- **Who and what:** The developer sees one change list with contributors, unresolved requirements and checks. The supervisor compares each returned patch with the assigned scope and base. It combines disjoint patches in dependency order in an approved disposable workspace. An overlap or incompatible contract opens a choice of variants with the affected checks. The user can request a separately approved repair or keep a subset and validate it again.
- **Why it matters:** A filter and its tests may pass independently yet disagree about whether a renewal due today is included. The combined check catches that discrepancy before the user's project changes.
- **Builds on:** `architecture.md` §§6.3, 7.2 and tests H-10, H-12. Ask an optional reviewer for findings against the scoped diff. Run deterministic checks against the assembled tree and attach exit status, base, patch digest and artifact identifiers. Review findings are data. The runtime returns `review_ready` only for a complete verified candidate.
- **Effort:** M. **When:** March.
- **Rules:** 1, 3, 5. Staging, test execution, applying to the target, committing, pushing and publishing have distinct approvals. Bind the final apply to the reviewed digest and unchanged target. A moved base or new edit invalidates that review. Preserve rejected work separately and report incomplete goals honestly.

### 10. Adapter compatibility rehearsal

- **Who and what:** A maintainer selects **Verify this version**. A local simulator replays malformed, duplicate, delayed, missing and reordered events. An optional separately approved smoke run uses an empty disposable project and a benign fixture. Publish a dated capability report for that version, platform and account mode, with fixture and live results separated.
- **Why it matters:** A changed usage field disables the corresponding meter without inventing a price. A changed cancellation contract prevents managed launches. A judge can see exactly which combinations passed.
- **Builds on:** `architecture.md` §10.1 H-01–04, H-09–12 and H-15. Add cases for expired sign-in, denial, quota exhaustion, two windows starting the same attempt, a stale hook after resume, a dropped final event and a process exit with an unverified remote result.
- **Effort:** S for fixture replay, M for live checks. **When:** March for the first adapter, May for the full matrix.
- **Rules:** 1, 2, 3, 4, 6. Use labelled synthetic records and redacted failure codes. No unattended sign-in, paid tests, provider changes or background model polling. A version change reopens only the affected capability checks.

## 4. Top 3 for the March build

1. **Qualify the first adapter (#2).** Use #1 and #10 to prove native account detection, a structured turn, cancellation, usage and exact-session continuation on the founder's machine. Start with the local app-server protocol under a verified account mode. If no mode qualifies, demonstrate observation and manual handoff only. Defer automatic provider switching.
2. **Make stop and recovery reliable (#7).** Build the smallest supervisor, event log and usage ledger from #3, #5, #6 and #8. Disconnect the editor mid-turn, reconnect twice, then stop. Require one launch, one terminal outcome or an explicit unknown, and no duplicated usage. Defer dashboard history, billing imports and cross-device resume.
3. **Show one split that changes the result (#4).** Use #9 to combine the filter and its tests. Start with separate authorized sessions under the same qualified adapter. Add a second provider only after its independent checks pass. Demonstrate a failed combined check, approval for a narrow repair and a fresh review. Defer arbitrary project generation and automatic retries.

January's 2-minute video remains unchanged. For the March demonstration, replace a tour of terminals with the moment the developer reconnects, keeps the finished test work and reviews a single verified change. Identify same-provider parallel sessions accurately. A multi-provider claim requires actual runs with different verified providers.

## 5. Pitch ideas

- **Opening hook** — “My renewals tracker needs a filter. Can it handle something due today, and can I interrupt the work without starting over?”
- **Wow moment** — The developer stops the builder while the independent test finishes. On reconnect, only the interrupted work resumes. The combined check catches the date boundary. After an approved repair, the user sees the passing result, exact patch and usage receipt.
- **One number to earn** — Median minutes saved to the first correct, review-ready patch versus one agent working sequentially. Start from identical base revisions, goals, checks, model class and budget. Apply the same interruption at a matched milestone. Include waiting, retries and verification. Alternate order, pair successful trials and record dates, attempts, failures and usage with the result. No speed claim until measured. This is a proposed comparison, not an official judging criterion.

## 6. Bigger bets for March and May

- **March exit test.** With two approved child sessions, disconnect the editor, replay duplicate events and change the target branch before apply. The supervisor must reconstruct the work, preserve cost totals and reject the stale approval. Repeat with one provider offline. Prove the developer can finish with a narrower approved plan.
- **May live test.** A judge changes the acceptance rule midway. Mark only affected descendants stale, offer the smallest revised split and carry forward verified unaffected artifacts. Exercise a second qualified provider with an explicitly approved handoff. Keep the first provider's conversation private. Run the combined checks on the actual final tree.
- **May operating evidence.** Compare local estimates with authorized provider usage statements where possible. Report discrepancies, unsupported counters and version-specific limitations. Recheck Gemini CLI availability and terms before allocating engineering work to it.

## 7. Ideas considered and parked, with the reason

- **Hooks as login or completion proof.** A hook can be absent, stale or emitted by a different session. Treat it as progress evidence only under rule 1.
- **A universal terminal driver that types into interactive prompts.** Display changes and permission prompts make state ambiguous. Use documented protocols or a manual handoff. Third-party automation rights remain account-specific.
- **Silent fallback to a cheaper provider.** This would change the recipient and budget under rule 3. Show a revised dispatch for approval.
- **Reading all historical sessions to rebuild a lost run.** That expands the data scope under rules 3 and 5. Persist a narrow operational checkpoint.
- **Automatic merge on unanimous agent approval.** This would require changing rule 3. Agreement cannot replace verification against the current target.

## 8. Questions for the founder

1. Is the first March acceptance target parallel sessions under one qualified provider, or must the live demonstration use two different providers? I recommend accepting the former and gating the latter separately.
2. Which account classes and deployment model should be verified first, local personal use or a distributed extension for customers? No credentials are needed for this decision.
3. Should already approved jobs continue if the last editor closes? I recommend pausing new dispatch, retaining the current budget and letting the owner choose what happens to active workers before launch.
4. If exact usage is unavailable, may a worker run under an explicit time and turn limit with cost shown as unknown? I recommend blocking that worker whenever the user requires a monetary ceiling.

## 9. Seams

| Other slice | Contract the runtime needs | What the runtime returns |
|---|---|---|
| Product | Submit `goalRef, workspaceId, baseRevision, selectedAdapterIds, acceptanceRefs`. Commands are Check, Start, Stop, Reconnect, Continue and Review. | Capability reasons, the proposed split, node states, last observation time, usage coverage, reviewable artifacts and explicit unavailable actions. |
| Safety | Provide a lease per writable workspace and scoped grants binding owner, attempt, provider, context digest, allowed operations, spend reservation and expiry. Revoke by grant ID. | Check grants before dispatch and every consequential operation. Report lease loss, approval requests, stop acknowledgement, unknown outcomes, artifact digest and verified cleanup. No automatic merge or external effect. |
| Repo fit | Resolve owner and task linkage, durable checkpoint storage, private local transport and typed IPC. Keep the existing task and action engines authoritative for their own records. | The supervisor owns process liveness and attempts. Persist a reference to the run in the task. Publish a verified result or blocker without inventing a task transition. |
| Memory through Repo fit | Supply only approved, expiring context references and a revocation signal. Decide whether project handoffs can be retained and for how long. | Keep prompts, provider sessions, tokens and source text out of personal memory. Revoke future access on withdrawal, invalidate affected previews and flag already shared context as non-retractable. |

**Shared event contract.** Extend §5.3 with `runId, nodeId, attemptId, seq, observedAt, source, sourceEventId?, kind, evidenceRefs, usageRef?, approvalRef?`. Map native session and turn IDs privately. The UI replays after `seq`. Keep a separate source cursor for provider reattachment. Use a new attempt ID for a retry, never for a reconnect.

**State contract.** Normal progression is `created → preparing → running → validating → review_ready`. Expose `waiting_user`, `blocked`, `stopping`, `stopped`, `failed` and `unknown` explicitly. Only the approved goal's verified receipt or the user's explicit acceptance of a review-only result moves the parent run to `completed`. Task completion and real-world actions retain their own evidence requirements.
