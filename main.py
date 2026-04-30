"""CLI entry point for the recursive-SNARK benchmark.

Examples
--------
Run the full benchmark and produce plots:

    python main.py run

Run benchmark only (no plots), with explicit chain lengths:

    python main.py run --n 1 5 10 50 100 --no-plot

Re-render the plots from a saved benchmark.json without re-proving:

    python main.py plot

Skip Mode 2 if you have not built the chain circuits yet:

    python main.py run --skip-recursive
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from src.benchmark import run_full_benchmark
from src.config import N_VALUES, RESULTS_DIR
from src.plot import plot_all
from src.runner import Runner


def _add_run(sub: argparse._SubParsersAction) -> None:
    p = sub.add_parser("run", help="Run benchmark (mode 1 + mode 2) and plot.")
    p.add_argument(
        "--n", nargs="+", type=int, default=list(N_VALUES),
        help="Chain lengths to benchmark (default: %(default)s).",
    )
    p.add_argument(
        "-k", "--repeats", type=int, default=10,
        help="Number of measured runs per (N, mode). Default: %(default)s.",
    )
    p.add_argument(
        "-w", "--warmup", type=int, default=1,
        help="Number of warmup runs to discard before measuring. "
             "Default: %(default)s.",
    )
    p.add_argument("--skip-non-recursive", action="store_true")
    p.add_argument("--skip-recursive", action="store_true")
    p.add_argument("--no-plot", action="store_true",
                   help="Do not render plots after benchmarking.")
    p.add_argument("-v", "--verbose", action="store_true",
                   help="Echo each subprocess command.")


def _add_plot(sub: argparse._SubParsersAction) -> None:
    p = sub.add_parser("plot", help="Re-plot from results/benchmark.json.")
    p.add_argument("--report", type=Path, default=RESULTS_DIR / "benchmark.json")
    p.add_argument("--out-dir", type=Path, default=RESULTS_DIR)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="recursive-snark-bench",
        description="Empirical comparison of standard vs. recursive Groth16 SNARKs "
                    "on the iterated map x_{i+1} = x_i^2 + c.",
    )
    sub = parser.add_subparsers(dest="cmd", required=True)
    _add_run(sub)
    _add_plot(sub)

    args = parser.parse_args(argv)

    if args.cmd == "run":
        runner = Runner(verbose=args.verbose)
        run_full_benchmark(
            args.n,
            runner=runner,
            skip_non_recursive=args.skip_non_recursive,
            skip_recursive=args.skip_recursive,
            repeats=args.repeats,
            warmup=args.warmup,
        )
        if not args.no_plot:
            plot_all()
        return 0

    if args.cmd == "plot":
        plot_all(args.report, args.out_dir)
        return 0

    parser.error(f"unknown command: {args.cmd}")
    return 2


if __name__ == "__main__":
    sys.exit(main())
