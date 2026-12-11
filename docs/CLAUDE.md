# docs/ — where things go

Canon lives at the repo root (`CLAUDE.md`, `PLAN.md`, `ARCHITECTURE.md`, `README.md`); never add other top-level `.md`. Consolidated 9 Dec 2026 (D26): `docs/` holds about 20 files. Everything older is in git tag `archive/docs-2026-12-09` (`git show archive/docs-2026-12-09:<path>`).

| What | Where | Notes |
|---|---|---|
| Current state, run commands, keys | `status.md` | Keep short. A test reads it. |
| Founder requests and the `## Feature decisions` ledger | `request-backlog.md` | Written by the `feature-ledger` skill. A test reads it. |
| Plans, one folder per contest entry | `plan/README.md` → `plan/personal/`, `plan/business/`, `plan/societal/` | 1–3 files each (`plan.md`, `architecture.md`, `application.md`). The fleet's plans live in its own repo (`HAV`). |
| Shared memory design | `plan/Memory/memory.md` | `plan/Memory/_archive/` holds **protected Quest references: never move or delete**. |
| Founder decisions D1–D27, cross-app memory contract | `submissions/shared/` | Add decisions at the end; mark superseded ones, never delete. |
| Connectors | `connectors/README.md` | A test checks it against the registry. |
| Service intake and cases | `services/` | Follow `services/intake.md`; never write a case into `PLAN.md`. |
| External review prompts and reports (temporary) | `reviews/` (flushed 11 Dec; recreate only for a new review round) | Prompts: `git show fd6bb96:docs/reviews/README.md`. Reports land as `<project>-<llm>.md`. Claude synthesises them into each `plan.md`, then removes the reports. Earlier rounds: commits `b569dae`, `fd6bb96`. |
| Contest rules (official text) | `Researches/contest.md` | Input, not canon. |
| Privacy and memory FAQ | `PRIVACY_AND_MEMORY_FAQ.md` | Rule 9 cites it. |

## Rules
- **No new doc in `docs/` without the founder's OK.** Update the entry's `plan.md` instead of adding a file.
- New feature idea: ask first with the `feature-ledger` skill. Don't draft a design for a LATER or NEVER item.
- A plan proposes; only `PLAN.md` and the ledger say what is IN.
