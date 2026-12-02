# `l0_int_add` example packages

These packages hold ready-to-use RTL for an integer adder, one design for each width.
The widths are the base and scalar field widths of BN254, BLS12-381, BLS12-377, Pallas, Vesta and ed25519.

| Width | Delay (ns) | Catapult area (um^2) | Synopsys DC area (um^2) | Package |
|---|---|---|---|---|
| 253 | 0.71 | 323.48 | 306.35 | `l0_int_add-27b8ceac50ae0326.tar.gz` |
| 254 | 0.71 | 324.76 | 307.80 | `l0_int_add-c7419c75c7cfdd2c.tar.gz` |
| 255 | 0.71 | 326.04 | 309.09 | `l0_int_add-0b3193f03f0e5b5d.tar.gz` |
| 377 | 0.21 | 480.36 | 472.51 | `l0_int_add-6e2c6c01845d521b.tar.gz` |
| 381 | 0.21 | 485.01 | 477.87 | `l0_int_add-704b3a8f27aae6f1.tar.gz` |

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
tessera run l0_int_add -s kernels/l0/l0_int_add/examples/sweep.yaml --to syn
```
