# Dubai-io expansion — Codex (file renamed by Claude; header fixed) — 14 Dec 2026

## 1. Verdict

Build with changes

Dubai-io fits Best Personal AI Agent well when a resident can point to a decision that changed because the agent knew their day.  
The current script visits several screens without showing what the resident can now do. Even a beautifully cited answer leaves them to reconcile the times.  
Keep government help as an optional starting point for residents who prefer Dubai-io. Prove the convenience of starting here with one decision that works even without a portal.  
The 21 days are realistic for that narrow path if the founder drops extra footage now. D29 and D31 compete for the same build time. Live delivery, a new desktop surface and a tool builder together are too much.

## 2. Gaps (what is missing), ranked

| # | Severity (blocker / major / minor) | Gap | Who notices it (user role / judge) | What to add |
|---|---|---|---|---|
| 1 | blocker | Today and chat use a verified user ID. Tasks look up a separate cookie owner. A resident cannot yet rely on the same private task following them across screens. | Resident changing devices, tester | Use the verified principal for the Personal task path. Test reopen, sign-out, a second account and deletion before filming #3. |
| 2 | blocker | I found no mobile task save or approval call. The existing dispatch code expects a provider reference. | Resident, judge | Give the resident a real private save with its own receipt in #3. Never pass it off as a provider submission. |
| 3 | blocker | Demo mode skips live Today fetches, while the network card parser sets `demo: false`. A static card could look like a live decision or synthetic inputs could lose their label. | Recorder, judge | Run the real computation on an isolated synthetic owner. Carry the demo flag through every screen and the reopened result. |
| 4 | major | The plan leaves a resident who prefers starting government errands here without a clear way to continue, especially when no portal can be verified. | Resident, newcomer | Keep preparation available and make any official handoff conditional in #11. |
| 5 | major | The feed ranks interests. It cannot explain why one offered time fails against a personal commitment. | Busy worker, tenant | Add the private comparison in #1 and show the rejected option. |
| 6 | major | The Vault shows fact edit labels, but correcting a fact has no visible consequence in an open proposal. | Returning resident | Preview the changed recommendation in #2 and withdraw obsolete approvals. |
| 7 | major | A family member can agree to cover a pickup, yet the resident has no reliable way to tell agreement from completion. | Resident and helper | Give the helper a limited reply view in #4. |
| 8 | major | A newcomer without connected accounts has little to return to tomorrow. A long-time resident has to rediscover what changed. | New tenant, returning user | Start from a single pasted instruction in #5. Revisit only changes that affect a decision in #6–10. |
| 9 | major | The older video script runs 2:45 and the deck leans on test totals. Neither measures a resident outcome. | Founder, judge | Use the timed task in §5 and the current two-video brief in §4. |
| 10 | minor | The daily feed needs an original public name under D30. | Designer, narrator | Choose once in §5 and replace the old label across screens, deck, captions and voiceover before capture. |

## 3. New features (8–12)

The following are proposals based on source inspection. Live operation is UNVERIFIED. S, M and L are small, medium and large effort estimates for one developer with AI coding agents. Rule numbers refer to Block A. All screens use original, unbranded English copy, dated sources beside values, explicit estimate labels and a persistent `Demo data` marker for synthetic inputs and their derivatives.

### 1. Which slot fits?

- **Who and what:** A tenant opens Today and sees “Choose a key collection time before your meeting.” Tap **Compare**. The agent finds the building's offered times in approved mail and the next selected commitment in Calendar, then asks a time calculator to test each offer against the resident's pickup and travel allowances. For a request to keep as much of the afternoon free as possible, the agent selects the latest slot that fits. Show the winner, the rejected alternative and the reason. If none fit, offer to draft a request for other times.
- **Why it matters:** The resident gets a choice they can defend. A judge can independently check the agent's arithmetic and see why it didn't simply repeat the latest offer.
- **Builds on:** `apps/api/app/connectors/e3_google.py` imports mail subject and snippet, and event start, summary and optional location. It omits event end and skips private events. Compare only against the chosen start. Ask for missing text or a confirmed time if truncated, ambiguous or stale. Add a private card before discovery in `apps/api/app/today_feed.py` and **Compare** to `apps/mobile/src/components/TodayCarouselCard.tsx`, which already renders source, date and “Because”.
- **Effort:** M. **When:** before 4 Jan.
- **Rules:** 2, 3, 4, 5. On open, a dated offer and a same-day commitment trigger the card. Use confirmed inputs only, in Asia/Dubai. No claim of calendar-wide availability, live traffic or guaranteed arrival. Keep this path separate from `_build_provider_query` so private constraints never reach public search. No write.

### 2. Try a correction before remembering it

- **Who and what:** In chat ask “Why the later slot?” Tap the cited travel allowance, then **Try another time**. Show both outcomes side by side. **Use once** changes only the current preview on the device. **Remember for this trip** separately previews the exact route, allowance and effective date before saving. Cancel leaves the old fact intact.
- **Why it matters:** A resident can fix an unrealistically short estimate without teaching the agent that every trip takes longer. The judge sees the proposed request change in front of them.
- **Builds on:** `apps/api/app/chat_memory.py` validates cited IDs. `apps/mobile/src/components/ChatMessageList.tsx` renders ID and text. Open `apps/mobile/src/features/vault/WhyProvenanceSheet.tsx` from the citation, showing original source date and “You told me” or “I noticed”. Wire the inert fact labels in `apps/mobile/src/features/vault/VaultScreen.tsx` through an authorized Personal route to `apps/api/app/memory_bridge/bridge.py` and `apps/memory/src/temporal_memory/core/bridge_store.py` for durable edits. Recompute against the returned replacement ID.
- **Effort:** S for **Use once**, M for durable edits. **When:** before 4 Jan for the preview, March for durable route edits.
- **Rules:** 2, 3, 5. Keep one-off input out of chat ingestion. Label it “For this trip only” and show its date. Exclude guesses from the calculation. Lower, rejection or lost consent removes the input from passive proposals and requires a fresh review.

### 3. Save the request I can actually use

- **Who and what:** Tap **Prepare request**. Review the exact private task title, date, draft and next step. “Could I collect the keys at 17:00 on 18 December? Please let me know if that slot is still available.” Tap **Save private draft**. Reopen it from Today after restarting the app. Show “Saved here · Nothing sent” and the next step **Ask the desk**. The meeting, route and reason stay out of the message.
- **Why it matters:** A resident leaves with a usable request. The judge sees an approved, persistent result while the real-world question stays open.
- **Builds on:** Register a private save backed by `CreateTask` in `apps/api/app/tasks.py` with draft text in details, a stable creation key and a read-back by task ID. Preserve `WAITING_USER`. Use the review pattern in `apps/api/app/actions.py` without invoking its provider dispatch. Add verified-owner save and read paths using the same principal as Today. Add the mobile review sheet in `apps/mobile/src/components/TodayView.tsx`. Keep source references and dates separate from editable copy.
- **Effort:** M. **When:** before 4 Jan.
- **Rules:** 1, 2, 3. Bind review to the owner, exact fields and input versions. A change forces review again. A double tap returns the same task. On timeout check the original key before retrying. Only a successful read-back earns “Saved”. Sending, scheduling and marking collected are separate actions.

### 4. Can you cover pickup?

- **Who and what:** A resident who has explicitly named a helper sees a clash and taps **Ask someone**. The agent proposes the minimum handoff. After previewing the recipient, task, time, meeting point and expiry, the resident approves one invitation. The signed-in helper sees only that request and taps **I can cover**, **I can't** or later **Picked up**. A decline brings back the next feasible option for review.
- **Why it matters:** The other adult gets a useful screen of their own. Both people can see who agreed to go and whether anyone actually went. A judge can watch a decline change the plan across two phones.
- **Builds on:** Reuse task events and revision checks in `apps/api/app/tasks.py` and the outbox in `apps/api/app/proactive.py`. Add a recipient-bound, expiring invitation with its own permission checks. Keep the owner's task private. Start with an ordinary parcel the resident says can be collected by someone else.
- **Effort:** L. **When:** May.
- **Rules:** 1, 3, 4, 5. Each tap reports only its actor's action. “Helper reported pickup” needs that tap. Silence proves nothing. Revocation ends access. No inferred relationships, location trail, entry codes, child details or implied authority to release an item.

### 5. My first month, one instruction at a time

- **Who and what:** A newcomer skips connectors and pastes a move-in note. Tap **What can I do today?** The agent underlines “send the vehicle details before requesting the service lift”, asks which step is already done and proposes the first missing prerequisite. Save that one task. On return, an explicit completion unlocks a lift request preview. A missing date produces a question for the desk.
- **Why it matters:** A first-time user gets a useful next step before building a profile. A judge sees the agent distinguish this building's instructions from a general rule about Dubai.
- **Builds on:** Extend the skip path in `docs/plan/personal/plan.md` §5 and the dated evidence view in `apps/memory/src/temporal_memory/api/vault.py`. Add a predecessor reference and cycle check to #3. Keep pasted text temporary unless the resident approves saving it.
- **Effort:** M. **When:** March.
- **Rules:** 1, 2, 3, 5, 6. Treat the note as untrusted evidence. Show the exact line and user-supplied date. Never infer residency status, invent requirements, submit documents or represent official services.

### 6. Did the rent date change?

- **Who and what:** A tenant opens **This week in AED**. The agent groups a rent instalment and its reminder by the resident-confirmed agreement and instalment reference. It shows one expected amount, both sources and any conflicting dates. Tap **Different instalments** to split, or **Use this date** to preview a correction. Keep unresolved items outside the single total and show why.
- **Why it matters:** The resident can see whether a second message changed the week or repeated an obligation. A judge can add a duplicate and watch the total stay steady, then change a reference and see the uncertainty return.
- **Builds on:** Reuse amount and identifier parsing helpers from `apps/memory/src/temporal_memory/ingest/receipts.py`. Add explicit agreement and instalment matching, decimal AED arithmetic and evidence links. Receipt parsing alone cannot establish a rent schedule.
- **Effort:** M. **When:** March.
- **Rules:** 1, 2, 3, 5. Show “Expected from selected documents”, coverage date and excluded rows. Same amount alone never merges items. No payment status, balance prediction, bank connection or transfer.

### 7. Can I leave the car overnight?

- **Who and what:** A driver selects a workshop's proposed return window and taps **Check tomorrow**. The agent compares the latest estimated return plus the resident's pickup allowance with the first trip the resident marked **Car needed**. If they overlap, preview a request for an earlier handback. If the workshop only said “tomorrow”, ask for a time first.
- **Why it matters:** A resident sees the consequence for tomorrow's plans before agreeing today. A judge sees the answer change when the return window narrows.
- **Builds on:** Extend #1 across midnight with a range instead of a single time. Use the calendar start in `apps/api/app/connectors/e3_google.py`, the #3 draft and the task check-back in `apps/api/app/tasks.py`.
- **Effort:** S. **When:** March.
- **Rules:** 1, 2, 3, 4. Estimated handback stays an estimate. Only a separate approved check-back can prompt the resident. No inferred driving habits, vehicle tracking, automatic booking or claim the car is ready.

### 8. One stop before heading home

- **Who and what:** Leaving work, the resident taps **I'm starting from Business Bay** and selects a fixed arrival deadline. The agent tries each saved errand individually using dated pickup windows, time at the counter and the user's travel estimates for both legs. It recommends the fitting errand whose collection window closes first. **Why skip the other?** shows the limiting time. With no fit, keep the direct trip.
- **Why it matters:** The resident can use a small gap without committing to an impossible detour. A judge sees one rejected stop and exactly which assumption would make it possible.
- **Builds on:** Reuse #1 and the task list in `apps/api/app/tasks.py`. Add a one-off start selector to `apps/mobile/src/components/TodayView.tsx`. Ask for a missing leg rather than guessing from neighbourhood names.
- **Effort:** M. **When:** March.
- **Rules:** 2, 3, 4, 5. Show dated estimates and unknown hours. No GPS, public query with a private itinerary, automatic task reordering or background tracking.

### 9. Work changed my evening

- **Who and what:** A worker opts into a discreet desktop line, “A plan needs another look.” A changed calendar start invalidates a previously feasible errand. Click to open the authenticated app, see the previous and revised times, and review a replacement draft. If an earlier request already went out, offer a separate correction.
- **Why it matters:** The resident discovers the consequence of a moved meeting while still at work. A judge sees one change invalidate an old proposal without exposing private information on a shared screen.
- **Builds on:** Add a stable event identity alongside the versioned record in `apps/api/app/connectors/e3_google.py`. Compare on successful consented refresh, deduplicate with `apps/api/app/proactive.py`. Extend `apps/desktop/electron/main/window.ts` and `apps/desktop/electron/main/ipcAllowlist.ts` with a local status view. Keep the remote main window bridge-free.
- **Effort:** M. **When:** March for Windows, May for a separately verified second platform.
- **Rules:** 1, 2, 3, 4. Only a verified revision triggers a notice. A missing event in a partial sync proves no cancellation. Respect quiet hours, hide details until opened and expire the previous approval. No automatic edit or send.

### 10. What is still missing from my move-out?

- **Who and what:** A departing tenant opens a private checklist built from the handover email. The agent pairs resident-selected evidence with each requested item and flags gaps. A photo of returned keys can support “I returned them” while “Desk acknowledged receipt” remains open. Tap a gap to draft a request for the missing acknowledgement.
- **Why it matters:** The resident can find a specific piece of evidence weeks later. A judge sees the agent refuse to treat the resident's own record as another person's answer.
- **Builds on:** Reuse the evidence spans in `apps/memory/src/temporal_memory/api/vault.py` and #3. If the optional personal tool works, fill a private checklist using the typed preview and save flow in `docs/plan/personal/architecture.md` §15.2. Otherwise keep it inside task detail.
- **Effort:** M. **When:** May.
- **Rules:** 1, 2, 3, 5. Distinguish user report, source document and verified response. Save references only on approval. Recheck access on every open. Attach nothing by default and make no claim about refunds or legal entitlement.

### 11. Start a government errand here

- **Who and what:** A resident taps **Government errands** in chat or asks “Can I fit the appointment from this notice around key pickup?” Choose **Use this notice**. The agent extracts the dated appointment, highlights preparation instructions verbatim and runs #1 against the resident's day. Show **Prepare my visit** even without a connector. The resident can approve a private checklist or save a question about a missing detail. If they prefer an official assistant, offer **Continue on official service** only for a verified destination.
- **Why it matters:** A resident can stay in the app they find convenient for the parts that require their personal context. A judge can disable the handoff and still see a useful plan. Treat convenience as a hypothesis to test with residents who already use official channels.
- **Builds on:** Reuse #1, #3 and #5. Add a small reviewed directory keyed by service, destination, verification date and availability. Use the navigation guards in `apps/desktop/electron/main/window.ts` as a pattern for validating outbound links. The existing lost-item capability in `apps/api/app/actions.py` illustrates a saved draft when no provider is connected. Keep its branded fields out of the UI.
- **Effort:** S for notice preparation after #1 and #3, M for verified handoff. **When:** March for preparation, May for handoff if verified.
- **Rules:** 1, 2, 3, 5, 6. MIRA portal, deep links, supported services and third-party API access are each **UNVERIFIED**. A public video is insufficient evidence of access. Without a verified route show “Online handoff unavailable” and keep the checklist. With one, show the destination and ask before opening externally. Pass no private fields, use no model-generated links, collect no login details and embed no official branding. Opening a page leaves the task open. On return, offer **Add my result** or **Still waiting**. A resident may record their own result. Only verified service evidence earns a provider status.

## 4. Top 3 to add before 4 Jan

Build **#1 Which slot fits, #2 Try a correction and #3 Save the request** as one small journey. The agent compares the offered options, the resident changes its mind with better information, and the resulting work survives a restart. A resident can also select a government appointment already on their calendar as the fixed commitment from day one. No access agreement is on the January critical path.

**Proposed recording case, entirely synthetic.** Label every frame `Demo data`. A building email dated 17 Dec 2026 offers key collection in JLT on 18 Dec at 17:00 or 17:30 GST. A calendar entry checked 17 Dec shows a Media City meeting starting 18 Dec at 18:00 GST. The resident's 17 Dec note asks for the latest feasible option and estimates 10 minutes at the desk and 15 minutes to reach the meeting. In the demo the resident revises the latter estimate to 40 minutes to include parking and the walk. These are personal planning inputs, never published travel times.

| Proposed demo time | What happens on screen |
|---|---|
| 0:00–0:15 | “Can I pick up my keys and still make my meeting?” Show the offered slots and the meeting start with their dated sources. |
| 0:15–0:35 | Open the Vault evidence behind the travel allowance. Lower an unrelated old suggestion, show it under Lowered and return to Today. |
| 0:35–0:55 | The private card picks 17:30. Ask “Why that one?” Chat cites the note and meeting. Estimated arrival is 17:55. Tap the allowance. |
| 0:55–1:20 | Choose 40 minutes and **Use once**. The later slot now gives 18:20. The earlier slot gives 17:50. Both calculations appear beside the dated inputs. The proposed time switches to 17:00. |
| 1:20–1:45 | Inspect the exact private request and next step. Tap **Save private draft**. Show the saved time and “Nothing sent”. |
| 1:45–2:00 | Reopen the same task, with no meeting details in the request. End on the measured comparison from §5 if available. Otherwise end on the reopened draft. |

**What moves out.** Drop the people-map tour, extra imports, news, the general tool build and the separate architecture close from the recording. Keep D25's desktop status bar on the roadmap. Only substitute a working Windows view for the final reopen if verified by 20 Dec. Defer durable route editing, helper invitations, external sending and portal work. Keep January to one dated offer format, one selected start, one local calculator and one task type.

**Recording gate.** By the 18 Dec fallback take in `docs/plan/personal/plan.md` §9, try both the normal path and a changed source just before save. Check duplicate taps, a second owner and deletion. In `apps/mobile/src/components/TodayView.tsx` avoid the static demo branch for this take. Fix label propagation in `apps/mobile/src/lib/api.ts`. If the bridge is unavailable, say so. If retrieval fails, let the user explicitly select or paste the dated details and show that step. If safe persistence fails, stop at an unsaved preview labelled “Save unavailable”. Never stage a successful reload. Label a time jump `Demo trigger`.

Use the current Block A deadline of **4 Jan 2027, 23:59 GST** and its **2-minute demo inside a 6-minute pitch**. Update the older timing in the working script when the founder merges the plan. Keep the prototype, deck and both videos in English.

## 5. Pitch ideas

**Opening hook** — “My building offered two times to collect my keys. My calendar says I have a meeting. Neither knows how long it takes me to park and get upstairs.”

**Wow moment** — The resident corrects one number. The later offer turns into a conflict, the earlier one fits and the agent drafts the request for the earlier time. The building never learns where the resident works.

**One number to earn** — **Median seconds saved per correct, reopened draft.** In the planned 17–18 Dec rehearsal, give each tester matched synthetic cases with different values. Alternate which method goes first. Start at the same instruction with the same sources available. Stop when the tester reopens a saved, unsent request with the right date, latest fitting time and no work details. Compare manual lookup and a notes app against Dubai-io. For each correct pair subtract agent time from manual time, then take the median. Show the dated test log, sample size and failed attempts beside the result. No speed claim without valid pairs or if the agent loses. Never turn estimated arrival into time saved.

**Positioning** — “Start here with the details of your day. Continue with the official service when you need it.” Keep government help accessible from chat. D23 and D25 separate the products' responsibilities. The founder's 14 Dec clarification preserves the resident's choice of where to start. D30 supports independent development in parallel. Claims that other assistants cannot do this are UNVERIFIED. Demonstrate the local decisions, editable evidence and private handoff instead.

**Daily feed names** — **My Next Move** (recommended, UNVERIFIED for trademark) puts the decision first. **Day Ahead** (UNVERIFIED for trademark) suits a morning brief. **Dubai Daybook** (UNVERIFIED for trademark) ties the feed to place. Keep Today as the navigation label.

## 6. Bigger bets for March and May

**March — give the resident a reason to come back.** Pilot a newcomer week with #5 on move-in day, #6 when the rent reminder repeats, #9 when work shifts, and #7 or #8 before heading home. On a quiet day show no new decision. Start with #5 and #11 because both use a notice the resident already has. Ask returning testers to show which card actually changed their plan.

**March — test the government route independently.** Have residents compare starting inside Dubai-io with their usual route using the same synthetic notice. Observe where they switch apps, repeat information or prefer to go directly. Verify any public destination and permitted use before showing the button. A link alone provides no ability to read back a transaction. A future authorized adapter would need separate scope, exact-field approval and a verifiable receipt.

**May — let another person change the outcome.** Prioritize #4 over a second tool build. On stage, a consenting helper declines on their phone. The resident sees the next viable slot and approves a new draft. Repeat with access revoked to show the helper can no longer open the request. Use real consenting participants and a working flow for 6 May. Keep #10 as the follow-through only if it works live.

## 7. Ideas considered and parked, with the reason

- **A universal government transaction button.** Access is UNVERIFIED. Keep #11 available independently. Reopen individual transactions only with a supported route, permission and evidence under rules 1 and 3. No copied screens or marks under rule 6.
- **Automatic “I'm running late” messages.** Sending without reviewing the specific recipient and text would require relaxing rule 3. Prepare a draft instead.
- **Learning parking delays from background journeys.** This would require changing rule 4. A dated, resident-supplied allowance already changes the decision and can be corrected.
- **Guessing who usually collects a child from chat history.** This would require changing rule 5. Let the user choose the helper and the exact information shared.
- **A full personal tool studio or business dashboard in the pitch.** D25 keeps personal tools secondary and D26 leaves room for work skills. Neither needs screen time to prove this resident outcome.

## 8. Questions for the founder

1. Which government errand have you personally wanted to start in Dubai-io? I would use that notice as the first #11 example, with preparation available regardless of portal access.
2. Is a reopened private request the right January finish, or would you prefer a separately approved in-app check-back as the final shot if delivery is verified?
3. Which daily feed name should go through clearance first? My pick is **My Next Move**.
4. For May, can a second consenting adult join the live handoff, or should the solo move-out evidence flow take priority?
