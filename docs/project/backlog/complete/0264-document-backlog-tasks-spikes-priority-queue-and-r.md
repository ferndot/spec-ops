---
id: '0264'
title: Document Backlog Tasks, Spikes, Priority Queue, and Roadmap Specifications
status: Complete
governing_adrs:
- ADR-0001
- ADR-0005
- ADR-0008
- ADR-0022
governing_prds:
- PRD-0008
governing_stories:
- US-0133
target_bc: docs
signed_off_by: Ty Evans <tyler@poorlythoughtout.com>
signed_off_at: '2026-10-16T04:55:21.463446+00:00'
commit_signature_status: SIGNED
persona: Alex (The Agentic Systems Architect)
mutation_scope:
- src/spec_ops/backlog
has_signed_commits: true
---

# TASK-0264: Document Backlog Tasks, Spikes, Priority Queue, and Roadmap Specifications

## Summary
Author a comprehensive reference specification document at `docs/reference/specs/backlog-tasks-and-queues.md` detailing the structure, configuration, and lifecycle grammar of `docs/project/backlog/` across `proposed/`, `refined/`, and `complete/`, including `TaskFrontmatter` (all 28+ fields, spike fields, dual-custody sign-off fields, `blocker` object, `failure_history` entries, deprecated legacy field mappings), required Definition of Ready (DoR) Markdown sections, `PRIORITY.md` sequential ranking grammar, `ROADMAP.md` milestone horizon format, and `README.md`.

## Problem Statement & Context
Research Area 5 identified in `SPIKE-0259` and `ADR-0022` covers Backlog Tasks, Architectural Spikes, the Priority Queue (`PRIORITY.md`), and the Roadmap (`ROADMAP.md`). Task files have the richest metadata contract in SpecOps (governing traceability links, worker lease claims, cryptographic commit signature flags, dual-custody human sign-off, blocker sub-objects, anti-loop failure history, and 7 DoR gate sections). Documenting this specification completely is essential for both human leads and coding agents.

## Detailed Objectives
1. Create `docs/reference/specs/backlog-tasks-and-queues.md` following Diataxis reference standards.
2. Document directory lifecycle stages (`proposed/`, `refined/`, `complete/`), folder-based status precedence in `parse_task`, filename conventions (`XXXX-<slug>.md` and `XXXX-spike-<slug>.md`), and strict worktree backlog isolation (ADR-0005).
3. Document all `TaskFrontmatter` and `Task` model fields (core identity, traceability lists, worker claim/lease heartbeats, spike `hypothesis`/`timebox`, dual-custody `signed_off_by`/`signed_off_at`/`has_signed_commits`/`commit_signature_status`, nested `BlockerInfo` schema, `failure_history` list, and deprecated legacy field hints).
4. Document the 7 Definition of Ready (DoR) Markdown body sections (`## Summary`, `## Problem Statement & Context`, `## Definition of Done`, `## Acceptance Criteria`, `## Mutation Testing Scope`, `## Hypothesis Invariant Properties`, `## Scope & Architectural Invariants`), `PRIORITY.md` entry syntax (`- **TASK-XXXX (<Status>)**: [\`<stem>\`](<folder>/<filename>)`), and `ROADMAP.md` milestone sections.
5. Verify with blackbox tests and `uv run spec-ops docs build`.

## Definition of Done (Blackbox Frontdoor TDD)
1. `docs/reference/specs/backlog-tasks-and-queues.md` is authored and indexed in documentation.
2. Automated tests verify all `TaskFrontmatter` fields, DoR rules, and `PRIORITY.md` grammar rules are documented and `uv run spec-ops docs build` succeeds.
3. All touched source files strictly under 500 lines (ADR-0002).

## Acceptance Criteria

```gherkin
Scenario: Authoring reference specifications for PRDs personas user stories ADRs and backlog queues
  Given the system is initialized and ready
  When the user executes the workflow for "Authoring reference specifications for PRDs personas user stories ADRs and backlog queues"
  Then observable outputs satisfy public contracts without backdoor tampering
  And no internal invariants are violated.
```

## Mutation Testing Scope
- Target domain module: `src/spec_ops/backlog/dor_gate.py`
- Minimum mutation kill score: >=80% under Mutmut (ADR-0009).

## Hypothesis Invariant Properties
- `@given(...)`: Generative property tests asserting task serialization and DoR validation invariants across randomized inputs without shrinking failures (ADR-0009).

## Scope & Architectural Invariants
- Target Bounded Context: `docs` (single bounded context)
- Estimated Implementation Diff: <400 lines
- File Length Limit: all touched source files strictly <500 lines (ADR-0002).
