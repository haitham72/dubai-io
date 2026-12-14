---
name: composable-sql
description: Grow Masar's compiled query system (QuerySpec -> compiler -> SQL) when the fleet agent can't answer a question. Use when a Masar/fleet question about warehouses, vehicles, fines, fuel or routes comes back unsupported, clarify or wrong; when the user says "the agent can't answer X", "add a metric/filter/grouping for warehouses/vehicles/routes", "review the failed queries", or "composable SQL". It logs the failure, sends a cloud model a sanitized packet (no real names or ids, 3 sample rows per table), waits for the user's approval, then implements the general fix at spec + compiler level on a short-lived branch and checks it against a base-table oracle.
---

# composable-sql (Masar)

Masar answers fleet questions (warehouse -> vehicles -> routes) by having a planner fill a **QuerySpec** form (`app/queryspec/spec.py`) that `app/queryspec/compiler.py` turns into SQL. The model never writes SQL, so answers stay valid, but a question outside the form can't be answered. This skill closes such gaps **generally** (a new metric, grouping, filter or comparison that unlocks a family of questions), never with a handler for one phrasing.

Scripts: `.claude/skills/composable-sql/scripts/`, run from the HAV backend with `uv run --no-sync python <script>` (so `app.*` imports resolve). Repo specifics live in `scripts/adapters/masar.py` (selected by `COMPOSABLE_SQL_ADAPTER`, default `masar`). All DB access is read-only.

**Design mode now:** HAV has no question-to-spec planner yet (stage 3), and QuerySpec covers fines count/amount only. Steps marked *planner* wait until it exists.

## Setup, outside the repo
- Reports (raw questions can contain driver names): `COMPOSABLE_SQL_REPORTS`, default `G:\Haitham\lab-data\composable-sql\masar\`.
- Denylist (royal/government-office names, personal emails; one per line, may be empty): `COMPOSABLE_SQL_DENYLIST`, default `...\masar\denylist.txt`. If it is missing, `sample_packet.py` and `propose.py` refuse. Never put real names in the repo.
- Backend: `MASAR_BACKEND`, else `apps/masar/backend` (after D28), else the HAV checkout. `MASAR_DB_URL` points at a throwaway DB if needed.

## The loop

### 1. Triage
*Planner:* run the question through the agent; if it answers correctly, stop. Until then, read the spec and metric registry (`app/queryspec/metrics.py`) and decide by hand whether the form can express it. If it answers but the number looks wrong, check it with SQL over the base tables first. Note plausible readings of a vague question.

### 2. Log it
`failed_queries.py add --question "<raw>" --status unsupported|clarify|wrong|error|vague --reason "<why>"`. The same question again bumps its count and keeps the raw wording in `variants`. `failed_queries.py list` is the backlog; when asked to review it, sort by count and pick with the user.

### 3. Build the sanitized packet
`sample_packet.py F001 [--seed N] [--rows 3]`. The packet has the sanitized question, the QuerySpec schema, the metric table, and 3 deterministic sample rows per table where only the adapter's `SAFE` columns show values (everything else is `<column>`). Tables missing in the DB (e.g. 0053 not applied) show "unavailable". It is then sanitized (names incl. Arabic with attached prefixes, ids, plates, emails, UAE phones, IBAN, Emirates ID, coordinates) and leak-checked against DB terms plus the denylist. A hit means exit 2 and nothing written: fix the cause (usually a column that must leave `SAFE`), never bypass it.

### 4. Ask the cloud model
`propose.py F001 --dry-run` shows what is sent; `propose.py F001` sends it. Default backend is `claude -p` with **no tools**, no MCP, no skills, empty cwd, model `haiku` (`--model` or `COMPOSABLE_SQL_CLOUD_MODEL`), so it sees only the packet. `--backend codex` can read local files even in its read-only sandbox and needs `--i-understand-codex-reads-files`. The leak check is re-run on the exact final prompt right before sending (exit 2 on any hit). Output: `proposal.md` + `.json` next to the packet: interpretation, clarification options, whether the form already covers it, new primitives with files to change, sibling questions, oracle SQL test cases, risks.

### 5. Review and get approval (stop here)
The cloud model hasn't seen the code. Check: is it the most general fix, does it reuse an existing slot, does it keep metric definitions in `metrics.py`, would it change an existing metric's meaning or break role masks (`app/authz/policy.py`)? Show the user the proposal in plain words, the oracle SQL and your concerns. **Do not implement until the user approves**; their edits win. On refusal run `failed_queries.py set F001 --state rejected --note "<why>"`; store clarified readings with `--note "clarified: ..."`.

### 6. Implement (code home = adapter `code_home`)
Work in the repo where Masar's code lives (HAV today, `apps/masar/` after D28): `git status --short` must be clean, then `git switch enhance/composable-sql || git switch -c enhance/composable-sql main`. Never on `main`, never push or merge, and follow that repo's own CLAUDE.md/AGENTS.md branch rules. Prefer, in order: a planner prompt rule (*planner*), generalising an existing primitive, then a new metric/filter/grouping in `spec.py` + `metrics.py` + `compiler.py`. Metrics live only in `metrics.py`, dates only in `dates.py`.
Add the approved cases: compiler tests in `tests/queryspec/`, and a **base-table oracle** `tests/analytics/oracles/<name>.sql` (+ `oracle_manifest.json` entry) written independently of the view the compiler uses. Expected values come from the oracle, never from the new code.

### 7. Test
1. Compiler/spec tests: `cd <code_home> && uv run --no-sync python -m pytest -p no:cacheprovider -o addopts="" tests/queryspec -q`.
2. Oracle vs compiled result on the **seeded throwaway test DB** (HAV rule: set `HAV_TEST_DB_SUFFIX`, never the live `hav-db`). Show the user both numbers.
3. *Planner:* ask the sibling questions through the agent and run the LM Studio matrix, baseline first.
Passes only if new cases pass, nothing regresses, and **wrong numbers don't increase**.

### 8. Record and finish
Commit on `enhance/composable-sql`, `failed_queries.py set F001 --state implemented --note "<commit>"`, tell the user the branch, results and what still fails. Leave merging to them.

## Why the guardrails
- Sanitized packet + hard leak check, repeated at send time: a send can't be undone.
- Tool-less model call: a cloud agent with shell access could read the DB or `.env`.
- Approval before code: a confident proposal can change a metric's meaning for everyone.
- Oracle-based truth: code that defines its own expected answers passes its own bug.
- Wrong numbers weigh more than pass counts: a refusal is fine, a confident wrong figure is not.
