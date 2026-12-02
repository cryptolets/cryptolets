# `l1_mod_mul` example packages

These packages hold ready-to-use RTL for a modular multiplier.
Each field has two designs: one with the lowest latency and one with the smallest area.
Each design is for one fixed modulus, so use the design that matches your field.

| Field | Goal | Cycles | Latency (ns) | Synopsys DC area (um^2) | Package |
|---|---|---|---|---|---|
| bn254_base | latency | 2 | 2 | 65455.45 | `l1_mod_mul-2cdab8342689d9bc.tar.gz` |
| bn254_base | area | 4 | 4 | 52814.69 | `l1_mod_mul-3256d1dcdc3bbf34.tar.gz` |
| bn254_scalar | latency | 2 | 2 | 61895.23 | `l1_mod_mul-96998312ff807fac.tar.gz` |
| bn254_scalar | area | 4 | 4 | 49970.07 | `l1_mod_mul-5d39e75426ba2807.tar.gz` |
| bls12_381_base | latency | 3 | 3 | 112671.50 | `l1_mod_mul-adad041674c8e0fc.tar.gz` |
| bls12_381_base | area | 4 | 4 | 106859.25 | `l1_mod_mul-6c53f20bd4815d8e.tar.gz` |
| bls12_381_scalar | latency | 2 | 2 | 54006.22 | `l1_mod_mul-a4e3a1707decdd5b.tar.gz` |
| bls12_381_scalar | area | 4 | 4 | 44452.64 | `l1_mod_mul-050f6330d18e3ddc.tar.gz` |
| bls12_377_base | latency | 3 | 3 | 103441.12 | `l1_mod_mul-1d14cb0d3fa960e0.tar.gz` |
| bls12_377_base | area | 4 | 4 | 97824.47 | `l1_mod_mul-a43e2893fd215acd.tar.gz` |
| bls12_377_scalar | latency | 2 | 2 | 56521.46 | `l1_mod_mul-0095cd02a78a64ec.tar.gz` |
| bls12_377_scalar | area | 4 | 4 | 46280.02 | `l1_mod_mul-e29e8f0411377235.tar.gz` |
| pallas_base | latency | 2 | 2 | 56622.14 | `l1_mod_mul-4bc8302f815bcbc6.tar.gz` |
| pallas_base | area | 4 | 4 | 43475.56 | `l1_mod_mul-4c12fdb792deeb93.tar.gz` |
| vesta_base | latency | 2 | 2 | 52605.55 | `l1_mod_mul-1ddcc5c97df257be.tar.gz` |
| vesta_base | area | 4 | 4 | 42406.44 | `l1_mod_mul-b13f3c2787b84f61.tar.gz` |
| ed25519_base | latency | 2 | 2 | 48363.96 | `l1_mod_mul-823596704017076d.tar.gz` |
| ed25519_base | area | 4 | 4 | 38393.91 | `l1_mod_mul-30deaa0045e29d44.tar.gz` |

## Design details

- Each design is pipelined with an initiation interval of 1. The clock period is 1.0 ns, so the latency in ns is the number of cycles.
- Siemens Catapult generated the RTL for the GlobalFoundries 12 nm high-performance library (`gf12_highperf`).
- Synopsys DC synthesized each design. The area is the DC area, and all designs meet timing (worst slack 0.00 ns or more).
- Each package holds the Verilog, the SDC constraints and a `manifest.yaml` with the ports and metrics.

## Use a package

Extract a package with `tar -xzf <package>`, or install it into `build/` with `tessera unpack <package>`.
See [Packaging](../../../../docs/packaging.md) for the contents and the interface.

## Rebuild the designs

[sweep.yaml](sweep.yaml) gives the parameters of these designs. To build them again, run this command from the repository root:

```sh
tessera run l1_mod_mul -s kernels/l1/l1_mod_mul/examples/sweep.yaml --to syn
```

Some designs used another `syn_passes` value than the sweep file, so a rebuild can give another hash and a slightly different area.
