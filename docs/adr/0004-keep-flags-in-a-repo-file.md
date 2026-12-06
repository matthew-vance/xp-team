# 4. Keep flags in a repo file

Status: accepted, 2026-12-05

## Context

The workflow calls for every change to ship behind a flag, and the design left the flag tool open. The pilot has no flag service.

## Decision

Flags live in files the config names (`flags/flags.json` in the pilot service). Every new flag is added off. The guard refuses any edit that turns a flag on, and flag files reach main only through `scripts/merge-pr`.

## Consequences

Turning a flag on is a merge the human makes, which is Gate 4. A real flag tool is on the roadmap.
