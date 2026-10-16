---
id: '0022'
title: Declarative Markdown and YAML Specification Grammar and Document Metamodel
status: Accepted
domain: Architecture
---

# ADR-0022: Declarative Markdown and YAML Specification Grammar and Document Metamodel

## Status
Accepted

## Context
Exploratory architectural spike `SPIKE-0259` investigated the hypothesis:
"What are the distinct document research areas in `docs/project/`, their file structures, YAML frontmatter schemas, markdown AST conventions, and configuration touchpoints?"

Empirical benchmark findings from `SPIKE-0259`:
- `p95 latency = 641.47ms` across 5 research areas (7 personas, 8 PRDs, 135 stories, 21 ADRs, 253 tasks/spikes).
- SpecOps project documents fall into **5 canonical research areas** and **9 document archetypes**:
  1. **Area 1 — Project Topology, Root Governance & Configuration**: `specops.toml`, `AGENTS.md`, `docs/project/SECURITY.md`, and `docs/.spec-ops/` runtime state.
  2. **Area 2 — Product Discovery & PRD Specifications**: `docs/project/product/{idea,shaped,accepted,shipped}/prd-XXXX-*.md` and `docs/project/product/REGISTRY.md`.
  3. **Area 3 — Personas & Executable BDD User Story Specifications**: `docs/project/user_stories/PERSONAS.md`, `docs/project/user_stories/accepted/us-XXXX-*.md`, and `docs/project/user_stories/REGISTRY.md`.
  4. **Area 4 — Architectural Decision Records & Evolution Lineage**: `docs/project/adrs/{proposed,accepted}/adr-XXXX-*.md` and `docs/project/adrs/REGISTRY.md`.
  5. **Area 5 — Backlog Tasks, Spikes, Priority Queue & Roadmap**: `docs/project/backlog/{proposed,refined,complete}/XXXX-*.md`, `PRIORITY.md`, `ROADMAP.md`, and `README.md`.
- Previously, frontmatter validation (`schema_validator.py`) only checked top-level YAML keys for 4 types (`task`, `story`, `prd`, `adr`), while Markdown body sections (`## Who this is for`, `## Checkable Outcomes`, Gherkin `Scenario:` blocks, ADR `## Status`/`## Context`/`## Decision`/`## Consequences`, `PERSONAS.md` H2 archetypes, `PRIORITY.md` rank lines, and `REGISTRY.md` pipe tables) were implicitly scattered across regexes in `parser.py`, `prd/linter.py`, `backlog/dor_gate.py`, and `numbering.py`.

## Decision
We adopt a formal **Declarative Markdown+YAML Specification Grammar & Metamodel** (`spec_ops.spec` / `core` grammar engine) based on empirical findings from `SPIKE-0259`:
1. **Five Reference Specification Guides (`docs/reference/specs/`)**:
   - Every research area in `docs/project/` is formally documented in its own reference specification under `docs/reference/specs/`.
2. **Declarative Document Grammar Metamodel (`DocumentGrammar`)**:
   - Analogous to JSON Schema for hybrid Markdown+YAML files, each document archetype is described by a `DocumentGrammar` contract comprising:
     - `doc_type` and `title`: Canonical identifier (`task`, `spike`, `story`, `prd`, `adr`, `personas`, `priority`, `roadmap`, `registry`).
     - `directory_rule` (`DirectoryTopologyRule`): Allowed directory globs, filename regex patterns, and lifecycle stage folders.
     - `frontmatter_schema` (`FrontmatterSchema`): Whether YAML frontmatter is required, optional, or forbidden; allowed/required fields with types and descriptions; whether extra keys are forbidden (`extra="forbid"`) or allowed; deprecated legacy field mappings.
     - `section_rules` (`list[MarkdownSectionRule]`): Required and optional Markdown headings (`# H1` / `## H2`), heading regex patterns, ordering constraints, and body content grammars (e.g., Gherkin `Scenario:` blocks, numbered/bulleted outcome lists, bold narrative clauses, or Markdown pipe tables).
3. **Unified Validation & Export (`spec-ops schema`)**:
   - The core specification grammar package validates both YAML frontmatter and Markdown AST body structure, explains what can and cannot be tracked in each file type, and exports machine-readable JSON Schema + Markdown grammar specifications via `spec-ops schema grammar` and `spec-ops schema check --grammar`.

## Consequences
- **Positive**: Unifies frontmatter validation, markdown section linting, and directory topology rules under one self-describing specification grammar; enables zero-drift agent authoring and instant schema introspection.
- **Negative**: Requires keeping declarative grammar rules synchronized with reference documentation in `docs/reference/specs/`.
