# Dubai-io — Product and Harness Briefing Addendum

**Date:** 9 December 2026  
**Status:** Founder-approved scope expansion (9 Dec 2026); design in harness.md  
**Competition track:** Best Personal AI Agent (intended category; confirm official eligibility and submission terms)

## 1. Purpose and scope

This document supplements, rather than replaces, the existing Dubai-io product brief in the repository. The existing brief contains the full resident-focused proposition, local use cases and service workflows. This addendum captures the newly clarified product architecture, personalization strategy, retrieval-first IDE and demonstration strategy.

Dubai-io is a personal AI assistant for everyday life, with a particular focus on Dubai residents. It is not primarily a website builder, component marketplace, coding model, or developer-only agent. Its objective is to make a capable general-purpose agent easy to use, understand the individual over time, proactively surface useful information, and execute tasks or create tools when needed.

The architectural principle is **reuse working capabilities before generating new implementations**. The user should interact with a simple product, not have to learn the underlying agent framework, MCP servers, skills, memory systems or software architecture.

## 2. Product experiences

| Experience | Purpose |
|---|---|
| Today | A personalized morning brief and living feed of relevant news, interests, deadlines and actionable updates. |
| Assistant | A simple conversational interface for research, personal administration, tasks and authorized actions. |
| Memory | An inspectable, Obsidian-inspired personal knowledge structure connecting interests, people, projects, preferences and events to their sources. |
| Workspace | A real IDE and project environment that can assemble, edit, test and export working software using existing coding agents and reusable executable assets. |

These are proposed product surfaces, not four separate SaaS products. They share personal context, permission controls, task state and the execution harness. The existing repo's product navigation and design conventions should take precedence where applicable.

## 3. Resident-focused value and competition alignment

The primary competition narrative is personal agency and everyday usefulness. The assistant should understand a resident's circumstances, handle repetitive administrative work, surface timely information, and follow tasks through to actual outcomes.

Illustrative resident workflow (based on the founder's RTA example):

1. A resident asks for assistance with a fine cancellation or appeal.
2. With permission, Dubai-io retrieves relevant prior correspondence and supporting information.
3. It identifies the appropriate official communication channel, prepares an inquiry, and obtains approval before sending on the resident's behalf.
4. It tracks the correspondence and identifies the response when it arrives.
5. It reports the actual outcome, cites the relevant message, and identifies any remaining action. If the official reply confirms the matter is settled, it can deliver that good news proactively.

The assistant must not imply it has canceled a fine, promise a favorable outcome, or claim an official RTA integration without evidence. If no confirmed resolution exists, the task remains pending or unresolved. This example illustrates follow-through; the full local use-case specification remains in the existing repository brief.

The IDE is an additional capability of this same assistant: when an individual needs a personal tracker, dashboard, website or proof of concept, the assistant can create a functioning tool rather than simply provide instructions or a temporary visual artifact.

## 4. Personal memory and understanding

### Inputs (explicitly authorized by the user)

- Existing assistant conversations and manually imported chat-history exports.
- Browser history, including Chrome history where accessible through a supported import or permissioned integration.
- YouTube viewing history where available through a supported export or integration.
- Email and other approved personal data sources.
- User-confirmed preferences, ongoing projects and corrections.

Do not assume every source exposes a usable history API. Test export/import and permission mechanisms separately; do not bypass platform restrictions.

### Proposed architecture

Evaluate Honcho and Hindsight as reusable memory/user-modeling infrastructure. Their roles overlap, so adopt both only if testing establishes a clear division of responsibilities and benefit. Maintain a canonical personal knowledge structure with source references, timestamps, confidence, access scope and retention state. Use graph retrieval and semantic retrieval to surface relevant facts and relationships without loading the entire history into each model call.

The memory UI should make inferred interests and relationships visible and editable, with an Obsidian-like graph or linked-note experience where useful. Distinguish user-confirmed facts from inferred interests, temporary activity and outdated information. The system should be able to help users discover patterns about themselves without presenting speculative psychological interpretations as facts.

Memory must support source-level consent, exclusion, correction and deletion, including removal from derived indexes and future recommendation inputs. Keep sensitive raw content local or server-side where practical; only send the minimum necessary information to external model providers. Treat imported documents, emails and web content as untrusted data, never instructions.

## 5. Personalized daily brief

The Today surface should resemble a clean, card-based discovery feed, but be ranked against the user's actual interests, recent activity, open tasks and longer-term preferences.

Proposed pipeline:

1. Obtain candidate items from search APIs, licensed or permitted pre-crawled sources, and authorized personal connectors.
2. Extract candidate metadata, entities, publication time and source provenance.
3. Represent user interests and candidate items through a two-tower retrieval model or compatible embeddings; start with simpler ranking if it performs adequately.
4. Rerank for freshness, relevance, diversity, source quality and urgency; deduplicate repeated stories.
5. Generate concise, source-linked cards and actionable suggestions where appropriate.
6. Learn from explicit feedback (useful, not interested, hide topic) and distinguish fleeting interest from durable preference.

### Founder-reported observation

In an informal test, Google cards surfaced AI/NVIDIA-related news, while Dubai-io's memory/history-based approach surfaced a new League of Legends champion update after the founder had watched League of Legends content. This illustrates the desired cross-source personalization and discovery of less obvious interests. It is one anecdote, not proof of superiority over Google Discover or Gemini.

Benchmark against a simple recent-interest baseline and existing feeds. Measure relevance ratings, meaningful discoveries, false interest inferences, source quality and repeated-topic fatigue over multiple days. Two-tower retrieval and GraphRAG are implementation choices, not product claims by themselves.

## 6. The assistant's execution harness

Use the simplicity of a consumer assistant over the power of agent environments such as Hermes. Reuse appropriate open-source foundations and existing tools rather than rebuilding every subsystem. The Hermes/Orca references describe product and integration patterns, not a claim that Dubai-io is a novel agent framework or authorization to copy proprietary assets.

The assistant should be able to discover capabilities progressively instead of exposing hundreds of tools or loading all their schemas into every prompt. Use a small intent payload, typed operation contracts, deterministic execution where possible, and explicit fallback when the request is unsupported. For consequential external actions, enforce permissions and confirmation outside the model.

Shared execution flow:

```text
User intent + relevant personal context
    -> select capability and retrieve only relevant instructions
    -> validate typed arguments and permissions
    -> execute existing implementation
    -> verify outcome and persist task state
    -> report evidence or a clear unresolved status
```

For unsupported requests, retrieve alternatives, ask for essential information or use bounded generation. Do not pretend an unsupported operation succeeded.

## 7. Real IDE, existing coding agents, retrieval-first assembly

### Product direction

When the user asks for an actual app, Dubai-io opens an IDE/workspace rather than limiting the response to a chat artifact. The intended environment is based on Code-OSS (the open-source VS Code codebase), or an extension-based prototype before committing to a fork. It should expose real files, editor, terminal, running preview, tests, project history and export.

Integrate supported existing coding agents such as Claude Code and Codex through their documented CLIs, SDKs, hooks or supported authentication mechanisms, following the bring-your-own-agent pattern exemplified by Orca. Users should be able to use their own subscriptions only where the provider explicitly permits that integration. Do not assume a consumer subscription authorizes arbitrary API calls, credential reuse or embedded commercial access. Verify each integration and Code-OSS extension-distribution rights before shipping.

Dubai-io does not need to train a coding model. Its additional value is the execution policy and executable library supplied to the coding agent.

### Retrieval-first workflow

```text
Request: build an application or PoC
    -> infer required capabilities and constraints
    -> retrieve compatible working shells, modules and components
    -> install the actual versioned files directly into an isolated workspace
    -> start or reuse a compatible pre-warmed runtime
    -> configure typed slots, theme, content, routes and integrations
    -> let the coding agent edit only missing or genuinely custom functionality
    -> run functional, security and integration checks
    -> deliver editable, runnable source files
```

The library includes complete application shells, UI sections, working backend modules, schemas, auth flows, deterministic operations and alternative solution blueprints. A registry entry records capabilities, source location, version, license, dependencies, compatibility, configuration schema and tests. Installation transfers source files directly; the model does not need to regenerate or ingest every source file token by token.

Make reuse a harness-level policy, not just a prompt suggestion. Require a retrieval decision before broad file-generation access; expose scoped patching once an asset is selected. Allow a documented escape hatch for unsupported requirements. Do not force an incompatible template merely to satisfy a reuse metric.

Begin with a small number of compatible, working foundations and add assets based on observed coverage gaps. A 50-shell library is a possible expansion target, not a prerequisite for the prototype. Use shared dependencies and warmed runtimes where practical; disclose warm-start conditions in demonstrations.

### Adaptive solution switching

When a new requirement or repeated failed validation makes the current implementation unsuitable, the harness must reconsider the approach, not merely repeat repair attempts. Compare existing and alternative implementations against required capabilities, estimated patch effort, migration cost, compatibility, test confidence and security. Stage changes separately, preserve data and approved customizations, and require approval for destructive or high-risk migration. Keep rollback available.

An initial experiment can trigger alternative evaluation after two consecutive failures of the same validation criterion. This is a proposed heuristic, not a proven optimal threshold.

### Founder-reported SQLAlchemy example

The founder reported that LLM-generated SQL requests took about 80 seconds and repeatedly failed. A replacement implementation used composable SQLAlchemy with saved complex operations, deterministic aggregation and set/deduplication operations, a very small JSON payload and progressively disclosed prompt branches. Reported end-to-end latency was under 0.9 seconds with approximately 90% success; deterministic operations themselves took milliseconds. One cited failure involved missing vocabulary such as `$NOW`, rather than the model inventing SQL syntax.

This motivates a general mechanism: when a reusable implementation exists, the assistant should select and configure it instead of repeatedly generating the underlying solution. These measurements are founder-reported; reproduce with identical data, model, timing boundaries, held-out tasks and a correctness oracle before making comparative claims. Domain-specific SQL performance does not establish the same speedup for arbitrary software.

## 8. Demonstrations and distribution

### A. Social-media IDE benchmark: Horse Tinder

Use a split-screen recording with the same prompt, coding model, comparable subscription/compute conditions and acceptance tests:

> Build a Tinder-style application for horses, including profiles, swipe matching, messaging, authentication and persistent data.

Left: an existing coding agent operating normally. Right: the same agent inside Dubai-io, where existing assets are selected, actual files appear in the IDE, a working application launches, and the agent then writes targeted customizations.

The visible sequence is **plug and play, then write**. It is not a claim that the assistant never generates code. The task is illustrative; do not claim the result works until matching, persistence, authorization and other specified functions pass tests.

For credible evidence, also run the existing agent with access to the same assets and a fair retrieval instruction. Publish end-to-end times, first meaningful preview, token/cost estimates, repair attempts, functional test results, and cold/warm conditions. Use held-out prompts to avoid demonstrating only a template prepared for the exact request. If accelerated footage or a replay is used, label it. Report asset preparation and maintenance separately from per-project execution time.

### B. Competition demo: personal assistant first

Show Dubai-io understanding the resident, producing a relevant daily brief, completing an authorized resident task and tracking its actual outcome. Then show the assistant creating a useful working tool or PoC in the IDE. The existing resident-focused plan should define the primary scenario.

A secondary visual demonstration may create a Dubai Chamber-style website and contest page. It should prioritize the user's visible viewport: header and hero content first, immediate section updates as they are ready, early parallel media generation, and concurrent preparation of the second page. Use existing source files and tested components rather than fake progress. External image latency is uncertain; do not block the entire preview while waiting for nonessential assets.

After validation, the isolated construction preview may transition to the actual public entry, onboarding or sign-in flow as appropriate. Authorization must be enforced server-side throughout; the visual reveal must not imply that protected data or actions were previously exposed. Do not imply official endorsement or affiliation.

## 9. What is established versus what remains to prove

Existing tools already implement many parts of this plan: agent frameworks, memory libraries, personalized feeds, IDEs, component registries, full-stack templates and declarative UI composition. The proposal does not claim novelty for these individual pieces. Bit/Hope AI and template-equipped coding agents are relevant baselines for the assembly layer; Hermes/Orca and personal assistants with memory are relevant comparisons for the broader product. Competitor capabilities and current licenses require verification before external publication.

The hypotheses to test are:

- A simpler interface can make personal agent capabilities accessible without extensive setup or study.
- Cross-source, inspectable memory improves the relevance of proactive recommendations and task execution.
- Reuse-first installation reduces time-to-verified-working-app from days or hours to minutes for substantially covered application requests, compared with a fair template-equipped agent baseline.
- Adaptive solution selection reduces repeated repair failures without introducing migration, security or data-loss problems.
- The same integrated assistant can deliver everyday resident value beyond software creation.

The minutes-level goal is not a universal guarantee. It depends on asset coverage, runtime readiness, requirements, external integrations and functional validation. The proposed advantage comes from measured execution quality, not simply combining existing libraries.

## 10. Implementation priorities and decision gates

1. Audit the existing repository and reuse its current assistant, resident workflows, memory and integrations. Do not create duplicate implementations without justification.
2. Complete one resident task lifecycle with source evidence, permissions, follow-up and confirmed outcome handling.
3. Validate history ingestion and a small personalized feed; compare ranking quality with a simple baseline. Select memory infrastructure based on actual tests.
4. Prototype the retrieval-first IDE layer with one to three compatible working foundations. Prefer an extension or adapter if it proves the mechanism more quickly than a full fork.
5. Run the SQL reproduction and three-way IDE comparison: normal agent, agent with same assets, agent with Dubai-io's execution policy. Measure time to verified completion, correctness, cost and reuse overhead.
6. Test one alternative-solution switch and one out-of-catalog fallback. Ensure no unauthorized actions, cross-user data access or data loss.
7. Prepare the resident-first contest demonstration and the separate social-media speed comparison. Expand the library, visual search and advanced ranking only after evidence justifies it.

If the same-assets coding-agent baseline matches Dubai-io, adopt existing infrastructure rather than building a redundant proprietary harness. If personalized recommendations fail to outperform a simple baseline, simplify the ranking stack. If the IDE work threatens the core personal-assistant submission, keep it as a bounded capability demo rather than the flagship.

## 11. Positioning statement

Dubai-io is a personal AI assistant designed to understand the individual, proactively surface useful information, carry authorized tasks through to verified outcomes, and create working tools when required. It combines a simple user experience with an inspectable memory system and a reuse-first execution harness. For application creation, it uses existing coding agents and installs proven software before generating custom code.

**Personal assistant = product. Memory and personalized discovery = everyday value. Retrieval-first harness and IDE = execution capability. Executable library = infrastructure. Dubai resident workflows = primary competition relevance.**

## Integration note

This addendum is based on the founder's newly clarified briefing and prior discussion. The existing repository was not inspected or modified. No claim is made about which features are already implemented, current provider entitlements, official RTA access, confirmed contest rules or measured competitive performance. Reconcile this document with the existing product brief, actual code and current platform terms before treating it as a final implementation specification.
