pragma circom 2.1.6;

// Chain of N consecutive state transitions:
//   x_{i+1} = x_i^2 + c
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
//
// To benchmark several chain lengths, generate one circuit per N by
// tweaking the `Chain(N)` argument on the `main` line below (or use
// `python -m src.gen_chain N` to emit `chain_N.circom`).
template Chain(N) {
    signal input  x_init;
    signal input  c;
    signal output x_final;

    signal x[N + 1];
    x[0] <== x_init;

    for (var i = 0; i < N; i++) {
        x[i + 1] <== x[i] * x[i] + c;
    }

    x_final <== x[N];
}

component main {public [x_init, c]} = Chain(100);
