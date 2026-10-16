"""Blackbox Frontdoor TDD, BDD (US-0134, US-0135), and Hypothesis Property Tests
for the Declarative Markdown+YAML Specification Grammar Engine (TASK-0265, ADR-0022).
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from spec_ops.cli.main import build_parser
from spec_ops.cli.schema_handler import handle_schema_command
from spec_ops.config.models import SpecOpsConfig
from spec_ops.core import (
    GRAMMAR_VERSION,
    SPEC_GRAMMARS,
    DocumentGrammar,
    classify_project_document,
    export_grammar_json_schema,
    extract_markdown_headings,
    get_document_grammar,
    list_document_grammars,
    render_grammar_markdown,
    validate_document_grammar,
    validate_project_grammar,
)


# ---------------------------------------------------------------------------
# 1. Blackbox Public API & Metamodel Introspection Tests (US-0134)
# ---------------------------------------------------------------------------


def test_inspecting_declarative_grammar_rules_for_yaml_frontmatter_and_markdown_ast_sections():
    expected_types = {
        "task",
        "spike",
        "story",
        "prd",
        "adr",
        "personas",
        "priority",
        "roadmap",
        "registry",
    }
    assert set(SPEC_GRAMMARS.keys()) == expected_types
    grammars = list_document_grammars()
    assert len(grammars) == 9

    for g in grammars:
        assert isinstance(g, DocumentGrammar)
        assert g.doc_type in expected_types
        assert g.title
        assert g.research_area
        assert g.reference_doc.startswith("docs/reference/specs/")
        assert g.directory_rule.allowed_dirs
        assert g.directory_rule.filename_pattern
        assert g.frontmatter_schema.policy in ("required", "optional", "forbidden")
        assert g.frontmatter_schema.extra_fields in ("forbid", "allow")
        assert len(g.section_rules) >= 1
        assert len(g.tracked_capabilities) >= 1
        assert len(g.forbidden_capabilities) >= 1

        d = g.to_dict()
        assert d["doc_type"] == g.doc_type
        js = g.to_json_schema()
        assert js["doc_type"] == g.doc_type
        assert js["grammar_version"] == GRAMMAR_VERSION
        assert "frontmatter" in js
        assert "markdown_ast" in js
        assert "governance" in js


def test_validating_what_can_and_cannot_be_tracked_in_specification_frontmatter_and_markdown_bodies():
    task_g = get_document_grammar("TASK")
    assert task_g.doc_type == "task"
    assert task_g.frontmatter_schema.policy == "required"
    assert task_g.frontmatter_schema.extra_fields == "forbid"
    field_names = {f.name for f in task_g.frontmatter_schema.fields}
    assert {"id", "title", "status", "target_bc", "persona", "mutation_scope"} <= field_names

    story_g = get_document_grammar("story")
    story_fields = {f.name for f in story_g.frontmatter_schema.fields}
    assert "outcome_id" in story_fields

    with pytest.raises(KeyError, match="Unknown document grammar type"):
        get_document_grammar("nonexistent_type")


def test_exporting_machinereadable_json_schema_and_markdown_grammar_descriptors():
    full_catalog = export_grammar_json_schema()
    assert "document_types" in full_catalog
    assert len(full_catalog["document_types"]) == 9

    single_schema = export_grammar_json_schema("prd")
    assert single_schema["doc_type"] == "prd"
    assert "target_persona" in single_schema["frontmatter"]["properties"]

    md_all = render_grammar_markdown()
    assert "# SpecOps Declarative Specification Grammar" in md_all
    assert "## `task` — Backlog Task Specification" in md_all
    assert "## `priority` — Sequential Backlog Priority Queue (PRIORITY.md)" in md_all

    md_single = render_grammar_markdown("story")
    assert "## `story` — Executable BDD User Story Specification" in md_single
    assert "## `task`" not in md_single


def test_research_spike_cataloguing_all_docsproject_document_classes_and_graduating_specification_grammar_adr():
    repo_root = Path(__file__).resolve().parents[1]
    adr_path = (
        repo_root
        / "docs/project/adrs/accepted/adr-0022-declarative-markdown-and-yaml-specification-grammar-and-document-metamodel.md"
    )
    assert adr_path.exists()
    assert "SPIKE-0259" in adr_path.read_text(encoding="utf-8")


def test_authoring_reference_specification_for_project_topology_and_root_configuration():
    repo_root = Path(__file__).resolve().parents[1]
    spec_path = repo_root / "docs/reference/specs/project-topology-and-configuration.md"
    assert spec_path.exists()
    assert "specops.toml" in spec_path.read_text(encoding="utf-8")


def test_authoring_reference_specifications_for_prds_personas_user_stories_adrs_and_backlog_queues():
    repo_root = Path(__file__).resolve().parents[1]
    for g in list_document_grammars():
        assert (repo_root / g.reference_doc).exists()


# ---------------------------------------------------------------------------
# 2. Full-Document Grammar Validator & Classification Tests (US-0134 & US-0135)
# ---------------------------------------------------------------------------


def test_classify_project_document_all_archetypes():
    assert classify_project_document("docs/project/user_stories/PERSONAS.md") == "personas"
    assert classify_project_document("docs/project/backlog/PRIORITY.md") == "priority"
    assert classify_project_document("docs/project/backlog/ROADMAP.md") == "roadmap"
    assert classify_project_document("docs/project/product/REGISTRY.md") == "registry"
    assert classify_project_document("docs/project/user_stories/accepted/us-0134-test.md") == "story"
    assert classify_project_document("docs/project/product/accepted/prd-0008-test.md") == "prd"
    assert classify_project_document("docs/project/adrs/accepted/adr-0022-test.md") == "adr"
    assert classify_project_document("docs/project/backlog/complete/0259-spike-test.md") == "spike"
    assert classify_project_document("docs/project/backlog/refined/0265-task.md", {"hypothesis": "Q?"}) == "spike"
    assert classify_project_document("docs/project/backlog/refined/0265-task.md") == "task"


def test_extract_markdown_headings_ignores_frontmatter_and_code_fences():
    doc = (
        "---\n"
        "id: '0001'\n"
        "# comment in yaml\n"
        "---\n\n"
        "# Main Title\n\n"
        "```python\n"
        "# Not a heading inside code fence\n"
        "## Also not a heading\n"
        "```\n\n"
        "## Real Section\n"
    )
    headings = extract_markdown_headings(doc)
    assert len(headings) == 2
    assert headings[0].level == 1
    assert headings[0].text == "Main Title"
    assert headings[1].level == 2
    assert headings[1].text == "Real Section"


def test_validate_document_grammar_catches_structural_violations():
    # 1. Forbidden frontmatter in PRIORITY.md
    bad_priority = "---\nid: '1'\n---\n# Backlog Priority Index\n"
    errs = validate_document_grammar(bad_priority, "docs/project/backlog/PRIORITY.md")
    assert any("YAML frontmatter is forbidden in 'priority'" in e.message for e in errs)

    # 2. Malformed priority entry in PRIORITY.md
    bad_prio_line = "# Backlog Priority Index\n\n- bad entry without task id\n"
    errs = validate_document_grammar(bad_prio_line, "docs/project/backlog/PRIORITY.md")
    assert any("Malformed priority queue entry" in e.message for e in errs)

    # 3. Story missing Gherkin Scenario block
    bad_story = (
        "---\n"
        "id: '0134'\n"
        "title: Story Title\n"
        "status: Accepted\n"
        "persona: Morgan\n"
        "governing_prd: PRD-0008\n"
        "---\n\n"
        "# US-0134 — Story Title\n\n"
        "## Governing PRD\n- PRD-0008\n\n"
        "## User Story\nAs a Morgan...\n\n"
        "## Acceptance Criteria\nNo scenario block here.\n"
    )
    errs = validate_document_grammar(bad_story, "docs/project/user_stories/accepted/us-0134.md")
    assert any("must contain at least one executable Gherkin 'Scenario:' block" in e.message for e in errs)

    # 4. REGISTRY.md missing table or required column
    bad_reg_no_table = "# PRD Registry\n\nNo table at all.\n"
    errs = validate_document_grammar(bad_reg_no_table, "docs/project/product/REGISTRY.md")
    assert any("Missing required Markdown pipe table" in e.message for e in errs)

    bad_reg_cols = "# PRD Registry\n\n| ID | Name |\n|---|---|\n| PRD-0001 | Foo |\n"
    errs = validate_document_grammar(bad_reg_cols, "docs/project/product/REGISTRY.md")
    assert any("Missing required table column 'Title'" in e.message for e in errs)


# ---------------------------------------------------------------------------
# 3. CLI Frontdoor & BDD Scenario Tests (US-0134 & US-0135)
# ---------------------------------------------------------------------------


def test_running_specops_schema_grammar_to_inspect_document_structure_contracts(tmp_path: Path, capsys):
    """BDD Scenario 1 for US-0135 via CLI parser and handler frontdoor."""
    parser = build_parser()
    cfg = SpecOpsConfig(root_dir=tmp_path)

    args_table = parser.parse_args(["schema", "grammar", "--type", "task", "--format", "table"])
    assert handle_schema_command(args_table, cfg) == 0
    out_table = capsys.readouterr().out
    assert "SpecOps Declarative Specification Grammar" in out_table
    assert "Tracked Capabilities (task):" in out_table

    args_json = parser.parse_args(["schema", "grammar", "--format", "json"])
    assert handle_schema_command(args_json, cfg) == 0
    parsed_json = json.loads(capsys.readouterr().out)
    assert "document_types" in parsed_json
    assert "task" in parsed_json["document_types"]

    args_md = parser.parse_args(["schema", "grammar", "--type", "prd", "--format", "markdown"])
    assert handle_schema_command(args_md, cfg) == 0
    assert "## `prd` — Product Requirements Document" in capsys.readouterr().out

    args_bad = argparse.Namespace(schema_action="grammar", doc_type="unknown", format="table")
    assert handle_schema_command(args_bad, cfg) == 1
    assert "Unknown document grammar type" in capsys.readouterr().out


def test_running_specops_schema_check_grammar_to_validate_frontmatter_and_markdown_section_rules_across_docsproject(
    tmp_path: Path, capsys
):
    """BDD Scenario 2 for US-0135: running spec-ops schema check --grammar across docs/project."""
    parser = build_parser()
    cfg = SpecOpsConfig(root_dir=tmp_path)

    backlog_dir = tmp_path / "docs" / "project" / "backlog" / "refined"
    backlog_dir.mkdir(parents=True)
    task_file = backlog_dir / "0001-sample-task.md"
    task_file.write_text(
        "---\n"
        "id: '0001'\n"
        "title: Sample Task\n"
        "status: Refined\n"
        "target_bc: core\n"
        "persona: Morgan\n"
        "governing_adrs: ['ADR-0001']\n"
        "---\n\n"
        "# TASK-0001: Sample Task\n\n"
        "## Summary\nValid task summary.\n",
        encoding="utf-8",
    )

    args_check = parser.parse_args(["schema", "check", "--grammar"])
    assert handle_schema_command(args_check, cfg) == 0
    assert "Grammar Check Passed: All 1 project documents conform" in capsys.readouterr().out

    task_file.write_text(
        "---\n"
        "id: '0001'\n"
        "title: Sample Task\n"
        "status: Refined\n"
        "target_bc: core\n"
        "---\n\n"
        "# TASK-0001: Sample Task\n",
        encoding="utf-8",
    )
    assert handle_schema_command(args_check, cfg) == 1
    err_out = capsys.readouterr().out
    assert "Grammar Validation Failed" in err_out
    assert "Missing required Markdown H2 section 'Summary'" in err_out


def test_real_repository_passes_full_project_grammar_audit():
    """Verifies that the entire real docs/project/ directory conforms to the grammar."""
    repo_root = Path(__file__).resolve().parents[1]
    is_valid, errors, count = validate_project_grammar(repo_root)
    assert is_valid is True, f"Grammar errors found: {[e.format_error() for e in errors]}"
    assert count >= 400


# ---------------------------------------------------------------------------
# 4. Hypothesis Generative Property Tests (ADR-0009)
# ---------------------------------------------------------------------------

_SAFE_TEXT = st.text(
    alphabet=st.characters(whitelist_categories=("Lu", "Ll", "Nd"), whitelist_characters=" -_"),
    min_size=3,
    max_size=30,
).map(str.strip).filter(lambda s: len(s) >= 3)

_FORBIDDEN_KEYS = st.sampled_from(
    [
        "hallucinated_key",
        "sprint_points",
        "jira_ticket",
        "secret_token",
        "untracked_metadata",
        "custom_owner",
    ]
)


@given(title=_SAFE_TEXT, summary=_SAFE_TEXT, persona=_SAFE_TEXT)
@settings(max_examples=25)
def test_property_valid_synthesized_task_and_adr_always_pass_grammar(
    title: str, summary: str, persona: str
):
    """Property 1: Valid synthesized documents conforming to DocumentGrammar pass with 0 errors."""
    task_doc = (
        f"---\n"
        f"id: '0265'\n"
        f"title: '{title}'\n"
        f"status: Refined\n"
        f"target_bc: core\n"
        f"persona: '{persona}'\n"
        f"---\n\n"
        f"# TASK-0265: {title}\n\n"
        f"## Summary\n{summary}\n"
    )
    assert validate_document_grammar(task_doc, "docs/project/backlog/refined/0265-test.md") == []

    adr_doc = (
        f"# ADR-0022: {title}\n\n"
        f"## Status\nAccepted\n\n"
        f"## Context\n{summary}\n\n"
        f"## Decision\n{summary}\n\n"
        f"## Consequences\n- Good outcome\n"
    )
    assert validate_document_grammar(adr_doc, "docs/project/adrs/accepted/adr-0022-test.md") == []


@given(bad_key=_FORBIDDEN_KEYS, val=_SAFE_TEXT)
@settings(max_examples=20)
def test_property_forbidden_extra_frontmatter_key_always_rejected(bad_key: str, val: str):
    """Property 2: Injecting any untracked YAML key into a forbid-policy archetype produces a diagnostic."""
    task_doc = (
        f"---\n"
        f"id: '0265'\n"
        f"title: Valid Title\n"
        f"status: Refined\n"
        f"target_bc: core\n"
        f"{bad_key}: '{val}'\n"
        f"---\n\n"
        f"## Summary\nBody text.\n"
    )
    errs = validate_document_grammar(task_doc, "docs/project/backlog/refined/0265-test.md")
    assert len(errs) >= 1
    assert any(bad_key in e.message for e in errs)


@given(
    index_file=st.sampled_from(
        [
            "docs/project/user_stories/PERSONAS.md",
            "docs/project/backlog/PRIORITY.md",
            "docs/project/backlog/ROADMAP.md",
            "docs/project/product/REGISTRY.md",
        ]
    )
)
@settings(max_examples=10)
def test_property_forbidden_frontmatter_on_index_archetypes_always_rejected(index_file: str):
    """Property 3: Adding YAML frontmatter to any pure-Markdown index archetype is deterministically rejected."""
    doc = "---\nid: '9999'\ntitle: Illegal Frontmatter\n---\n\n# Heading\n"
    errs = validate_document_grammar(doc, index_file)
    assert len(errs) >= 1
    assert any("YAML frontmatter is forbidden" in e.message for e in errs)
