"""Full-document Markdown AST and YAML Frontmatter Grammar Validator (ADR-0022).

Validates hybrid Markdown+YAML specification documents and pure-Markdown project indexes
against the declarative DocumentGrammar contracts in `spec_ops.core.spec_grammar`.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .ast_parser import FrontmatterDiagnosticError, parse_markdown_document
from .schema_validator import (
    SchemaDiagnosticError,
    detect_document_type,
    validate_frontmatter_dict,
)
from .spec_grammar import DocumentGrammar, get_document_grammar

_FENCE_RE = re.compile(r"^\s*(`{3,}|~{3,})")
_HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*$")
_PRIORITY_ENTRY_RE = re.compile(
    r"^-\s+\*\*(?:TASK|SPIKE)-\d{4}\s+\([^)]+\)\*\*:\s+\[`[^`]+`\]\([^)]+\)"
)


@dataclass(frozen=True)
class HeadingNode:
    """Represents a parsed Markdown heading outside fenced code blocks."""

    level: int
    text: str
    line: int
    raw_line: str


def classify_project_document(
    file_path: Path | str, meta: dict[str, Any] | None = None
) -> str:
    """Classifies any file in `docs/project/` into one of the 9 canonical grammar archetypes."""
    path_obj = Path(file_path)
    name_lower = path_obj.name.lower()
    parts = [p.lower() for p in path_obj.parts]

    if name_lower == "personas.md":
        return "personas"
    if name_lower == "priority.md":
        return "priority"
    if name_lower == "roadmap.md":
        return "roadmap"
    if name_lower == "registry.md":
        return "registry"

    if "user_stories" in parts or name_lower.startswith("us-"):
        return "story"
    if "product" in parts or name_lower.startswith("prd-"):
        return "prd"
    if "adrs" in parts or name_lower.startswith("adr-"):
        return "adr"

    meta_dict = meta or {}
    is_spike_meta = (
        str(meta_dict.get("type", "")).lower() == "spike"
        or str(meta_dict.get("slice_type", "")).lower() == "spike"
        or bool(meta_dict.get("hypothesis"))
    )
    if "spike" in name_lower or is_spike_meta:
        return "spike"

    if "backlog" in parts or name_lower.startswith("task-"):
        return "task"

    return detect_document_type(file_path, meta_dict)


def extract_markdown_headings(content: str) -> list[HeadingNode]:
    """Extracts Markdown headings with 1-based line numbers, skipping YAML frontmatter and code fences."""
    lines = content.splitlines()
    start_idx = 0

    if content.startswith("---"):
        rest = content[3:]
        m = re.search(r"(\r?\n)---[ \t]*(\r?\n|\Z)", rest)
        if m:
            fm_block = content[: 3 + m.end()]
            start_idx = len(fm_block.splitlines())

    headings: list[HeadingNode] = []
    in_fence = False
    fence_marker = ""

    for idx in range(start_idx, len(lines)):
        line = lines[idx]
        fence_match = _FENCE_RE.match(line)
        if fence_match:
            marker = fence_match.group(1)[:3]
            if not in_fence:
                in_fence = True
                fence_marker = marker
            elif marker == fence_marker:
                in_fence = False
                fence_marker = ""
            continue

        if in_fence:
            continue

        h_match = _HEADING_RE.match(line)
        if h_match:
            headings.append(
                HeadingNode(
                    level=len(h_match.group(1)),
                    text=h_match.group(2).strip(),
                    line=idx + 1,
                    raw_line=line,
                )
            )

    return headings


def _validate_sections_and_tables(
    content: str,
    file_lines: list[str],
    str_path: str,
    grammar: DocumentGrammar,
) -> list[SchemaDiagnosticError]:
    """Validates Markdown headings, content grammars, and pipe tables against DocumentGrammar."""
    errors: list[SchemaDiagnosticError] = []
    headings = extract_markdown_headings(content)

    for s_rule in grammar.section_rules:
        pattern = s_rule.pattern or f"^{re.escape(s_rule.heading)}$"
        matched = [
            h
            for h in headings
            if h.level == s_rule.level and re.search(pattern, h.text, re.IGNORECASE)
        ]
        if s_rule.required and not matched:
            errors.append(
                SchemaDiagnosticError(
                    file_path=str_path,
                    line=max(1, len(file_lines)),
                    column=1,
                    message=(
                        f"Missing required Markdown H{s_rule.level} section '{s_rule.heading}' "
                        f"for '{grammar.doc_type}' grammar"
                    ),
                    source_snippet=file_lines[-1] if file_lines else "",
                    hint=(
                        f"Add a level-{s_rule.level} heading matching '{pattern}' ({s_rule.description}). "
                        f"See {grammar.reference_doc}."
                    ),
                )
            )
            continue

        if matched and s_rule.content_grammar == "gherkin":
            if not re.search(r"(?:^\s*Scenario\s*:|^\s*###\s*Scenario\b)", content, re.MULTILINE):
                h_node = matched[0]
                errors.append(
                    SchemaDiagnosticError(
                        file_path=str_path,
                        line=h_node.line,
                        column=1,
                        message=(
                            f"Section '{s_rule.heading}' in '{grammar.doc_type}' must contain at least "
                            "one executable Gherkin 'Scenario:' block"
                        ),
                        source_snippet=h_node.raw_line,
                        hint=f"Include a fenced ```gherkin block with 'Scenario: ...'. See {grammar.reference_doc}.",
                    )
                )

        if matched and s_rule.content_grammar == "priority_list":
            for idx, raw_line in enumerate(file_lines, start=1):
                stripped = raw_line.strip()
                if stripped.startswith("- ") and not _PRIORITY_ENTRY_RE.match(stripped):
                    errors.append(
                        SchemaDiagnosticError(
                            file_path=str_path,
                            line=idx,
                            column=1,
                            message="Malformed priority queue entry in PRIORITY.md",
                            source_snippet=raw_line,
                            hint="Entries must match '- **TASK-XXXX (Status)**: [`slug`](stage/slug.md)'.",
                        )
                    )

    if grammar.table_grammar and grammar.table_grammar.required:
        table_lines = [
            (idx, ln)
            for idx, ln in enumerate(file_lines, start=1)
            if ln.strip().startswith("|")
        ]
        if not table_lines:
            errors.append(
                SchemaDiagnosticError(
                    file_path=str_path,
                    line=max(1, len(file_lines)),
                    column=1,
                    message=f"Missing required Markdown pipe table in '{grammar.doc_type}' document",
                    source_snippet=file_lines[-1] if file_lines else "",
                    hint=f"Include a Markdown table with columns: {', '.join(grammar.table_grammar.columns)}.",
                )
            )
        else:
            header_idx, header_line = table_lines[0]
            header_cells = [c.strip().lower() for c in header_line.strip().strip("|").split("|")]
            for req_col in grammar.table_grammar.columns:
                if req_col.lower() not in header_cells:
                    errors.append(
                        SchemaDiagnosticError(
                            file_path=str_path,
                            line=header_idx,
                            column=1,
                            message=f"Missing required table column '{req_col}' in '{grammar.doc_type}' table header",
                            source_snippet=header_line,
                            hint=f"Required table columns: {', '.join(grammar.table_grammar.columns)}.",
                        )
                    )

    return errors


def validate_document_grammar(
    content: str,
    file_path: Path | str = "",
    doc_type: str | None = None,
) -> list[SchemaDiagnosticError]:
    """Validates a document's YAML frontmatter and Markdown AST structure against its formal grammar."""
    str_path = str(file_path)
    file_lines = content.splitlines()
    has_frontmatter = content.startswith("---")

    prelim_type = doc_type or classify_project_document(str_path)
    grammar = get_document_grammar(prelim_type)
    errors: list[SchemaDiagnosticError] = []

    if grammar.frontmatter_schema.policy == "forbidden":
        if has_frontmatter:
            errors.append(
                SchemaDiagnosticError(
                    file_path=str_path,
                    line=1,
                    column=1,
                    message=(
                        f"YAML frontmatter is forbidden in '{grammar.doc_type}' ({grammar.title}) documents"
                    ),
                    source_snippet=file_lines[0] if file_lines else "---",
                    hint=f"Remove the '---' YAML frontmatter block. See {grammar.reference_doc}.",
                )
            )
        errors.extend(_validate_sections_and_tables(content, file_lines, str_path, grammar))
        return errors

    meta: dict[str, Any] = {}
    if has_frontmatter or grammar.frontmatter_schema.policy == "required":
        try:
            meta, _ = parse_markdown_document(content, file_path=str_path)
        except FrontmatterDiagnosticError as fm_err:
            return [
                SchemaDiagnosticError(
                    file_path=str_path,
                    line=fm_err.line,
                    column=fm_err.column,
                    message=fm_err.message,
                    source_snippet=fm_err.source_snippet,
                    hint=fm_err.hint,
                )
            ]

        resolved_type = doc_type or classify_project_document(str_path, meta)
        grammar = get_document_grammar(resolved_type)

        yaml_text = ""
        if has_frontmatter:
            rest = content[3:]
            m = re.search(r"(\r?\n)---[ \t]*(\r?\n|\Z)", rest)
            if m:
                yaml_text = rest[: m.start()]

        errors.extend(
            validate_frontmatter_dict(meta, grammar.doc_type, str_path, yaml_text, file_lines)
        )

    errors.extend(_validate_sections_and_tables(content, file_lines, str_path, grammar))
    return errors


def is_grammar_audited_file(path: Path) -> bool:
    """Returns True if the Markdown file in `docs/project/` is governed by a formal DocumentGrammar."""
    if path.suffix.lower() != ".md":
        return False
    if path.name.lower() in {"readme.md", "security.md"}:
        return False
    return True


def collect_grammar_files(target: Path) -> list[Path]:
    """Collects all Markdown files subject to full specification grammar validation."""
    if target.is_file():
        return [target] if is_grammar_audited_file(target) else []
    return [p for p in sorted(target.rglob("*.md")) if is_grammar_audited_file(p)]


def validate_project_grammar(
    root_dir: Path, target_path: Path | None = None
) -> tuple[bool, list[SchemaDiagnosticError], int]:
    """Audits all project specification and index files against their formal DocumentGrammar.

    Returns (is_valid, all_errors, total_audited_count).
    """
    target = target_path if target_path is not None else (root_dir / "docs" / "project")
    if not target.exists():
        return True, [], 0

    files = collect_grammar_files(target)
    all_errors: list[SchemaDiagnosticError] = []

    for file_path in files:
        try:
            content = file_path.read_text(encoding="utf-8")
        except OSError as os_err:
            all_errors.append(
                SchemaDiagnosticError(
                    file_path=str(file_path),
                    line=1,
                    column=1,
                    message=f"Could not read file: {os_err}",
                )
            )
            continue
        all_errors.extend(validate_document_grammar(content, file_path=file_path))

    return len(all_errors) == 0, all_errors, len(files)
