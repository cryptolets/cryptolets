# `l2_point_add_te` example packages

These packages hold ready-to-use RTL for a twisted Edwards point adder.
Each field has two designs: one with the lowest latency and one with the smallest area.
Each design is for one fixed field. Its modulus and curve constant are built into the logic.

| Field | Goal | Cycles | Latency (ns) | Synopsys DC area (um^2) | Package |
|---|---|---|---|---|---|
| ed25519 base | latency | 8 | 8 | 541318.46 | `l2_point_add_te-cd4427fc108618bc.tar.gz` |
| ed25519 base | area | 16 | 16 | 395015.01 | `l2_point_add_te-10933c6ef25a5398.tar.gz` |
| BLS12-377 ed base | latency | 8 | 8 | 661741.41 | `l2_point_add_te-03a4dfcf0301214e.tar.gz` |
| BLS12-377 ed base | area | 14 | 14 | 491088.54 | `l2_point_add_te-39c04e59534a318b.tar.gz` |
| BLS12-377 on-te base | latency | 11 | 11 | 1067093.94 | `l2_point_add_te-d6ce261f29723685.tar.gz` |
| BLS12-377 on-te base | area | 14 | 14 | 878990.13 | `l2_point_add_te-e8db5aad1682d0d4.tar.gz` |

## Design details

- The clock period is 1.0 ns, so the latency in ns is the number of cycles.
- The ed25519 and BLS12-377 ed designs use the `padd_te_add` form. The BLS12-377 on-te designs use the `padd_te_cyclone` form.
- Siemens Catapult generated the RTL for the GlobalFoundries 12 nm high-performance library (`gf12_highperf`).
- Synopsys DC synthesized each design. The area is the DC area, and all designs meet timing (worst slack 0.00 ns or more).
- Each package holds the Verilog, the SDC constraints and a `manifest.yaml` with the ports and metrics.

## Use a package

Extract a package with `tar -xzf <package>`, or install it into `build/` with `tessera unpack <package>`.
See [Packaging](../../../../docs/packaging.md) for the contents and the interface.

## Rebuild the designs

The designs need different flags, so five sweep files give their parameters:

- [sweep.yaml](sweep.yaml): the BLS12-377 ed and BLS12-377 on-te area designs.
- [sweep_latency_ed25519.yaml](sweep_latency_ed25519.yaml): the ed25519 latency design.
- [sweep_area_ed25519.yaml](sweep_area_ed25519.yaml): the ed25519 area design.
- [sweep_latency_bls12_377_ed.yaml](sweep_latency_bls12_377_ed.yaml): the BLS12-377 ed latency design.
- [sweep_latency_bls12_377_on_te.yaml](sweep_latency_bls12_377_on_te.yaml): the BLS12-377 on-te latency design. It was built on a prebuilt `l1_mod_mul`, so a rebuild gives another hash.

To build them again, run each file from the repository root:

```sh
tessera run l2_point_add_te -s kernels/l2/l2_point_add_te/examples/sweep.yaml --to syn
```

