"""CLI command handler for schema validation, grammar introspection, and migration."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from ..config.models import SpecOpsConfig
from ..core.grammar_validator import validate_project_grammar
from ..core.migration import migrate_specifications
from ..core.schema_validator import SCHEMA_VERSION, validate_specifications
from ..core.spec_grammar import (
    export_grammar_json_schema,
    get_document_grammar,
    list_document_grammars,
    render_grammar_markdown,
)


def _print_grammar_table(doc_type: str | None) -> None:
    """Prints a structured summary table of the declarative specification grammar."""
    grammars = [get_document_grammar(doc_type)] if doc_type else list_document_grammars()
    print(f"SpecOps Declarative Specification Grammar ({SCHEMA_VERSION})")
    print("=" * 96)
    header = f"{'TYPE':<10} | {'FRONTMATTER':<18} | {'REQUIRED SECTIONS':<36} | {'REFERENCE SPEC'}"
    print(header)
    print("-" * 96)
    for g in grammars:
        fm_policy = f"{g.frontmatter_schema.policy} ({g.frontmatter_schema.extra_fields})"
        req_secs = ", ".join(f"H{s.level}:{s.heading}" for s in g.section_rules if s.required)
        if len(req_secs) > 34:
            req_secs = req_secs[:31] + "..."
        print(f"{g.doc_type:<10} | {fm_policy:<18} | {req_secs:<36} | {g.reference_doc}")
    print("=" * 96)
    if doc_type and len(grammars) == 1:
        g = grammars[0]
        print(f"\nTracked Capabilities ({g.doc_type}):")
        for cap in g.tracked_capabilities:
            print(f"  + {cap}")
        print(f"Forbidden Capabilities ({g.doc_type}):")
        for fcap in g.forbidden_capabilities:
            print(f"  - {fcap}")


def handle_schema_command(args: argparse.Namespace, config: SpecOpsConfig) -> int:
    """Dispatches schema validation, grammar introspection, and migration CLI commands."""
    action = getattr(args, "schema_action", None)
    if not action:
        print("Usage: spec-ops schema {check,validate,grammar,migrate} [options]")
        return 0

    if action == "grammar":
        doc_type = getattr(args, "doc_type", None)
        fmt = getattr(args, "format", "table") or "table"
        try:
            if fmt == "json":
                payload = export_grammar_json_schema(doc_type)
                print(json.dumps(payload, indent=2))
            elif fmt == "markdown":
                print(render_grammar_markdown(doc_type))
            else:
                _print_grammar_table(doc_type)
            return 0
        except KeyError as err:
            print(f"❌ {err.args[0]}")
            return 1

    raw_path = getattr(args, "opt_path", None) or getattr(args, "path", None)
    target = Path(raw_path).resolve() if raw_path else None

    if action in ("check", "validate"):
        if getattr(args, "grammar", False):
            is_valid, errors, count = validate_project_grammar(config.root_dir, target_path=target)
            if is_valid:
                print(
                    f"Grammar Check Passed: All {count} project documents conform to SpecOps specification grammar {SCHEMA_VERSION}"
                )
                return 0
            print(
                f"❌ Grammar Validation Failed: {len(errors)} error(s) detected across {count} project document(s):\n"
            )
            for err in errors:
                print(err.format_error())
                print()
            return 1

        is_valid, errors, _ = validate_specifications(config.root_dir, target_path=target)
        if is_valid:
            print(f"Schema Check Passed: All specification documents conform to schema {SCHEMA_VERSION}")
            return 0

        print(f"❌ Schema Validation Failed: {len(errors)} error(s) detected in specification documents:\n")
        for err in errors:
            print(err.format_error())
            print()
        return 1

    if action == "migrate":
        in_place = getattr(args, "in_place", False)
        mod_count, diff_text, mod_files = migrate_specifications(
            config.root_dir, target_path=target, in_place=in_place
        )

        if mod_count == 0:
            print(f"✨ All specification documents conform to schema {SCHEMA_VERSION}. No migrations required.")
            return 0

        if in_place:
            print(f"✨ Successfully migrated {mod_count} specification document(s) in-place to schema {SCHEMA_VERSION}:")
            for f in mod_files:
                try:
                    rel = f.relative_to(config.root_dir)
                except ValueError:
                    rel = f
                print(f"   ✓ {rel}")
            return 0

        if diff_text:
            print(diff_text, end="")
        return 0

    return 0
