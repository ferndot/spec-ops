---
id: '0260'
title: Document Project Topology, Root Governance, and Configuration Specifications
status: Complete
governing_adrs:
- ADR-0001
- ADR-0008
- ADR-0022
governing_prds:
- PRD-0008
governing_stories:
- US-0133
target_bc: docs
signed_off_by: Ty Evans <tyler@poorlythoughtout.com>
signed_off_at: '2026-10-16T04:55:18.241093+00:00'
commit_signature_status: SIGNED
persona: Alex (The Agentic Systems Architect)
mutation_scope:
- src/spec_ops/docs
has_signed_commits: true
---

# TASK-0260: Document Project Topology, Root Governance, and Configuration Specifications

## Summary
Author a comprehensive reference specification document at `docs/reference/specs/project-topology-and-configuration.md` describing the root directory structure of a SpecOps repository (`docs/project/`, `docs/`, `.worktrees/`, `.specops/`, `docs/.spec-ops/`), the complete configuration schema for `specops.toml` (`[project]`, `[architecture]`, `[vertical_slices]`, `[quality]`, `[execution]`, `[documentation]`, `[security]`, `[security.licenses]`, `[security.compliance]`), constitution synchronization rules for `AGENTS.md` (`<!-- BEGIN CUSTOM INVARIANTS -->`), and `docs/project/SECURITY.md`.

## Problem Statement & Context
Research Area 1 identified in `SPIKE-0259` and `ADR-0022` covers the foundational project directory layout, root governance files, and configuration settings (`SpecOpsConfig` in `src/spec_ops/config/models.py`). Human architects and autonomous agents need an authoritative reference specification detailing every directory path, configuration section, default value, and invariant governing a SpecOps project's root files.

## Detailed Objectives
1. Create `docs/reference/specs/project-topology-and-configuration.md` following Diataxis reference standards.
2. Document the canonical directory layout (`docs/project/{adrs,product,user_stories,backlog}`, `docs/{tutorials,how-to,reference,explanation}`, `docs/.spec-ops/{events,locks,backups,tmp}`, `.worktrees/`).
3. Document every section and key in `specops.toml` mapped to `SpecOpsConfig`, including types, defaults, and architectural layer contracts (`[tool.importlinter]` in `pyproject.toml`).
4. Document `AGENTS.md` constitution structure, custom invariant preservation markers, and `docs/project/SECURITY.md`.
5. Add blackbox verification tests asserting the reference specification exists, covers all `SpecOpsConfig` sections, and builds cleanly via `spec-ops docs build`.

## Definition of Done (Blackbox Frontdoor TDD)
1. `docs/reference/specs/project-topology-and-configuration.md` is authored and linked in `docs/index.md`.
2. Automated tests verify completeness against `SpecOpsConfig` fields and clean documentation build (`uv run spec-ops docs build`).
3. All touched source files strictly under 500 lines (ADR-0002).

## Acceptance Criteria

```gherkin
Scenario: Authoring reference specification for project topology and root configuration
  Given the system is initialized and ready
  When the user executes the workflow for "Authoring reference specification for project topology and root configuration"
  Then observable outputs satisfy public contracts without backdoor tampering
  And no internal invariants are violated.
```

## Mutation Testing Scope
- Target domain module: `src/spec_ops/docs/builder.py`
- Minimum mutation kill score: >=80% under Mutmut (ADR-0009).

## Hypothesis Invariant Properties
- `@given(...)`: Generative property tests asserting configuration and documentation structure invariants across randomized inputs without shrinking failures (ADR-0009).

## Scope & Architectural Invariants
- Target Bounded Context: `docs` (single bounded context)
- Estimated Implementation Diff: <400 lines
- File Length Limit: all touched source files strictly <500 lines (ADR-0002).
