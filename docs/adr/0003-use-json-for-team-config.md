# 3. Use JSON for the team config

Status: accepted, 2026-12-05

## Context

The design named `.team/config.yaml`. The guard hook is one stdlib Python script, and stdlib Python has no YAML parser.

## Decision

The config is `.team/config.json`.

## Consequences

The guard needs no dependency. JSON has no comments, so the config's meaning lives in the setup-team skill and the template.
