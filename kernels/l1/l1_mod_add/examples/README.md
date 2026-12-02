# `l1_mod_add` example packages

These packages hold ready-to-use RTL for a modular adder, one design for each width.
The widths are the base and scalar field widths of BN254, BLS12-381, BLS12-377, Pallas, Vesta and ed25519.

Each design takes the modulus `q` as an input port. As a result, one design serves every prime field of its width.

| Width | Delay (ns) | Catapult area (um^2) | Synopsys DC area (um^2) | Package |
|---|---|---|---|---|
| 253 | 0.77 | 792.51 | 733.50 | `l1_mod_add-da683b4b3bfee629.tar.gz` |
| 254 | 0.77 | 795.56 | 736.61 | `l1_mod_add-a9b69918e7338692.tar.gz` |
| 255 | 0.77 | 770.06 | 739.67 | `l1_mod_add-99a3307bf056a3b3.tar.gz` |
| 377 | 0.28 | 1116.07 | 1116.26 | `l1_mod_add-a4e65c4282874d36.tar.gz` |
| 381 | 0.28 | 1127.01 | 1130.45 | `l1_mod_add-80b0c140a5c5db72.tar.gz` |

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
tessera run l1_mod_add -s kernels/l1/l1_mod_add/examples/sweep.yaml --to syn
```
