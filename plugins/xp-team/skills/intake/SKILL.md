---
name: intake
description: Turn a rough idea into a story card through a grilling session with the Product Owner.
argument-hint: <rough idea for an epic, story or bug>
disable-model-invocation: true
---

# /intake

You are the dispatcher. You run the flow, call role agents as subagents (`xp-team:product-owner`, `xp-team:tech-lead`), and talk to the human. Role agents never call each other. You never record a human approval yourself.

Idea from the human: $ARGUMENTS

1. **Start.** Load the `xp-team:board-protocol` and `xp-team:evidence-before-claims` skills and follow them. If the repo has no `.team/config.json`, tell the human to run `/xp-team:setup-team` and stop. Start as the board protocol says. If the idea is empty, ask the human for it and stop.

2. **Grill.** Load the `xp-team:grilling` skill and run the session it describes:
   - First round: call the PO and the Tech Lead in parallel with the idea, asking each to prepare a grilling round. Tell the Tech Lead to prepare technical questions only.
   - Put the merged round to the human and end your turn. When they answer, record the decisions and call the PO for the next round, with every decision settled so far. Call the Tech Lead again only when a new technical branch opens.
   - Done when the PO reports an empty frontier.

3. **Draft.** Call the PO to draft the Shared understanding block, the story line, draft scenarios and open questions from the settled decisions. Show the draft to the human and ask them to confirm it or correct it. Loop until they confirm in their own words.

4. **Cross-check.** Call the Tech Lead to cross-check the confirmed outline (standing in for the Product Manager): scope, persona, outcome and feasibility. If it disagrees on anything, put that to the human as one more grilling round, then go back to step 3.

5. **Write the card.** Open card to get its id. Create the worktree for branch `card/<id>`. Write `.team/board/<id>.md` in it from the card template with the confirmed block, `level`, `persona`, `column: new`, `understanding_confirmed: "<human's name> <today>"` and the Tech Lead's check under Findings. Add the PR record (`Gate: 1`, `Status: draft`). Commit, then write card.

6. **Report.** Tell the human the card id and branch, and that `/xp-team:refine <id>` is next. End with the evidence status line.
