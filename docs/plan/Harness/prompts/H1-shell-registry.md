# Harness build plan + H1 agent prompt

Status: founder-approved direction (9 Dec 2026). Design: `docs/plan/Harness/harness.md`. Builder: an external agent (Codex / Gemini / Devin). Reviewer: Claude (main session). D25 (9 Dec): the harness is a secondary Personal capability; the January slice is one personal tool end to end (`docs/plan/dubai-io harness/DUBAI-IO-HARNESS-ADDENDUM.md` §15.2).

## Plan (one slice per PR; don't start a slice before the previous one is reviewed)

| Slice | Delivers | Proof |
|---|---|---|
| **H1 — Shell registry + deterministic composer** | `apps/harness/`: 7 seed shells, manifest schema, search, payload validation, compose, verify CLI. **No LLM.** | Coffee-shop payload → runnable Expo app; bad payloads rejected before any file is copied; same payload → identical output |
| H2 — Selection | Request → search top-k manifests → model fills the JSON payload only → validate → compose | 10 held-out requests; payload valid on first try ≥ 8/10 |
| H3 — Workspace UI | Desktop pane (`apps/desktop`): chat · live preview · shell library · payload panel; recolour in place. iOS-modern, Claude/ChatGPT-app style (`design/09-12-2026/INDEX.md`) | Screenshot review against the design set |
| H4 — Write the gaps | Claude Code / Codex CLI edits only missing parts in the isolated workspace; scoped patching; switch shells after 2 failures of the same check | One out-of-catalog feature added; one forced switch |
| H5 — Evidence | SQLAlchemy reproduction; three-way Horse Tinder run (plain agent · agent + same shells · agent + harness) | Times, cost, repair attempts, test results, cold vs warm |

Ingest / knowledge / output templates (harness.md §2) continue on the existing E-series track; they are not in H1–H5.

---

## H1 prompt (paste everything below this line into the builder agent)

You are building slice **H1** of the Dubai-io harness in the monorepo at the repo root. Read, in order and only these: `CLAUDE.md` (root rules), `docs/plan/Harness/harness.md` §3–§5 and §7, `apps/mobile/package.json` (match its Expo / React / TypeScript versions). Do not read `docs/archive/`.

### Goal
A deterministic **shell registry + composer**. Instead of writing a checkout, menu or cart from scratch, the system picks hand-curated working shells, copies their real files into an isolated workspace, and applies a small JSON payload of typed slots (child shells, theme tokens, copy). No LLM anywhere in H1.

### Branch and boundaries
- Branch `dev/harness-h1` from `main`. Open a PR; **do not merge**.
- Write only under `apps/harness/` plus one line in `docs/plan/Harness/harness.md` §5 pointing to it. Standalone package (own `package.json` + lockfile); don't change other apps or root workspace config.
- **Never touch `apps/web/`.** Before finishing, `git diff --quiet mobile-pwa-baseline-2026-10-23 HEAD -- apps/web` must exit 0.
- **NEVER use anything from the sticker Builder repo `mirsal-builder-io`** (code, prompts, design, data, adapters; PLAN.md NEVER, D6). Write shells fresh, or copy from MIT/Apache sources and record the license + source URL in the manifest.
- No brand logos or names in shells. Demo content shows a small `Demo data` label. Checkout must never show Paid, Confirmed or Booked; its submit button is disabled with "Payment not connected" (CLAUDE.md rules 1, 2, 4).
- No secrets, no network calls at compose time.

### Stack
Expo (same versions as `apps/mobile`), React Native + TypeScript, so a composed app runs on iPhone through Expo Go and in the browser through Expo web. Every visual value comes from a single `theme.ts` token object (colours, fonts, radius, spacing). No hard-coded colours in shells, so changing the theme slot recolours everything.

### Layout
```
apps/harness/
  shells/<id>/            real source files + shell.json manifest + preview.png
  src/registry.ts         load + validate manifests (zod)
  src/search.ts           keyword/BM25 over id, kind, tags, description; filter by kind + platform
  src/payload.ts          build a zod schema from each shell's slot_schema; validate payloads
  src/compose.ts          copy files + write theme.ts / content.json from the payload
  src/verify.ts           tsc --noEmit + each shell's tests (+ optional `expo export --platform web`)
  src/cli.ts              harness search | compose | apply-theme | verify
  tests/                  vitest
  fixtures/payloads/      coffee-shop.json (valid) + invalid cases
  workspaces/             composed output (gitignored)
```

### Manifest (`shell.json`), matching harness.md §3.2
`id`, `kind` (app | section | module), `platform`, `style`, `description`, `tags[]`, `slot_schema` (each slot: type `shell` with allowed child kinds/ids, or `token`, `text`, `enum`, `number`, plus `required`), `dependencies`, `version`, `license`, `source`, `tests[]`, `preview`.

### Seed shells (7)
`shop_001_ios_modern` (app: tab bar + stack, slots for nav, home sections, cart, checkout, theme) · `nav_001_drawer_minimal` · `hero_001_banner` · `menu_grid_001` · `product_card_001` · `cart_001_sheet` (slot `add_quantity.control` enum: `stepper_add_sub_icon` | `stepper_text`) · `checkout_001_summary` (disabled pay button as above). Use iOS-modern styling: large titles, grouped lists, sheets, SF-like system font stack, no drop shadows (1px hairlines).

### Payload contract (harness.md §3.3)
```json
{
  "shell": "shop_001_ios_modern",
  "slots": {
    "nav": "nav_001_drawer_minimal",
    "home": ["hero_001_banner", "menu_grid_001"],
    "cart": { "shell": "cart_001_sheet", "add_quantity": { "control": "stepper_add_sub_icon" } },
    "checkout": "checkout_001_summary",
    "theme": { "primary": "#1C1C1E", "surface": "#FFFFFF", "radius": 14, "font": "system" },
    "content": { "brand_name": "Bean & Co.", "currency": "AED" }
  }
}
```
Validation rules (all before any file is written): unknown shell id → reject; child shell of a disallowed kind → reject; unknown slot or wrong type → reject; any string value that looks like code, HTML, a URL or a file path → reject; missing required slot → reject. Error messages name the exact JSON path.

### Composer rules
- Deterministic: same payload + same registry version → byte-identical workspace (sort keys, no timestamps in files; put the run id only in the folder name).
- `apply-theme <workspace> <theme.json>` rewrites only `theme.ts` (recolour in place, no other file changes).
- Warm start: keep one pre-installed `runtime/expo-base/node_modules` and link it into workspaces; report cold vs warm timings.

### Tests (vitest), required
- Happy path: coffee-shop payload composes; `verify` passes (tsc + shell tests); output tree matches a snapshot of file paths.
- Determinism: compose twice → identical file hashes.
- Recolour: `apply-theme` changes only `theme.ts`.
- Failure paths (each must write **zero** files): unknown shell id; disallowed child kind; wrong slot type; URL in a text slot; `<script>` in a text slot; missing required slot.
- Search: query "coffee shop ordering app" ranks `shop_001_ios_modern` first; kind filter works.

### Done means
1. `cd apps/harness && npm ci && npm test` is green.
2. `npx harness compose fixtures/payloads/coffee-shop.json` then `npx harness verify <workspace>` is green, and `npx expo export --platform web` builds in the workspace.
3. Two headless screenshots of the composed app (default theme + one recolour) attached to the PR.
4. PR description lists: shells and their licenses, compose time (cold / warm), test counts, anything skipped and why.

Report in ≤ 15 lines. Don't claim anything you didn't run.

---

## Review checklist (Claude, after the PR opens)
- Diff touches only `apps/harness/` + the one harness.md line; `apps/web` gate passes; no `mirsal-builder-io` content.
- Run `npm ci && npm test`, compose + verify the coffee-shop payload myself, run each failure fixture and confirm zero files written.
- Determinism and `apply-theme` checks rerun locally.
- Screenshots: iOS-modern, no shadows, no brand marks, `Demo data` visible, checkout shows no success state.
- Licenses recorded for any copied file. Then: approve, or list fixes back to the builder.
