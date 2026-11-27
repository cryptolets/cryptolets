![Tessera](imgs/mosaic.jpg)

# Tessera: A Framework for Cryptographic Hardware Kernels

Tessera combines a hierarchical library of arithmetic kernels, hardware optimizations, and automated design space exploration for cryptographic hardware. A **kernel** defines a hardware function in C++. Integer kernels provide the building blocks for modular arithmetic, which in turn supports elliptic curve point operations. The library implements recursive multiplier decomposition, constant hardwiring, optimized modular-reduction algorithms, etc. These building blocks support workloads such as zero-knowledge proofs (ZKPs), fully homomorphic encryption (FHE), and post-quantum cryptography (PQC).

A **sweep** lists the design choices to explore: algorithms, operand widths, clock periods, and throughput targets. Tessera derives the child designs that each parent needs and reuses matching RTL components across parents. It generates RTL, verifies designs with test samples, and runs logic synthesis and power analysis through the selected stages. The resulting area, timing, and power metrics let you compare implementations without rewriting the arithmetic for each design. New kernels can extend the same flow to hardware domains beyond cryptography.

## Install

### Prerequisites

| Tool | Recorded version | Role |
|---|---|---|
| Siemens Catapult HLS Ultra | 2026.1 | C++ verification and high-level synthesis (HLS) |
| Siemens QuestaSim | 2026.2 | RTL and gate-level simulation |
| Synopsys DC | Y-2026.03 | Logic synthesis |
| Synopsys PrimePower | Y-2026.03 | Power analysis |
| AMD Vivado | 2026.1 | FPGA synthesis |
| Python | 3.9.25 | Tessera commands and reference models |

### Setup

Run these commands from the repository root:

```sh
bash setup.sh
source .venv/bin/activate
cp config.yaml.tmpl config.yaml
```

The setup creates a Python environment and installs the `tessera` command. Set the tool paths and add a technology entry for your ASIC cell library in `config.yaml`. The comments in [config.yaml.tmpl](config.yaml.tmpl) explain the entries.

## Quick Start

This example builds three versions of the modular-addition kernel, `l1_mod_add`, at 64, 128, and 256 bits. You will generate their RTL, compare the results, then optionally continue to logic synthesis and power analysis.

The [quick-start sweep](sweeps/quick_start_l1_mod_add.yaml) contains these widths and selects `tech_type: [gf12_highperf]`. Match this name to the technology entry in your `config.yaml`. Run all commands from the repository root.

### Generate RTL

The `run` command takes a kernel name and a sweep file (`-s`). It builds the designs described by that file. Here, `--to rtl` runs through RTL verification:

```sh
tessera run l1_mod_add -s sweeps/quick_start_l1_mod_add.yaml --to rtl
```

For each width, Tessera verifies the C++ implementation, converts it to RTL through HLS, and verifies the RTL with the testbench. The terminal shows progress and a summary of completed steps.

### Monitor and compare results

Use `analyze` to see the available metrics (e.g. area, latency, and power) in one table. Each row describes a design, so you can compare results across the three widths:

```sh
tessera analyze l1_mod_add
```

Rerun this command during a sweep to monitor progress through completed steps and newly available metrics. Designs appear in the table once their RTL packages exist.

At this stage, the table shows HLS estimates. Synthesis and power metrics appear after their stages run. [Analyze](docs/analyze.md) explains the metrics and how to filter or export them.

The generated RTL is in `build/l1_mod_add/<hash>/package/l1_mod_add.v`. The `<hash>` identifies one design's folder. The same package folder contains `manifest.yaml`, which records the ports, parameters, and metrics for that design. See [Packaging](docs/packaging.md#what-is-inside) for the package layout and how to use its contents.

### Continue to synthesis and power analysis

These optional stages reuse the RTL from the first run. Before these steps, configure the synthesis tools and the simulation models for your cell library.

Logic synthesis maps the generated RTL to gates from your cell library. This gives area and timing results for that library. Run only the synthesis stage on the existing RTL:

```sh
tessera run l1_mod_add -s sweeps/quick_start_l1_mod_add.yaml --only syn
```

Next, gate-level simulation verifies the synthesized circuit. Power analysis uses the recorded signal activity to estimate power:

```sh
tessera run l1_mod_add -s sweeps/quick_start_l1_mod_add.yaml --from gls --to pwr
```

The current tool integrations use Synopsys DC for synthesis, Siemens QuestaSim for gate-level simulation, and Synopsys PrimePower for power analysis.

Rerun the analysis to see the additional metrics:

```sh
tessera analyze l1_mod_add
```

See [Running](docs/running.md) for tool requirements and control over individual stages.

## Use an example package

An example package lets you use generated RTL in your own hardware without running the Tessera build flow. It contains the RTL, timing constraints, and a description of the design's ports and parameters.

For example, extract a package from the [modular-addition examples](kernels/l1/l1_mod_add/examples/README.md):

```sh
archive=kernels/l1/l1_mod_add/examples/l1_mod_add-a9b69918e7338692.tar.gz
tar -xzf "$archive"
```

The extracted folder contains the design's RTL package. See [Packaging](docs/packaging.md) for how to connect its ports, apply its timing constraints, or reuse it in another Tessera build.

## Documentation

Start with **Concepts** for the terms used throughout the framework, or **Kernels** to find a hardware function. Then choose a guide for the task you want to complete:

| Goal | Guides |
|---|---|
| Understand the framework | [Concepts](docs/concepts.md): kernels, designs, sweeps, and how they relate. |
| Find a kernel | [Kernels](docs/kernels.md): available kernels, their status, and links to their individual guides. |
| Explore design choices | [Sweeps](docs/sweeps.md): select parameter combinations. [Running](docs/running.md): choose stages and repeat or continue work. |
| Compare results | [Analyze](docs/analyze.md): interpret area, timing, and power, then filter or export the results. |
| Use generated hardware | [Packaging](docs/packaging.md): integrate RTL into your design or share it with another user. |
| Add a hardware function | [Writing Kernels](docs/writing-kernels.md): create an implementation, testbench, and sweep. [Verification](docs/verification.md): understand the checks and investigate failures. |
| Extend or contribute to Tessera | [Architecture](docs/architecture.md): component responsibilities and tool integration. [Contributing](CONTRIBUTING.md): development setup and checks for a change. |

## Authors

Gaurav Kuwar

## Citing

Use the citation in [CITATION.md](CITATION.md) for research that uses Tessera.

## License

The project license is undecided. [LICENSE](LICENSE) is a placeholder until the project selects one.
