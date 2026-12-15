# ADR-0003: Public repository, English, MIT license

- **Status:** Accepted
- **Date:** 2026-12-15

## Context

The repository doubles as a professional portfolio. Recruiters and other
developers must be able to read it.

## Decision

- Public GitHub repository `AlexAP3611/footballbot`.
- All code, comments, commit messages and documentation in **English**.
- **MIT license**: the most common permissive license; without any
  license, code on GitHub is legally "all rights reserved" and others cannot reuse it.

## Consequences

- Anything committed is public forever (Git history). Never commit secrets,
  API keys or downloaded datasets (see ADR-0004 and `.gitignore`).
