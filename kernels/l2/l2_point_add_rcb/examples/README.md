# `l2_point_add_rcb` example packages

These packages hold ready-to-use RTL for a complete projective point adder (Renes, Costello and Batina, Algorithm 7).
Each field has two designs: one with the lowest latency and one with the smallest area.
Each design is for one fixed field. Its modulus and curve constants are built into the logic.

| Point | Goal | Cycles | Latency (ns) | Synopsys DC area (um^2) | Package |
|---|---|---|---|---|---|
| BN254 base (254 bits) | latency | 9 | 9 | 941721.92 | `l2_point_add_rcb-b9ae97cae975713f.tar.gz` |
| BN254 base (254 bits) | area | 16 | 16 | 738994.21 | `l2_point_add_rcb-58951c455d5ae33c.tar.gz` |
| BLS12-381 base (381 bits) | latency | 11 | 11 | 1778012.80 | `l2_point_add_rcb-e6e2ca9b4c6bea0e.tar.gz` |
| BLS12-381 base (381 bits) | area | 16 | 16 | 1476993.60 | `l2_point_add_rcb-4fcefc0d4c0f8805.tar.gz` |
| BLS12-377 base (377 bits) | latency | 10 | 10 | 1579580.02 | `l2_point_add_rcb-e43339112791d1bf.tar.gz` |
| BLS12-377 base (377 bits) | area | 18 | 18 | 1352667.85 | `l2_point_add_rcb-27a39636b9707014.tar.gz` |
| Pallas base (255 bits) | latency | 6 | 6 | 768497.11 | `l2_point_add_rcb-f72906456a99ba44.tar.gz` |
| Pallas base (255 bits) | area | 15 | 15 | 593659.84 | `l2_point_add_rcb-fd94d18ef9aa3c3a.tar.gz` |
| Vesta base (255 bits) | latency | 6 | 6 | 764628.21 | `l2_point_add_rcb-1e3f9fb3a8375fe2.tar.gz` |
| Vesta base (255 bits) | area | 16 | 16 | 571995.46 | `l2_point_add_rcb-1110b58908eed6c1.tar.gz` |

## Design details

- The clock period is 1.0 ns, so the latency in ns is the number of cycles.
- Siemens Catapult generated the RTL for the GlobalFoundries 12 nm high-performance library (`gf12_highperf`).
- Synopsys DC synthesized each design. The area is the DC area, and all designs meet timing (worst slack 0.00 ns or more).
- Each package holds the Verilog, the SDC constraints and a `manifest.yaml` with the ports and metrics.

## Use a package

Extract a package with `tar -xzf <package>`, or install it into `build/` with `tessera unpack <package>`.
See [Packaging](../../../../docs/packaging.md) for the contents and the interface.

## Rebuild the designs

The designs need different flags, so four sweep files give their parameters:

- [sweep.yaml](sweep.yaml): the five area designs.
- [sweep_latency.yaml](sweep_latency.yaml): the BN254, BLS12-377 and Vesta latency designs.
- [sweep_latency_pallas.yaml](sweep_latency_pallas.yaml): the Pallas latency design.
- [sweep_latency_bls12_381.yaml](sweep_latency_bls12_381.yaml): the BLS12-381 latency design. It reuses a built `l1_mod_mul` (`0aeb868cace100cf`), so build that design first.

To build them again, run each file from the repository root:

```sh
tessera run l2_point_add_rcb -s kernels/l2/l2_point_add_rcb/examples/sweep.yaml --to syn
```

