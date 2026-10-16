---
id: '0135'
title: "CLI Specification Grammar Inspection and Full-Document Structural Validation"
status: Accepted
created: 2026-10-15
persona: "Riley"
target_bc: "cli"
feature: "FEAT-SPEC-03"
governing_prd: "PRD-0008"
scenarios:
  - "Running spec-ops schema grammar to inspect document structure contracts"
  - "Running spec-ops schema check --grammar to validate frontmatter and markdown section rules across docs/project"
---

# US-0135 — CLI Specification Grammar Inspection and Full-Document Structural Validation

## Governing PRD
- [`PRD-0008: Formal Specification Grammar, Document Metamodel & Project Directory Schema Engine`](../../product/accepted/prd-0008-formal-specification-grammar--document-metamo.md)

## User Story

**As an** Riley,
**I want** an autonomous capability to execute "CLI Specification Grammar Inspection and Full-Document Structural Validation",
**So that** business outcomes are delivered reliably across the cli bounded context.

## Acceptance Criteria

```gherkin
Scenario: Running spec-ops schema grammar to inspect document structure contracts
  Given the system is initialized and ready
  When the user executes the workflow for "Running spec-ops schema grammar to inspect document structure contracts"
  Then observable outputs satisfy public contracts without backdoor tampering.
```

```gherkin
Scenario: Running spec-ops schema check --grammar to validate frontmatter and markdown section rules across docs/project
  Given the system is initialized and ready
  When the user executes the workflow for "Running spec-ops schema check --grammar to validate frontmatter and markdown section rules across docs/project"
  Then observable outputs satisfy public contracts without backdoor tampering.
```
