# `l0_int_sq` example packages

These packages hold ready-to-use RTL for an integer squarer.
Each width has two designs: one with the lowest latency and one with the smallest area.

| Width | Goal | Cycles | Latency (ns) | Synopsys DC area (um^2) | Package |
|---|---|---|---|---|---|
| 253 | latency | 0 | 0 | 24462.67 | `l0_int_sq-90a33ebbeab81d2b.tar.gz` |
| 253 | area | 0 | 0 | 24457.59 | `l0_int_sq-83a43a7668e31f24.tar.gz` |
| 254 | latency | 0 | 0 | 22348.61 | `l0_int_sq-7900aff22ab6011e.tar.gz` |
| 254 | area | 2 | 2 | 21692.44 | `l0_int_sq-04beadea41c46861.tar.gz` |
| 255 | latency | 0 | 0 | 24924.94 | `l0_int_sq-748a3c708d547cb5.tar.gz` |
| 255 | area | 0 | 0 | 24921.51 | `l0_int_sq-0433cea515b6d7a6.tar.gz` |
| 377 | latency | 0 | 0 | 53532.46 | `l0_int_sq-90fd5acb684d186a.tar.gz` |
| 377 | area | 0 | 0 | 53551.53 | `l0_int_sq-f628a332303ec513.tar.gz` |
| 381 | latency | 0 | 0 | 54284.51 | `l0_int_sq-6c0f4f4e83a80e56.tar.gz` |
| 381 | area | 0 | 0 | 53931.95 | `l0_int_sq-9883bca30477a2cf.tar.gz` |

## Design details

- The clock period is 1.0 ns, so the latency in ns is the number of cycles. A design with 0 cycles is combinational.
- Siemens Catapult generated the RTL for the GlobalFoundries 12 nm high-performance library (`gf12_highperf`).
- Synopsys DC synthesized each design. The area is the DC area, and all designs meet timing (worst slack 0.00 ns or more).
- Each package holds the Verilog, the SDC constraints and a `manifest.yaml` with the ports and metrics.

## Use a package

Extract a package with `tar -xzf <package>`, or install it into `build/` with `tessera unpack <package>`.
See [Packaging](../../../../docs/packaging.md) for the contents and the interface.

## Rebuild the designs

[sweep.yaml](sweep.yaml) gives the parameters of these designs. To build them again, run this command from the repository root:

```sh
tessera run l0_int_sq -s kernels/l0/l0_int_sq/examples/sweep.yaml --to syn
```

Some designs used another `syn_passes` value than the sweep file, so a rebuild can give another hash and a slightly different area.
