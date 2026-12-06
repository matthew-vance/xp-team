# Kanban Delivery Workflow for an AI Software Team

Dec 5, 2026 · Matthew Vance

The workflow the team follows, exported unchanged from the approved doc. [design.md](design.md) says how the plugin implements it, and wins where the two differ.

## Summary

Work flows continuously across a Kanban board with WIP limits and no sprints. Each card is a small, similarly sized task taken from a user story, which belongs to an epic and names a persona. Every story and task is specified in Given-When-Then. Humans approve at four gates: the epic's definition, the task's expectations before an agent picks it up, the code review, and the feature-flag release. Every merge to main deploys automatically in under 10 minutes. The code is hexagonal (ports and adapters), and all infrastructure and configuration is code.

The workflow draws on three books in the project folder. Citations use these short names:

- **XP**: Kent Beck and Cynthia Andres, *Extreme Programming Explained: Embrace Change*, 2nd ed. (2004)
- **Accelerate**: Nicole Forsgren, Jez Humble and Gene Kim, *Accelerate* (2018)
- **DDIA**: Martin Kleppmann and Chris Riccomini, *Designing Data-Intensive Applications*, 2nd ed. (2026)

The books do not cover several of your requirements, including Kanban boards, epics, Given-When-Then, feature flags, hexagonal architecture and infrastructure as code by name. In those places this doc says the practice comes from your brief and shows which book principle supports it. The full lists are under Gaps and Contradictions.

## Core philosophies

The team has four core philosophies. They override any other practice in this doc that conflicts with them.

| Philosophy | What it means here | Book support |
| --- | --- | --- |
| **Kanban** | Continuous pull flow with WIP limits; no sprints or timeboxes; small, similarly sized tasks; the board is visible to every role | Pull model and Theory of Constraints (XP ch. 11); WIP limits plus visual displays plus monitoring feedback (Accelerate ch. 7); small batches (Accelerate ch. 8) |
| **Trunk-based development** | One shared main branch. Branches live hours, never more than a day, with fewer than three active at once. No code freezes or stabilization phases. Unfinished work merges behind feature flags rather than waiting on a branch. Every merge to main deploys | Trunk-based development predicts high performance "independent of team size, organization size, or industry" (Accelerate ch. 4, App. A); Single Code Base, branches no longer than "a few hours" (XP ch. 9); integrate "after no more than a couple of hours" (XP ch. 7) |
| **Hexagonal architecture** | Domain logic behind ports wherever it meets I/O (database, network, clock, UI); every I/O dependency is an adapter; glue scripts, IaC modules and one-off tooling are exempt; most tests run through ports with no integrated environment | Testability and deployability (Accelerate ch. 5); hard-to-test code signals a design problem (XP ch. 7); simulation testing needs I/O behind interfaces (DDIA ch. 9) |

Trunk-based development fixes several rules elsewhere in this doc:

- A task must be small enough to merge within a day, so task size is capped by branch life, not only by flow.
- Feature flags become required, not optional. They are what lets half-built work sit safely on main.
- Human code review (Gate 3) has to happen within the same day. A review queue is the main way a team drifts away from trunk-based development. See C6.
- Accelerate suggests long-lived branches discourage refactoring and communication within the team (Accelerate ch. 4). Agents should therefore rebase or merge from main at least every few hours.

### Cross-checking: no single agent's output stands alone

The fourth core philosophy: no agent's output is relied on by itself. Every finding, breakdown, estimate, review and test gets a check by at least one agent in a different role, who can agree or disagree. Not every role checks everything. The checker is the role best placed to catch a mistake in that kind of work. If the two disagree, the escalation rule applies: the management agents decide, and if they disagree, the human does.

This is XP's double-checking principle: "Double-checking works best when two distinct thought processes arrive at the same answer" (XP ch. 13). XP's pairing (ch. 7) and Accelerate's peer review (ch. 7) are the same idea applied to code.

| Step | Primary agent | Second-role check |
| --- | --- | --- |
| Intake outline | PM or PO, with the human | The other of PM and PO |
| Refinement finding (a concern, risk or open question) | Any role | The role it affects, or Tech Lead for technical and PO for product findings |
| Story and Given-When-Then | PO | QA (testability) and Tech Lead (feasibility) |
| Task breakdown and ports touched | Tech Lead | The implementing role (front-end, back-end, DevOps or data) |
| Size estimate | Implementing role | Tech Lead; a large spread becomes an open question |
| Threat model or security finding | SecOps | Tech Lead, or Back-end for code-level findings |
| SLO, alert or reliability finding | SRE | DevOps |
| Schema or data change | Back-end | Data Engineer |
| Acceptance tests | QA | PO (do the tests match the intent?) |
| Code change (PR) | Implementing agent | Reviewer agent in a different role, then the human at Gate 3 |
| Docs and release notes | Technical Writer | PO |
| Metrics and outcome analysis | Business Analyst | PM |
| Postmortem | SRE | Delivery Lead |

In refinement, this means the core reviewers (PO, Tech Lead, QA) plus the roles that tags pull in. Every role's finding stays open until a second role has agreed or disagreed with it.

## Board and flow

Work is pulled, never pushed, through a board with an explicit WIP limit on every active column. XP's pull model specifies a story "in detail immediately before" it is built while the rest wait on the wall (XP ch. 11). Accelerate finds that WIP limits only predict performance when paired with visual displays and production-monitoring feedback (Accelerate ch. 7).

*(The original doc embeds a board diagram here: six work columns and four human gates. The column table below holds the same information.)*

Cards move left to right and wrap to the second row once the expectations are checked. Deployment happens automatically on merge; release is a separate human decision made by turning on the flag.

| Column | Entry rule (pull policy) | Who works it | WIP limit |
| --- | --- | --- | --- |
| Epic backlog | Rough epic: problem, personas, draft stories | PM, PO | none |
| Epic refinement | Epic chosen as next; open questions due now are triaged | Whole team, all roles | 1 to 2 epics |
| **Gate 1: Definition review** | Stories in Given-When-Then, sized, NFRs noted | Human approves | n/a |
| Ready tasks | Task is small, sized, has Given-When-Then and ports named | Tech lead with roles | about 2 days of work |
| **Gate 2: Expectation check** | Human confirms acceptance tests and scope before agent hand-off | Human approves | n/a |
| In progress | Agent writes failing tests first, then code | Implementing agent | 1 per agent |
| **Gate 3: Code review** | CI green; human and peer review the PR | Human plus reviewer agent | low (2 to 3) |
| Deployed, flag off | Merged to main and auto-deployed in under 10 minutes | Pipeline | n/a |
| **Gate 4: Release** | Flag turned on for users, staged | Only a human turns it on | n/a |
| Released and measured | Monitoring and user feedback reviewed; flag removed | PO, DevOps | n/a |

The WIP limit on review is deliberately low. Accelerate's warning that utilization near 100% sends lead times toward infinity applies to the human reviewer most of all (Accelerate ch. 2). XP's Theory of Constraints chapter says to find where work piles up and fix that step first (XP ch. 11). In this flow, the human gates are the likely constraint.

### Task sizing

Tasks aim for one size (decided): about half a day to one day of work for one agent, ending in one mergeable PR behind a flag. Accelerate sets the outer bound: work is sliced so it "can be completed in a week or less" (Accelerate ch. 8, App. A). XP's continuous integration practice sets a tighter one: integrate "after no more than a couple of hours" (XP ch. 7).

Estimates come from the team that will do the work, as in XP's accepted responsibility (XP ch. 5). XP 2e prefers real-time estimates over points (XP ch. 12). Under Kanban the real check is cycle-time spread. When a task's cycle time is far outside the usual range, the team splits it and asks why it was missed at sizing.

### Replenishment and slack

Without sprints, replenishment is a short planning meeting that runs whenever Ready tasks drop below a threshold. It replaces XP's weekly planning meeting (XP ch. 7, ch. 12). XP's quarterly cycle maps to a periodic theme review: bottlenecks, themes, and which epics come next (XP ch. 7). Keep slack, meaning small droppable tasks and capacity for improvement work (XP ch. 7 "Slack").

## Intake, refinement and pickup

Work enters through a human working with an agent, is refined asynchronously by the relevant roles until it is ready, and is then pulled by implementation agents working independently.

### Intake

There are two ways in, and both land in the same intake column with one template: problem, persona, rough size and open questions.

- **Agent-aided outline:** the human works with the PM or PO agent to draft a rough epic, story or task. The agent asks only the questions that block the next step. XP calls over-detailed early requirements "the waste of overproduction" (XP ch. 19).
- **Direct ticket:** the human creates a ticket, with or without an agent's help. If no agent helped, the first refinement step is the PM or PO agent filling the gaps an agent-aided intake would have covered: template fields, persona, link to an epic and open questions. A second role cross-checks the result. Bugs and chores can take a lighter path but still link to an epic and a persona.

### Asynchronous refinement

Refinement is the agent version of a team refinement meeting. The PO owns content and order, and the Delivery Lead runs the process.

- **Who takes part:** PO, Tech Lead and QA on every item. SecOps and SRE do a quick check on every epic, since their findings can block release. Other roles join by tag: Designer (UI), Data Engineer (schema or data), DevOps (infrastructure), Business Analyst (metrics), Technical Writer (user-facing change).
- **How they answer:** each role fills in a fixed form: concerns, open questions with the stage each must be answered by, and a size estimate. "No concerns" is a valid answer.
- **Cross-checking:** every finding stays open until a second role agrees or disagrees with it. Disagreements follow the escalation rule.
- **Loop cap:** an item that goes around refinement three times without converging goes to the human.
- **How far ahead:** refine only about a few days of agent capacity ahead, so ready work doesn't go stale (XP ch. 11, ch. 19).

### Definition of Ready

Ready is the exit test for refinement. An item that doesn't meet it stays in refinement.

| Level | Ready when | Checked at |
| --- | --- | --- |
| Story | Names its persona(s); acceptance criteria in Given-When-Then; NFR, security and monitoring notes (SecOps and SRE have checked); size agreed; open questions due at this stage answered; every finding cross-checked | Gate 1 (human) |
| Task | Within half a day to one day of work; ports and adapters listed; feature flag named; QA's acceptance tests written in the pending set; no unresolved overlap with in-progress tasks | Gate 2 (human) |

### Definition of Done

Done has two levels, because deploying and releasing are separate.

| Level | Done when |
| --- | --- |
| Task | Merged to main; unit and acceptance tests passing in CI; cross-checked by a reviewer agent in another role; reviewed by the human at Gate 3; deployed to production behind its flag (off); docs updated |
| Story or epic | All tasks done; a human has turned the flag on; SLOs healthy after release; outcome metric reviewed by the Business Analyst; flag removed from the code |

### Independent pickup

- **WIP:** one task per implementation agent.
- **Pull order:** expedite items first (incidents, SLO or security), then finishing work already in flight (reviews, broken builds), then the PO's order filtered by the agent's role tag.
- **Overlap:** the Tech Lead sequences tasks that touch the same port during breakdown. An agent does not pull a task whose port is already in progress.
- **Front-end and back-end splits:** the API or port contract is its own first task, so both sides can then work in parallel.
- **Acceptance tests:** QA commits acceptance tests before implementation in a "pending" set that does not gate merges. They start gating when an agent picks up the task, so main stays green under trunk-based development.

## Defining the work

Work moves through four levels: persona, epic, user story, task. Each level adds detail as late as the next decision needs it. XP's principle is "requirements detail, just before it is needed" (XP ch. 19), and design happens at "the last responsible moment" (XP ch. 7).

| Level | Contains | Written by | When it gets detail |
| --- | --- | --- | --- |
| Persona | Goals, context, pains; real user evidence where possible | UI/UX, PM | At project start; revised from usage data |
| Epic | Problem, outcome metric, target personas, rough stories, known risks, open questions | PM, PO | When it enters the epic backlog |
| User story | "As a persona, I want..., so that..." plus Given-When-Then scenarios, NFRs and a size | PO with whole team | During epic refinement, just before Gate 1 |
| Task | One behavior or slice: Given-When-Then, ports and adapters touched, flag name, test plan | Tech lead with roles | Just before Gate 2 |

### Personas

Every project starts with personas, and every story names one. XP lists personas as an interaction-design tool that helps the team "make sense of the world of the user," but adds that they are "no substitute for conversation with real people" (XP ch. 10). XP also warns that a customer proxy "leads to waste" (XP ch. 9 "Real Customer Involvement"). Personas should be checked against real feedback, which Accelerate also finds predicts performance (Accelerate ch. 8).

### Stories and Given-When-Then

Stories describe customer-visible behavior and are sized as soon as they are written. XP calls early estimation "a key difference between stories and other requirements practices" (XP ch. 7). Each story's acceptance criteria are Given-When-Then scenarios. They become the automated system-level tests written before the code, as in XP's weekly cycle and tester role (XP ch. 7, ch. 10). XP keeps two independent test sets that double-check each other: customer-perspective tests and programmer-perspective tests (XP ch. 13). Given-When-Then scenarios are the customer-perspective set, and unit tests from test-first programming are the other.

Given-When-Then itself comes from your brief, not the books.

### Sequencing

Stories are ordered for business reasons, not technical ones. The system should be usable end to end as early as possible, even with stub data (XP ch. 10 "Product Managers"). Dependencies such as data, auth or infrastructure become thin tasks inside the first valuable slice, not a separate up-front phase. XP's account of architects, interaction designers and infrastructure planners who each wanted a phase up front is a direct warning against this (XP ch. 10).

### Triage open questions at the last responsible moment

Each open question records the latest point it can stay open: before epic approval, before task hand-off, or before release. During refinement, the team answers the questions due at the current stage and leaves the rest open on the card. This is XP's "make decisions as late as possible so they are based on the best possible information" (XP ch. 12). Users "defer decisions with broad consequences" while the team works on other stories (XP ch. 10). One exception: questions about irreversible choices are answered early. DDIA advises that "irreversible actions need to be taken very carefully" (DDIA ch. 2 "Evolvability"). Database migrations and public API contracts are the usual examples.

### All roles in definition, breakdown and sizing

Every role reviews each epic at refinement and each story's breakdown, because XP plans with "everyone on the team" (XP ch. 12, ch. 7 "Whole Team"). Testers ask the "what if login fails three times" questions (XP ch. 10). Technical writers ask "how am I going to explain that?" (XP ch. 10). Security joins at design and demo, not after (Accelerate ch. 4, ch. 6). In an agent team, each role agent comments on the card in a fixed order, and sizing is the median of their estimates. A large spread is itself an open question to triage.

## Human checkpoints

A human signs off at four points. The human is the person working with the agents on the task, usually the one ultimately responsible for the project or task. Each one is a peer review inside the team, never an external approval board. Accelerate found that approval by an external body was "worse than having no change approval process at all." Peer review, "such as pair programming or intrateam code review, combined with a deployment pipeline," predicted higher performance (Accelerate ch. 7).

| Gate | The human checks | Book support | Kept fast by |
| --- | --- | --- | --- |
| 1. Definition review (epic and stories) | Right problem and personas; Given-When-Then complete; NFRs and risks noted; size credible | XP ch. 12: plans need agreement between "people who need work done and people who do work well" | Reviewing a whole epic at once, not story by story |
| 2. Expectation check (task, before agent hand-off) | Acceptance tests say what is meant; scope boundaries; which ports and adapters change; flag name | XP ch. 13 double-checking: a second, distinct mind confirms the expectation | A short checklist; agents prepare the card |
| 3. Code review (PR) | Behavior matches the task; tests are meaningful, not just green; architecture rules kept | Accelerate ch. 7: someone who "wasn't involved in authoring the change" approves it in a system of record | Small PRs; reviewer agent runs first; review WIP limit |
| 4. Release (flag on) | Monitoring is healthy; who gets it first; rollback plan | XP ch. 9 "Daily Deployment": separate the "keystone" UI change from the deployed work | Staged rollout set up in IaC |

Gate 3 also meets segregation-of-duties needs: a non-author approves, and only the pipeline changes production (Accelerate ch. 7).

The gates need a clear rule for when a spec changes. Accelerate finds that teams able to "create and update specifications during the development process, without requiring approval from outside of the team" perform better (Accelerate ch. 8). The rule: when an IC-level agent needs to change a task's Given-When-Then, it consults the management-level agents (for example the product owner and tech lead agents). If they agree, the change goes ahead and is recorded on the card. If they disagree, the human is consulted. The roles thread defines which roles are IC and which are management. See Contradiction C4.

## Engineering standards

### Hexagonal architecture (ports and adapters)

Domain logic sits behind ports. Every database, queue, clock, HTTP client, UI and third-party service is an adapter. The books never name hexagonal architecture, but they all argue for the properties it delivers:

- **Test without an integrated environment.** Accelerate's strongest architectural predictor of continuous delivery includes doing "most of their testing on demand, without requiring an integrated test environment." It names "test doubles and virtualization" as the means (Accelerate ch. 5). Ports are where those test doubles plug in.
- **Testability signals good design.** "If it's hard to write a test, it's a signal that you have a design problem" (XP ch. 7). Developer-written tests make code "more testable" (Accelerate ch. 4).
- **Swappable infrastructure.** XP's example moves a running system from RPC to CORBA to a message queue by concentrating "those assumptions in as few places as possible" (XP ch. 14). That is an adapter swap.
- **Deterministic simulation.** DDIA's deterministic simulation testing replaces "network communication, I/O, and clock timing" with mocks the simulator controls (DDIA ch. 9). It only works when those are behind interfaces.

Tasks name the ports and adapters they touch, which keeps parallel agent work from colliding. The pattern applies at every domain-to-I/O boundary; glue scripts, IaC modules and one-off tooling are exempt (decision on C3).

### Testing

- Test-first: one failing test at a time, then the code, then refactor (XP ch. 7, ch. 13).
- QA turns each story's Given-When-Then into executable acceptance tests at the ports before implementation starts. Implementing agents write their own unit tests test-first and cannot edit the acceptance tests (XP ch. 10, ch. 13). This departs from Accelerate's finding that QA-owned suites "did not correlate" with performance (Accelerate ch. 4); see Contradiction C5 for the mitigation.
- Tests must be reliable. Flaky tests go to quarantine or are deleted (Accelerate ch. 4).
- Test pyramid by speed: domain tests through ports run in seconds; a few adapter contract tests run against real dependencies in ephemeral containers; end-to-end smoke tests run after deploy.
- Load, stress and fault tests run continuously, not as a phase at the end (XP ch. 13; DDIA ch. 9 on fault injection and property-based testing). They run outside the 10-minute merge path.
- Every escaped defect follows XP's root-cause routine: a system test that reproduces it, then the smallest unit test, then the fix, then Five Whys (XP ch. 9). DDIA adds blameless postmortems, saying "human error" is "a symptom of a problem with the sociotechnical system" (DDIA ch. 2).

### Infrastructure and configuration as code

Environments, pipelines, feature-flag definitions, alerts and access policies live in version control and are applied only by automation. Accelerate's strongest support: keeping "system and application configuration in version control was more highly correlated with software delivery performance than keeping application code in version control." It also says "it should be possible to provision our environments... purely from information stored in version control" (Accelerate ch. 4). DDIA's DevOps/SRE list prefers "repeatable processes over manual one-off jobs" and "ephemeral VMs" (DDIA ch. 1). It also notes configuration changes "were the leading cause of outages" and recommends "rollback mechanisms for quickly reverting configuration changes" (DDIA ch. 2). IaC changes go through the same PR review and pipeline as application code (Accelerate ch. 7).

### Data and schema evolution

Deploy-on-merge means old and new code run side by side during rollouts, and flags keep old paths alive. Every schema and message change must stay backward- and forward-compatible (DDIA ch. 5). Database changes use numbered, automated migration scripts (XP ch. 14), split into expand and contract steps across separate merges.

## CI/CD and release

The pipeline has a 10-minute budget from merge to running in production. It matches XP's Ten-Minute Build, which says a longer build "will be used much less often" (XP ch. 7). Each stage has its own time budget, and a pipeline that exceeds the total is treated as a stop-the-line defect.

1. **Pre-merge CI on the PR (not counted in the 10 minutes):** build, static analysis (lint, types, security and dependency scans, architecture-boundary checks), all unit and contract tests, and an IaC plan. These must pass before Gate 3. XP sees static analysis as test-first-style double-checking once it is fast enough for "the inner loop" (XP ch. 7, ch. 13). Accelerate asks for preapproved security libraries and security tests in the automated suite (Accelerate ch. 4, App. A).
2. **Merge to main:** trunk-based, with branches under a day old and fewer than three active (Accelerate ch. 4). XP's Single Code Base limits branches to "a few hours" (XP ch. 9).
3. **Post-merge pipeline (the 10 minutes):** build the artifact once, apply IaC, deploy with a rolling or canary rollout, run smoke tests, and roll back automatically on failed health checks. DDIA explains why staged rollouts lower risk: faulty releases are "detected and rolled back before they affect a large number of users" (DDIA ch. 5). XP lists automated incremental rollout and rollback as prerequisites for daily deployment (XP ch. 9).
4. **Release by flag:** new behavior ships dark and turns on per cohort at Gate 4. Only a human turns a feature on; agents can propose a rollout but never enable one. XP's "keystone" practice is the book-era version: deploy everything except the user-visible change, which lands last (XP ch. 9). Each flag has an owner and a removal task created with it, so flags don't pile up as dead code.

If main breaks, fixing it comes before any new work. Continuous delivery means the team "prioritizes keeping the software in a deployable state over working on new features" (Accelerate App. A). Toyota's stop-the-line cord is XP's image for the same rule (XP ch. 19).

## Security and monitoring from the start

Security and monitoring are part of the workflow from the first epic, not added later. Accelerate finds high performers bring infosec in "from design through demos to helping with test automation" (Accelerate ch. 4). It also finds WIP limits only work when paired with production-monitoring feedback (Accelerate ch. 7). The roles thread is adding proposed new roles for this work.

| Workflow step | Security (SecOps engineer) | Monitoring and reliability (reliability engineer) | Business outcomes (business analyst) |
| --- | --- | --- | --- |
| Epic refinement | Threat model and privacy questions on every epic (DDIA ch. 14) | SLOs and failure modes for the epic | Outcome metric and how it will be measured |
| Gate 1 and Gate 2 | Security scenarios in Given-When-Then | Monitoring and alert scenarios in Given-When-Then | Analytics events named on the task |
| CI | Dependency, secret and static security scans; preapproved libraries (Accelerate App. A) | Dashboards, alerts and SLOs checked as IaC | n/a |
| Deploy and release | Security checks in the pipeline; no manual production access | Health checks drive automatic rollback; staged flag rollout watches SLOs | Flag cohorts set up to measure the outcome |
| After release | Findings become tasks through the expedite lane | Incidents, blameless postmortems (DDIA ch. 2), time to restore | Outcome reviewed against the epic's metric (Accelerate ch. 8) |

The first epic of any project, the walking skeleton (C7), includes the pipeline's security scans, baseline dashboards and alerts, and rollback on failed health checks.

### Default reliability targets

Every new service starts with these targets, written as IaC (SLOs, dashboards, alerts). A project can tighten or loosen them at Gate 1 and records why. They also appear as Given-When-Then on stories that touch the service ("Given normal load, when a user loads the dashboard, then 95% of responses arrive within 300 ms").

| Target | Default | Source |
| --- | --- | --- |
| Availability | 99.9% of requests succeed per month (about 43 minutes of error budget) | Your choice; percentiles and SLAs in DDIA ch. 2 |
| Speed, user-facing requests | p95 under 300 ms, p99 under 1 s | Your choice; percentile measurement in DDIA ch. 2 |
| Change fail rate | 15% or less | Accelerate ch. 2, high performers |
| Time to restore | Under 1 hour | Accelerate ch. 2, high performers |
| Lead time, merge to production | Under 10 minutes | Your brief; Accelerate high performers: under 1 hour from commit |

**When the error budget runs out:** no new flags are turned on, and reliability tasks go to the top of Ready until the budget recovers. Merges, deploys and fixes keep flowing, so trunk-based development is unaffected. Accelerate's high performers "never had 'code freeze' or stabilization periods" (Accelerate ch. 4). The reliability engineer flags the state; the human still owns every flag decision.

## Metrics and improvement

The team tracks Accelerate's four delivery measures plus flow measures from the board, all shown on a shared dashboard (Accelerate ch. 2, ch. 7).

| Measure | Definition | Source |
| --- | --- | --- |
| Lead time for changes | Commit to running in production; target under 10 minutes after merge | Accelerate ch. 2 |
| Deployment frequency | Deploys to production per day | Accelerate ch. 2 |
| Change fail rate | Share of deploys that cause a failure or rollback | Accelerate ch. 2 |
| Time to restore | Incident start to service restored | Accelerate ch. 2 |
| Cycle time and its spread | Ready to Released, per task; the spread tests the equal-sizing goal | Kanban (your brief) |
| Time waiting at each gate | Time cards sit at Gates 1 to 4 | XP ch. 11 (find where work piles up) |
| Escaped defects | Defects found after Released | XP ch. 10 ("defects found after development") |
| Rework share | Share of time on unplanned work and rework | Accelerate ch. 4 |

Metrics are indicators, never targets to game. XP compares them to a speedometer: "You don't make a car go faster by grabbing the speedometer needle" (XP ch. 10). A periodic retrospective, matching XP's quarterly cycle, reviews the bottleneck and picks one experiment (XP ch. 7, ch. 11).

## Gaps

These are things the workflow needs that neither your brief nor the books fully specify. Each one has a proposed default.

| # | Gap | Why it matters | Proposed default |
| --- | --- | --- | --- |
| G1 | Kanban policies: classes of service, an expedite lane, how bugs and tech debt enter | No book defines Kanban; XP's root-cause routine (ch. 9) needs a way in | Expedite lane (WIP 1) for incidents; bugs become tasks with a failing test; a fixed share of capacity for improvement (XP "Slack") |
| G2 | Written Definition of Ready and Definition of Done | The gates need explicit checklists that agents can apply | Decided: see Definition of Ready and Definition of Done |
| G3 | Non-functional requirements and SLOs | DDIA ch. 2 makes performance, reliability, scalability and maintainability first-class requirements; the brief only covers behavior | Decided: see Default reliability targets |
| G4 | Monitoring, alerting, on-call and incident response | Accelerate ch. 7 and 13 tie performance to monitoring that feeds decisions; time to restore is a key metric; the brief stops at deploy | Decided: core from the start (see Security and monitoring from the start) |
| G5 | Security, privacy and data ethics | Accelerate ch. 4 and 6 "shift left"; DDIA ch. 14 on harm from data about people; no security role in the brief | Decided: core from the start, with a SecOps engineer role (see Security and monitoring from the start) |
| G6 | Feature-flag lifecycle | No book covers flags; unmanaged flags become dead branches in code (the multi-version waste XP ch. 9 warns about) | Flags defined in IaC, each with an owner and expiry; a removal task created with the flag; tests run with the flag on and off |
| G7 | Schema and contract changes under deploy-on-merge | DDIA ch. 5: old and new code coexist | Expand/contract migrations; compatibility checks in CI |
| G8 | Documentation and decision records | XP keeps "only the code and the tests" (ch. 9) but also has technical writers (ch. 10); agents need durable context between tasks | ADRs and user docs as tasks in the same flow, done the same week as the story |
| G9 | Validating outcomes after release | Accelerate ch. 8: customer feedback and experimentation drive performance; XP ch. 10: designers analyze real usage | Each epic has an outcome metric checked after release, which can spawn new stories |
| G10 | How pairing translates to agents | XP's primary practice is pair programming (ch. 7); agents work alone | Implementer agent plus reviewer agent per task, with the human as the third check |
| G11 | Human review capacity | Gates 1 to 4 are the likely bottleneck (XP ch. 11); review queues lengthen branch life | Review WIP limit, a target review time, and agents batching related tasks into one review session |
| G12 | Test data and environments | Accelerate ch. 4 on test data management; IaC makes per-PR preview environments possible | Minimal fixtures through ports; ephemeral preview environments built from IaC; no long-lived shared staging |
| G13 | Role coverage | XP's whole team includes testers, designers, architects, writers, users and executives (ch. 10); your brief's list has no security, technical writer, data/DBA or SRE | Raise with the roles thread |

## Contradictions and inconsistencies

C3 is decided. C4 and C5 change how the agents are built, so they are the ones to settle next. The rest have workable resolutions already folded into the workflow above.

### Between your brief and the books

| # | Tension | Sources | Proposed resolution |
| --- | --- | --- | --- |
| C1 | **No sprints vs XP's timeboxes.** XP plans with a weekly cycle, a quarterly cycle and "yesterday's weather" budgets. | XP ch. 7, ch. 12 | Keep XP's purposes and drop the timebox: on-demand replenishment, a periodic theme review and retrospective, and forecasts from measured throughput |
| C2 | **Equal-size tasks vs customer-visible stories.** XP plans in "units of customer-visible functionality" and says small stories can replace tasks. Accelerate's small batches are features that deliver "measurable business outcomes." Flowing technical tasks can look busy without delivering value. | XP ch. 7; Accelerate ch. 4, ch. 8 | Tasks are vertical slices where possible. Track story and epic lead time as well as task cycle time |
| C3 | **Hexagonal "for all implementation" vs incremental, minimal design.** XP: keep design "in proportion to the needs of the system so far"; "Minimal" is a simplicity criterion; a little system needs "just the right little architecture." DDIA: avoid unnecessary complexity. Accelerate: architects should focus on outcomes, "not tools or technologies." | XP ch. 7, ch. 10, ch. 14; DDIA ch. 2; Accelerate ch. 5 | Decided: apply hexagonal wherever domain logic meets I/O (database, network, clock, UI). Exempt glue scripts, IaC modules and one-off tooling. Judge it by the outcome Accelerate measures: most tests run without an integrated environment |
| C4 | **Human sign-off before work vs team autonomy.** Accelerate: teams that update specs "without requiring approval from outside of the team" do better, and external approval is worse than none. XP: responsibility "can only be accepted," and authority sits with it. | Accelerate ch. 7, ch. 8; XP ch. 5 | Decided: the human is the person working with the agents on the task, usually the one ultimately responsible for the project or task. That makes the gates intrateam review by the accountable owner, not outside approval, and matches XP's rule that authority goes with responsibility. Spec changes during work: the IC agent consults the management agents, and the human decides only if they disagree |
| C5 | **A QA automation role vs developer-owned tests.** Accelerate: suites owned by QA "not correlated" with performance; developers should own acceptance tests. XP: testers help customers write system-level tests before implementation. | Accelerate ch. 4; XP ch. 10, ch. 13 | Decided (roles thread, approved by Matthew): QA turns each story's Given-When-Then into executable acceptance tests at the ports before implementation starts. Implementing agents write their own unit tests test-first but cannot edit acceptance tests. Acceptance-test changes go through QA; changes to the criteria behind them follow the management-consult and escalation rule (C4). QA also does exploratory testing and keeps the test framework healthy. This follows XP's split (testers write system-level tests up front, two independent test sets double-check each other) and departs from Accelerate's finding. Mitigation: implementing agents can run every acceptance test locally, and QA treats flaky or slow tests as defects (Accelerate ch. 4). |
| C6 | **Asynchronous human code review vs pairing and short branches.** XP writes all production code in pairs and integrates synchronously within hours. Accelerate wants branches under a day. A review queue makes branches older. | XP ch. 7, ch. 9; Accelerate ch. 4, ch. 7 | Trunk-based development is a core philosophy, so review must finish the same day: small PRs, a review WIP limit and a target review time of a few hours. Accelerate counts intrateam review as equivalent to pairing |
| C7 | **Deploy every merge from day one vs XP's prerequisites.** XP calls daily deployment a corollary practice and warns of "a disaster" without a near-zero defect rate, automated rollback and trust. | XP ch. 9 | Build the pipeline, rollback and flags as the first epic, a walking skeleton. Flags carry the risk until defect rates fall |
| C8 | **Physical cards vs an agent board.** XP: "Every attempt I've seen to computerize stories has failed." | XP ch. 7, ch. 12 | Unavoidable for agents. Keep XP's point: the board is where all roles talk, not just a tracker |
| C9 | **Personas vs real customers.** XP calls a proxy customer wasteful, and personas are a kind of proxy. | XP ch. 9, ch. 10 | Treat personas as hypotheses checked against real usage and feedback (G9) |
| C10 | **"Code and Tests" only vs persistent personas, epics and docs.** | XP ch. 9 | Keep the artifacts agents need as context, and generate the rest from code and tests where possible |

### Between the books

| # | Tension | Sources | Proposed resolution |
| --- | --- | --- | --- |
| B1 | **Who writes acceptance tests.** XP gives system-level tests to testers and customers. Accelerate's data favors developers. Resolved in favor of XP's split; see C5. | XP ch. 10; Accelerate ch. 4 | Same as C5 |
| B2 | **Where tests run.** Accelerate wants most testing without an integrated environment. DDIA's fault injection runs "in an environment that closely resembles the production environment," or in production. | Accelerate ch. 5; DDIA ch. 9 | Layer them: port-level and simulation tests in the 10-minute path; fault injection and load tests on a schedule against IaC-built environments |
| B3 | **How much to automate.** Accelerate pushes full deployment and config automation. DDIA warns that "more automation is not always better for operability" because an automated system that goes wrong is harder to troubleshoot. | Accelerate ch. 4; DDIA ch. 2 | Declare all state in IaC, but keep manual overrides, documented runbooks and break-glass access |
| B4 | **Estimate units.** XP 2e moved from points to real time, which suits a timebox. Equal-size Kanban tasks suggest counting items, not estimating hours. | XP ch. 12 | Size into buckets (S, M, too big to split) and forecast from throughput |
| B5 | **Bigger build scope.** XP's Ten-Minute Build covers "the whole system and run all of the tests." DDIA's deterministic simulation, model checking and fault injection cannot fit in 10 minutes. | XP ch. 7; DDIA ch. 9 | Same as B2 |

### Inside the project

- The roles file (roles/team-roles.md) gives the Product Owner "sprint/iteration goals." That conflicts with no sprints. Suggest "epic outcomes and replenishment priorities" instead.

## Decisions needed

- [ ] C3 (decided 2026-12-05): hexagonal at every domain-to-I/O boundary; glue scripts and IaC are exempt.
- [ ] C4 (reviewer decided 2026-12-05: the person working with the agents, usually the accountable owner). Spec changes: the IC agent consults the management agents, and escalates to the human if they disagree.
- [ ] C5 (decided 2026-12-05): QA owns executable acceptance tests at the ports; implementing agents own unit tests and cannot edit acceptance tests.
- [ ] Task size (decided 2026-12-05): half a day to one day of agent work per task.
- [ ] Decided 2026-12-05: only a human turns feature flags on.
- [ ] Decided 2026-12-05: monitoring (G4) and security (G5) are core from the start, with new SecOps, reliability engineer and business analyst roles proposed. G3 (NFRs and SLOs) decided the same day: see Default reliability targets.
