---
id: '0263'
title: Document Architectural Decision Records and Evolution Lineage Specifications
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
signed_off_at: '2026-10-16T04:55:20.683933+00:00'
commit_signature_status: SIGNED
persona: Alex (The Agentic Systems Architect)
mutation_scope:
- src/spec_ops/adrs
has_signed_commits: true
---

# TASK-0263: Document Architectural Decision Records and Evolution Lineage Specifications

## Summary
Author a comprehensive reference specification document at `docs/reference/specs/architectural-decision-records.md` detailing the structure, hybrid YAML frontmatter + Markdown section grammar (`ADRFrontmatter` and `# ADR-XXXX: <Title>`, `## Status`, `## Context`, `## Decision`, `## Consequences`), lifecycle folders (`proposed/`, `accepted/`), supersession vs. non-destructive amendment lineage (`supersedes`/`superseded_by` vs. `amends`/`amended_by`), cycle detection invariants, and `docs/project/adrs/REGISTRY.md` table format.

## Problem Statement & Context
Research Area 4 identified in `SPIKE-0259` and `ADR-0022` covers Architectural Decision Records (`docs/project/adrs/`). Unlike other PMaC documents, ADRs support both pure Markdown format and YAML frontmatter format, plus bidirectional lineage tracking for both full supersession and incremental amendments (`TASK-0253`/`TASK-0254`). This dual grammar and lineage state machine must be formally specified.

## Detailed Objectives
1. Create `docs/reference/specs/architectural-decision-records.md` following Diataxis reference standards.
2. Document directory layout (`docs/project/adrs/proposed/`, `docs/project/adrs/accepted/`), filename convention (`adr-XXXX-<slug>.md`), and numbering uniqueness rules.
3. Document `ADRFrontmatter` fields (`id`, `title`, `status`, `domain`, `supersedes`, `superseded_by`, `amends`, `amended_by`) and how `parse_adr` reconciles frontmatter metadata with Markdown `# ADR-XXXX: <Title>` and `## Status` / `## Context` / `## Decision` / `## Consequences` sections.
4. Document the evolution state machine (Supersession vs. Amendment), DAG cycle prevention (`CircularAmendmentError`), DoR gate interaction, and `docs/project/adrs/REGISTRY.md` columns.
5. Verify with blackbox tests and `uv run spec-ops docs build`.

## Definition of Done (Blackbox Frontdoor TDD)
1. `docs/reference/specs/architectural-decision-records.md` is authored and indexed in documentation.
2. Automated tests verify all `ADRFrontmatter` and `parse_adr` grammar rules are documented and `uv run spec-ops docs build` succeeds.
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
- Target domain module: `src/spec_ops/adrs/amend.py`
- Minimum mutation kill score: >=80% under Mutmut (ADR-0009).

## Hypothesis Invariant Properties
- `@given(...)`: Generative property tests asserting ADR parsing and amendment cycle invariants across randomized inputs without shrinking failures (ADR-0009).

## Scope & Architectural Invariants
- Target Bounded Context: `docs` (single bounded context)
- Estimated Implementation Diff: <400 lines
- File Length Limit: all touched source files strictly <500 lines (ADR-0002).
