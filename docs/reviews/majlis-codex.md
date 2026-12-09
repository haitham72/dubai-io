# Majlis review — Codex — 9 Dec 2026
Commit reviewed: 4fefc97 (`origin/main`; docs-only D28 after the other review’s cf64f40)

**Reviews collected:**
| Project | Reviewer | Branch or path |
|---|---|---|
| majlis | Muse | `origin/review/majlis-muse` → `docs/reviews/majlis-muse.md` (local: `~/VsCode/review-majlis-muse/docs/reviews/majlis-muse.md`) |
| dubai-io | SubQ Savant | `origin/review/dubai-io-subq-savant` |
| masar | muse-spark | `origin/review/masar-muse-spark` |

No second Majlis review on `origin/review/*`.

## 1. Verdict
**Not ready.**
Jobs 2, 5 and 6 have no objects in code; job 3 flags after publish; job 1 cites allowlisted official URLs, not residents’ posts. The pack is honest about “in build”, but 11 days cannot carry six jobs plus a T&C scrub. Cut to: answer-thin + pre-publish hold + maker-thin, and strip government-office remnants (Diwan / Sheikh Rashid / UAE PASS mock).

## 2. Top issues (max 8, ranked)
| # | Severity | Issue | Evidence | Fix |
|---|---|---|---|---|
| 1 | blocker | Jobs 2, 5, 6 absent | `apps/api/app/community/agents.py:22` “No messenger: no DM endpoints”. No maker/shop/help-request types in community/messenger APIs (seed copy only) | Thin job 2+5; defer matching |
| 2 | blocker | Posts go live then maybe flag; pack says before publish | `_create_post` `routes.py:614-630` insert with no screen; `moderation.py:1-4` “FLAGS ONLY… never auto-hides” | Held state + reason + queue in `_create_post` |
| 3 | major | Answer job does not use residents’ posts | `agents.py:53-56,411-423` allowlist `gov.ae,dubai.ae,…` required on draft sources | Retrieve seeded posts; “not enough evidence”; route-to-group |
| 4 | major | Office/ruling-family remnants in Messenger | `ARCHITECTURE.md:87` “Diwan Hamdan”; `:97` “Sheikh Rashid bin Saeed Al Maktoum death anniversary”; `.env.example:44-52` DIWAN/NADI + Sheikh Rashid demo date; `config.py:87-116` `r.khalfan@nadi.ae`, DIWAN_*; `mcp_client.py:1-8` Diwan + Builder; `planner.py:493` Nadi default. **`diwan.py` is not in `git ls-files`** | Delete connectors, demo event copy, and public Diwan folders; rewrite docs |
| 5 | major | UAE PASS e-sign mock (gov identity UI) — missed by first review | `apps/messenger/src/esign/Document.tsx:25-28,108`; `DynamicIsland.tsx:8,193-199`; README:10 “UAE PASS e-sign (mock)” | Remove from January demo and UI; T&C 2.4/2.5 |
| 6 | major | Thread summarise has citations, no summary text | `apps/api/app/messenger/business.py:12-18` | Cut job 4 from video |
| 7 | major | 18+ only at community profile upsert | `routes.py:497-500`; identity allows `under_13`/`teen_13_17` (`identity/router.py:32`); no messenger age check | Gate demo sessions on `adult_18_plus` |
| 8 | major | Docs still sell dropped watermark cleaner as built; cleaner modules not in tree | `ARCHITECTURE.md:57`; `agents/README.md:17`; `README.md:29,74`; `git ls-files` has no `ai_cleaner.py` | Rewrite as dropped (D8) |

## 3. Claims check
| Claim | Verdict | Evidence |
|---|---|---|
| Stage Prototyping; apps built, maker/help in build | Verified | Matches code |
| Answers from residents’ posts with links | Not found | Allowlisted official URLs only |
| Route question to the right group | Not found | |
| Help request → volunteers → chat → follow-up | Not found | |
| Safety before publish + reason | Partly | Post-publish flags/queue (`moderation.py`); no hold |
| Summarise threads | Partly | Citations only (`business.py:12-18`) |
| Maker campaign/shop/licence/orders | Not found | |
| No payments / never Paid | Verified | No pay states |
| Matching opt-in | Not found | Discovery ranks posts/groups (`agents.py:336-407`) |
| Approval before send/share/order | Partly | Answer drafts yes; posts publish immediately; orders absent |
| Family/faith/health never inferred | Verified (no matching code to misuse) | recommender skips sensitive tokens; gates exist |
| Adults only 18+ | Partly | issue 7 |
| Seeded 10 users / 7 groups, Demo data | Verified | `demo_10_users.py` (other review); DemoPill |
| No gov integration | Partly | No live call; Diwan/UAE PASS **names and mock UI** remain |
| No AI-generated images | Partly | No generator in stickers.py; frontend still POSTs `/stickers/generate` (`agents.ts:118`) |
| git grep m[i]rsal on messenger+api messenger | Verified empty | `git grep … -- apps/messenger apps/api/app/messenger` exit 1 |

## 4. Tests run
- `cd apps/api && <main apps/api .venv> pytest -q tests/test_community_*.py tests/test_messenger_*.py tests/test_identity_*.py tests/test_memory_bridge_*.py` → **1 failed, 234 passed, 4 skipped** in 6.69s. Same numpy failure Muse reported. Skips: Supabase live (unset).
- Full `apps/api pytest -q`: collection errors (`python-multipart` missing in that venv). Not used for Majlis verdict.
- Community: this worktree has no `node_modules`. In Muse’s worktree (same app sources): `npm test` → **58 passed, 8 files**. `npm install` not re-run (ERESOLVE reported by Muse).
- Messenger: `npm run typecheck` in Muse worktree → clean. `npm run test:store` / photo-window / memory / `agents:test` **not re-run** (time); Muse’s 159 agent tests treated as Unclear-not-repeated, not disputed.

## 5. Contest fit (score 1–5 each, one line why)
- **Category: 4** — Community + safety + makers fits Societal.
- **Real problem: 5** — Specific newcomer story.
- **Agent behaviour: 2** — CRUD + ranking + a few approval drafts; the agent jobs in the script are missing.
- **Measurable impact: 2** — Metrics defined, no panel, no resolved-request counter.
- **Originality: 3** — Cited answers + visible memory; social UI is familiar (and UAE PASS/iOS glass raise copy risk).

## 6. Rules, IP and legal risks
D1 name grep on messenger paths is clean. Docs still discuss Mirsal (`docs/submissions/shared/founder-decisions.md`, `docs/plan/societal/ip-and-baseline.md`) — keep those out of the video and public pack. T&C 10.4: pre-contest Mirsal-redesign import still needs organisers’ answer (D10/D12). T&C 2.4: UAE PASS mock + Apple Pay-style island + Instagram named in demo copy (`src/ai/data.ts` per Muse). Maker licence: no wording yet; do not invent names. `public/diwan/…` is documented; folder listing in this worktree was empty (assets may be gitignored or missing) — do not restore ruling-family commemoration photos.

## 7. The January demo
| Job | Today | Cut |
|---|---|---|
| 1 Answer | Draft+approve+allowlist URLs | Build post retrieval or do not film “residents’ posts” |
| 2 Help | Chat exists | Thin or honesty card |
| 3 Safety | Flags after the fact | **Must** add hold |
| 4 Summary | Citations only | Cut |
| 5 Makers | Nothing | Thin (photos, licence checkbox, order chat) or cut |
| 6 Matching | Nothing | Cut |

Flow: one cited answer from **seeded posts** (not gov.ae); one held scam with reason; one maker order-as-chat with no Paid. Hide UAE PASS, Diwan, Nadi, Builder, watermark cleaner.

## 8. The one change that matters most
Pre-publish hold with a shown reason (job 3): smallest delta on existing moderation, and the headline T&C 2.5 claim is otherwise false on stage.

**January ranked fix list (max 10):** 1. Pre-publish hold + reason. 2. Retrieve residents’ posts or rewrite job 1. 3. Remove UAE PASS mock. 4. Remove Diwan/Nadi/Sheikh Rashid copy and config. 5. Maker thin slice **or** drop from video. 6. Help thin **or** honesty card. 7. 18+ on messenger/identity sessions. 8. Docs: cleaner dropped. 9. Dead `/stickers/generate` UI. 10. Demo data labels; no Instagram/gov marks in frame.

## 9. What you could not check
Founder tunnel/Windows exe; live Supabase/Google; image-by-eye D8; trademark Majlis; licence legal wording; full messenger agent suite re-run; `public/diwan` binaries.

## 10. Review of the other reviews
| Reviewer | Their finding (short quote) | Confirmed / Refuted / Unclear | Your evidence |
|---|---|---|---|
| Muse | Jobs 2/5/6 have no code | Confirmed | agents.py:22; no maker/help endpoints |
| Muse | No pre-publish hold | Confirmed | routes.py:614-630; moderation.py:1-4 |
| Muse | Answers cite allowlisted official URLs | Confirmed | agents.py:56,412-423 |
| Muse | summarise returns scope+citations only | Confirmed | business.py:12-18 |
| Muse | Nadi/Diwan remnants; `diwan.py:1-8` | Partly | config.py:87-116, mcp_client.py:1-8, planner.py:493, ARCHITECTURE.md:87 **confirmed**. **`diwan.py` not tracked** |
| Muse | Watermark cleaner docs vs D8 | Confirmed | ARCHITECTURE.md:57; no `ai_cleaner.py` in ls-files |
| Muse | 18+ only at profile creation | Confirmed | routes.py:497-500; identity/router.py:32 |
| Muse | API 234 passed, 4 skipped, 1 numpy fail | Confirmed | same command, same fail |
| Muse | Community 58 passed | Confirmed | re-run in Muse worktree |
| Muse | `m[i]rsal` grep prints nothing | Confirmed | git grep exit 1 |
| Muse | “Family, faith and health are never inferred” Verified | Confirmed as absence of matching misuse | no matching endpoints |
| — (missed) | UAE PASS mock e-sign | — | esign/Document.tsx:25-28; DynamicIsland.tsx:193-199 |
| — (missed) | “Sheikh Rashid bin Saeed Al Maktoum death anniversary” in ARCHITECTURE | — | ARCHITECTURE.md:97 |
