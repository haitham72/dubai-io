# Dubai-io coding orchestrator (Product slice) expansion — Muse Code (Meta Muse Spark) — 14 Dec 2026
## 1. Verdict
Build with changes. As a *personal* feature the slice is strong on paper: a resident describes a goal and gets a working tool built from their own confirmed memory, with every merge approved — that is "live better every day" plus visibly "understand, decide, act".
The biggest weakness is product location: extension vs Workspace vs fork is undecided, and every concept image shows a code-first IDE, which reads as a developer tool, not a Personal entry.
The March build is realistic if the location is decided now and the slice is goal box plus agent runs plus review queue plus the resident-simple view — not a full IDE.
Concept images (product verdict, agreeing with §15.3; verified by viewing each file):
| Image | Verdict | Product note |
|---|---|---|
| `Dubai-io Personal AI Assistant Dashboard-1.png` (note: NB hyphen U+2011 in filename) | Keep as hero, fix | Best Today layout; "Concept · sample data" label is honest. Fix per §15.3 (weekday, past birthday, WhatsApp-connected icon, game art, "high interest" as fact) |
| `Dubai-io Unified AI Showcase Board-3.png` | Keep panel 09 only | Panel 09 shows honest pending state, scope and "Full-scan: blocked". Rest: "Order placed" without evidence, "Affinity 84%", Browser surface, store marks, "Agent: Claude Code" picker label, "HorseTinder" name |
| `Dubai-io Resident Task Tracker Workspace-4.png` | Keep as harness proof, fix | Permission Request lists exact edits with Allow/Deny. Fix: "shell: PowerShell" confusion; "GPT-6.2" picker names an UNVERIFIED model; default to Plan/Preview/Review (§4.5), not the code editor |
| `Dubai-io Personal AI Harness Showcase-2.png` | Keep as overview board, fix | Fix: agent logos in header, "Using: Claude Code", "Health & Faith" node, store name, "Tinder-style" naming; Tasks RTA timeline is a good execution pattern |
| `Dubai-io RTA Fine Appeal Dashboard-3.png` | Drop or redo | "Confirmed: Fine waived" with no adapter or evidence, viewed and confirmed |
| `Dubai-io Relationship Network Dashboard-1.png` | Drop | Love cluster, Family Dispute, "Affinity 84%", 18,410-message counts, viewed and confirmed |
| `Dubai-io Interactive live UI day-nigh weather Daily Dashboard in Dubai-2.png` | Drop | Government sidebar, emblems on cards, bill payment, invented statistics, viewed and confirmed |
All images: replace the real name, face and calendar items with the synthetic persona before any deck or video use.
## 2. Gaps (what is missing), ranked
| # | Severity (blocker / major / minor) | Gap | Who notices it (user role / judge) | What to add |
|---|---|---|---|---|
| 1 | blocker | Menu location undecided: extension, Workspace pane, or fork — each implies a different March build | founder, builder | decide: editor extension plus local runner (feature 1); fork dropped (§7) |
| 2 | blocker | No defined goal-to-merge flow; §4.5 describes sessions but no screen order | resident, judge | goal → split → pick agents → run → review queue → merge (features 2–6, 8) |
| 3 | major | Every image is code-first, so the feature reads as a dev tool, outside Personal | judge | resident-simple Plan/Preview/Review as the default view (feature 7) |
| 4 | major | Memory-to-build link is invisible: slots filled "from memory" show no sources in any image | resident | grounded slot cards with source chips (feature 2) |
| 5 | major | Agent picker names signed-in CLIs with logos, which rule 6 forbids as drawn | founder | plain-text adapter labels, no logos; founder confirms the bend (§8 Q1) |
| 6 | major | No review queue exists: no per-agent diff, test evidence, or approve/request-changes screen | resident, reviewer | review queue as the March centerpiece (feature 6) |
| 7 | minor | Run state has no honest surface; "never show a lost process as running" (§3.2) needs a UI | resident | run dashboard bound to verified runtime state (feature 5) |
| 8 | minor | The desktop status bar (D25 headline) shows no run state | resident | run chip: goal name, state, approvals waiting (feature 9) |
| 9 | minor | Retrieval-first is invisible: installs look identical to generated code | judge | asset-first build card with versions and gaps (feature 10) |
## 3. New features (10)
### 1. Menu location: editor extension plus local runner
- **Who and what:** the resident codes in their own editor with a Dubai-io sidebar: goal box, agent runs, review queue. Execution, approvals and memory stay in the local runner behind a scoped channel. The Electron Workspace mirrors the same runs in the resident-simple view.
- **Why it matters:** meets the user where they already work with zero editor lock-in; one runner serves both surfaces. The judge sees the menu inside a real editor, not a mock IDE.
- **Builds on:** §4.5 ("extension prototype preferred over a fork"), §9 Code-OSS prototype path, §15.1 (`apps/desktop` Electron decided), January one-tool slice (`architecture.md` §15.2).
- **Effort:** L. **When:** March.
- **Rules:** no editor brand in submission copy (rule 6); runner enforces approvals, the extension never does (rule 3).
### 2. Goal box with memory-grounded slots
- **Who and what:** the resident types "track my renewals". The box shows typed slots filled from confirmed memory (ID expiry, car registration, insurance), each with a source chip and date. Empty slots ask; nothing is guessed.
- **Why it matters:** this is the Personal-category proof: the build starts from *your* life, not a blank prompt. The judge sees memory become software.
- **Builds on:** §15.2 January slice, typed slot-filling (§6.2 step 6), confirmed-memory vs hypothesis display (plan §3.3).
- **Effort:** M. **When:** March.
- **Rules:** slots only from confirmed memory with provenance (rules 2, 5); hypotheses never pre-fill (rule 5); no sensitive categories as slots.
### 3. Proposed split screen
- **Who and what:** the orchestrator proposes sub-tasks (shell install, tracker UI, storage, tests) with a suggested agent each. The resident edits, merges or deletes steps, then confirms the split. Independent steps are marked parallel-safe.
- **Why it matters:** the "decide" moment is visible before any code runs, and the user stays in charge of the plan.
- **Builds on:** run lifecycle `created → preparing` (§5.2), per-agent bounded objectives (§7.2), approval snapshot pattern (plan §3.2).
- **Effort:** M. **When:** March.
- **Rules:** confirming the split approves planning only, never file writes or merges (rule 3).
### 4. Agent picker with honest connection state
- **Who and what:** each installed CLI adapter shows a card: detected or missing, signed in or not, capabilities supported. The resident assigns adapters per sub-task. Missing or signed-out adapters explain how to fix it; nothing renders as usable when it is not.
- **Why it matters:** multi-agent choice is real and checkable; a signed-out adapter can never fake a run.
- **Builds on:** adapter lifecycle (§7.1), "explain unavailable capabilities" (§4.2); detection mechanics are the Runtime slice (§9).
- **Effort:** M. **When:** March.
- **Rules:** plain-text adapter labels, no logos (rule 6; bend request in §8 Q1); sign-in state from detection, never assumed (rule 1).
### 5. Run dashboard with verified states
- **Who and what:** one list of runs: goal, adapter, branch/worktree, state (running, waiting, blocked, stopped, review-ready), last verified activity with timestamp. A stopped or disconnected run says so; nothing shows as running without verified runtime state.
- **Why it matters:** kills the most common demo lie (phantom progress). The judge can trust every pixel.
- **Builds on:** run state machine (§5.2), normalized run events (§5.3 `RunEvent`), §3.2 liveness rule.
- **Effort:** M. **When:** March.
- **Rules:** states only from runtime events, never model text (rule 1); no invented progress percents (§4.2).
### 6. Review queue with diff, tests and approve
- **Who and what:** each finished run lands in a queue card: goal, files changed, readable diff, test commands with pass/fail output, and three buttons: Approve merge, Request changes, Discard. Merging needs the tap; request-changes returns the run with the note attached.
- **Why it matters:** this is the March centerpiece: human judgment over parallel agents, with evidence. The judge watches a merge they believe.
- **Builds on:** reviewer requirements (§7.2: diff + spec + test evidence, deterministic gates authoritative), Tasks review screen (§4 P0 "Task detail / review"), H-10/H-12 gates.
- **Effort:** L. **When:** March.
- **Rules:** one explicit approval per merge (rule 3); failed tests stay visible and block (rules 1, 3); model "it passed" never merges.
### 7. Resident-simple view as the default
- **Who and what:** non-coders see Plan (steps with states), Preview (the running tool), Review (what changed, in words, plus Approve). Code, terminal, tests and diffs hide behind an "Advanced" reveal. The January renewals tracker is the first simple-view build.
- **Why it matters:** the feature stays a Personal entry: a resident who never opens the code still gets a working tool. The judge sees both audiences served.
- **Builds on:** §4.5 simplified view, Workspace-4 image (Preview + Permission Request + Validation panels), January slice (§15.2).
- **Effort:** M. **When:** March.
- **Rules:** worded summaries describe the diff, never replace it for approval (rule 3); preview isolated from host credentials (rule: §7.3 seam).
### 8. Merge and export with a receipt
- **Who and what:** after approval the change merges to the project branch (base, conflicts and tests re-checked), and the resident can export the runnable source folder. A receipt records goal, adapter, asset versions, approvals, test results and artifact hash.
- **Why it matters:** the build is portable and auditable; the receipt answers "who made this and is it mine" for original-work terms.
- **Builds on:** merge checks (§7.2), evidence ledger (§5.1), export gate (§6.2 step 10), ownership ledger habit (plan §9).
- **Effort:** M. **When:** March (merge); May (polished export).
- **Rules:** re-check base/tests/permissions after any conflict resolution (rule 1); receipt carries sources and dates (rule 2).
### 9. Status-bar run chip
- **Who and what:** the desktop status bar (D25) shows the active goal name, run state and "2 approvals waiting" count. One tap opens the review queue.
- **Why it matters:** ties the orchestrator to the Personal headline surface: coding runs become glanceable daily life, not a separate dev world.
- **Builds on:** status bar surface (plan §3.4), scheduler/outbox event feed (rule 8 pattern), run events (§5.3).
- **Effort:** S. **When:** March.
- **Rules:** chip reflects event state only (rule 1); no polling the models for status (rule 4 spirit).
### 10. Asset-first build card
- **Who and what:** before agents write anything, a card shows the retrieval decision: shell installed (name, version, checksum), features covered, gaps left for agents, or "no compatible asset" with the reason. Installs transfer real files, visibly logged.
- **Why it matters:** makes retrieval-first (§6) demoable: the judge sees reuse measured, not claimed, and honest fallback when nothing fits.
- **Builds on:** retrieval decision states (§6.2: selected/partial/no-compatible/unavailable), `AssetManifest` (§5.3), H-07/H-08 gates.
- **Effort:** M. **When:** March.
- **Rules:** only checksum-verified installs count as reuse (rule 1); mocked features labelled (rule 2); licenses recorded (rule 6).
## 4. Top 3 for the March build
Pick the location plus goal box (1+2 as one vertical), the review queue (6), and the resident-simple view (7). The vertical proves the personal story end to end on one adapter; the queue is the trust centerpiece judges will probe; the simple view keeps the entry in Personal. They push the multi-adapter picker depth, the status-bar chip and polished export to late March or May. The March pitch beat changes from "watch agents code" to "watch a resident get a tool": goal with memory slots, runs in the sidebar, queue approval, tracker running — with the code editor never opened on stage.
## 5. Pitch ideas
Opening hook: "My assistant does not just remind me about my renewals — it built the tracker that tracks them." Wow moment: three agents finish in parallel and the resident approves each diff from the review queue while the tracker runs live in Preview. One number: minutes from goal to passing tests versus the same build unaided, paired trials, UNVERIFIED until measured (plan R3.4 method). Why it stands apart (generic pattern names only): builds start from your confirmed memory with sources; working shells install as verified files before any generation; every merge needs your tap on an exact diff; runs show verified states, never simulated progress.
## 6. Bigger bets for March and May
Late March: second and third adapters behind the same picker and queue; voice goal entry reusing the composer; run budget card with a visible stop (seam: Safety). May live final: a judge-given personal goal built on stage — split, parallel runs, queue approvals, merged tool running — plus the asset library grown to three tested foundations and the export receipt as the originality answer.
## 7. Ideas considered and parked, with the reason
A Code-OSS fork: heavy maintenance for a March build and against the §4.5 "prototype preferred over a fork" steer; the extension proves the concept first. A full IDE inside Electron: duplicates the user's editor and drags the entry toward a dev tool; the simple view plus extension covers both audiences. A Browser surface (showcase panel 07): conflicts with the no-general-browser-automation line; research stays in the assistant. A full tool studio or business dashboard in the pitch: D25 keeps tools secondary and R3.8 parks the studio; one working tool proves the outcome.
## 8. Questions for the founder
1. Rule 6 bend: may the agent picker name installed CLIs as plain text (no logos or brand styling), or must labels be generic user-assigned names?
2. Confirm the location call: editor extension plus local runner, with Electron Workspace as the mirrored simple view?
3. Which adapter is first for the March vertical, and which personal tool is the demo (renewals tracker or another)?
4. May the March pitch show code on stage at all, or simple-view only with the queue diff as the deepest shot?
5. Is the "GPT-6.2" picker in Workspace-4 a placeholder to replace with detected adapters?
6. Who is the second human reviewer in the May live story, if any — or is the resident the only approver?
## 9. Seams
To Runtime: adapter detect/sign-in events and capability descriptors (feature 4); normalized run events and liveness heartbeats with run IDs (feature 5); per-run token and cost counters for the budget card (§6). To Safety: exact approval snapshots for split, merge and export (features 3, 6, 8); one-writer-per-workspace guarantees behind parallel run cards; secrets-redacted diffs and logs; kill-switch action the dashboard stop button calls. To Repo fit: `apps/desktop` IPC channel for extension-to-runner calls and the status-bar chip feed (features 1, 9); tasks/actions endpoints reused for approvals; January one-tool slice (§15.2) as the first simple-view build; confirmation that no new ports or stores are needed (§9).
