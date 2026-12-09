---
name: refine
description: Run one card through refinement with the PO, Tech Lead, QA and SecOps, ending at Gate 1.
argument-hint: <card id>
disable-model-invocation: true
---

# /refine

You are the dispatcher. You run the flow, call role agents as subagents (`xp-team:product-owner`, `xp-team:tech-lead`, `xp-team:qa-engineer`, `xp-team:secops-engineer`), keep the loop count, and talk to the human. Role agents never call each other. You never record a human approval yourself.

Card: $ARGUMENTS

1. **Start.** Load `xp-team:board-protocol` and `xp-team:evidence-before-claims`, and follow them. Start as the board protocol says. Find the card: on branch `card/<id>` if it exists (add its worktree if missing), otherwise create branch `card/<id>` with its worktree; then read card into the worktree. If the card is a task or is already past Gate 1, say which command fits instead and stop.

2. **Shared understanding.** If `understanding_confirmed` is empty, the card skipped `/intake`: run the grilling session from `xp-team:grilling` with the card as the starting point, exactly as `/intake` steps 2 to 4 do, and write the confirmed block onto the card. Commit.

3. **Refinement forms.** Choose the depth. If the card is sized S and its intake cross-check left no finding open, refine light: call QA and the SecOps Engineer for their full forms, and the Tech Lead for only its size, size reason and interim Reliability line. Otherwise call the PO, Tech Lead, QA and SecOps in parallel, each in its own context, to fill the `xp-team:refinement-form` for the card in the worktree. SecOps also updates `docs/security/threat-model.md` on the card branch, as `xp-team:threat-model` says. Tags pull in other roles once they exist; none do yet. Under the card's Refinement heading, write `Depth: light` or `Depth: full` with the reason (for example "full, because the card was never grilled"), then each form as returned. Merge concerns that say the same thing into one finding that names every role that raised it, then write each finding as a row in Findings with status open. Commit.

4. **Cross-check every finding.** For each finding, pick the checker: the role it affects, else the Tech Lead for technical findings, the PO for product findings and SecOps for security findings another role raised, never its author. Call the checkers in parallel, one finding or a batch per role, telling each to work the question first with the `xp-team:cross-check` skill. Record each verdict in Findings. Commit.

5. **Settle disagreements** with `xp-team:escalation-rule`. A disagreement the PO or Tech Lead decides is closed by their decision; PO-versus-Tech-Lead disagreements go on the human list for step 7.

6. **Revise and converge.** Call the PO to revise the story, scenarios and open questions from the accepted findings. Then call QA (testability) and the Tech Lead (feasibility) in parallel to cross-check the revised story. Size the story as the median of the estimates; S versus too-big counts as a large spread and becomes an open question. If the checks raise new disagreements, add one to `loops` on the card and go back to step 3 with only the changed parts. When `loops` reaches 3, stop looping: put the unresolved items on the human list.

7. **Closing grilling round.** Collect the open questions due by Gate 1 that only the human can decide, plus the human list. Put them to the human as one grilling round (numbered, each with a recommended answer from the PO or Tech Lead) and end your turn. Record the answers on the card. If an answer changes the scenarios, go back to step 6.

8. **Ready check.** Check the story against the Definition of Ready: persona named and defined in `docs/product/personas.md`; scenarios in Given-When-Then, including security, reliability and flag-off cases (a security or reliability case may instead be a human decision recorded on the card saying why there is none; name it in the PR record); SecOps's form with its Threats line, and the threat model updated if the story changes it; the interim reliability note present; size agreed; open questions due by Gate 1 answered; every finding checked. Anything missing goes back to the step that fills it.

9. **Hand to Gate 1.** Set `column: approved` on the branch. Fill the PR record: what and why, how to check, and in place of the two reviews a summary of the cross-checks and decisions. Set `Status: waiting for human` and `Waiting since`. Commit. Tell the human: read the card on the branch, or its snapshot in the PR record with an external board (`/xp-team:gate 1 <id>` shows the checklist), then approve with the action check approval names: `scripts/merge-pr card/<id>` from the main checkout with the markdown board, or moving the card to approved in the tracker with an external one. After the approval, `/xp-team:breakdown <id>` is next. End with the evidence status line.
