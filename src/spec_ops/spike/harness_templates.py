"""Spike harness file templates, git hook installation, and metadata cleanup helpers."""

from __future__ import annotations

import json
import subprocess
from collections.abc import Callable
from pathlib import Path
from typing import Any


def write_harness_files(
    harness_dir: Path,
    canonical_id: str,
    num: str,
    hypothesis: str,
    timebox: str = "2h",
) -> dict[str, Path]:
    """Scaffolds harness.py, test_spike.py, and README.md inside the spike harness directory."""
    harness_dir.mkdir(parents=True, exist_ok=True)

    harness_py = harness_dir / "harness.py"
    harness_py.write_text(
        f'"""Spike benchmark harness for {canonical_id}."""\n\n'
        "from __future__ import annotations\n\n"
        "import json\nimport time\nfrom pathlib import Path\nfrom typing import Any\n\n\n"
        "def run_benchmark(iterations: int = 100) -> dict[str, Any]:\n"
        '    """Executes empirical benchmark iterations and records latency metrics."""\n'
        "    start = time.perf_counter()\n"
        "    for _ in range(iterations):\n"
        "        pass\n"
        "    elapsed_ms = (time.perf_counter() - start) * 1000\n"
        "    avg_latency = elapsed_ms / max(1, iterations)\n"
        "    return {\n"
        '        "iterations": iterations,\n'
        '        "total_time_ms": round(elapsed_ms, 3),\n'
        '        "p95_latency_ms": round(avg_latency, 3),\n'
        '        "status": "completed",\n'
        "    }\n\n\n"
        "def record_findings(harness_dir: Path, output: str) -> Path:\n"
        '    """Persists empirical findings to disk."""\n'
        '    out_path = harness_dir / "benchmark.txt"\n'
        '    out_path.write_text(output.strip(), encoding="utf-8")\n'
        "    return out_path\n",
        encoding="utf-8",
    )

    test_spike_py = harness_dir / "test_spike.py"
    test_spike_py.write_text(
        f'"""Executable benchmark skeleton for {canonical_id}.\n\n'
        f"Hypothesis: {hypothesis}\n"
        '"""\n\n'
        "from __future__ import annotations\n\n"
        "import pytest\n"
        "from .harness import run_benchmark\n\n\n"
        "def test_hypothesis_benchmark():\n"
        f'    """Empirical benchmark assertion for {canonical_id}.\n\n'
        f"    Hypothesis: {hypothesis}\n"
        '    """\n'
        "    results = run_benchmark()\n"
        '    assert results["status"] == "completed"\n'
        '    assert results["p95_latency_ms"] >= 0\n',
        encoding="utf-8",
    )

    readme_md = harness_dir / "README.md"
    readme_md.write_text(
        f"# Architectural Spike Harness: {canonical_id}\n\n"
        f"## Hypothesis\n{hypothesis}\n\n"
        f"## Timebox\n{timebox}\n\n"
        "## Rules & Guidelines\n"
        f"1. Implement prototype logic strictly within `spikes/spike_{num}/`.\n"
        "2. Modifying files under `src/` violates write isolation and will trigger preflight rejection.\n"
        f"3. Run benchmark tests via `pytest spikes/spike_{num}/test_spike.py`.\n"
        f"4. Conclude experiment via `spec-ops spike graduate {canonical_id} --result proven|disproven`.\n",
        encoding="utf-8",
    )

    return {
        "harness.py": harness_py,
        "test_spike.py": test_spike_py,
        "README.md": readme_md,
    }


def install_worktree_preflight_hook(
    worktree_dir: Path,
    repo_root: Path,
    load_metadata_fn: Callable[[], dict[str, Any]],
    save_metadata_fn: Callable[[dict[str, Any]], None],
) -> None:
    """Installs the write-isolation preflight hook inside the spike worktree."""
    hooks_dir = worktree_dir / ".specops" / "hooks"
    hooks_dir.mkdir(parents=True, exist_ok=True)
    pre_commit_script = hooks_dir / "pre-commit"
    pre_commit_script.write_text(
        "#!/bin/sh\n"
        "exec uv run spec-ops spike preflight\n",
        encoding="utf-8",
    )
    pre_commit_script.chmod(0o755)

    prev_hooks = ""
    chk_target = worktree_dir if worktree_dir.exists() else repo_root
    res = subprocess.run(
        ["git", "config", "--get", "core.hooksPath"],
        cwd=chk_target,
        capture_output=True,
        text=True,
    )
    if res.returncode == 0 and res.stdout.strip():
        prev_hooks = res.stdout.strip()

    meta = load_metadata_fn()
    if "previous_hooks_path" not in meta:
        meta["previous_hooks_path"] = prev_hooks
        save_metadata_fn(meta)

    subprocess.run(
        ["git", "config", "core.hooksPath", ".specops/hooks"],
        cwd=worktree_dir,
        capture_output=True,
    )


def uninstall_worktree_preflight_hook(
    worktree_dir: Path,
    repo_root: Path,
    prev_hooks: str,
) -> None:
    """Removes the preflight hook script and restores git hooks configuration."""
    targets = [d for d in [worktree_dir, repo_root] if d.exists()]
    for target in targets:
        res = subprocess.run(
            ["git", "config", "--get", "core.hooksPath"],
            cwd=target,
            capture_output=True,
            text=True,
        )
        curr = res.stdout.strip()
        if curr in (
            ".specops/hooks",
            str(worktree_dir / ".specops" / "hooks"),
            str(repo_root / ".specops" / "hooks"),
        ):
            if prev_hooks and prev_hooks != curr:
                subprocess.run(
                    ["git", "config", "core.hooksPath", prev_hooks],
                    cwd=target,
                    capture_output=True,
                )
            else:
                subprocess.run(
                    ["git", "config", "--unset", "core.hooksPath"],
                    cwd=target,
                    capture_output=True,
                )

        script = target / ".specops" / "hooks" / "pre-commit"
        if script.exists():
            try:
                script.unlink(missing_ok=True)
            except Exception:
                pass

        h_dir = target / ".specops" / "hooks"
        if h_dir.exists():
            try:
                if not any(h_dir.iterdir()):
                    h_dir.rmdir()
            except Exception:
                pass


def cleanup_worktree_metadata(
    worktree_dir: Path,
    repo_root: Path,
    canonical_id: str,
    num: str,
) -> None:
    """Cleans up transient spike metadata and empty .specops directories."""
    targets = [d for d in [worktree_dir, repo_root] if d.exists()]
    for target in targets:
        meta_file = target / ".specops" / "spike.json"
        if meta_file.exists():
            try:
                try:
                    data = json.loads(meta_file.read_text(encoding="utf-8"))
                    sid = data.get("spike_id") or data.get("num")
                    if (
                        not sid
                        or sid == canonical_id
                        or sid == num
                        or str(sid).zfill(4) == num
                        or target == worktree_dir
                    ):
                        meta_file.unlink(missing_ok=True)
                except Exception:
                    meta_file.unlink(missing_ok=True)
            except Exception:
                pass

        specops_dir = target / ".specops"
        if specops_dir.exists():
            try:
                if not any(specops_dir.iterdir()):
                    specops_dir.rmdir()
            except Exception:
                pass
