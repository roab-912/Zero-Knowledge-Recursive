pragma circom 2.1.6;

// Auto-generated for build/step. Mirror of circuits/step.circom.
// Single MiMC-style state transition: x_out = MiMC_K(x_in, c).
template Step(K) {
    signal input  x_in;
    signal input  c;
    signal output x_out;

    signal t [K + 1];
    signal s [K];
    signal s2[K];
    signal s4[K];
    signal s6[K];
    signal s7[K];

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
