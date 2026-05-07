pragma circom 2.1.6;

// Auto-generated for build/chain_100. Mirror of circuits/chain.circom
// with the chain length hard-coded to N = 100 (and K = 16 MiMC rounds).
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

component main {public [x_init, c]} = Chain(250, 16);
