"""Run the two benchmark modes, repeat each measurement, persist stats."""

from __future__ import annotations

import json
import shutil
import statistics
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Callable, Iterable

from .config import (
    C, FIELD, LAYOUT, MIMC_ROUNDS, N_VALUES, RESULTS_DIR, WORK_DIR, X0,
)
from .runner import Runner, SnarkjsError


# ----------------------------------------------------------------------
# Math reference — must mirror `step.circom` / `chain.circom` exactly.
# ----------------------------------------------------------------------

def step(
    x: int, c: int = C, p: int = FIELD, rounds: int = MIMC_ROUNDS,
) -> int:
    """One state transition: K rounds of (t + c)^7 + c in the BN254 field."""
    t = x % p
    cm = c % p
    for _ in range(rounds):
        s = (t + cm) % p
        t = (pow(s, 7, p) + cm) % p
    return t


def iterate(
    x0: int, n: int, c: int = C, p: int = FIELD, rounds: int = MIMC_ROUNDS,
) -> list[int]:
    """Return [x_0, x_1, ..., x_n] computed in the BN254 scalar field."""
    out = [x0 % p]
    for _ in range(n):
        out.append(step(out[-1], c, p, rounds))
    return out


# ----------------------------------------------------------------------
# Result containers
# ----------------------------------------------------------------------

@dataclass
class ModeResult:
    """Measurements from a single batch (one full Mode-1 or Mode-2 run)."""

    n: int
    prove_time_s: float
    verify_time_s: float
    witness_time_s: float
    proof_size_bytes: int
    public_size_bytes: int
    num_proofs: int


@dataclass
class Stats:
    mean: float
    std: float
    min: float
    max: float
    samples: list[float]

    @classmethod
    def from_samples(cls, samples: list[float]) -> "Stats":
        if not samples:
            return cls(0.0, 0.0, 0.0, 0.0, [])
        return cls(
            mean=statistics.fmean(samples),
            std=statistics.pstdev(samples) if len(samples) > 1 else 0.0,
            min=min(samples),
            max=max(samples),
            samples=list(samples),
        )


@dataclass
class AggregatedModeResult:
    """Aggregated statistics over `repeats` batches at a given N."""

    n: int
    num_proofs: int
    repeats: int
    warmup: int
    prove_time_s: Stats
    verify_time_s: Stats
    witness_time_s: Stats
    proof_size_bytes: Stats
    public_size_bytes: Stats

    @classmethod
    def aggregate(
        cls, n: int, results: list[ModeResult], warmup: int
    ) -> "AggregatedModeResult":
        return cls(
            n=n,
            num_proofs=results[0].num_proofs,
            repeats=len(results),
            warmup=warmup,
            prove_time_s=Stats.from_samples([r.prove_time_s for r in results]),
            verify_time_s=Stats.from_samples([r.verify_time_s for r in results]),
            witness_time_s=Stats.from_samples([r.witness_time_s for r in results]),
            proof_size_bytes=Stats.from_samples(
                [float(r.proof_size_bytes) for r in results]
            ),
            public_size_bytes=Stats.from_samples(
                [float(r.public_size_bytes) for r in results]
            ),
        )


@dataclass
class BenchmarkReport:
    x0: int
    c: int
    field_prime: int
    repeats: int
    warmup: int
    non_recursive: list[AggregatedModeResult] = field(default_factory=list)
    recursive: list[AggregatedModeResult] = field(default_factory=list)

    def to_json(self) -> str:
        return json.dumps(
            {
                "x0": self.x0,
                "c": self.c,
                "field_prime": str(self.field_prime),
                "repeats": self.repeats,
                "warmup": self.warmup,
                "non_recursive": [asdict(r) for r in self.non_recursive],
                "recursive": [asdict(r) for r in self.recursive],
            },
            indent=2,
        )


# ----------------------------------------------------------------------
# Filesystem helpers
# ----------------------------------------------------------------------

def _fresh_workdir(tag: str) -> Path:
    d = WORK_DIR / tag
    if d.exists():
        shutil.rmtree(d)
    d.mkdir(parents=True, exist_ok=True)
    return d


def _write_json(path: Path, obj: dict) -> None:
    path.write_text(json.dumps(obj), encoding="utf-8")


def _file_size(path: Path) -> int:
    return path.stat().st_size


# ----------------------------------------------------------------------
# Mode 1 — no recursion: N independent step proofs
# ----------------------------------------------------------------------

def benchmark_non_recursive(n: int, runner: Runner) -> ModeResult:
    """Prove and verify N transitions of x_{i+1} = x_i^2 + c separately."""
    build = LAYOUT.step()
    build.assert_ready()
    work = _fresh_workdir(f"step_N{n}")

    trace = iterate(X0, n)

    witness_t = prove_t = verify_t = 0.0
    total_proof_bytes = total_public_bytes = 0

    for i in range(n):
        input_path   = work / f"input_{i}.json"
        witness_path = work / f"witness_{i}.wtns"
        proof_path   = work / f"proof_{i}.json"
        public_path  = work / f"public_{i}.json"

        _write_json(input_path, {"x_in": str(trace[i]), "c": str(C)})

        witness_t += runner.generate_witness(build, input_path, witness_path).elapsed_s
        prove_t   += runner.prove(build, witness_path, proof_path, public_path).elapsed_s
        verify_t  += runner.verify(build, public_path, proof_path).elapsed_s

        total_proof_bytes  += _file_size(proof_path)
        total_public_bytes += _file_size(public_path)

    return ModeResult(
        n=n,
        prove_time_s=prove_t,
        verify_time_s=verify_t,
        witness_time_s=witness_t,
        proof_size_bytes=total_proof_bytes,
        public_size_bytes=total_public_bytes,
        num_proofs=n,
    )


# ----------------------------------------------------------------------
# Mode 2 — recursion proxy: one chain proof for N steps
# ----------------------------------------------------------------------

def benchmark_recursive(n: int, runner: Runner) -> ModeResult:
    """Prove and verify the whole length-N chain in a single SNARK."""
    build = LAYOUT.chain(n)
    build.assert_ready()
    work = _fresh_workdir(f"chain_N{n}")

    input_path   = work / "input.json"
    witness_path = work / "witness.wtns"
    proof_path   = work / "proof.json"
    public_path  = work / "public.json"

    _write_json(input_path, {"x_init": str(X0), "c": str(C)})

    witness_t = runner.generate_witness(build, input_path, witness_path).elapsed_s
    prove_t   = runner.prove(build, witness_path, proof_path, public_path).elapsed_s
    verify_t  = runner.verify(build, public_path, proof_path).elapsed_s

    return ModeResult(
        n=n,
        prove_time_s=prove_t,
        verify_time_s=verify_t,
        witness_time_s=witness_t,
        proof_size_bytes=_file_size(proof_path),
        public_size_bytes=_file_size(public_path),
        num_proofs=1,
    )


# ----------------------------------------------------------------------
# Repeat-and-aggregate
# ----------------------------------------------------------------------

ModeFn = Callable[[int, Runner], ModeResult]


RETRY_BACKOFF_S = 0.75
MAX_TRANSIENT_FAILURES_FACTOR = 2  # tolerate up to 2x as many failures as good runs


def _attempt(fn: ModeFn, n: int, runner: Runner, max_failures: int) -> ModeResult:
    """Run one batch, retrying transient SnarkjsError up to `max_failures` times.

    On Windows, antivirus scanners can briefly lock files freshly written by
    `snarkjs prove`, causing the next `snarkjs verify` to ENOENT. Retrying
    the whole batch (which rebuilds the work dir from scratch) is the
    simplest reliable workaround.
    """
    failures = 0
    while True:
        try:
            return fn(n, runner)
        except SnarkjsError as e:
            failures += 1
            if failures > max_failures:
                raise
            print(
                f"    ! transient snarkjs failure (#{failures}), "
                f"retrying in {RETRY_BACKOFF_S:.2f}s ..."
            )
            time.sleep(RETRY_BACKOFF_S)


def _run_repeated(
    fn: ModeFn, n: int, runner: Runner, repeats: int, warmup: int
) -> AggregatedModeResult:
    """Run `fn(n, runner)` `warmup + repeats` times. Discard warmup samples."""
    if repeats < 1:
        raise ValueError("repeats must be >= 1")
    needed = warmup + repeats
    max_failures = max(3, needed * MAX_TRANSIENT_FAILURES_FACTOR)
    samples: list[ModeResult] = []
    for i in range(needed):
        result = _attempt(fn, n, runner, max_failures)
        if i < warmup:
            print(f"    · warmup {i + 1}/{warmup} ({result.prove_time_s:.3f}s prove)")
        else:
            idx = i - warmup + 1
            samples.append(result)
            print(
                f"    · run    {idx}/{repeats} "
                f"(prove={result.prove_time_s:.3f}s "
                f"verify={result.verify_time_s:.3f}s)"
            )
    return AggregatedModeResult.aggregate(n, samples, warmup)


def _fmt(stats: Stats) -> str:
    return f"{stats.mean:.3f}±{stats.std:.3f}s  (min={stats.min:.3f}, max={stats.max:.3f})"


# ----------------------------------------------------------------------
# Top-level orchestrator
# ----------------------------------------------------------------------

def run_full_benchmark(
    n_values: Iterable[int] = N_VALUES,
    *,
    runner: Runner | None = None,
    skip_non_recursive: bool = False,
    skip_recursive: bool = False,
    repeats: int = 10,
    warmup: int = 1,
) -> BenchmarkReport:
    runner = runner or Runner()
    report = BenchmarkReport(
        x0=X0, c=C, field_prime=FIELD, repeats=repeats, warmup=warmup,
    )

    for n in n_values:
        print(f"\n=== N = {n}    [{warmup} warmup + {repeats} measured] ===")

        if not skip_non_recursive:
            print(f"  [mode 1] {n} independent step-proofs per batch")
            r1 = _run_repeated(benchmark_non_recursive, n, runner, repeats, warmup)
            report.non_recursive.append(r1)
            print(
                f"    => prove  {_fmt(r1.prove_time_s)}\n"
                f"       verify {_fmt(r1.verify_time_s)}\n"
                f"       size   {int(r1.proof_size_bytes.mean)} B"
            )

        if not skip_recursive:
            print(f"  [mode 2] 1 chain-proof of {n} steps per batch")
            try:
                r2 = _run_repeated(
                    benchmark_recursive, n, runner, repeats, warmup,
                )
            except FileNotFoundError as e:
                print(f"    skipped - {e}")
                continue
            report.recursive.append(r2)
            print(
                f"    => prove  {_fmt(r2.prove_time_s)}\n"
                f"       verify {_fmt(r2.verify_time_s)}\n"
                f"       size   {int(r2.proof_size_bytes.mean)} B"
            )

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    out = RESULTS_DIR / "benchmark.json"
    out.write_text(report.to_json(), encoding="utf-8")
    print(f"\nResults written to {out}")
    return report
