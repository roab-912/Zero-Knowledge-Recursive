"""Render the benchmark curves with mean ± std error bars.

The benchmark report stores aggregated `Stats` objects (mean, std, min,
max, samples) for every metric. The plotting code reads only mean and std
to draw error bars on the time axes; sizes are deterministic per circuit
so their std is zero in practice but we still draw the same way for
uniformity.
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt

from .config import RESULTS_DIR


def _series(
    items: list[dict], key: str
) -> tuple[list[int], list[float], list[float]]:
    items = sorted(items, key=lambda r: r["n"])
    ns    = [r["n"] for r in items]
    mean  = [r[key]["mean"] for r in items]
    std   = [r[key]["std"] for r in items]
    return ns, mean, std


def _save(fig: plt.Figure, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(path, dpi=140)
    plt.close(fig)


def _annotate_repeats(fig: plt.Figure, data: dict) -> None:
    fig.text(
        0.99, 0.01,
        f"repeats={data.get('repeats', '?')} (warmup={data.get('warmup', '?')})",
        ha="right", va="bottom", fontsize=8, color="gray",
    )


def _errorbar(ax, x, y, yerr, label: str, marker: str) -> None:
    ax.errorbar(
        x, y, yerr=yerr,
        fmt=f"{marker}-", capsize=4, elinewidth=1, label=label,
    )


def plot_all(report_path: Path | None = None, out_dir: Path | None = None) -> None:
    report_path = report_path or RESULTS_DIR / "benchmark.json"
    out_dir = out_dir or RESULTS_DIR
    data = json.loads(Path(report_path).read_text(encoding="utf-8"))

    nr = data["non_recursive"]
    rc = data["recursive"]

    plot_verify_time(nr, rc, out_dir / "verify_time.png", data)
    plot_proof_size(nr, rc, out_dir / "proof_size.png", data)
    plot_prove_time(nr, rc, out_dir / "prove_time.png", data)
    plot_summary(nr, rc, out_dir / "summary.png", data)
    print(f"Plots written to {out_dir}")


# ----------------------------------------------------------------------
# Individual figures
# ----------------------------------------------------------------------

def plot_verify_time(nr, rc, path: Path, data: dict) -> None:
    fig, ax = plt.subplots(figsize=(8, 5))
    if nr:
        x, m, s = _series(nr, "verify_time_s")
        _errorbar(ax, x, m, s, "Mode 1 — N independent proofs  [O(N)]", "o")
    if rc:
        x, m, s = _series(rc, "verify_time_s")
        _errorbar(ax, x, m, s, "Mode 2 — single chain proof  [O(1)]", "s")
    ax.set_xlabel("Chain length N")
    ax.set_ylabel("Total verification time (s)")
    ax.set_title("Verification cost: standard vs. recursive (compressed) SNARK")
    ax.grid(True, alpha=0.3)
    ax.legend()
    _annotate_repeats(fig, data)
    _save(fig, path)


def plot_proof_size(nr, rc, path: Path, data: dict) -> None:
    fig, ax = plt.subplots(figsize=(8, 5))
    if nr:
        x, m, s = _series(nr, "proof_size_bytes")
        _errorbar(ax, x, m, s, "Mode 1 — cumulative proof size", "o")
    if rc:
        x, m, s = _series(rc, "proof_size_bytes")
        _errorbar(ax, x, m, s, "Mode 2 — final proof size (constant)", "s")
    ax.set_xlabel("Chain length N")
    ax.set_ylabel("Proof size (bytes)")
    ax.set_title("On-chain footprint: linear vs. constant")
    ax.grid(True, alpha=0.3)
    ax.legend()
    _annotate_repeats(fig, data)
    _save(fig, path)


def plot_prove_time(nr, rc, path: Path, data: dict) -> None:
    fig, ax = plt.subplots(figsize=(8, 5))
    if nr:
        x, m, s = _series(nr, "prove_time_s")
        _errorbar(ax, x, m, s, "Mode 1 — sum of per-step proving", "o")
    if rc:
        x, m, s = _series(rc, "prove_time_s")
        _errorbar(ax, x, m, s, "Mode 2 — single chain proving (with overhead)", "s")
    ax.set_xlabel("Chain length N")
    ax.set_ylabel("Total proving time (s)")
    ax.set_title("Proving cost: where the work is shifted")
    ax.grid(True, alpha=0.3)
    ax.legend()
    _annotate_repeats(fig, data)
    _save(fig, path)


def plot_summary(nr, rc, path: Path, data: dict) -> None:
    fig, axes = plt.subplots(1, 3, figsize=(16, 4.5))
    metrics = [
        ("verify_time_s",     "Verification time (s)",   axes[0]),
        ("proof_size_bytes",  "Proof size (bytes)",      axes[1]),
        ("prove_time_s",      "Proving time (s)",        axes[2]),
    ]
    for key, label, ax in metrics:
        if nr:
            x, m, s = _series(nr, key)
            _errorbar(ax, x, m, s, "standard", "o")
        if rc:
            x, m, s = _series(rc, key)
            _errorbar(ax, x, m, s, "recursive", "s")
        ax.set_xlabel("N")
        ax.set_ylabel(label)
        ax.grid(True, alpha=0.3)
        ax.legend()
    fig.suptitle("Recursive SNARK Benchmark — standard vs. recursive (mean ± std)")
    _annotate_repeats(fig, data)
    _save(fig, path)
