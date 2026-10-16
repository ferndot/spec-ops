---
id: '0008'
title: Formal Specification Grammar, Document Metamodel & Project Directory Schema Engine
status: Accepted
created: 2026-10-15
target_persona: Alex (The Agentic Systems Architect) & Morgan (The Autonomous Coding Agent)
component: core
---

# PRD-0008 — Formal Specification Grammar, Document Metamodel & Project Directory Schema Engine

## Who this is for

- **Alex (The Agentic Systems Architect)**: Needs a formal, self-describing grammar and metamodel for `docs/project/` markdown and YAML documents so that directory topology, YAML frontmatter schemas, markdown AST section headers, and index table columns are governed by a single declarative specification package rather than scattered regex heuristics.
- **Morgan (The Autonomous Coding Agent)**: Needs programmatic introspection, structural grammar validation, and machine-readable JSON/Markdown schema definitions for every document type in `docs/project/` (`adrs/`, `product/`, `user_stories/`, `backlog/`, registries, and `specops.toml`) to author zero-drift PMaC artifacts without guessing field names or markdown heading contracts.
- **Riley (The Human IC Developer)**: Needs comprehensive reference specifications under `docs/reference/specs/` documenting every file type, frontmatter field, markdown section contract, and directory convention in a SpecOps project, alongside CLI grammar inspection and validation commands.

## What the person cannot do today

- **Implicit & Fragmented Document Contracts**: While `schema_validator.py` validates basic YAML frontmatter keys for four entity types, the markdown body grammar (required H1/H2 headers, Gherkin `Scenario:` blocks, numbered Checkable Outcomes lists, ADR `Status`/`Context`/`Decision`/`Consequences` sections, `REGISTRY.md` pipe tables, `PRIORITY.md` rank lines, and `PERSONAS.md` archetype sections) is implicitly hardcoded across disparate regexes in `parser.py`, `adr_parser.py`, `prd/linter.py`, `backlog/dor_gate.py`, and `numbering.py`.
- **Missing Reference Specifications for `docs/project/` Areas**: Contributors and external tooling lack authoritative reference documents detailing the exact structure, YAML frontmatter configuration, markdown AST rules, lifecycle directory transitions, and relational invariants for each research area of `docs/project/`.
- **No Declarative Markdown+YAML Grammar Engine**: There is no unified specification grammar package ("JSON Schema for Markdown with YAML frontmatter and directory topology") that formally defines what can and cannot be tracked in SpecOps files, exports JSON Schema / Markdown grammar manifests, and validates both frontmatter and markdown AST structure against a single canonical metamodel.

## What good looks like

1. **Empirical Research & Taxonomy of `docs/project/` Areas**:
   - An initial architectural spike audits all files, directory structures, parsers, validators, and configuration touchpoints across `docs/project/` and `specops.toml`, establishing the canonical taxonomy of research areas and graduating an ADR for the formal specification grammar architecture.
2. **Comprehensive Reference Documentation per Research Area**:
   - Dedicated reference documents in `docs/reference/specs/` thoroughly specifying the document structures, YAML frontmatter schemas, markdown body grammars, lifecycle directories, and configuration rules for:
     1. Project Topology, Root Governance & Configuration (`specops.toml`, `AGENTS.md`, `SECURITY.md`, `.spec-ops/`, and directory layout).
     2. Product Discovery & PRD Specifications (`docs/project/product/` across `idea/`, `shaped/`, `accepted/`, `shipped/`, and `REGISTRY.md`).
     3. Personas & Executable BDD User Story Specifications (`docs/project/user_stories/PERSONAS.md`, `accepted/`, and `REGISTRY.md`).
     4. Architectural Decision Records & Evolution Lineage (`docs/project/adrs/accepted/`, `proposed/`, and `REGISTRY.md`).
     5. Backlog Tasks, Spikes, Priority Queue & Roadmap (`docs/project/backlog/proposed/`, `refined/`, `complete/`, `PRIORITY.md`, `ROADMAP.md`, and `README.md`).
3. **Formal Specification Grammar & Core `spec` Package (`src/spec_ops/spec/`)**:
   - A dedicated bounded context `src/spec_ops/spec/` (the SpecOps Formal Document Grammar & Metamodel Engine) defining declarative `DocumentGrammar`, `FrontmatterSchema`, `MarkdownSectionRule`, `TableGrammar`, and `DirectoryTopologyRule` models.
   - Full structural validation verifying YAML frontmatter, Markdown H1/H2 section ordering and content patterns (e.g., Gherkin blocks, checkable outcomes, registry tables), and file placement within `docs/project/`.
   - First-class CLI integration (`spec-ops schema grammar`, `spec-ops schema export`, `spec-ops schema check --grammar`) enabling human architects and coding agents to inspect the grammar, export JSON Schema + Markdown AST descriptors, and validate any project file or directory against the formal specification grammar.

## What this does not do

- It does not replace standard Markdown or YAML syntax with a proprietary binary file format; all specifications remain human-readable Markdown and YAML files in git.
- It does not break backward compatibility with existing `spec-ops schema check` frontmatter validation workflows.

## Checkable Outcomes

1. Executing the research spike audits all `docs/project/` document classes and graduates an accepted ADR defining the formal Markdown+YAML specification grammar metamodel and `spec_ops.spec` bounded context architecture.
2. Five comprehensive reference specification documents exist under `docs/reference/specs/` covering project topology/configuration, PRDs, personas/user stories, ADRs, and backlog tasks/queues, and `uv run spec-ops docs build` compiles them with zero warnings.
3. Importing `spec_ops.spec` provides declarative grammar definitions for all SpecOps document types (Task, Spike, UserStory, PRD, ADR, PersonasIndex, PriorityQueue, Roadmap, RegistryTable) including frontmatter field rules, allowed/forbidden extra keys, required markdown sections, and directory path patterns.
4. Running `uv run spec-ops schema grammar` outputs the formal document grammar specification (in terminal table, Markdown, or JSON Schema format) describing what can and cannot be tracked across every file type in `docs/project/`.
5. Running `uv run spec-ops schema check --grammar` validates both YAML frontmatter and Markdown AST section/table grammar across `docs/project/` and returns line-accurate `SchemaDiagnosticError` entries when mandatory markdown sections, Gherkin blocks, or frontmatter constraints are violated.

## Linked User Stories

- `US-0133`
- `US-0134`
- `US-0135`

## Implementing Backlog Tasks

- `TASK-0259`
- `TASK-0260`
- `TASK-0261`
- `TASK-0262`
- `TASK-0263`
- `TASK-0264`
- `TASK-0265`
