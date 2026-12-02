# `l0_int_sub` example packages

These packages hold ready-to-use RTL for an integer subtractor, one design for each width.
The widths are the base and scalar field widths of BN254, BLS12-381, BLS12-377, Pallas, Vesta and ed25519.

| Width | Delay (ns) | Catapult area (um^2) | Synopsys DC area (um^2) | Package |
|---|---|---|---|---|
| 253 | 0.71 | 344.51 | 327.24 | `l0_int_sub-27b8ceac50ae0326.tar.gz` |
| 254 | 0.71 | 345.88 | 328.77 | `l0_int_sub-c7419c75c7cfdd2c.tar.gz` |
| 255 | 0.72 | 347.24 | 330.14 | `l0_int_sub-0b3193f03f0e5b5d.tar.gz` |
| 377 | 0.22 | 511.49 | 504.24 | `l0_int_sub-6e2c6c01845d521b.tar.gz` |
| 381 | 0.22 | 516.47 | 509.93 | `l0_int_sub-704b3a8f27aae6f1.tar.gz` |

## Design details

- Each design is combinational, so the delay is the delay of the logic.
- Siemens Catapult generated the RTL for the GlobalFoundries 12 nm high-performance library (`gf12_highperf`).
- The delay and the Catapult area are Siemens Catapult estimates.
- Synopsys DC synthesized each design. All designs meet timing (worst slack 0.00 ns or more).
- Each package holds the Verilog, the SDC constraints and a `manifest.yaml` with the ports and metrics.

## Use a package

Extract a package with `tar -xzf <package>`, or install it into `build/` with `tessera unpack <package>`.
See [Packaging](../../../../docs/packaging.md) for the contents and the interface.

## Rebuild the designs

[sweep.yaml](sweep.yaml) gives the parameters of these designs. To build them again, run this command from the repository root:

```sh
tessera run l0_int_sub -s kernels/l0/l0_int_sub/examples/sweep.yaml --to syn
```
