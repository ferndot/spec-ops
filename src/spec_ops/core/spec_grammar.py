"""Declarative Markdown and YAML Specification Grammar and Document Metamodel (ADR-0022).

Defines the formal grammar—like JSON Schema, but purpose-built for hybrid Markdown files
with YAML frontmatter, AST section hierarchies, table schemas, and directory topology—that
declaratively specifies what can and cannot be tracked across all 9 SpecOps document archetypes.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any

from pydantic import BaseModel

from .schema_validator import (
    LEGACY_FIELD_HINTS,
    SCHEMA_VERSION,
    ADRFrontmatter,
    PRDFrontmatter,
    TaskFrontmatter,
    UserStoryFrontmatter,
)

GRAMMAR_VERSION = "2.0.0"


@dataclass(frozen=True)
class FieldRule:
    """Declarative rule for a YAML frontmatter key."""

    name: str
    field_type: str
    required: bool = False
    default: Any = None
    description: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {"name": self.name, "type": self.field_type, "required": self.required, "default": self.default, "description": self.description}


@dataclass(frozen=True)
class FrontmatterSchema:
    """YAML frontmatter grammar contract for a document archetype."""

    policy: str  # "required" | "optional" | "forbidden"
    extra_fields: str  # "forbid" | "allow"
    fields: list[FieldRule] = field(default_factory=list)
    deprecated_fields: dict[str, str] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "policy": self.policy, "extra_fields": self.extra_fields,
            "required_fields": [f.name for f in self.fields if f.required],
            "allowed_fields": [f.to_dict() for f in self.fields],
            "deprecated_fields": dict(self.deprecated_fields),
        }


@dataclass(frozen=True)
class MarkdownSectionRule:
    """Declarative rule for a Markdown heading section and its body grammar."""

    heading: str
    level: int = 2
    required: bool = True
    pattern: str = ""
    content_grammar: str = ""
    description: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "heading": self.heading, "level": self.level, "required": self.required,
            "pattern": self.pattern or f"^{self.heading}$",
            "content_grammar": self.content_grammar, "description": self.description,
        }


@dataclass(frozen=True)
class TableGrammar:
    """Declarative rule for Markdown pipe tables inside index/registry documents."""

    required: bool = False
    columns: list[str] = field(default_factory=list)
    row_pattern: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class DirectoryTopologyRule:
    """Filesystem location, filename convention, and lifecycle stage rules."""

    allowed_dirs: list[str]
    filename_pattern: str
    lifecycle_stages: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class DocumentGrammar:
    """Complete declarative grammar contract for a SpecOps document archetype."""

    doc_type: str
    title: str
    research_area: str
    reference_doc: str
    description: str
    directory_rule: DirectoryTopologyRule
    frontmatter_schema: FrontmatterSchema
    section_rules: list[MarkdownSectionRule]
    table_grammar: TableGrammar | None = None
    tracked_capabilities: list[str] = field(default_factory=list)
    forbidden_capabilities: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "doc_type": self.doc_type, "title": self.title, "research_area": self.research_area,
            "reference_doc": self.reference_doc, "description": self.description,
            "directory_rule": self.directory_rule.to_dict(),
            "frontmatter_schema": self.frontmatter_schema.to_dict(),
            "section_rules": [s.to_dict() for s in self.section_rules],
            "table_grammar": self.table_grammar.to_dict() if self.table_grammar else None,
            "tracked_capabilities": list(self.tracked_capabilities),
            "forbidden_capabilities": list(self.forbidden_capabilities),
        }

    def to_json_schema(self) -> dict[str, Any]:
        """Exports a JSON Schema + Markdown AST hybrid specification descriptor."""
        props = {
            f.name: {"type": f.field_type, "description": f.description, "default": f.default}
            for f in self.frontmatter_schema.fields
        }
        return {
            "$schema": "https://spec-ops.dev/schemas/document-grammar/v2.0.json",
            "grammar_version": GRAMMAR_VERSION, "schema_version": SCHEMA_VERSION,
            "doc_type": self.doc_type, "title": self.title, "research_area": self.research_area,
            "reference_doc": self.reference_doc, "description": self.description,
            "directory_topology": self.directory_rule.to_dict(),
            "frontmatter": {
                "policy": self.frontmatter_schema.policy,
                "additionalProperties": self.frontmatter_schema.extra_fields == "allow",
                "required": [f.name for f in self.frontmatter_schema.fields if f.required],
                "properties": props, "deprecated": dict(self.frontmatter_schema.deprecated_fields),
            },
            "markdown_ast": {
                "sections": [s.to_dict() for s in self.section_rules],
                "table": self.table_grammar.to_dict() if self.table_grammar else None,
            },
            "governance": {
                "tracked_capabilities": list(self.tracked_capabilities),
                "forbidden_capabilities": list(self.forbidden_capabilities),
            },
        }


def _fields_from_model(
    model_cls: type[BaseModel], descriptions: dict[str, str] | None = None
) -> list[FieldRule]:
    """Derives FieldRule definitions directly from a Pydantic frontmatter model."""
    desc_map = descriptions or {}
    rules: list[FieldRule] = []
    for name, info in model_cls.model_fields.items():
        ann = str(info.annotation or "any").replace("typing.", "")
        is_req = info.is_required()
        default_val = [] if info.default_factory is list else (None if is_req or info.default_factory else info.default)
        rules.append(FieldRule(name, ann, is_req, default_val, desc_map.get(name, f"Frontmatter attribute '{name}'")))
    return rules


_TASK_FIELDS = _fields_from_model(TaskFrontmatter, {
    "id": "4-digit zero-padded task ID", "title": "Imperative slice title",
    "status": "Lifecycle state (Proposed, Refined, Complete)", "target_bc": "Owning bounded context",
    "dependencies": "Prerequisite task/spike IDs", "governing_adrs": "Governing ADR IDs",
    "governing_prds": "Parent PRD IDs", "governing_stories": "Satisfied User Story IDs",
    "hypothesis": "Falsifiable spike question", "timebox": "Spike duration bound",
    "mutation_scope": "Target modules for >=80% Mutmut gate", "signed_off_by": "Dual-custody human reviewer",
})
_STORY_FIELDS = _fields_from_model(UserStoryFrontmatter, {
    "id": "4-digit story ID", "title": "End-to-end user capability title", "persona": "Target user persona",
    "governing_prd": "Parent PRD canonical ID", "outcome_id": "1-based PRD outcome index",
    "scenarios": "Executable Gherkin Scenario titles",
})
_PRD_FIELDS = _fields_from_model(PRDFrontmatter, {
    "id": "4-digit PRD ID", "title": "Product capability title",
    "target_persona": "Primary user persona(s)", "component": "Owning bounded context",
})
_ADR_FIELDS = _fields_from_model(ADRFrontmatter, {
    "id": "4-digit ADR ID", "title": "Architectural decision title",
    "supersedes": "Replaced ADR ID(s)", "amends": "Incrementally refined ADR ID(s)",
})

_BACKLOG_DIRS = ["docs/project/backlog/proposed", "docs/project/backlog/refined", "docs/project/backlog/complete"]
_BACKLOG_STAGES = ["proposed", "refined", "complete"]

SPEC_GRAMMARS: dict[str, DocumentGrammar] = {
    "task": DocumentGrammar(
        "task", "Backlog Task Specification", "Area 5: Backlog Tasks, Spikes, Priority Queue & Roadmap",
        "docs/reference/specs/backlog-tasks-and-queues.md",
        "Single-pass vertical implementation slice with relational lineage, DoD, and verification gates.",
        DirectoryTopologyRule(_BACKLOG_DIRS, r"^\d{4}-[a-z0-9-]+\.md$", _BACKLOG_STAGES),
        FrontmatterSchema("required", "forbid", _TASK_FIELDS, LEGACY_FIELD_HINTS),
        [
            MarkdownSectionRule("Summary", 2, True, r"^Summary\b", "prose", "Concise summary of the vertical slice"),
            MarkdownSectionRule("Problem Statement & Context", 2, False, r"^Problem Statement", "prose", "Context and motivation"),
            MarkdownSectionRule("Definition of Done (Blackbox Frontdoor TDD)", 2, False, r"^Definition of Done", "list", "Observable verification checks"),
            MarkdownSectionRule("Acceptance Criteria", 2, False, r"^Acceptance Criteria", "list_or_gherkin", "Executable Gherkin scenarios or checklist"),
            MarkdownSectionRule("Mutation Testing Scope", 2, False, r"^Mutation Testing Scope", "list", "Target modules for Mutmut"),
            MarkdownSectionRule("Hypothesis Invariant Properties", 2, False, r"^Hypothesis Invariant Properties", "list", "Generative @given properties"),
        ],
        None,
        ["Relational lineage (dependencies, governing_adrs, governing_prds, governing_stories)", "Bounded context ownership (target_bc) and mutation_scope", "Worker claim locks and dual-custody sign-off"],
        ["Arbitrary/untracked YAML frontmatter keys (extra='forbid')", "Singular legacy lineage keys (governing_adr, governing_prd, governing_story)", "Hardcoded credentials or private mock backdoors"],
    ),
    "spike": DocumentGrammar(
        "spike", "Architectural Spike Specification", "Area 5: Backlog Tasks, Spikes, Priority Queue & Roadmap",
        "docs/reference/specs/backlog-tasks-and-queues.md",
        "Timeboxed exploratory research item investigating a falsifiable architectural hypothesis.",
        DirectoryTopologyRule(_BACKLOG_DIRS, r"^\d{4}-spike-[a-z0-9-]+\.md$", _BACKLOG_STAGES),
        FrontmatterSchema("required", "forbid", _TASK_FIELDS, LEGACY_FIELD_HINTS),
        [MarkdownSectionRule("Summary", 2, True, r"^Summary\b", "prose", "Spike summary and unanswered question")],
        None,
        ["Falsifiable research hypothesis (`hypothesis`) and strict timebox (`timebox`)", "Upstream PRD/ADR lineage and graduation findings"],
        ["Unbounded production feature implementation without graduating to an ADR/PRD", "Untracked YAML frontmatter keys (extra='forbid')"],
    ),
    "story": DocumentGrammar(
        "story", "Executable BDD User Story Specification", "Area 3: Personas & Executable BDD User Story Specifications",
        "docs/reference/specs/personas-and-user-stories.md",
        "End-to-end user journey linking a Persona and PRD outcome to executable Gherkin scenarios.",
        DirectoryTopologyRule(["docs/project/user_stories/accepted"], r"^us-\d{4}-[a-z0-9-]+\.md$", ["accepted"]),
        FrontmatterSchema("required", "forbid", _STORY_FIELDS),
        [
            MarkdownSectionRule("H1 Title", 1, True, r"^US-\d{4}\b", "heading", "Canonical story H1 heading"),
            MarkdownSectionRule("Governing PRD", 2, True, r"^Governing PRD$", "links", "Markdown link to parent PRD"),
            MarkdownSectionRule("User Story", 2, True, r"^User Story$", "narrative", "As a / I want / So that narrative"),
            MarkdownSectionRule("Acceptance Criteria", 2, True, r"^Acceptance Criteria$", "gherkin", "Fenced ```gherkin Scenario blocks"),
        ],
        None,
        ["Persona alignment (`persona`), parent PRD (`governing_prd`), and 1-based outcome link (`outcome_id`)", "Executable Gherkin scenarios (`Scenario:` with `Given` / `When` / `Then` steps)"],
        ["Untracked YAML frontmatter keys (extra='forbid')", "Private mock backdoor test instructions violating ADR-0003/ADR-0006"],
    ),
    "prd": DocumentGrammar(
        "prd", "Product Requirements Document (PRD) Specification", "Area 2: Product Discovery & PRD Specifications",
        "docs/reference/specs/product-requirements-documents.md",
        "Falsifiable product specification progressing from idea/ to shaped/, accepted/, and shipped/.",
        DirectoryTopologyRule(["docs/project/product/idea", "docs/project/product/shaped", "docs/project/product/accepted", "docs/project/product/shipped"], r"^prd-\d{4}-[a-z0-9-]+\.md$", ["idea", "shaped", "accepted", "shipped"]),
        FrontmatterSchema("required", "forbid", _PRD_FIELDS),
        [
            MarkdownSectionRule("H1 Title", 1, True, r"^PRD-\d{4}\b", "heading", "Canonical PRD-XXXX heading"),
            MarkdownSectionRule("Who this is for", 2, True, r"^Who this is for$", "prose", "Target persona context"),
            MarkdownSectionRule("What the person cannot do today", 2, True, r"^What the person cannot do today$", "prose", "Customer friction"),
            MarkdownSectionRule("What good looks like", 2, True, r"^What good looks like$", "list", "Core capabilities"),
            MarkdownSectionRule("What this does not do", 2, True, r"^What this does not do$", "list", "Explicit anti-goals"),
            MarkdownSectionRule("Checkable Outcomes", 2, True, r"^Checkable Outcomes$", "outcomes", "Falsifiable outcomes"),
            MarkdownSectionRule("Linked User Stories", 2, False, r"^Linked User Stories$", "links", "Downstream stories"),
            MarkdownSectionRule("Implementing Backlog Tasks", 2, False, r"^Implementing Backlog Tasks$", "links", "Downstream tasks"),
        ],
        None,
        ["Target persona (`target_persona`), owning bounded context (`component`), and lifecycle `status`", "Falsifiable checkable outcomes, anti-goals, and bidirectional story/task links"],
        ["Untracked YAML frontmatter keys (extra='forbid')", "Vague/unfalsifiable outcomes without observable CLI/UI/API verification"],
    ),
    "adr": DocumentGrammar(
        "adr", "Architectural Decision Record (ADR) Specification", "Area 4: Architectural Decision Records & Evolution Lineage",
        "docs/reference/specs/architectural-decision-records.md",
        "Immutable architectural invariant and decision record with supersession/amendment lineage.",
        DirectoryTopologyRule(["docs/project/adrs/proposed", "docs/project/adrs/accepted"], r"^adr-\d{4}-[a-z0-9-]+\.md$", ["proposed", "accepted"]),
        FrontmatterSchema("optional", "allow", _ADR_FIELDS),
        [
            MarkdownSectionRule("H1 Title", 1, True, r"^ADR-\d{4}:", "heading", "Canonical ADR-XXXX: Title heading"),
            MarkdownSectionRule("Status", 2, True, r"^Status$", "status_token", "Accepted/Proposed/Superseded"),
            MarkdownSectionRule("Context", 2, True, r"^Context$", "prose", "Forces and problem context"),
            MarkdownSectionRule("Decision", 2, True, r"^Decision$", "prose", "Binding architectural decision"),
            MarkdownSectionRule("Consequences", 2, True, r"^Consequences$", "list", "Positive and negative trade-offs"),
        ],
        None,
        ["Optional YAML frontmatter (`id`, `title`, `status`, `domain`, `supersedes`, `amends`, `amended_by`)", "Mandatory Nygard H2 sections (`Status`, `Context`, `Decision`, `Consequences`)"],
        ["Deleting or overwriting historical ADRs without `supersedes` / `amends` lineage", "Omitting any of the 4 core Nygard sections"],
    ),
    "personas": DocumentGrammar(
        "personas", "User Personas Registry (PERSONAS.md)", "Area 3: Personas & Executable BDD User Story Specifications",
        "docs/reference/specs/personas-and-user-stories.md",
        "Canonical index of user archetypes, roles, pain points, and goals.",
        DirectoryTopologyRule(["docs/project/user_stories"], r"^PERSONAS\.md$"),
        FrontmatterSchema("forbidden", "forbid"),
        [
            MarkdownSectionRule("SpecOps User Personas", 1, True, r"Personas", "heading", "Root H1 heading"),
            MarkdownSectionRule("Persona Entry", 2, True, r"^\d+\.\s+\S+", "persona_bullets", "Numbered persona H2 (`## 1. Name — Role`)"),
        ],
        None,
        ["Numbered H2 persona headings (`## N. Name — Archetype Title`)", "Structured `- **Role**:`, `- **Pain Points**:`, and `- **Goals with SpecOps**:` bullets"],
        ["YAML frontmatter blocks (pure Markdown index; frontmatter is forbidden)", "Task execution statuses or sprint assignments"],
    ),
    "priority": DocumentGrammar(
        "priority", "Sequential Backlog Priority Queue (PRIORITY.md)", "Area 5: Backlog Tasks, Spikes, Priority Queue & Roadmap",
        "docs/reference/specs/backlog-tasks-and-queues.md",
        "Single source of truth for strict sequential task execution order and status synchronization.",
        DirectoryTopologyRule(["docs/project/backlog"], r"^PRIORITY\.md$"),
        FrontmatterSchema("forbidden", "forbid"),
        [MarkdownSectionRule("Backlog Priority Index", 1, True, r"^Backlog Priority Index$", "priority_list", "Canonical H1 heading and `- **TASK-XXXX (Status)**: [slug](path)` entries")],
        None,
        ["Ordered task/spike queue lines (`- **TASK-XXXX (Status)**: [slug](stage/file.md)`)"],
        ["YAML frontmatter blocks (forbidden)", "Direct manual edits on feature branches (violates ADR-0005 strict backlog isolation)"],
    ),
    "roadmap": DocumentGrammar(
        "roadmap", "Delivery Milestones Roadmap (ROADMAP.md)", "Area 5: Backlog Tasks, Spikes, Priority Queue & Roadmap",
        "docs/reference/specs/backlog-tasks-and-queues.md",
        "High-level delivery milestones grouping completed and active backlog capabilities.",
        DirectoryTopologyRule(["docs/project/backlog"], r"^ROADMAP\.md$"),
        FrontmatterSchema("forbidden", "forbid"),
        [
            MarkdownSectionRule("Delivery Roadmap", 1, True, r"^Delivery Roadmap$", "heading", "Canonical H1 heading"),
            MarkdownSectionRule("Milestone Section", 2, True, r"^Milestone\s+\d+", "list", "H2 milestone section (`## Milestone N: ...`)"),
        ],
        None,
        ["H2 Milestone headings (`## Milestone N: Name (Status)`) and capability summary bullets"],
        ["YAML frontmatter blocks (forbidden)"],
    ),
    "registry": DocumentGrammar(
        "registry", "Relational Entity Index (REGISTRY.md)", "Area 1: Project Topology, Root Governance & Configuration",
        "docs/reference/specs/project-topology-and-configuration.md",
        "Auto-synchronized Markdown pipe table index for PRDs, User Stories, or ADRs.",
        DirectoryTopologyRule(["docs/project/product", "docs/project/user_stories", "docs/project/adrs"], r"^REGISTRY\.md$"),
        FrontmatterSchema("forbidden", "forbid"),
        [MarkdownSectionRule("Registry Heading", 1, True, r"Registry$", "table", "H1 `<Domain> Registry` heading")],
        TableGrammar(True, ["ID", "Title", "Status"], r"^\|\s*`?(?:PRD|US|ADR)-\d{4}`?\s*\|"),
        ["Markdown pipe tables indexing canonical `ID`, `Title`, `Status`, and domain columns"],
        ["YAML frontmatter blocks (forbidden)", "Unindexed orphan entities out of sync with stage directories"],
    ),
}


def get_document_grammar(doc_type: str) -> DocumentGrammar:
    """Returns the formal DocumentGrammar for a given archetype key."""
    key = doc_type.strip().lower()
    if key not in SPEC_GRAMMARS:
        valid = ", ".join(sorted(SPEC_GRAMMARS.keys()))
        raise KeyError(f"Unknown document grammar type '{doc_type}'. Valid types: {valid}")
    return SPEC_GRAMMARS[key]


def list_document_grammars() -> list[DocumentGrammar]:
    """Returns all 9 formal DocumentGrammar definitions in canonical order."""
    return list(SPEC_GRAMMARS.values())


def export_grammar_json_schema(doc_type: str | None = None) -> dict[str, Any]:
    """Exports the declarative specification grammar as a JSON Schema manifest."""
    if doc_type:
        return get_document_grammar(doc_type).to_json_schema()
    return {
        "$schema": "https://spec-ops.dev/schemas/specification-grammar-catalog/v2.0.json",
        "grammar_version": GRAMMAR_VERSION,
        "schema_version": SCHEMA_VERSION,
        "document_types": {k: v.to_json_schema() for k, v in SPEC_GRAMMARS.items()},
    }


def render_grammar_markdown(doc_type: str | None = None) -> str:
    """Renders human- and agent-readable Markdown documentation of the specification grammar."""
    grammars = [get_document_grammar(doc_type)] if doc_type else list_document_grammars()
    lines = [
        f"# SpecOps Declarative Specification Grammar (v{GRAMMAR_VERSION})",
        "",
        "Formal Markdown AST + YAML Frontmatter grammar defining what can and cannot be tracked.",
        "",
    ]
    for g in grammars:
        req = ", ".join(f"`H{s.level}: {s.heading}`" for s in g.section_rules if s.required) or "None"
        lines.extend(
            [
                f"## `{g.doc_type}` — {g.title}",
                f"- **Research Area**: {g.research_area}",
                f"- **Reference Spec**: `{g.reference_doc}`",
                f"- **Allowed Directories**: `{', '.join(g.directory_rule.allowed_dirs)}`",
                f"- **Filename Pattern**: `{g.directory_rule.filename_pattern}`",
                f"- **Frontmatter Policy**: `{g.frontmatter_schema.policy}` (extra fields: `{g.frontmatter_schema.extra_fields}`)",
                f"- **Required Sections**: {req}",
                f"- **Tracked Capabilities**: {'; '.join(g.tracked_capabilities)}",
                f"- **Forbidden Capabilities**: {'; '.join(g.forbidden_capabilities)}",
                "",
            ]
        )
    return "\n".join(lines)
