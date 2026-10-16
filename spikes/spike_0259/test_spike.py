"""Empirical test harness for SPIKE-0259: Project Document Areas and Specification Taxonomy Research."""

from __future__ import annotations

from pathlib import Path

from spikes.spike_0259.harness import RESEARCH_AREAS, record_findings, run_benchmark


def test_project_document_areas_and_specification_hypothesis():
    """Validates the empirical hypothesis for SPIKE-0259 across all 5 research areas."""
    harness_dir = Path(__file__).parent
    results = run_benchmark(repo_root=Path.cwd())
    record_findings(harness_dir, results)

    assert results["status"] == "completed"
    assert results["research_areas_count"] == 5
    assert len(RESEARCH_AREAS) == 5
    assert results["entity_counts"]["personas"] >= 7
    assert results["entity_counts"]["prds"] >= 7
    assert results["entity_counts"]["stories"] >= 100
    assert results["entity_counts"]["adrs"] >= 21
    assert results["entity_counts"]["tasks"] >= 200
    assert "id" in results["discovered_frontmatter_keys"]["task"]
    assert "title" in results["discovered_frontmatter_keys"]["prd"]
    assert "persona" in results["discovered_frontmatter_keys"]["story"]
