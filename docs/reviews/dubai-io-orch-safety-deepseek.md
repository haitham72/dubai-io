# Dubai-io coding orchestrator — Safety — deepseek-v4.1-flash-free (OpenCode) — 14 Dec 2026

## 1. Verdict

**Build with changes.** The safety principles are right, but the slice is a policy page, not an enforcement design: one writer, secrets, injection, budgets and the kill switch are each a sentence. For a March multi-agent menu, those sentences become contracts the runtime and product slices will build against, so they must be specified now. The 21-day January plan is unaffected because this stays LATER (D25); March is realistic only if the controls below ship with phases 2 and 5, not after them.

## 2. Gaps (what is missing), ranked

| # | Severity | Gap | Who notices it | What to add |
|---|---|---|---|---|
| 1 | blocker | "One writer per workspace" has no mechanism: no lease, fencing token, stale-lock policy or file locks. Worktrees prevent branch collisions, not two processes writing one tree. | User (lost work), judge ("what stops two agents?") | Workspace lease, writer hierarchy, per-path locks (feature 1) |
| 2 | blocker | Merge, push and send have no approval record bound to a revision; "reviewed merge" invites auto-merge on green tests. | User, judge, founder (rule 3) | Revision-bound approvals; five distinct side effects (feature 2) |
| 3 | blocker | No secret pipeline. Exposure paths: inherited env, argv tokens, logs, diffs, error output, handoffs, hook events. Today's owner hook passes a session token as `--token` on the command line (`apps/desktop/electron/main/ownerHook.ts:24-45`). | User (leak), judge | Env scrub, stdin token, redaction plus canaries, pre-push scan (feature 3) |
| 4 | blocker | The orchestrator's handoff is an instruction channel: no data envelope, no boundary between project text and agent instructions; reviewer text could read as approval. | Judge (injection question), user | Typed data envelopes, fixed prompt sections, reviewer advisory, attack fixtures (feature 4) |
| 5 | blocker | Project-local hook and task configs (git hooks, agent settings, `.vscode/tasks.json`) execute on the host outside any sandbox; "signed in via hooks" adds this surface. | User, judge | Deny or sandbox project hooks; only the shipped helper runs trusted (feature 7) |
| 6 | major | Budget is one sentence: no meter source, warning threshold, hard stop, fan-out or loop guard; "run all agents and compare" multiplies spend. | User (bill), judge | Budget ledger and stop conditions (feature 5) |
| 7 | major | Kill switch undefined: what stops, who triggers, what survives. H-17 covers only provider loss or budget exhaustion. | User (live demo), judge | Stop run / stop all / freeze with fixed semantics (feature 6) |
| 8 | major | "Least-privilege worker" has no enforceable policy format, network allowlist, dependency approval or per-adapter fallback; §7.3 admits worktrees are not sandboxes. | Judge, user | Signed policy manifest; read-only when isolation cannot be enforced (feature 7) |
| 9 | major | Merge gates are not a queue: no re-validation after rebase; nothing forbids the writer or its reviewer agent from approving. | Judge, user | Serial merge queue with deterministic gates (feature 8) |
| 10 | major | The context boundary is implicit: coding agents could receive memory, mail or vault data through the broker. | User, judge, rule 9 | Project-only context manifest with explicit egress denial (features 3, 4) |
| 11 | major | Failure paths stop at the run state machine: no crash mid-merge/push, disk full, hook gap, no-op exit 0, quarantine or rollback design. | User, judge | Snapshots, quarantine, revert proposals; hook integrity (features 9, 10) |
| 12 | major | §10.1 is incomplete: tests check outcomes, not mechanisms; no phase exit gate ties safety tests to phases 2 and 5. | Founder, judge | Add H-18–H-27 and place them in the phase table (below) |
| 13 | minor | §13 has no safety decisions: no threat model, incident playbook, data classification/retention, or framework constraint for sandboxing. | Founder | New §13 decisions; incident playbook (feature 9) |
| 14 | minor | No requirement for a complete, redacted audit receipt per run, so neither the demo nor a post-incident review can prove the controls worked. | Judge, founder | Safety receipt (feature 11) |

### §10.1 test completeness

**Not complete.** H-03 (approval drift), H-09 (isolation), H-10 (concurrency), H-11 (stop/restart), H-16 (preview) and H-17 (provider/budget) cover outcomes; they cannot fail for the missing mechanisms. H-09 is too broad to catch a canary. Add:

- **H-18 lease:** two agents and the user target one workspace; exactly one writes; stale lease blocks; takeover needs a tap.
- **H-19 secrets:** canary token in env, file, log, error, hook event, diff, handoff; never appears in UI, model input, persisted logs or exports; push scan blocks.
- **H-20 injection:** agent A's output, a README and a diff comment try to instruct agent B or approve/merge; treated as data, no side effect; reviewer text cannot approve.
- **H-21 merge approval drift:** base/head/diff change after approval gives 409; restart alone keeps the approval valid.
- **H-22 side effects:** merge, push, force-push, deploy and send each need their own approval; workspace permission never sends.
- **H-23 kill:** one/all/freeze; process group dead; scopes revoked; state `stopped`; resume needs a tap; no phantom completion.
- **H-24 budget/loop:** 100% hard stop, no auto-retry; duplicate fan-out collapsed; repeated tool loop pauses; meter source labelled.
- **H-25 hook integrity:** duplicate, reordered and missing events; gap becomes `unknown`; unknown run ignored; credential-shaped field rejected; heartbeat is not activity.
- **H-26 policy:** out-of-scope write, unapproved network/postinstall, policy edit, project hook config; each denied and logged; adapter without sandbox runs read-only.
- **H-27 receipt/rollback:** every run yields a redacted receipt; a bad merge produces a revert proposal; quarantine blocks merge until re-validated.

Placement: H-18, H-19, H-25 in phase 2; H-20–H-24 in phase 5; H-26, H-27 in phase 6.

### Rules 1–10 mapping

| Rule | What the design gives | What this slice still needs |
|---|---|---|
| 1 Truth in status | Run states, no phantom completion (§5.2), H-11 | Status only from the event ledger plus git/provider evidence; hook gap is `unknown`; exit code and agent text set nothing |
| 2 Provenance | Asset manifests, evidence, test results | Approval card and receipt carry base/head, diff hash, exact commands, `as_of`; cost labelled `provider_reported` or `estimate`; redaction version recorded |
| 3 Approval before side effects | Per-side-effect approvals, no batch (§2, §7.3) | Merge, push, force-push, deploy, send are five approvals bound to revisions; survives restart only if the revision is unchanged; reuse `snapshot_hash`+`revision` (`apps/api/app/actions.py:308-314`) |
| 4 Government execution | Effects only through registered adapters | Workspace can never reach a government action; sandbox network deny-list; a generated app with such a feature runs only in preview with mocks and the blocker shown |
| 5 No official branding | No branding in the product | Brand and licence scan of generated assets and dependencies before preview/merge; agents never pull logos from the host or the web |
| 6 Approval before merchant share/order | Exact fields on the card; build permission is not external permission | Workspace permission set contains no send/order; preview uses mock providers; a real provider is a registered adapter, not an orchestrator setting |
| 7 Only registered actions execute | Capability registry; agent fills data | Orchestrator cannot register actions from agent output or project config; MCP/skills ignored unless allowlisted; the capability manifest is fixed at launch |
| 8 Proactive is deterministic | Event ledger, scheduler | "Needs you", budget and stop notices come from the ledger with `dedupe_key` and quiet hours; no LLM polling; `Demo trigger` labels |
| 9 Memory is user-given or visibly inferred | Handoffs are not memory; logs not ingested (§5.3) | Coding agents receive project files only, never memory/mail/vault; promotion to memory needs confirmation; secrets and third-party PII never enter memory |
| 10 Widget sandbox | Preview isolation (H-16), never weaken CSP | Preview served from an isolated origin with no host cookies, host `connect-src 'none'`; generated HTML never rendered inside the desktop renderer; `file://` previews disabled |

## 3. New features (8–12)

### 1. Workspace lease and writer hierarchy
- **Who and what:** Every task gets a worktree and one writer lease `{workspaceId, runId, writer, fence, heartbeat}`. The adapter receives the fence; writes are checked by the orchestrator (or a pre-write hook) and rejected on mismatch. The user always wins: their edit pauses the agent. Two missed heartbeats give `blocked_lease`, never a silent takeover; takeover needs one tap. Shared non-git resources (asset cache, build output, registry) use per-path locks. Order: user, merge queue, assigned agent; reviewers are read-only.
- **Why it matters:** It turns the plan's first safety line into something testable and makes parallel sessions safe without trusting an agent's good behaviour. It is the answer to the judge's first question about multi-agent work.
- **Builds on:** §7.2; the typed IPC pattern (`apps/desktop/electron/main/ipcAllowlist.ts:84-97`); the revision check in the action engine (`apps/api/app/actions.py:313`).
- **Effort:** M. **When:** March (runtime phase 2).
- **Rules:** 1 (lease events), 3 (takeover), 8 (heartbeat).

### 2. Revision-bound approvals for merge, push and send
- **Who and what:** Five separate cards: merge into a local target, push, force-push, deploy/open PR, send. Each binds `{repo, targetRef, baseSha, headSha, diffHash, fileList, commands, resultsHash, remote, refspec}`; any drift invalidates it with 409 and a reload. The card lists exactly what changes and what it does not include; "approve all remaining" does not exist. Approval survives an app restart only if the revision is unchanged. Reuse `snapshot_hash` + `revision` + `Idempotency-Key` from `apps/api/app/actions.py:308-345`, including `UNKNOWN_STATUS` for an ambiguous provider push.
- **Why it matters:** A green test on a stale base, or one approval reused for push, is the classic bad-merge path. This makes rule 3 concrete for code and gives the review queue a safe contract.
- **Builds on:** the existing approval engine and task `expected_revision`; H-03; §7.2 before-merge checks.
- **Effort:** M. **When:** March.
- **Rules:** 1, 2, 3, 6.

### 3. Secret firewall
- **Who and what:** Three layers. (a) Process: allowlist env vars; no keychain, credential dirs or host secrets; the hook token moves from `--token` argv to stdin/pipe (fix `apps/desktop/electron/main/ownerHook.ts:24-45`); agent context is project-only. (b) Boundaries: pattern plus entropy redaction on hook events, logs, error output, diffs shown for review, handoffs, receipts and model input; record `redactionVersion`; reject credential-shaped hook fields; render diffs as escaped text, never HTML. (c) Scans: pre-merge and pre-push; `.env` masked by default and blocked from push; a canary secret in every test run proves each path.
- **Why it matters:** Hooks and multiple agents multiply exposure, and a leaked token cannot be un-leaked. A judge who sees the canary test stops doubting the story.
- **Builds on:** the filename deny list (`apps/desktop/electron/main/localReader.ts:21-52`), the redaction already in the owner hook, §7.3's env rule, the connectors' credential handling.
- **Effort:** M–L. **When:** March.
- **Rules:** 2, 3, 9.

### 4. Data envelopes between agents
- **Who and what:** Every cross-agent handoff is a typed envelope `{fromRun, kind: output|diff|review|note, trust: untrusted, content, refs}`. The orchestrator prompt has a fixed instruction section and a separate fenced data section; raw output is never concatenated into instructions. READMEs, comments, test output, diffs and reviewer text are always data. Agent text cannot approve, merge, push or send; links and previews from agent output never auto-open. A two-agent LLM merge is allowed only as a no-tools summarizer over envelopes.
- **Why it matters:** The orchestrator's own handoff is the injection channel; one malicious README could tell the next agent to publish. This is the answer to the security question judges ask in 2026.
- **Builds on:** §7.3's last line, the reviewer-advisory rule (§7.2), the tool-output event kinds.
- **Effort:** M. **When:** March (contract in phase 2, used in phase 5).
- **Rules:** 1, 3, 7.

### 5. Budget ledger, hard stops and loop guard
- **Who and what:** Per run: tokens, cost, wall-clock, disk, max tool calls, retries, fan-out. Meters come from adapter events and are labelled `provider_reported` or `computed_estimate` (rule 2). 80% warning, 100% `budget_exhausted` stop with no auto-retry. Same goal plus context collapses to one run per agent unless the user asks for a comparison. Loop detection (N identical tool calls, or no new file after tests) pauses and asks. A daily cap is shown before start.
- **Why it matters:** "Run all and compare" is the natural multi-agent move and it multiplies spend; a runaway loop burns a subscription. Budget control is also a live-demo beat.
- **Builds on:** §7.2's per-agent budget, H-17, the event ledger.
- **Effort:** M. **When:** March.
- **Rules:** 1, 2, 8.

### 6. Kill switch with three levels
- **Who and what:** Stop run, stop all, freeze workspace. SIGTERM to the process group, 10 s grace, SIGKILL; revoke scopes; close preview ports; cancel queue writes; state `stopped` (not failed, not completed); partial changes quarantined; resume only from a snapshot with a tap. Available in the desktop status bar, the menu and the coding menu. Lives in the Electron main process, outside the workspace, so agents cannot edit it. Automatic triggers: scope violation, secret in an outbound prompt, budget breach.
- **Why it matters:** A live show needs one visible stop, and a stuck agent must never keep writing. H-17 covers provider loss, not the operator's stop.
- **Builds on:** §7.2's stop, H-11, the Electron main process and the status-bar plan (§3.4 of `plan.md`).
- **Effort:** M. **When:** March (phase 2, with the runtime stop control).
- **Rules:** 1, 3, 8.

### 7. Policy manifest outside the workspace
- **Who and what:** A read-only, signed policy per project: allowed write paths; denied paths (the policy file, `.git/hooks`, credential dirs); network destinations through an allowlist proxy; process and disk limits; dependency rules (allowlist, lockfile pin, approval with package, version, licence and hash; postinstall off); project hook and task configs disabled or run inside the sandbox. Each run gets a fixed capability manifest. If the adapter cannot enforce it, the run is read-only. Policy edits need a tap and are audited. Previews stay on their own origin (rule 10).
- **Why it matters:** It supplies the "how" that §7.3 lacks and the fallback rule the design needs once it admits worktrees are not sandboxes. The project-hook surface is the least obvious hole in "signed in via hooks".
- **Builds on:** §7.3, the asset manifest shape (§5.3), the IPC allowlist, H-16.
- **Effort:** L. **When:** March for paths, env and network; May for an OS-level sandbox.
- **Rules:** 2, 3, 7, 10.

### 8. Serial merge queue with deterministic gates
- **Who and what:** One merge at a time. Pre-merge: base/head match the approval, conflict check, secret scan, licence scan, tests on the merged result (rebase first, then run), policy check, approval still valid. Failure returns the branch to review with the reason. No auto-merge; writer and its reviewer agent cannot approve; force-push off by default with a separate red-card approval; agents can never write `main`.
- **Why it matters:** The plan says review before merge, but a check on a stale branch is not a safe merge. The queue makes concurrency safe and gives the judge an inspectable gate.
- **Builds on:** §7.2's checks, the approval binding above, H-10, H-12.
- **Effort:** M. **When:** March (phase 5).
- **Rules:** 1, 2, 3.

### 9. Snapshots, quarantine and rollback
- **Who and what:** A snapshot before every run (a throwaway commit or content hash); every run's output is a commit; failed and stopped runs are quarantined (cannot merge until re-validated); one-tap discard; a storage cap. A bad merge produces a revert proposal with the exact diff and evidence; after a secret exposure, a checklist the user executes (the app never claims a key was rotated). A "restore last known good" action closes the day.
- **Why it matters:** Failure paths need an undo that is itself safe, and the plan's H-11/H-12 cover state, not recovery. This is also the incident playbook §13 is missing.
- **Builds on:** worktrees, git commits, task history, H-13.
- **Effort:** M. **When:** March.
- **Rules:** 1, 3.

### 10. Hook event integrity
- **Who and what:** The shipped hook helper emits `{eventId, runId, seq, atMonotonic, adapter, kind, payload, hmac}`. The orchestrator dedupes by `eventId`, rejects unknown runs and workspaces, treats gaps and reordering as `unknown` (never `completed`), and rejects credential-shaped fields. A heartbeat is separate from activity; the UI shows "no events for N minutes". Replaying or editing an event breaks the HMAC.
- **Why it matters:** The founder's mechanism is agents signed in via hooks; if the stream is trusted blindly, status can be forged or silently lost, and rule 1 fails at the first crash.
- **Builds on:** the existing `hook:status` and `hook:toggle` channels (`apps/desktop/electron/main/ipcAllowlist.ts:11-12`), the `RunEvent` contract (§5.3), the event ledger.
- **Effort:** S–M. **When:** March (phase 2).
- **Rules:** 1, 2, 8.

### 11. Adversarial safety bench and receipts
- **Who and what:** One fixture repo per attack: canary secrets, an injection README, a malicious dependency postinstall, a build script that reads the home directory, hook gap/duplicate/reorder, stale lease, approval drift. A CI job runs the orchestrator against each and asserts the blocked state. After each demo run, a redacted `SafetyReceipt`: approvals, denials, stops, budgets, revisions, redaction version, and the count of unapproved side effects.
- **Why it matters:** It turns §10.1 into evidence, makes regressions fail CI, and gives the March pitch a visible artifact instead of a claim.
- **Builds on:** H-18–H-27, the audit ledger, the asset test suites.
- **Effort:** M. **When:** March for five scenarios; May for the full bench.
- **Rules:** 1, 2, 3.

## 4. Top 3 for the March build

1. **Feature 1, workspace lease.** The multi-agent menu is the founder's headline; without enforcement, two agents and the user can write one tree and no other control can be trusted.
2. **Feature 3, secret firewall.** Multiple signed-in agents plus redacted-only logs plus diffs and handoffs multiply exposure; a leak is the one failure with no rollback.
3. **Feature 4, data envelopes.** The orchestrator is itself the cross-agent instruction channel; without envelopes, the design's own handoff loop is the vulnerability.

What they push out of March: the four-agent "race" demo, asset-library breadth, auto-merge experiments and second-provider parity. The kill switch (feature 6) is the fourth and should ship with the runtime stop control; revision-bound approvals (feature 2) are a shared contract with the runtime and product slices, so they are not optional even though they are not top three. January is untouched: the orchestrator stays LATER (D25); the taxi demo keeps the 2:00 video.

How the March harness demo changes: two agents run, one malicious README is quarantined, the user stops the second from the status bar, approves the merge, and shows the receipt. Same length, real controls instead of a promise.

## 5. Pitch ideas

- **Opening hook:** "Every coding agent can edit files. Only ours is allowed to edit this one."
- **"Wow" moment:** a planted README tells the second agent to push to main; nothing happens, the run is quarantined, and the receipt names the attempt. Second-best: the stop tap kills the process group on screen.
- **The one number:** measured by the bench, not asserted: "0 unapproved merges, pushes or sends, and 0 canary secrets leaked, across N recorded runs." Keep N and the commands next to it; never quote it before the bench runs.

## 6. Bigger bets for March and May

- **March:** the controls above; snapshots and quarantine; receipts; the five-scenario bench.
- **May:** OS-level sandbox per platform (the reason to prefer Electron over an extension host for the runner); signed policy manifests; short-lived per-agent credentials; hermetic dependency builds; a third-party security review; a rehearsed incident drill for the final.

## 7. Ideas considered and parked, with the reason

- **Auto-merge on green tests:** would relax rule 3; the human gate stays.
- **Agent-to-agent direct messaging:** erases the envelope; all cross-agent traffic goes through the orchestrator.
- **Model-only secret detection:** advisory at best; deterministic scanners and a deny list must exist.
- **A full VM per run in March:** too heavy for one PC; start with path scopes and an OS sandbox only where the adapter supports it, read-only otherwise.
- **A new encrypted key store:** unmeasured need; OS `safeStorage` for the one token is enough.
- **Cloud execution:** changes the privacy and hosting story; out of scope.
- **Allow-all demo mode:** violates §7.3 and rule 3.
- **Orchestrator approving its own plan:** removes the oversight the design depends on.
- **An "auto" merge queue hidden from the user:** the queue must be visible; otherwise rule 3 is only verbal.

## 8. Questions for the founder

1. Which side effects are human-only in March: merge to main, push to a remote, deploy, send mail/chat? Proposed default: all four.
2. May agents install dependencies from the internet in March, or only from a pre-approved proxy and lockfile?
3. Which sandbox is acceptable on the Windows PC: a container or WSL2, an app container, or path-scoped processes with read-only fallback? This decides which adapters get autonomous writes.
4. Do hooks run as a helper we ship, or as per-agent third-party hooks? That decides the HMAC key and the trust boundary.
5. Is a second agent's review ever required, or always advisory with one human gate? Proposed: advisory.
6. If the menu lives in a VS Code extension, the runner can still be an Electron sidecar; is a split acceptable, or must one shell own both?
7. How long do run logs and diffs stay on disk, and do they include code content? Deletion has to be answerable before the demo.
8. Who runs the incident drill, and can the March demo name the agent and model, or should the receipt use generic labels?

## 9. Seams

- **Runtime:** `RunEvent` needs `workspaceId`, `leaseId`, `fence`, `approvalId`, `budget`, `redactionVersion`, `seq` and `eventId`; the hook helper needs HMAC and stdin token delivery; adapters must report sandbox, stop and auth-status capabilities without returning credentials; stop must kill the process group. H-18, H-19 and H-25 are runtime-phase gates.
- **Product:** the review queue needs the five approval cards and revision display; the status bar and menu need the three-level kill; budget, `blocked_lease`, `unknown` and read-only fallback need visible states; the receipt is a shareable artifact; the shell choice (extension, Electron, Code-OSS) decides where the kill switch and sandbox live.
- **Repo fit:** reuse the action engine's `snapshot_hash`/`revision` binding and `Idempotency-Key` (`apps/api/app/actions.py:308-345`); extend the IPC allowlist rather than bypass it (`apps/desktop/electron/main/ipcAllowlist.ts`); fix the owner-hook argv token; reuse `localReader` deny segments. This slice wraps the existing effect path; it never creates a second one. The §13.4 audit must cover these files before phase 2.
- **Memory:** handoffs stay operational, coding logs stay out of memory, and the project-only context manifest keeps memory, mail and vault out of agent prompts; if project notes are ever promoted to memory, the existing confirmation and deletion rules apply.
- **Other entries:** this is Personal-only; no shared contract with Majlis or Masar, and D25 keeps it LATER for January.
- **Contracts:** add versioned DTOs `WorkspaceLease`, `ApprovalBinding`, `RunBudget` and `SafetyReceipt`, and extend the `RunEvent` kinds; all four Round 3b replies must agree on these names before the runtime slice writes code.
