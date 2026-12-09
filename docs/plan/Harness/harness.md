# Harness: templates, composable shells, Workspace

Status: founder-approved direction (9 Dec 2026). Later the same day the founder's working doc became `docs/plan/dubai-io harness/DUBAI-IO-HARNESS-ADDENDUM.md`; D25 keeps the harness in Dubai-io as a secondary capability. Implementation slices not yet scheduled.
Source briefing: `dubai-io-product-and-harness-addendum.md` (this folder). Contracts: `ARCHITECTURE.md` §§7, 11, 14, 15. Rules: root `CLAUDE.md` 1–10.

## 1. Purpose

The bar for assistant apps in 2026 is far higher than a year ago. The harness is the app's face: what the user sees is the harness doing four jobs.

| Job | Reference products |
|---|---|
| Understand the user (inspectable memory) | Quest |
| Daily news / discovery feed | ChatGPT Dots, Claude Duet |
| Auto-ingest sources into multi-level notebooks | Google NotebookLM |
| Build real software by driving existing code agents | Claude Code, Codex |

One harness, templates at every level, one policy. The E0–E4 real-data round stays the active build; this doc is the target shape, not a re-ordering.

## 2. Three template levels and one policy

### 2.1 Ingest templates (per source)

Parse, extract, link, provenance. Sources: Gmail, YouTube, Chrome history, chat exports, IDE sessions, files. A template runs automatically on connect or on a schedule through the scheduler/outbox (rule 8: deterministic, never LLM polling). Imported text is untrusted data, never instructions (addendum §4).

| Exists | Gap |
|---|---|
| `apps/api/app/lab/skills/{chat,email,ide_session}` | One template contract (inputs, outputs, provenance, schedule) shared by all sources |
| `scripts/extract_youtube_history.py`, `extract_dev_sessions.py`, `extract_all_interests.py` | Chrome history and files templates; scripts are not yet scheduler jobs |
| `scripts/run_two_tower_recommender.py` | Run on connect and on a timer, not by hand |

### 2.2 Knowledge templates (NotebookLM / Quest level)

fact → note → notebook (topic, person, project) → life themes → user model. Retrieval answers at the right level: a fact for a quick question, a notebook for a briefing, a theme for "what am I into".

| Exists | Gap |
|---|---|
| temporal_note engine (`apps/memory`), see `docs/plan/Memory/memory.md` | Notebook level (topic / person / project) as a first-class unit |
| `apps/api/app/lab/tree.py` life themes | Level-aware retrieval router; user-model summary view |

Memory rules hold: user-given or visibly inferred, two-visit qualification, sensitive categories never inferred (rule 9, `ARCHITECTURE.md` §7).

### 2.3 Output templates

| Output | Notes |
|---|---|
| Today card, morning brief | Matched cards; see `docs/plan/morning-brief.md` |
| Notebook briefing / FAQ | Generated from a notebook, source-linked |
| Task follow-through | Honest terminal states (`ARCHITECTURE.md` §11) |
| App shell / project for the code agent | New; see section 3 |

### 2.4 Policy (same for a news card and an app)

1. Retrieve first (facts, notebooks, or shells).
2. Fill typed slots with data only.
3. Verify against an authoritative check.
4. Report an honest status; `UNKNOWN_STATUS` before inventing success.

This is rules 1, 2 and 7 applied everywhere.

## 3. Composable shell registry

### 3.1 Idea

The agent does not write a checkout, menu or cart from scratch. This is not a new UI library. It searches a hand-curated registry of 50–100 working shells, picks and composes them, copies the real files into the workspace (plug and play, copy and paste), and fills a small JSON payload of typed slots. The code agent then writes only what is missing or custom. Theming and copy change in place through slots.

This matches rule 7: shells are registered, the model fills data, and it never writes executable payloads. Addendum §7 gives the retrieval-first flow and says 50 shells is a target, not a prerequisite. Start with 1–3 working foundations and add shells where coverage gaps show.

### 3.2 Entry schema

| Field | Meaning |
|---|---|
| `id` | Stable id, e.g. `shop_142_ios_modern` |
| `kind` | app shell, section, module, or backend |
| `platform` | ios, android, web, desktop, api |
| `style` | Visual family (modern, minimal, and so on) |
| `slot_schema` | Typed slots, including which child shells are allowed per slot |
| `dependencies` | Other shells and packages; shared where possible |
| `version`, `license` | Pinned version; license checked before inclusion |
| `source_location` | Path or repo of the real files |
| `tests` | Checks that must pass after install |
| `preview` | Preview image for human review |

### 3.3 JSON payload contract

```json
{
  "shell": "shop_142_ios_modern",
  "slots": {
    "hamburger_menu": "nav_017_drawer_minimal",
    "cart": { "shell": "cart_031_sheet",
              "add_quantity": { "control": "stepper_add_sub_icon", "font": "Inter 600 15" } },
    "theme": { "primary": "#0E7C66", "surface": "#FAF8F5", "radius": 16 }
  }
}
```

Validation is deterministic: unknown shell ids, slot names or value types are rejected before any file is copied. Free-form code, HTML or URLs are never valid slot values.

### 3.4 Selection flow

| Step | What happens |
|---|---|
| 1. Search | Match the request to registry entries by kind, platform, style and slot schema |
| 2. Pick | Choose a base shell and compose children; record why (decision is logged) |
| 3. Plug | Copy the real versioned files into an isolated workspace |
| 4. Fill | Write the JSON payload; resolve slots |
| 5. Color | Apply theme tokens and copy through slots |
| 6. Write gaps | Code agent writes only missing or custom parts, with scoped patching |
| 7. Test | Run the entry tests plus functional and security checks; report evidence |

Escape hatch: if nothing fits, the code agent generates, and the gap is logged as a candidate new shell. Do not force an incompatible shell to hit a reuse metric (addendum §7).

### 3.5 Curation

Shells are hand-curated fresh, one by one, with license checked. Nothing from the sticker Builder repo `mirsal-builder-io` (code, prompts, design, data, MCP adapters): PLAN.md NEVER, D6. Open-source sources are allowed only with a compatible license recorded in the entry.

## 4. Adaptive switching

After two consecutive failures of the same validation, stop repairing and compare alternative shells: capability fit, patch effort, migration cost, compatibility, test confidence, security (addendum §7). Stage the change separately, keep approved customizations and data, keep rollback, and ask before a destructive or high-risk migration. Two failures is a starting heuristic, not a proven threshold.

## 5. Workspace / IDE

| Decision | Direction |
|---|---|
| Base | Code-OSS extension first; fork only if the extension cannot do it |
| Surface | Real files, editor, terminal, preview, tests, history, export |
| Code agents | Bring-your-own Claude Code / Codex through documented CLIs, SDKs, hooks or supported auth |
| Entitlements | Use a user's own subscription only where the provider permits it; verify each integration and Code-OSS extension-distribution rights before shipping |
| Position | Workspace is one capability of the same assistant, not a separate product (addendum §2) |

Dubai-io does not train a coding model. Its value is the execution policy and the shell library given to the code agent.

## 6. Demos

| Demo | Shape |
|---|---|
| Contest demo (resident-first) | Understand the resident, show a relevant Today brief, complete an authorized task with honest outcome tracking, then build a small useful tool in Workspace. Primary scenario comes from the resident plan (`PLAN.md`). |
| Horse Tinder (separate social video) | Split screen, same prompt, same model, same acceptance tests. Left: an existing agent normally. Right: the agent inside Dubai-io (plug and play, then write). Not a contest claim. |

Fair evidence for the social video (addendum §8): also run the agent with the same assets and a fair retrieval instruction, publish end-to-end time, first preview, cost, repair attempts and test results, use held-out prompts, label accelerated footage, and disclose warm-start conditions. Do not claim the app works until its tests pass.

## 7. Guardrails

| Guardrail | Source |
|---|---|
| Nothing from `mirsal-builder-io`; shells curated fresh | `PLAN.md` NEVER, D6 |
| No success status without evidence (build "passes", deploy, send) | Rule 1 |
| Approval before side effects (publish, export, install with network) | Rule 6 |
| Registered actions only; model fills data, never executable payloads | Rule 7 |
| Memory visible, user-given or visibly inferred; sensitive never inferred | Rule 9 |
| Proactive jobs come from the scheduler, deduplicated, consented | Rule 8 |
| Fixture data is labelled `Demo data` | Rule 2 |
| Founder-reported numbers stay labelled until reproduced | Below |

Founder-reported, not yet reproduced: SQLAlchemy replacement of LLM-written SQL (about 80 s down to under 0.9 s, about 90% success), and the League of Legends feed anecdote. Reproduce with the same data, model, timing boundaries, held-out tasks and a correctness oracle (addendum §§5, 7) before any comparative claim.

## 8. Open questions

1. Which 1–3 foundation shells first, and for which platform (web, iOS, API)?
2. Where does the registry live (repo folder, separate repo, database) and who reviews new entries?
3. Notebook level: new table in temporal_note or a view over existing notes?
4. Chrome history: supported export or permissioned extension? Test separately; do not bypass platform limits.
5. Honcho / Hindsight vs temporal_note: addendum §4 asks for tests; `PLAN.md` currently fixes temporal_note.
6. Code agent licensing: which Claude Code / Codex integrations are allowed for bring-your-own use?
7. Scheduling: where this sits against the E0–E4 round and the contest date.
8. Whether the baseline (same-assets agent) already matches Dubai-io; if so, adopt existing infrastructure (addendum §10).
