# `l0_int_mul` example packages

These packages hold ready-to-use RTL for an integer multiplier with a full-width output.
Each width has two designs: one with the lowest latency and one with the smallest area.

| Width | Goal | Cycles | Latency (ns) | Synopsys DC area (um^2) | Package |
|---|---|---|---|---|---|
| 253 | latency | 0 | 0 | 33524.99 | `l0_int_mul-b578bf004ef07b0c.tar.gz` |
| 253 | area | 2 | 2 | 28594.42 | `l0_int_mul-ece9d58ebd57d520.tar.gz` |
| 254 | latency | 0 | 0 | 33715.02 | `l0_int_mul-28a0b96fbefa1e2a.tar.gz` |
| 254 | area | 2 | 2 | 28723.28 | `l0_int_mul-e16c48f5eba8eeb3.tar.gz` |
| 255 | latency | 0 | 0 | 34224.30 | `l0_int_mul-e5c622915d6be13f.tar.gz` |
| 255 | area | 3 | 3 | 28856.50 | `l0_int_mul-710159863a6c760c.tar.gz` |
| 377 | latency | 0 | 0 | 72570.07 | `l0_int_mul-256b8bcd00b179ab.tar.gz` |
| 377 | area | 3 | 3 | 58988.12 | `l0_int_mul-9fdac32a7f25c82d.tar.gz` |
| 381 | latency | 0 | 0 | 73972.40 | `l0_int_mul-7538bd71b128ed8b.tar.gz` |
| 381 | area | 3 | 3 | 60017.81 | `l0_int_mul-8162f5bb371e072b.tar.gz` |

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
tessera run l0_int_mul -s kernels/l0/l0_int_mul/examples/sweep.yaml --to syn
```

Some designs used another `syn_passes` value than the sweep file, so a rebuild can give another hash and a slightly different area.
