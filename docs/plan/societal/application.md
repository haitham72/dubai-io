# Entry 3 Submission Pack — Best Societal AI Agent: **Majlis**

**Note (9 Dec 2026, D27).** The one-time registration was already submitted with Dubai-io's answers (see `../personal/application.md`). The answers below are for Majlis's own application when submissions open. Plan: [plan.md](plan.md).

**Award Category:** Best Societal AI Agent
**Product Name:** Majlis (مجلس, a gathering place). It replaces the working names "Dubai-io Social" and "/dubai".
**Ecosystem Connection:** Shares one verified `user_id` and `temporal_note` memory with Dubai-io (Entry 1) through opt-in `memory_bridge` controls. It stands on its own for Societal judging.
**Stage:** Prototyping. The community app, chat, agents, identity and memory layer are built; the maker shop flow and the help-request flow are in build for the December demo.

---

## Application answers

| Field | Answer |
|---|---|
| Stage | Prototyping |
| AI Agent / App name | Majlis |
| Industry | Technology & AI |
| Award category | Best Societal AI Agent |
| How will it solve the problem (140 of 150 words) | Majlis is a community agent for people who live in Dubai. A newcomer asks a question and Majlis answers from what residents have already posted, with links to the posts it used. If nobody has answered, it sends the question to the right group. When someone needs help, it finds the right group or volunteers, opens the chat after the user approves, and follows up until the request is resolved. Before a post goes live, it checks for political, religious or hateful content and for scams, and shows the reason when it holds one. It summarises long threads. It also helps families and home businesses launch a campaign and a shop page with fixed prices, using their own photos. Orders arrive as chat requests the maker confirms. Users can find friends and neighbours by interests, area and languages they choose. |
| What makes it different (132 of 150 words) | Most community spaces leave newcomers to scroll and hope. Majlis does the work: it answers with sources, routes the question, opens the chat and follows up until it is resolved. Every answer shows where it came from, and when it has no good answer it says so. Safety is a first step, not an afterthought: posts are checked before they publish and the reason is shown. Makers get a campaign and a shop without payments or negotiation. Orders are requests that the maker confirms, and the agent asks each maker to confirm a valid home-business licence first. Introductions are mutual, opt-in and never inferred. Users choose what to share, see what the agent remembers, and approve every action that sends or shares something. It is built for Dubai residents, by a resident. |
| Who benefits most | Communities. Specify: Dubai residents, newcomers, families and home businesses |
| How will you build it | Coding |
| Future value (123 of 150 words) | People from all over the world move to Dubai. When I moved here, I did not know where to start. Not knowing the rules nearly got me into trouble, and not finding the right information cost me opportunities. Majlis turns residents' own knowledge into answers for the next newcomer. Value grows with each group: more answers, faster help, safer spaces. Local makers are a second path. Families and home businesses get a simple way to launch and take order requests, and a small subscription for maker tools can follow. Later, payments through a verified provider and AI-made campaign images can be added, with clear evidence and consent. Neighbourhood groups and organisers can run their own Majlis with the same safety and approval rules. |
| Why join (68 of 75 words) | I moved to Dubai not knowing where to start, and I learned the rules the hard way. Majlis is the agent I wished I had: it answers newcomers, connects neighbours and helps local families sell what they make. I have a working community and messaging prototype and want the mentors, accelerator and stage to test it with real Dubai communities and make it safe and useful for everyone. |
| Consent | Tick the T&C (this declares sole ownership, T&C 10.4) and the privacy policy |
| Prototype link | Leave blank (private repo); add an unlisted demo-video link when submissions open |

---

## Part 1: Ready-to-Paste Portal Copy

### One-Line Tagline (116 of 120 characters)
> Majlis: a community agent that answers newcomers, connects neighbours, keeps Dubai safe and helps local makers sell.

### Short Summary (145 of 150 words)
> Majlis is a community agent for people who live in Dubai. It answers newcomers from residents' own posts, with links to the sources, and routes unanswered questions to the right group. It routes help requests to groups or volunteers, opens the chat after the user approves, and follows up until the request is resolved. It holds political, religious and hateful posts and scams before they publish, and shows the reason. It summarises long threads. It helps families and home businesses launch a campaign from their own photos and a shop page with fixed prices, where orders arrive as chat requests the maker confirms. There are no payments. It suggests friends and neighbours by interests, area, life stage and languages the user lists, and by a community they'd like to connect with, if both opt in. Users approve every action and can see what Majlis remembers.

### Problem Statement
People who move to Dubai arrive from many places and start with no local network. Three gaps follow.
1. **Information is scattered.** The answer to "where do I start?" sits in old posts and private chats, so newcomers ask the same questions again and miss opportunities.
2. **Help gets lost.** A request for a plumber, a lift or a babysitter-swap is posted once, then buried. Nobody follows up.
3. **Local makers have no easy way to be found.** Families and home businesses that make food, crafts and gifts need a simple way to launch and take orders, and newcomers need to know the rules before they sell.

Open groups also carry scams and heated posts. Moderators cannot read everything.

### Proposed Solution
**Majlis** is a community agent with six jobs:
- **Answer newcomers** from residents' posts, with citations, or route the question to the right group.
- **Route help requests** to the right group or volunteers, open the chat after approval, and follow up until resolved.
- **Keep it safe.** Political, religious and hateful posts, and scams, are held before publishing, with the reason shown.
- **Summarise long threads** with links to the exact messages.
- **Help local makers** launch a campaign from their own photos and a shop page with fixed prices. Orders arrive as chat requests the maker confirms. No payments. The agent asks each maker to confirm a valid home-business licence before the shop goes live.
- **Introduce friends and families** by interests, neighbourhood, life stage and languages the user lists, and by a community they'd like to connect with. Only when both sides opt in, with coarse area only, and never inferred from names, photos, language or messages.

Every send, share and order request waits for the user's approval. Every number shows its source and date.

### Target Users and Societal Impact
- **Users:** Dubai residents (18+), newcomers, neighbourhood groups and organisers, families and home businesses.
- **Impact we will measure:** questions answered with sources, help requests resolved, time to first answer, harmful posts and scams held, makers launched, order requests confirmed by makers, newcomers connected to a group, newcomer families introduced to a community they chose. Demo numbers are labelled `Demo data` until real testers use it.

---

## Part 2: Summary Report

### 1. Concept
Majlis is a community agent for people who live in Dubai. The founder moved here and did not know where to start. Not knowing the rules nearly got him into trouble, and not finding information cost him opportunities. Majlis does the work he needed done: it answers, routes, follows up, protects and helps people who make things reach their neighbours. It is built by a resident for residents and never presents itself as an official service.

### 2. How it works

| Job | Behaviour | Safeguard |
|---|---|---|
| Answer newcomers | Retrieves from residents' posts, drafts a cited reply, says "not enough evidence" when sources are thin, then routes the question. | The user approves the exact text and destination. |
| Route help requests | Picks a group or opt-in volunteers, opens a chat after approval, follows up through the scheduler. | Follow-ups are deduplicated, consented and respect quiet hours. A request closes only on a human reply and the requester's "resolved". |
| Keep it safe | Checks each post before it publishes for political, religious and hateful content and for scams. | The reason is shown. A human moderator decides. Nothing is silently banned. |
| Summarise threads | Short summary with links to the exact messages. | Every line cites a message. |
| Local makers | Agent-written campaign posts laid out with the maker's own photos and templates. Shop page with fixed prices. Orders arrive as chat requests. | No payments, no bidding, no quotes. The status stays "requested" until the maker confirms. Licence confirmation comes first and the agent never invents licence names or requirements. No AI-generated images. |
| Friends and families | Suggests people and groups by interests, neighbourhood, life stage, languages and a "community you'd like to connect with", all stated by the user. | Mutual opt-in only. Coarse area only (a district, never an address). Never inferred from names, photos, language or messages. Used only for the introduction, never for ranking or ads. Family details only when the user states them. Nobody is excluded from any group. |

### 3. Trust and safety
- **Approval before side effects.** Sharing data and sending a request each need an explicit tap on a card that lists exactly what is shared.
- **Only registered actions run.** The agent fills in data. It never writes code, links or payloads to call.
- **Truth in status.** Nothing shows "Confirmed", "Paid" or "Delivered" without a real event. Unknown stays unknown.
- **Provenance.** Counts and dates carry their source. Seeded content shows a `Demo data` pill.
- **Memory the user can see.** Facts the user states are shown as "You told me". Guesses are labelled and need confirmation. Family, faith and health are never inferred. Users can lower, export or delete their data.
- **Adults only (18+)** for the demo and launch.
- **Independent identity.** No government marks and no claim of an official integration.

### 4. Prototype readiness
Built (from the repository logs of 24 Nov; a founder visual check is still open):
- Community web app and API: feed, groups, profiles, notifications, media, reports and moderation.
- Approval-gated agents for cited answers, discovery with a "Why this?" chip, group organising and moderation support.
- Real-time two-user chat with decision and action-tracking agents.
- Shared verified identity and a consented, auditable memory bridge.
- A seeded demo with 10 synthetic users and 7 groups, labelled `Demo data`.

In build for the December demo: retrieval over residents' posts, the help-request flow, the safety hold with a shown reason, thread summaries with citations, the maker campaign and shop flow, interest-based matching, and a metrics panel.

### 4a. Order states a maker sees

| State | Set by | Meaning |
|---|---|---|
| Draft shop | The maker editing | Not visible to others |
| Licence pending | Shop ready, licence not confirmed | The shop cannot go live yet |
| Live | The maker's own licence confirmation | Shop page with fixed prices |
| Order requested | A buyer's approved order card | A chat request waits for the maker |
| Confirmed by maker | The maker's tap in the chat | The maker accepted. This is not a payment status |
| Not accepted | The maker or a timeout | The reason is shown |

There is no "Paid" or "Delivered" state in this version. Majlis does not handle money.

### 4b. How the safety check works
A fixed rule layer checks each post first and fails closed. A language model only writes the reason shown to the author. It cannot release a held post. A moderator reviews every hold, the author can appeal, and every decision is logged and counted.

### 5. Measurable impact
Questions answered with sources. Help requests resolved. Time to first answer. Harmful posts and scams held, and how many a moderator upheld. Makers launched. Order requests confirmed by makers. Newcomers connected to a group. Newcomer families introduced to a community they chose. Also "no answer" cases and released false positives, so the numbers stay honest.

### 6a. What this pack does not claim
- No statistics about Dubai's population or the market. None are used until a source is cited.
- No live integration with any government service.
- No payments, and no status that Majlis cannot prove with an event.
- No real people's data. The demo uses synthetic users, labelled `Demo data`.

### 6. Roadmap to the May 2027 Grand Final
- January: submission, then a closed pilot with consenting adult residents.
- February to March: real answers from real posts, a shared navigation between community and chat, polish.
- April: pilot with makers and groups; measure the impact numbers.
- May: a fully working agent live on stage. AI campaign images and real payments are added only with a new founder decision, and payments only through a verified provider with evidence.

---

## Part 3: Pitch Deck Outline (12 Slides)

| Slide | Title | Key points and visuals |
|---|---|---|
| 1 | **Majlis: a gathering place for Dubai** | Name, tagline, the Arabic word مجلس. |
| 2 | **The newcomer story** | "I didn't know where to start." Not knowing the rules nearly caused trouble. Missing information cost opportunities. |
| 3 | **Where is the agent?** | Six jobs on one slide: answer, route, protect, summarise, makers, matching. |
| 4 | **Answer with sources** | A question, a cited answer, a "no good answer yet" routed to a group. |
| 5 | **Help that follows up** | A help request, the approval card, the chat, the next-day follow-up, "resolved". |
| 6 | **Safe before it publishes** | A held scam and a held political post, each with its reason. A moderator releases one false positive. |
| 7 | **Local makers** | Own photos, agent-written campaign, shop page with fixed prices, licence confirmation step. |
| 8 | **Orders as chat requests** | An order arrives as a chat; the status reads "requested" until the maker confirms. No payments. |
| 9 | **Friends and families, fairly** | Mutual opt-in introductions by interests, area, life stage, languages and a community you'd like to connect with. Never inferred. Join any group. |
| 10 | **Trust and memory** | Approval cards, provenance, "You told me" and "I noticed", 18+, shared memory with Dubai-io. |
| 11 | **Prototype status** | What is built and what is in build; `Demo data` labels; synthetic users only. |
| 12 | **Impact and roadmap** | The impact numbers; pilot in spring; live final in May. |

---

## Part 4: Launch Feature Video Script (2:45)

> **14 Dec:** the contest now requires two videos per entry (2:00 demo + 6:00 pitch that includes the demo). See the video guide in `docs/plan/README.md` §3; adapt this script to the 2:00 demo.
>
> 14 Dec: the 2:00 demo closes on the impact strip and a live release of a held post; see plan.md Round 3.

Style: a calm product-launch film. Real screens, zoomed in on the one thing that matters. Synthetic users only. Every seeded number shows `Demo data`. No stock footage.

- **0:00 – 0:20 | Hook.**
  - *Visual:* A phone. A new resident types: "I just moved to Dubai. Where do I start?"
  - *Voiceover:* "When I moved to Dubai, I didn't know where to start. Not knowing the rules nearly got me into trouble. Not finding the right information cost me opportunities. This is Majlis."
- **0:20 – 0:55 | Job 1: answer and route.**
  - *Visual:* Zoom on the answer card. Source chips open the residents' posts. A second question shows "No good answer yet", then moves to the right group.
  - *Voiceover:* "Majlis answers from what residents have already said, and shows where each answer came from. When there is no good answer, it says so and asks the right group."
- **0:55 – 1:20 | Job 2: help that follows up.**
  - *Visual:* "I need help moving this weekend." The approval card lists exactly what is shared. The chat opens. The next day a reminder lands. The requester taps "Resolved".
  - *Voiceover:* "It asks before it shares anything, opens the chat, and follows up until the problem is solved."
- **1:20 – 2:00 | Job 5: a local maker.**
  - *Visual:* A home baker adds her own photos. Three campaign posts appear. The agent asks her to confirm a valid home-business licence. The shop page goes live with fixed prices. A neighbour's order arrives in chat as "Order requested". The baker confirms.
  - *Voiceover:* "Families and home businesses can launch in minutes, with their own photos and fixed prices. Majlis asks each maker to confirm their licence first. Orders arrive as chat requests, and the maker decides. No payments, no negotiation."
- **2:00 – 2:25 | Job 3: safe before it publishes.**
  - *Visual:* A scam post and a political post are held. Each shows its reason. A moderator releases one.
  - *Voiceover:* "Before anything is published, Majlis checks for scams and for political, religious and hateful content, and shows why. People stay in charge."
- **2:25 – 2:45 | Close.**
  - *Visual:* Architecture card: Answer, Route, Protect, Makers. Under it: Approval before action. Sources on every answer. Memory you can see. Adults only.
  - *Voiceover:* "Majlis. A gathering place for Dubai, built by a resident, for residents. Built in Dubai for the Create AI Agents Championship."
