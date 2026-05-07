# Recursive SNARK Benchmark

Empirical demonstration that the verification cost of a Groth16 proof
collapses from `O(N)` to `O(1)` when you replace **N independent proofs**
of an iterated computation with **a single proof that compresses the whole
chain**.

The iterated computation is a MiMC-style recurrence

```
x_{i+1} = MiMC_K(x_i, c)
        = (((... ((x_i + c)^7 + c) ...)^7 + c)^7 + c    // K rounds
                                                  (mod p, BN254 scalar field)
```

with `x_0` and `c` public. The `x^7` monomial is the standard MiMC S-box
over BN254. Each round costs 4 quadratic R1CS constraints, so a single
step compiles to `4·K` constraints and a length-`N` chain to `4·K·N`.
We default to `K = 16` (64 constraints/step). Pushing K up makes the
chain circuit grow faster, which exposes the prover's `O(M log M)` cost
in Mode 2 — without that the chain is too small for any cryptographic
work to be visible above Groth16's fixed setup overhead.

## Two benchmark modes

| Mode | Circuit | What is proven | Verifier cost | Total proof size |
|------|---------|----------------|---------------|------------------|
| 1 — standard  | `step.circom`  | one transition | run N times → `O(N)` | `O(N)` |
| 2 — recursive | `chain.circom` | N transitions in one shot | run once → `O(1)` | `O(1)` |

`recursive.circom` documents the *true* IVC shape — a circuit that
verifies the previous proof and extends the trace by one step. Implementing
the Groth16 verifier inside Circom requires non-native pairings (BN254
inside BN254), which is intractable for a teaching benchmark; we use
`chain.circom` as the Circom-friendly proxy. It exhibits exactly the
properties we want to measure (constant proof size, constant verifier
cost), so the empirical curves carry over.

## Layout

```
circuits/
  step.circom        single transition
  chain.circom       N-transition chain (parameterised by N)
  recursive.circom   conceptual proof-of-proof (documentation only)

src/
  config.py          parameters, paths, BN254 prime
  runner.py          subprocess wrapper around `snarkjs` + witness gen
  benchmark.py       Mode-1 and Mode-2 measurement loops
  plot.py            matplotlib renderers
  gen_chain.py       emit `chain_N.circom` for several N

main.py              CLI: `run` / `plot`
requirements.txt     matplotlib
```

## Expected build directories

The Python orchestrator does **not** compile circuits or run the trusted
setup — that is done with your own `circom` + `snarkjs` commands. It just
consumes the resulting artefacts. For each circuit it expects a directory
shaped like:

```
build/<name>/
  circuit.r1cs
  circuit_js/circuit.wasm
  circuit_js/generate_witness.js
  circuit_final.zkey
  verification_key.json
```

Default names (see `src/config.py`):

```
build/step/             # for step.circom
build/chain_1/          # for chain.circom compiled with Chain(1)
build/chain_5/          # ...
build/chain_10/
build/chain_25/
build/chain_50/
build/chain_100/
```

You can tweak the chain length by editing the `Chain(N, K)` argument on
the `component main` line of `chain.circom`, or auto-generate one file
per length with:

```
python -m src.gen_chain 1 5 10 25 50 100
```

The number of MiMC rounds `K` is a second template parameter. The
default `K = 16` is hard-coded in three places that **must stay in
sync**: `circuits/step.circom`, `circuits/chain.circom`, and
`MIMC_ROUNDS` in `src/config.py`. If you bump `K` (or the largest `N`)
high enough that `4·K·N` exceeds the powers-of-tau ceremony size, you
also need to redo the trusted setup with a larger `pot` file (e.g.
`pot15` for up to `2^15 = 32768` constraints).

## Running the benchmark

```
pip install -r requirements.txt
python main.py run                          # full benchmark + plots
python main.py run --n 1 10 100             # subset of N values
python main.py run --skip-recursive         # if chain_N builds are missing
python main.py plot                         # re-render from results/benchmark.json
```

Outputs land in `results/`:

```
results/benchmark.json    # raw measurements
results/verify_time.png   # O(N) vs O(1) verification curve
results/proof_size.png    # cumulative vs constant proof size
results/prove_time.png    # where the prover work is shifted
results/summary.png       # 3-panel overview
```

## Interpretation

- **Verifier**: Mode 2 stays flat (one Groth16 verification, ~constant)
  while Mode 1 grows linearly with N. This is the headline result.
- **Size**: same shape — the on-chain footprint of Mode 1 is the
  concatenation of N proofs, Mode 2 ships a single ~constant-size proof.
- **Prover**: Mode 2 is *not* free — the cost is shifted to a larger
  circuit. This is the standard rollup trade-off: heavy off-chain proving,
  cheap on-chain verification.

## License and reuse

**Copyright © Rémi Barbier. All rights reserved.**

This repository is published for the purposes of transparency, peer review,
and reproducibility. **No open-source licence is granted.** The absence of a
permissive licence (such as MIT, Apache-2.0, BSD, or GPL) is intentional:
this work is *not* free or open-source software in the legal sense of those
terms, and the author retains the entirety of the rights conferred by the
French *Code de la propriété intellectuelle* and, where applicable, the
Berne Convention.

Permitted, without prior written consent:

* viewing the source on this hosting platform;
* citing this work in academic or professional publications, with proper
  attribution to the author and a stable reference to this repository;
* executing the code locally for the **sole purpose of personal study,
  scientific verification, or reproduction of any results published herein**,
  in a private, non-commercial setting;
* quoting short excerpts (limited and non-substantial, in the sense of *fair
  use* / *courte citation*) within a properly attributed publication.

Not permitted, absent prior written authorisation from the author:

* redistribution, in source or compiled form, in whole or in part;
* the production of derivative works (forks, ports, refactorings,
  translations, integrations into other codebases);
* any commercial use, whether direct or indirect, including in
  proof-of-concept pilots, internal tooling, or hosted services;
* the use of this work, in whole or in part, to train, fine-tune, or
  otherwise inform the behaviour of automated systems (machine-learning
  models, code-generation models, retrieval-augmented systems);
* the removal or alteration of authorship, copyright, or licensing notices.

Requests for any use beyond the permissions enumerated above must be
addressed in writing to the author; such requests will be considered on a
case-by-case basis.

This notice is provided in good faith and is not intended to be exhaustive;
no clause of this section shall be construed to grant, by implication,
estoppel, or otherwise, any licence under any patent, trademark, copyright,
or other intellectual property right, except as explicitly stated above.
