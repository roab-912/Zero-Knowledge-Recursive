"""Thin subprocess wrapper around `snarkjs` and the witness generator.

Each public method returns the wall-clock time spent in the subprocess. The
orchestrator uses these timings as the experimental measurements; subprocess
overhead is constant across modes so it does not bias the comparison.
"""

from __future__ import annotations

import shutil
import subprocess
import time
from dataclasses import dataclass
from pathlib import Path

from .config import BuildLayout, TOOLCHAIN, Toolchain


@dataclass
class CommandResult:
    elapsed_s: float
    stdout: str
    stderr: str


class SnarkjsError(RuntimeError):
    pass


class Runner:
    def __init__(self, toolchain: Toolchain = TOOLCHAIN, verbose: bool = False) -> None:
        self.toolchain = toolchain
        self.verbose = verbose
        self._resolved: dict[str, str] = {}

    # ----- internal -----------------------------------------------------

    def _resolve(self, exe: str) -> str:
        """Resolve `snarkjs` / `node` to a concrete executable.

        On Windows these are `.cmd` shims that `subprocess.run` won't find
        without `shell=True`; `shutil.which` handles the PATHEXT lookup.
        """
        if exe in self._resolved:
            return self._resolved[exe]
        found = shutil.which(exe)
        if not found:
            raise SnarkjsError(
                f"Executable '{exe}' not found in PATH. "
                f"Install it (e.g. `npm i -g {exe}`) or override "
                f"`Toolchain` in src/config.py."
            )
        self._resolved[exe] = found
        return found

    def _run(self, argv: list[str]) -> CommandResult:
        argv = [self._resolve(argv[0]), *argv[1:]]
        if self.verbose:
            print("$", " ".join(argv))
        t0 = time.perf_counter()
        proc = subprocess.run(argv, capture_output=True, text=True)
        elapsed = time.perf_counter() - t0
        if proc.returncode != 0:
            raise SnarkjsError(
                f"Command failed ({proc.returncode}): {' '.join(argv)}\n"
                f"--- stdout ---\n{proc.stdout}\n"
                f"--- stderr ---\n{proc.stderr}"
            )
        return CommandResult(elapsed, proc.stdout, proc.stderr)

    # ----- pipeline steps ----------------------------------------------

    def generate_witness(
        self, build: BuildLayout, input_json: Path, witness_wtns: Path
    ) -> CommandResult:
        return self._run([
            self.toolchain.node,
            str(build.witness_js),
            str(build.wasm),
            str(input_json),
            str(witness_wtns),
        ])

    def prove(
        self,
        build: BuildLayout,
        witness_wtns: Path,
        proof_json: Path,
        public_json: Path,
    ) -> CommandResult:
        return self._run([
            self.toolchain.snarkjs, "groth16", "prove",
            str(build.zkey),
            str(witness_wtns),
            str(proof_json),
            str(public_json),
        ])

    def verify(
        self, build: BuildLayout, public_json: Path, proof_json: Path
    ) -> CommandResult:
        return self._run([
            self.toolchain.snarkjs, "groth16", "verify",
            str(build.vk),
            str(public_json),
            str(proof_json),
        ])
