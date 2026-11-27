# Packaging

A package lets you share a generated hardware design without repeating the Tessera build. It contains the RTL, timing constraints, ports, parameters, and available metrics for one design.

Use `tar` to extract the files for your own hardware project. Use `tessera unpack` to install the package for reuse as a child in another Tessera build.

## Open an RTL package

From the repository root, extract one of the [example packages](../kernels/l1/l1_mod_add/examples/README.md):

```bash
archive=kernels/l1/l1_mod_add/examples/l1_mod_add-a9b69918e7338692.tar.gz
tar -xzf "$archive"
```

This creates `l1_mod_add-a9b69918e7338692/` in the current directory. Extraction needs only `tar`, so you can use the RTL without installing Tessera or its build tools.

[What is inside](#what-is-inside) describes the extracted files. [Put the RTL into your design](#put-the-rtl-into-your-design) explains how to connect the hardware. Each kernel README lists its available examples and design details.

## Pack

To share your own design, first build it through `--to rtl`. Use [Analyze](analyze.md#see-the-results) to compare the results. Read the selected design's hash and parameters from `build/<kernel>/<hash>/design.yaml`. From the repository root, create an RTL-only archive:

```bash
read -r -p "Kernel name: " kernel
read -r -p "Completed design hash: " design_hash
tessera pack "$kernel" "$design_hash" -o packages/ --rtl-only
tar -tzf "packages/$kernel-$design_hash.tar.gz"
```

This writes `packages/<kernel>-<hash>.tar.gz` and prints its path. The `--rtl-only` option excludes synthesized netlists. Use this option for all example packages.

If the synthesis verdict `met_all` is not `true`, packing warns but still writes the archive. This includes designs built only through RTL. [Analyze](analyze.md#where-the-results-come-from) explains the verdicts.

## Unpack into Tessera

Import a package when a parent build needs it as a child. After [setup](../README.md#install), run this command from the repository root:

```bash
tessera unpack kernels/l1/l1_mod_add/examples/l1_mod_add-a9b69918e7338692.tar.gz
```

The command reads the archive directly and verifies its design identity. It installs the package under `build/<kernel>/<hash>/` and records it as a completed RTL build for parent reuse. With `tar`, the files remain in the folder you extracted instead.

Importing reuses the RTL without rerunning verification. The archive lacks the Siemens Catapult working files needed for RTL and gate-level simulation. To run those checks again, rebuild from the kernel sources.

[Sweeps](sweeps.md#pin-a-built-child) explains how to select the imported child with `deps.<kernel>.use` and verify compatibility.

## What is inside

The archive has one root folder, `<kernel>-<hash>/`:

| Path inside that folder | Contents |
|-------------------------|----------|
| `design.yaml` | Kernel name, design hash, and parameters. |
| `package/manifest.yaml` | Module name, ports, parameters, and available metrics. |
| `package/<kernel>.v` | Concatenated RTL, including child RTL. |
| `package/<kernel>.sdc` | Timing constraints, when available. |

RTL-only archives exclude `package/syn/` and its netlists. Archives also omit C++ sources, test samples, and tool working directories.

## Put the RTL into your design

1. Read `package/manifest.yaml`.
2. Add the file named by `rtl` to your hardware project.
3. Instantiate the module named by `module`.
4. Connect the ports listed in `ports` with their recorded widths.
5. Review the file named by `sdc` against your project constraints.

The `rtl` and `sdc` paths are relative to `package/`. The `sdc` field can be `null`. A constant built into the hardware needs no input port, so use the port list for that exact design.

### Combinational and sequential interfaces

`combinational: true` identifies a combinational core. For a sequential package, use the clock, reset, and control ports in its RTL. Port names and protocols depend on that design.

Existing sequential packages use `*_rsc_dat` data ports and `*_triosy_lz` outputs. These do not define a generic ready/valid interface. Review the RTL and its simulation interface before connecting control logic.

For example, the package extracted above has this port declaration:

```verilog
module l1_mod_add (
  a, b, q, z
);
  input [253:0] a;
  input [253:0] b;
  input [253:0] q;
  output [253:0] z;
```

Its manifest records `combinational: true`. An instance for that interface is:

```verilog
wire [253:0] a, b, q, z;
l1_mod_add u_add (.a(a), .b(b), .q(q), .z(z));
```

This snippet shows the connections. The [kernel README](../kernels/l1/l1_mod_add/README.md) defines the valid inputs and arithmetic.

### Latency and timing

The manifest's `latency` is in cycles. A combinational package records zero cycles and a `delay` in ns. The requested II is `params.ii`.

Use these values with the interface protocol to schedule inputs and capture outputs. See [Concepts](concepts.md) for latency and II definitions.

The package's constraints describe its original timing target. If your clock or I/O timing differs, apply your project constraints. Then rerun timing analysis.
