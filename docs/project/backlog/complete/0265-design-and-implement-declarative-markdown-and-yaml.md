---
id: '0265'
title: Design and Implement Declarative Markdown and YAML Specification Grammar Engine
status: Complete
dependencies:
- TASK-0260
- TASK-0261
- TASK-0262
- TASK-0263
- TASK-0264
governing_adrs:
- ADR-0001
- ADR-0002
- ADR-0003
- ADR-0007
- ADR-0009
- ADR-0022
governing_prds:
- PRD-0008
governing_stories:
- US-0134
- US-0135
target_bc: core
signed_off_by: Ty Evans <tyler@poorlythoughtout.com>
signed_off_at: '2026-10-16T05:25:20.212037+00:00'
commit_signature_status: SIGNED
persona: Morgan (The Autonomous Coding Agent) & Alex (The Agentic Systems Architect)
mutation_scope:
- src/spec_ops/core/spec_grammar.py
- src/spec_ops/core/schema_validator.py
has_signed_commits: true
---

# TASK-0265: Design and Implement Declarative Markdown and YAML Specification Grammar Engine

## Summary
Implement the core SpecOps Declarative Specification Grammar & Metamodel Engine (`src/spec_ops/core/spec_grammar.py` and `src/spec_ops/core/grammar_validator.py`, exposed via `spec_ops.core` and `spec-ops schema` CLI commands) as governed by `ADR-0022`. This provides a formal grammar—like JSON Schema, but purpose-built for hybrid Markdown files with YAML frontmatter and directory topology—that declaratively specifies what can and cannot be tracked across all 9 document archetypes in `docs/project/` (`task`, `spike`, `story`, `prd`, `adr`, `personas`, `priority`, `roadmap`, `registry`), reconciles schema drift (`persona`, `outcome_id`, etc. in `schema_validator.py`), exports JSON Schema + Markdown AST grammar manifests (`spec-ops schema grammar`), and validates both frontmatter and Markdown AST sections (`spec-ops schema check --grammar`).

## Problem Statement & Context
Following the research spike (`SPIKE-0259` / `ADR-0022`) and the five reference specifications (`TASK-0260` through `TASK-0264`), SpecOps needs its core programmatic specification grammar package. Currently:
1. `schema_validator.py` only checks YAML frontmatter for 4 document types and is out of sync with active fields synthesized by `DORSynthesizer` and `Task` (e.g. `persona`, `outcome_id`, `completed_at`, `claimed_at`, `heartbeat_at`, `pinned`, `priority_pin`, `expected_lines`, `target_release`).
2. There is no formal grammar model expressing required/optional/forbidden Markdown sections, Gherkin block rules, registry pipe table columns, or `PRIORITY.md` rank syntax.
3. Users and agents cannot run a CLI command to inspect the formal grammar or validate full Markdown+YAML documents against it.

## Detailed Objectives
1. **Declarative Specification Grammar Metamodel (`src/spec_ops/core/spec_grammar.py`)**:
   - Define `FieldRule`, `FrontmatterSchema`, `MarkdownSectionRule`, `TableGrammar`, `DirectoryTopologyRule`, and `DocumentGrammar` dataclasses/models.
   - Define the canonical registry `SPEC_GRAMMARS: dict[str, DocumentGrammar]` covering all 9 SpecOps document archetypes (`task`, `spike`, `story`, `prd`, `adr`, `personas`, `priority`, `roadmap`, `registry`), explicitly declaring what can and cannot be tracked in frontmatter and Markdown sections.
   - Provide `export_grammar_json_schema(doc_type: str | None = None) -> dict[str, Any]` and `render_grammar_markdown(doc_type: str | None = None) -> str`.
2. **Full-Document Grammar Validator & Schema Reconciliation (`src/spec_ops/core/grammar_validator.py` & `src/spec_ops/core/schema_validator.py`)**:
   - Reconcile `TaskFrontmatter` and `UserStoryFrontmatter` in `schema_validator.py` so all legitimate fields used across `docs/project/` (`persona`, `target_persona`, `outcome_id`, `completed_at`, `claimed_at`, `timestamp`, `heartbeat`, `heartbeat_at`, `pinned`, `priority_pin`, `expected_lines`, `target_release`, `unblocked`) are properly typed and validated while still forbidding unknown/hallucinated extra fields (`extra="forbid"`).
   - Implement `validate_document_grammar(content: str, file_path: Path | str = "") -> list[SchemaDiagnosticError]` and `validate_project_grammar(root_dir: Path, target_path: Path | None = None)` verifying YAML frontmatter, Markdown H1/H2 section rules, table schemas, and directory placement.
3. **CLI Frontdoor Integration (`src/spec_ops/cli/parser_ops.py` & `src/spec_ops/cli/schema_handler.py`)**:
   - Add `spec-ops schema grammar [--type <doc_type>] [--format {table,json,markdown}]` to inspect and export the specification grammar.
   - Add `--grammar` flag to `spec-ops schema check` / `spec-ops schema validate` to run full Markdown+YAML grammar validation across `docs/project/`.
4. **Testing (Blackbox Frontdoor TDD, BDD, Hypothesis)**:
   - Executable BDD tests for `US-0134` and `US-0135`.
   - Hypothesis `@given(...)` property tests verifying grammar round-trip introspection and deterministic diagnostic reporting on arbitrary valid/invalid Markdown+YAML documents.

## Definition of Done (Blackbox Frontdoor TDD)
1. `uv run spec-ops schema check` and `uv run spec-ops schema check --grammar` pass with 0 errors across the entire `docs/project/` repository.
2. `uv run spec-ops schema grammar` supports `--format table`, `--format json`, and `--format markdown` and `--type <archetype>`.
3. All unit, BDD, and Hypothesis property tests pass (`uv run pytest`).
4. All touched source files strictly under 500 lines (<400 lines warning threshold) per ADR-0002.

## Acceptance Criteria

```gherkin
Scenario: Inspecting declarative grammar rules for YAML frontmatter and Markdown AST sections
  Given a SpecOps repository with the declarative specification grammar engine
  When the user runs "spec-ops schema grammar --format json"
  Then the output is a valid JSON grammar manifest defining frontmatter rules, markdown sections, and directory topology for all document types

Scenario: Validating what can and cannot be tracked in specification frontmatter and markdown bodies
  Given a specification document with an untracked frontmatter key or missing required markdown section
  When the user runs "spec-ops schema check --grammar" on the document
  Then validation fails with a line-accurate SchemaDiagnosticError explaining what cannot be tracked or which section is missing
```

## Mutation Testing Scope
- Target domain modules: `src/spec_ops/core/spec_grammar.py`, `src/spec_ops/core/grammar_validator.py`, `src/spec_ops/core/schema_validator.py`
- Minimum mutation kill score: >=80% under Mutmut (ADR-0009).

## Hypothesis Invariant Properties
- `@given(...)`: Generative property tests asserting that any document conforming to `DocumentGrammar` passes `validate_document_grammar` with zero errors, and any injected forbidden frontmatter key or removed mandatory H2 section produces a deterministic `SchemaDiagnosticError` (ADR-0009).

## Scope & Architectural Invariants
- Target Bounded Context: `core` (with CLI handler wiring in `cli`)
- Estimated Implementation Diff: <400 lines per file
- File Length Limit: all touched source files strictly <500 lines (ADR-0002).
