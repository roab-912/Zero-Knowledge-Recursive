"""Central configuration for the recursive-SNARK benchmark."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

ROOT: Path = Path(__file__).resolve().parent.parent

# ----------------------------------------------------------------------
# Mathematical parameters of the iterated recurrence x_{i+1} = x_i^2 + c
# ----------------------------------------------------------------------

# BN254 scalar field, used by Circom / snarkjs by default.
BN254_PRIME: int = (
    21888242871839275222246405745257275088548364400416034343698204186575808495617
)

X0: int = 3        # public initial state
C: int = 5         # constant added at each step
FIELD: int = BN254_PRIME

# Number of MiMC-style rounds applied per state transition. One round
# costs 4 R1CS constraints (s^2, s^4, s^6, s^7), so a step has 4*K
# constraints and a length-N chain has 4*K*N constraints.
#
# MUST match the K value used in `circuits/step.circom` and
# `circuits/chain.circom`. Out-of-sync values silently break witness
# generation in Mode 1 (the Python trace stops matching the circuit).
MIMC_ROUNDS: int = 16

# ----------------------------------------------------------------------
# Benchmark parameters
# ----------------------------------------------------------------------

# Chain lengths probed. Mode 1 (no recursion) generates this many proofs;
# Mode 2 (recursion / chain) generates one proof per length using a
# pre-built chain_N circuit. Add entries here only if a matching build
# directory exists.
N_VALUES: tuple[int, ...] = (1, 5, 10, 25, 50, 100)

# ----------------------------------------------------------------------
# Filesystem layout
# ----------------------------------------------------------------------

CIRCUITS_DIR: Path = ROOT / "circuits"
BUILD_DIR: Path = ROOT / "build"
WORK_DIR: Path = ROOT / "work"
RESULTS_DIR: Path = ROOT / "results"


@dataclass(frozen=True)
class BuildLayout:
    """Where the artefacts produced by `circom` + `snarkjs` live.

    The orchestrator does not compile circuits or run the trusted setup —
    that is the user's responsibility. It just consumes the resulting files.
    A build directory is expected to contain:

        circuit.r1cs
        circuit_js/circuit.wasm
        circuit_js/generate_witness.js
        circuit_final.zkey
        verification_key.json
    """

    name: str
    path: Path

    @property
    def r1cs(self) -> Path: return self.path / "circuit.r1cs"

    @property
    def wasm_dir(self) -> Path: return self.path / "circuit_js"

    @property
    def wasm(self) -> Path: return self.wasm_dir / "circuit.wasm"

    @property
    def witness_js(self) -> Path: return self.wasm_dir / "generate_witness.js"

    @property
    def zkey(self) -> Path: return self.path / "circuit_final.zkey"

    @property
    def vk(self) -> Path: return self.path / "verification_key.json"

    def assert_ready(self) -> None:
        missing = [
            str(p) for p in (self.wasm, self.witness_js, self.zkey, self.vk)
            if not p.exists()
        ]
        if missing:
            raise FileNotFoundError(
                f"Build '{self.name}' is incomplete — missing:\n  "
                + "\n  ".join(missing)
                + f"\n\nMake sure you compiled the circuit and ran the trusted setup "
                f"into '{self.path}'."
            )


@dataclass(frozen=True)
class BenchmarkLayout:
    """Resolves build directories for the step circuit and each chain_N."""

    build_dir: Path = BUILD_DIR
    step_subdir: str = "step"
    chain_pattern: str = "chain_{N}"

    def step(self) -> BuildLayout:
        return BuildLayout("step", self.build_dir / self.step_subdir)

    def chain(self, n: int) -> BuildLayout:
        return BuildLayout(f"chain_{n}", self.build_dir / self.chain_pattern.format(N=n))


# ----------------------------------------------------------------------
# Toolchain (override via env vars or by editing this file)
# ----------------------------------------------------------------------

@dataclass(frozen=True)
class Toolchain:
    snarkjs: str = "snarkjs"
    node: str = "node"


LAYOUT: BenchmarkLayout = BenchmarkLayout()
TOOLCHAIN: Toolchain = Toolchain()
