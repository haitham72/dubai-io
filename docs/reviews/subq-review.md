# Portfolio review — subq — 10 Dec 2026

Commit reviewed: 1738724

One engineering program, three entry packs: Dubai-io (Personal), Majlis (Societal), Masar (Business). This review covers the portfolio as a program, then each entry.

## 1. Verdict

**Portfolio: Not ready today. Ready with fixes if four blockers close by ~20 Dec.**

- **Dubai-io (Personal): Ready with fixes.** The Know/Notice backend is real, but the Do moment has no UI in the shipping clients, and the desktop status bar in the pack is not built.
- **Majlis (Societal): Not ready as the six-job plan; Ready with fixes if cut to three flows** (answer + route, pre-publish hold, maker order-as-chat).
- **Masar (Business): Ready with fixes for a demo; Not ready to submit** until the code is imported into `apps/masar/`, rebranded, and scrubbed of the royal voice asset and "government fleet" framing.

The shared spine is not the risk. Identity, the memory bridge, `temporal_note`, the action/approval engine and the Rule-9 filter are built once and reused. The risk is that each pack describes more product than the January slice can record.

## 2. How the three entries relate

They are not three startups sharing a name. Dubai-io is the platform: a personal agent that complements UAE MIRA by owning everything outside official government transactions. Majlis is a community agent for residents, built on the Community and Messenger apps and sharing the same verified `user_id` and opt-in `temporal_note` memory with Dubai-io. Masar is a standalone enterprise fleet product imported from the founder's own HAV repo, with zero personal or social memory. Different users (a resident, a community, a fleet manager), different data boundaries, different demo stories; only the per-user identity/memory layer and the approval/safety primitives are shared. Each video must show one product with its own synthetic data and its own pack, and Majlis must not look like "Dubai-io with a feed".

## 3. Duplication: built once vs thrice

| Layer | Rule | Evidence |
|---|---|---|
| Verified identity `cs_*`, app sessions, WS tickets | Build once | `apps/api/app/identity/` (contract §2.2). `AppId = quest \| community \| messenger`; there is no Masar app id, so Masar cannot authenticate to the bridge |
| Memory bridge, consent, audit, Forget/Lower cascade | Build once | `apps/api/app/memory_bridge/`; `apps/memory/` (222 tracked files) |
| `temporal_note` engine | Build once | D5; `docs/plan/Memory/memory.md` §18 |
| Action/approval engine, registered capabilities | Build once | `apps/api/app/actions.py` (rules 6–7); D15 records this coupling |
| Rule-9 sensitive filter | Build once | `apps/api/app/lab/sensitive.py` |
| API server, web/mobile/desktop clients, demo seed, tests, pack | Per entry (legitimate) | Community `:8060`, Messenger `:8070`; `scripts/dev/start-all.ps1` |
| Chat protocol / realtime | Reuse Messenger's FastAPI WS hub | `apps/api/app/messenger/hub.py`; contract §2.3 |
| Video calls, push at scale, a second memory engine, P2P DMs in Community, AI stickers, payments | Do not build for January | ARCHITECTURE.md §10; D3; D7; plan.md §6 |

Do not let Masar import `memory_bridge` or read `cs_*`. Do not let Majlis's demo write into the founder's real vault; use a separate demo owner.

## 4. January critical path (ordered to ~20 Dec)

| When | Work | Depends on |
|---|---|---|
| 10–11 Dec | Shared scrub: UAE PASS mock, Dynamic Island, Diwan/Nadi, dead sticker generate, watermark-cleaner claims; D1 grep and `apps/web` diff gates | — |
| 10–13 Dec | Masar: rebrand/scrub HAV, delete `Plan/audio/*` royal voice, remove "government fleet" wording, import snapshot to `apps/masar/` | Founder's HAV scrub; T&C 10.4 |
| 10–14 Dec | Personal: port one approval screen + task thread to `apps/mobile` against `POST /api/actions/{id}/approve`; wire Vault Confirm/Edit/Not true | Existing backend `actions.py:308-346`, `tasks.py:237-313` |
| 10–11 Dec | Majlis job 3: pre-publish hold with reason, queue, release | Publish path `routes.py:614-630` |
| 12–15 Dec | Majlis job 1: retrieval from residents' posts, citation chips, no-evidence route | Job 3 not required, but shares the group flow |
| 15–19 Dec | Majlis job 5: maker shop thin slice, order-as-chat, licence step | Chat from Messenger |
| 12–17 Dec | Personal: E0–E4 real data or all-`Demo data` labels; provenance chips in chat/Today | Memory stack on the founder PC |
| 15–18 Dec | Masar: restore demo DB, fix or pre-record OSRM, record Ask → proposal → confirm; cut the route wizard and phase 03 wording | Masar import |
| 17–18 Dec | Go/no-go: desktop status bar pill, Personal harness. Cut both from the video if not working | Founder sign-off |
| 18–19 Dec | Per-entry visual sign-off and pack-to-demo reconciliation | All above |
| 22–26 Dec | Record the three videos | Frozen builds |
| ~30 Dec | Submit three separate entries (one registration) | Videos, decks, reports |

The hard dependency chain is: shared scrub → Masar import (needs HAV clean) and Personal recording (needs approval UI). Majlis has no dependency on the other two beyond the shared spine, which is why it is the most parallelizable entry and also the one with the most greenfield product code.

## 5. Registration and submission hygiene

- **One registration, three packs.** The participant form is submitted once with Dubai-io's answers and all three categories ticked; each entry is submitted separately when submissions open (D26; `docs/plan/README.md:12`).
- **T&C 10.4 (sole ownership).** Masar must be imported from the founder's own HAV repo, rebranded, with no government-office, royal-family or employer-owned asset. The royal voice sample (`Plan/audio/`, referenced by `infra/voice/*/compose.yml`) is the sharpest risk. The Messenger retired-name gate is clean (`git grep -n -i -e "m[i]rsal" -- apps/messenger apps/api/app/messenger` prints nothing, verified), and the contested sticker Builder is excluded (D6).
- **Synthetic data only.** Community's 10 synthetic users/7 groups, Masar's `seed 42` dataset, Personal's `Demo data` fixtures. No real customer, employer or family data in any frame. Every seeded number carries `Demo data`.
- **No cross-contamination.** Separate demo owners and databases per entry; Masar never reads `cs_*` or `temporal_note`; do not show the founder's real memory vault in any video; Majlis's community demo users are the seeded synthetic set, not the founder's account. The shared identity exists by design, but the videos should not imply one continuous user across all three products.
- **Honest framing.** No live government, UAE PASS or payment claim; no "Paid/Delivered" status; no E2EE claim.

## 6. Top issues (portfolio, max 8)

| # | Severity | Issue | Evidence | Fix |
|---|---|---|---|---|
| 1 | blocker | Masar is not in the monorepo, and its assets are not clean. | `Test-Path apps\masar` → False (verified 10 Dec); D28 says it enters after rebrand/scrub; business review #1–#3 (royal voice, "government fleet", `apps/masar` missing) | Founder scrubs HAV, then import one clean snapshot with no royal audio or government framing |
| 2 | blocker | The Personal approval/Do moment has no shipping-client UI. | No `approve`/`approval` match in `apps/mobile/src` or `apps/desktop/renderer/src` (verified); UI only in paused `apps/site`; backend `actions.py:308-346` | Port one card + one task thread to `apps/mobile`; test changed fields, duplicate taps, missing adapter |
| 3 | blocker | Majlis has no hold before publish, and three jobs have no code. | `routes.py:614-630`; `moderation.py:1-4`; societal review #1–#3 | Do job 3 first, then jobs 1 and 5; defer matching and cut summaries |
| 4 | blocker (eligibility) | Prohibited demo surfaces and names still ship in the Messenger. | UAE PASS `Document.tsx:25-28,108`; island `DynamicIsland.tsx:8,193-199`; Diwan/Nadi `config.py:87,105-114`, `planner.py:493-510`, `mcp_client.py:1-8`; sticker generate `agents.ts:115-118`, `MediaPanel.tsx:142-158` | Scrub before recording; keep them out of every frame and deck |
| 5 | major | Claims outrun code in all three packs. | Personal status bar/harness/follow-up; Majlis six jobs; Masar live ops, template counts, Arabic voice | Rewrite each pack to what the demo shows, or build it |
| 6 | major | Scope traps: Majlis matching, Masar route wizard and phase 03, Personal harness. | Societal review (defer job 6); business review #4, #6; personal review #3 | Cut all four from January |
| 7 | major | Test environments are inconsistent across machines. | 9 Dec: community ERESOLVE, numpy/python-multipart missing, memory Postgres refused, mobile/desktop `node_modules` missing | One documented venv + Postgres + node install; quote only reproduced counts |
| 8 | minor | The desktop status bar is Windows-only config, not a Windows/macOS pill. | `apps/desktop/electron/main/window.ts:11-18`; `electron-builder.yml:10-14` | Build one pill or strike the claim |

## 7. Claims check (portfolio summary)

| Entry | Claim | Verdict | Where checked |
|---|---|---|---|
| Personal | "always-on status bar, Windows and macOS" | False today | personal review #2; `electron-builder.yml:10-14` |
| Personal | "follows up until a real answer" | Partly: scheduled check-back into a pull outbox | personal review #4 |
| Personal | "1,270+ tests passing" | Unverified: sums an unverified Postgres count | personal review claims table |
| Majlis | "answers from residents' posts with links" | Not found: official allowlist only | `agents.py:53-56,411-424` |
| Majlis | "checks before publishing" | Partly: post-publish reports and flags | `moderation.py:1-4` |
| Majlis | "maker campaign, shop, licence, orders" | Not found | societal review #2 |
| Masar | "111 SQL templates" | False: code has 110 | business review #8 |
| Masar | "52 migrations" | False: 50 files, head 0053 | business review #8 |
| Masar | "synthetic data only" | Not true while the royal audio and Maktoum fixtures are tracked | business review claims table |
| Masar | live ops / Arabic field voice | Not built / default voice is the royal sample | business review #4 |

## 8. Tests run

Commands I ran on this checkout (10 Dec 2026):

- `cd apps/api; .\.venv\Scripts\python.exe -m pytest -q` on the community/messenger/identity/memory_bridge files: **235 passed, 4 skipped** in 24.4 s. The 9 Dec `numpy` failure did not reproduce here.
- `cd apps/community; npm test`: **58 passed (8 files)**.
- `cd apps/messenger; npm run test:store; npm run test:photo-window`: **all checks passed**.
- `git grep -n -i -e "m[i]rsal" -- apps/messenger apps/api/app/messenger`: no matches. `git diff --quiet mobile-pwa-baseline-2026-10-23 HEAD -- apps/web`: unchanged.
- Not run: memory tests against Postgres (`:5442`), mobile Jest, desktop Vitest, messenger agents tests, Masar (code absent). The 9 Dec counts in the per-entry plans are as reported, not re-verified here.

## 9. Contest fit (1–5, one line why)

| Entry | Score | Why |
|---|---|---|
| Personal | 4 | A real agentic memory companion with an approval-bound action engine; the demo blocker is UI, not the agent |
| Majlis | 3 | The societal problem is real and the agent jobs fit; today only 2 of 6 jobs have working agent code |
| Masar | 4 | Strong agent build (tools, SQL, proposals, human approval) and measurable enterprise value; eligibility scrub pending |

## 10. Rules, IP and legal risks

- **T&C 2.5 / 10.4:** the Masar royal voice and "government fleet" wording must be gone before submission; Majlis must stay neutral on politics and religion in demo content, and the safety pass must not be shown as a judiciary.
- **T&C 2.4 (no imitation):** Community's D14 direction is "native social app" but must not copy marks or layouts; the Messenger's UAE PASS mock must not appear.
- **Rule 1/2:** no status without an event; every number with provenance and `as_of`.
- **Rule 9:** matching fields must stay user-stated, mutual and never inferred; keep the fail-closed `is_minor_protected` path (D11, 18+).
- **Rule 5:** no government branding or implied integration in any of the three.
- **Pre-contest code:** the organisers' answer on reusing the founder's own earlier code is still open (D10, D12). Ask in writing.

## 11. The January demo (one flow per entry)

- **Personal:** consented source → "You told me" fact → Dots card with "Because…" → chat answer with provenance → one task with an approval card showing exact fields → honest outcome. Must be fixed: the approval UI and provenance chips.
- **Majlis:** newcomer question answered from two residents' posts with citation chips → a held scam post with reason → moderator release → maker shop order stays "requested" until the maker confirms. Must be fixed: the hold, the retrieval, the maker object.
- **Masar:** bilingual Ask → KPI cards + dashcam strip → one fingerprinted vehicle proposal → human confirm → audit entry. Must be fixed: import/scrub, demo DB, OSRM.

## 12. The one change that matters most

Finish the **shared scrub and the three demo blockers** (Masar import, Personal approval UI, Majlis hold) before adding any feature. Each entry's video is one approval-visible agent action; everything else is polish.

## 13. What I could not check

- Masar's code and tests: `apps/masar/` does not exist in this checkout; only the pack and the synthesised review were readable.
- Postgres-backed memory tests, mobile/desktop test suites, and the live three-server stack.
- Live behaviour of the founder's PC demo, the tunnel (D13), and any recording assets.
- The organisers' exact January deadline (not published).
