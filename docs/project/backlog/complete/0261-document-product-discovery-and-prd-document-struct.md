---
id: '0261'
title: Document Product Discovery and PRD Document Structure Specifications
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
signed_off_at: '2026-10-16T04:55:19.051982+00:00'
commit_signature_status: SIGNED
persona: Alex (The Agentic Systems Architect)
mutation_scope:
- src/spec_ops/docs
has_signed_commits: true
---

# TASK-0261: Document Product Discovery and PRD Document Structure Specifications

## Summary
Author a comprehensive reference specification document at `docs/reference/specs/product-requirements-documents.md` detailing the structure, YAML frontmatter schema (`PRDFrontmatter`), mandatory Markdown AST sections (`## Who this is for`, `## What the person cannot do today`, `## What good looks like`, `## What this does not do`, `## Checkable Outcomes`, `## Linked User Stories`, `## Implementing Backlog Tasks`), falsifiability lint rules (`PRDLinter`), lifecycle stage directories (`idea/`, `shaped/`, `accepted/`, `shipped/`), and `docs/project/product/REGISTRY.md` table format.

## Problem Statement & Context
Research Area 2 identified in `SPIKE-0259` and `ADR-0022` covers Product Requirements Documents (`docs/project/product/`). Authors and coding agents need a complete specification of what can and cannot be tracked in PRD YAML frontmatter and Markdown bodies, how falsifiability linting rejects subjective adjectives, and how PRDs progress across lifecycle directories.

## Detailed Objectives
1. Create `docs/reference/specs/product-requirements-documents.md` following Diataxis reference standards.
2. Document directory topology (`idea/`, `shaped/`, `accepted/`, `shipped/`), filename convention (`prd-XXXX-<slug>.md`), and ID normalization (`PRD-XXXX`).
3. Document `PRDFrontmatter` fields (`id`, `title`, `status`, `created`, `target_persona`, `component`), strict `extra="forbid"` policy, and allowed status transitions.
4. Document Markdown AST section grammar, checkable outcomes list syntax, forbidden subjective adjectives/phrases (`PRDLinter`), traceability link extraction (`US-XXXX`, `TASK-XXXX`), and `docs/project/product/REGISTRY.md` columns.
5. Verify with blackbox tests and `uv run spec-ops docs build`.

## Definition of Done (Blackbox Frontdoor TDD)
1. `docs/reference/specs/product-requirements-documents.md` is authored and indexed in documentation.
2. Automated tests verify all `PRDFrontmatter` fields and `PRDLinter` rules are documented and `uv run spec-ops docs build` succeeds.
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
- Target domain module: `src/spec_ops/prd/linter.py`
- Minimum mutation kill score: >=80% under Mutmut (ADR-0009).

## Hypothesis Invariant Properties
- `@given(...)`: Generative property tests asserting PRD schema and linter invariants across randomized inputs without shrinking failures (ADR-0009).

## Scope & Architectural Invariants
- Target Bounded Context: `docs` (single bounded context)
- Estimated Implementation Diff: <400 lines
- File Length Limit: all touched source files strictly <500 lines (ADR-0002).
