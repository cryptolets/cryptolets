# Concepts

Tessera lets you explore hardware implementations of arithmetic functions. Its kernel library supplies the algorithms and optimizations, while the build flow produces RTL and metrics for each design.

## Kernel, design, and sweep

A **kernel** defines a hardware function in C++. A **design** selects one set of parameters for that kernel, such as operand width and clock period. A **sweep** lists the combinations to build and compare.

For example, `l1_mod_add` is a kernel. Its quick-start sweep requests designs at 64, 128, and 256 bits:

```sh
tessera run l1_mod_add -s sweeps/quick_start_l1_mod_add.yaml --to rtl
```

The command generates and verifies RTL for each requested design. [Sweeps](sweeps.md) explains how to choose combinations. [Using Tessera](usage.md) explains how to select build stages.

## A hierarchy of building blocks

Tessera supports a general hierarchy of kernels. A kernel can compose other kernels, and this composition can continue across multiple levels. The current arithmetic library uses the following structure:

| Level | Arithmetic | Role |
|---|---|---|
| `l0` | Integer operations | Basic building blocks, such as addition and multiplication. |
| `l1` | Modular operations | Compose integer operations to compute in a finite field. |
| `l2` | Elliptic curve point operations | Compose modular operations to compute with curve points. |

Higher-level kernels reuse lower-level implementations and their optimizations. These include recursive multiplier decomposition and optimizations that use known field and curve constants. Sweeps select among the choices that each kernel supports.

These building blocks support cryptographic workloads, including ZKPs, FHE, and PQC. The [kernel table](kernels.md) links to each kernel's arithmetic, design choices, and examples.

## Child designs

A kernel that uses another kernel is its **parent**. The called kernel is its **child**. The sweep controls how Tessera builds each child:

- An **inline child** becomes part of the parent's HLS compilation.
- A **blackboxed child** has its own RTL package, which the parent uses as a component.

Tessera derives the child designs that each parent needs. Parents can share a packaged child when their required design configurations match. [Sweeps](sweeps.md#configure-child-designs) explains how to select packaged children and set their timing.

## Design identity

Tessera gives each design a 16-character **hash**, which identifies its configuration. The hash includes the kernel's design parameters and the relevant child, directive, and flag values.

The build path has this form:

```text
build/<kernel>/<hash>/
```

The generated `design.yaml` records the kernel, hash, readable name, and parameters. Source contents do not affect the hash. After a source change, follow the rebuild guidance in [Using Tessera](usage.md#rebuild-after-changes).

## Stages and packages

A **stage** is a checkpoint in the build flow. The stages cover code generation, C++ verification, HLS, RTL verification, synthesis, gate-level simulation, and power analysis. [Using Tessera](usage.md) maps these stages to commands and tools.

A **package** contains a design's reusable hardware and its manifest. The manifest describes the module, ports, parameters, and available metrics. A parent design or another hardware project can use the package. [Packaging](packaging.md) explains its contents and integration.

## Terms used in results

| Term | Meaning |
|---|---|
| Initiation interval (II) | The number of clock cycles between accepted inputs. |
| Latency | The time from an accepted input to its output. Reports can express it in cycles or time. |
| Period | The target clock period. |
| Slack | The time left between a signal's arrival and its required arrival time. Negative slack indicates a timing violation. |
| Field | The arithmetic domain for modular operations. These kernels use prime fields. |
| Fixed constant | A value built into the hardware. |
| Variable constant | A value supplied through an input port. |

[Analyze](analyze.md) explains the reported columns, units, and comparisons. Each kernel README gives its arithmetic and operand requirements.
