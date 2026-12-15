# ADR-0007: Interface: CLI first, Streamlit later

- **Status:** Accepted
- **Date:** 2026-12-15

## Context

The goal is to be able to "ask what to expect from a match". A web app is attractive
but premature before a validated model exists.

## Decision

1. Command-line interface first (`footballbot predict HOME AWAY`).
2. Streamlit web app later (roadmap phase 6), as a thin layer over the same package.

## Consequences

- All logic lives in the package, never in the interface, so the web app is cheap to add.
- Early feedback loop is fast and testable.
