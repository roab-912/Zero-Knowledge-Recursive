pragma circom 2.1.6;

// Chain of N consecutive MiMC-style state transitions:
//
//     for step i = 0 .. N-1:
//         t_{i,0} = x_i
//         for round r = 0 .. K-1:
//             t_{i,r+1} = (t_{i,r} + c)^7 + c    (mod BN254 scalar field)
//         x_{i+1} = t_{i,K}
//
// In a true Groth16 proof-of-proof setting (cf. recursive.circom), the
// circuit verifies the previous SNARK and extends the trace by one step.
// Implementing the Groth16 verifier inside Circom requires non-native
// pairing arithmetic (e.g. circom-pairing) and is intractable for a quick
// benchmark. We therefore use the standard *Circom-friendly* equivalent:
// flatten the whole iterated computation into a single circuit. The
// resulting proof attests that *all* N transitions were executed correctly
// from a single statement — exactly the compression effect we want to
// measure. See README.md for the formal mapping.
//
// MODE 2 (recursion / compression): a single proof covers the full chain.
// One step costs 4 * K constraints, so the chain has 4 * K * N constraints
// and exposes Groth16's O(M log M) prover curve as N grows — while the
// verifier cost stays constant (O(1) pairing checks).
//
// IMPORTANT: keep K in sync with `MIMC_ROUNDS` in `src/config.py` and
// with the value used in `step.circom`.
//
// To benchmark several chain lengths, generate one circuit per N by
// tweaking the `Chain(N, K)` argument on the `main` line below (or use
// `python -m src.gen_chain N` to emit `chain_N.circom`).
template Chain(N, K) {
    signal input  x_init;
    signal input  c;
    signal output x_final;

    signal x[N + 1];
    signal s [N][K];
    signal s2[N][K];
    signal s4[N][K];
    signal s6[N][K];
    signal s7[N][K];
    signal t [N][K + 1];

    x[0] <== x_init;

    for (var i = 0; i < N; i++) {
        t[i][0] <== x[i];
        for (var j = 0; j < K; j++) {
            s [i][j]    <== t[i][j] + c;
            s2[i][j]    <== s [i][j] * s [i][j];
            s4[i][j]    <== s2[i][j] * s2[i][j];
            s6[i][j]    <== s4[i][j] * s2[i][j];
            s7[i][j]    <== s6[i][j] * s [i][j];
            t[i][j + 1] <== s7[i][j] + c;
        }
        x[i + 1] <== t[i][K];
    }

    x_final <== x[N];
}

component main {public [x_init, c]} = Chain(100, 16);
