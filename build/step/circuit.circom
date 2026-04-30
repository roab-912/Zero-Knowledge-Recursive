pragma circom 2.1.6;

// Single state transition:
//   x_out = x_in^2 + c   (mod p, where p is the BN254 scalar field)
//
// Proves that one iteration of the recurrence x_{i+1} = x_i^2 + c was
// performed correctly. Used in MODE 1 (no recursion) where we generate
// N independent proofs, one per step.
template Step() {
    signal input  x_in;
    signal input  c;
    signal output x_out;

    signal x_squared;
    x_squared <== x_in * x_in;
    x_out     <== x_squared + c;
}

component main {public [x_in, c]} = Step();
