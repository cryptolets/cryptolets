# `l2_point_add_sw` example packages

These packages hold ready-to-use RTL for a short Weierstrass point adder.
Each field has two designs: one with the lowest latency and one with the smallest area.
Each design is for one fixed field. Its modulus and curve constant are built into the logic.

| Field | Goal | Cycles | Latency (ns) | Synopsys DC area (um^2) | Package |
|---|---|---|---|---|---|
| BN254 base | latency | 16 | 16 | 1436009.24 | `l2_point_add_sw-b11f7757eb5a1547.tar.gz` |
| BN254 base | area | 32 | 32 | 891261.72 | `l2_point_add_sw-5012910a91edde6b.tar.gz` |
| BLS12-381 base | latency | 21 | 21 | 2348639.03 | `l2_point_add_sw-f23e48a4d1238765.tar.gz` |
| BLS12-381 base | area | 37 | 37 | 1802896.14 | `l2_point_add_sw-58b60244c8f588d1.tar.gz` |
| BLS12-377 base | latency | 20 | 20 | 2648584.59 | `l2_point_add_sw-6b49799abb794b59.tar.gz` |
| BLS12-377 base | area | 43 | 43 | 1682458.20 | `l2_point_add_sw-7ebb030dace827a8.tar.gz` |

## Design details

- The clock period is 1.0 ns, so the latency in ns is the number of cycles.
- All designs use Montgomery reduction and the `pdbl_a0` doubling form.
- Siemens Catapult generated the RTL for the GlobalFoundries 12 nm high-performance library (`gf12_highperf`).
- Synopsys DC synthesized each design. The area is the DC area, and all designs meet timing (worst slack 0.00 ns or more).
- Each package holds the Verilog, the SDC constraints and a `manifest.yaml` with the ports and metrics.

## Use a package

Extract a package with `tar -xzf <package>`, or install it into `build/` with `tessera unpack <package>`.
See [Packaging](../../../../docs/packaging.md) for the contents and the interface.

## Rebuild the designs

[sweep.yaml](sweep.yaml) gives the parameters of these designs. To build them again, run this command from the repository root:

```sh
tessera run l2_point_add_sw -s kernels/l2/l2_point_add_sw/examples/sweep.yaml --to syn
```

Some designs used another `syn_passes` value than the sweep file, so a rebuild can give another hash and a slightly different area.
