---
name: escalation-rule
description: Who decides when xp-team roles disagree or a Given-When-Then scenario needs to change. Use when a cross-check disagrees, an IC role wants different acceptance criteria, or a loop is not converging.
user-invocable: false
---

# Escalation rule

Management roles decide; IC roles consult them. The Product Owner decides product questions (scope, behaviour, acceptance criteria). The Tech Lead decides technical questions and has the final say on technical tradeoffs. QA, the Back-end Engineer and the SecOps Engineer are IC roles. SecOps's open findings block release, and only the human lifts that by accepting the risk.

| Situation | Who decides |
|---|---|
| An IC role needs a Given-When-Then scenario changed | PO and Tech Lead, asked separately. Both agree: the change goes ahead and is recorded on the card. They disagree: the human decides |
| Two roles disagree on a technical finding | Tech Lead |
| Two roles disagree on a product finding | PO |
| PO and Tech Lead disagree | The human |
| Anyone disputes a security finding, or wants to ship with one open | The human: fix it, or accept the risk (recorded as `accepted risk: <human> YYYY-MM-DD`) |
| Three loops on the same item without converging | The human |

An acceptance test changes only through QA, and only after the scenario behind it has been settled this way.

To put a question to the human, write it so they can answer in one line: the decision, the options with each side's case in a sentence, and the recommended answer. Record the question and the answer on the card.
