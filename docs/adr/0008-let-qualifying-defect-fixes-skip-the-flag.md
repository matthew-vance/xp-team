# 8. Let qualifying defect fixes skip the flag

Status: accepted, 2026-12-05

## Context

Refining card 0003 (a store error crashed the service), Matthew approved `docs/product/product-rules.md`: a defect fix that only changes already-broken behaviour ships with no flag. task-breakdown still required one flag per story, so the next command contradicted the rule.

## Decision

A story that qualifies under the repo's product rules gets `flag: none`, recorded in the PR record. Gate 2 accepts the recorded exemption, and the Gate 3 merge releases the fix, so its card goes to `released`.

## Consequences

Fixes to broken behaviour don't wait on a flag nobody would turn off. Whether a story qualifies is a human decision written into the repo, not an agent's call.
