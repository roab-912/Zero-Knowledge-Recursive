pragma circom 2.1.6;

// Single state transition under the MiMC-style recurrence
//
//     t_0 = x_in
//     for r in 0..K-1:
//         t_{r+1} = (t_r + c)^7 + c        (mod BN254 scalar field)
//     x_out = t_K
//
// The x^7 monomial is bijective over the BN254 scalar field and is the
// standard MiMC S-box. K rounds is far below the cryptographic security
// target (a real MiMC-Feistel uses ~110 rounds with random round
// constants), but K=16 is plenty for a benchmark whose only purpose is
// to give the proving cost a non-trivial dependency on the chain length.
//
// One round costs 4 quadratic R1CS constraints (s^2, s^4, s^6, s^7),
// so K=16 rounds = 64 constraints per step. Used in MODE 1: we generate
// N independent proofs of this circuit, one per state transition, so the
// cumulative verifier cost is O(N).
//
// IMPORTANT: keep K in sync with `MIMC_ROUNDS` in `src/config.py` and
// with the value used in `chain.circom` — the Python reference iteration
// must match the circuit, otherwise witness generation fails.
template Step(K) {
    signal input  x_in;
    signal input  c;
    signal output x_out;

    signal t [K + 1];
    signal s [K];          // t_r + c
    signal s2[K];          // s^2
    signal s4[K];          // s^4
    signal s6[K];          // s^6
    signal s7[K];          // s^7

    t[0] <== x_in;
    for (var i = 0; i < K; i++) {
        s [i]    <== t[i] + c;
        s2[i]    <== s [i] * s [i];
        s4[i]    <== s2[i] * s2[i];
        s6[i]    <== s4[i] * s2[i];
        s7[i]    <== s6[i] * s [i];
        t[i + 1] <== s7[i] + c;
    }

    x_out <== t[K];
}

component main {public [x_in, c]} = Step(16);
