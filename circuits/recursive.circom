pragma circom 2.1.6;

// =====================================================================
// CONCEPTUAL recursive (proof-of-proof) circuit.
//
// In an *incrementally verifiable computation* (IVC) style construction,
// the recursive circuit at step i+1 proves the statement:
//
//     "I know a valid Groth16 proof π_i for state x_i,
//      and x_{i+1} = MiMC_K(x_i, c)."
//
// Schematically:
//
//     inputs (private): π_i, vk
//     inputs (public) : x_i, x_{i+1}, c
//
//     constraints:
//         Groth16Verify(vk, [x_i, c], π_i) == 1
//         x_{i+1} == MiMC_K(x_i, c)        // K rounds of (t + c)^7 + c
//
// Implementing Groth16Verify natively in Circom requires emulating the
// BN254 pairing inside a BN254 SNARK (non-native field arithmetic), which
// blows the constraint budget far past what makes sense for a teaching
// benchmark. Production systems sidestep this with cycle-of-curves
// (BLS12-377 / BW6-761), Halo2/Nova-style folding, or Plonky2.
//
// We therefore keep this file as documentation of the *intended* shape
// and use `chain.circom` as the practical Circom-friendly proxy for the
// "Mode 2 / recursive" benchmark — it exhibits the same O(1) verification
// and constant proof size, which is the property we are measuring.
// =====================================================================

// Placeholder template — DO NOT compile. Reading-only.
template RecursiveStep(K) {
    signal input  x_prev;
    signal input  c;
    signal output x_next;

    // Verifier sub-circuit would go here, e.g.:
    //   component verifier = Groth16Verifier();
    //   verifier.proof  <== prev_proof;
    //   verifier.public <== [x_prev, c];
    //   verifier.vk     <== vk;
    //   verifier.ok === 1;

    signal t [K + 1];
    signal s [K];
    signal s2[K];
    signal s4[K];
    signal s6[K];
    signal s7[K];

    t[0] <== x_prev;
    for (var i = 0; i < K; i++) {
        s [i]    <== t[i] + c;
        s2[i]    <== s [i] * s [i];
        s4[i]    <== s2[i] * s2[i];
        s6[i]    <== s4[i] * s2[i];
        s7[i]    <== s6[i] * s [i];
        t[i + 1] <== s7[i] + c;
    }

    x_next <== t[K];
}
