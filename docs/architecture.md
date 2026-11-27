# Architecture

The same hardware function can have several useful implementations. Algorithm choices and timing targets affect area, latency, and power, so finding a suitable design requires multiple builds. Those builds often share components and use the same tools. Tessera organizes this work around a reusable kernel library, a scheduler, and a sequence of build steps.

## Choosing designs

The [kernel library](../kernels/) provides hardware functions in C++, along with their implementation choices, optimizations, and tests. You select a kernel and describe the choices to explore in a **sweep**. Each combination becomes a **design**: one configuration of that kernel.

[Sweep processing](../tessera/sweep.py) expands the requested combinations, derives related parameters, and removes invalid or duplicate designs. This lets one kernel implementation support many design choices without a separate build procedure for each. [Sweeps](sweeps.md) explains how to specify those choices.

## Sharing child designs

Larger kernels often combine smaller kernels. Tessera calls the larger kernel the **parent** and the kernels it uses its **children**. Children can have children of their own, so the same approach supports a hierarchy of hardware functions.

For each parent design, the [scheduler](../tessera/schedule.py) determines which child designs it needs. A child can remain part of the parent's compilation or become a separate RTL component. When several parents need the same separate child design, Tessera shares its build results between them.

A separate child produces a **package** with its RTL, interface, and hardware metrics. The parent uses this package to incorporate the child into its own design. This reuse carries both the implementation and its optimizations into larger functions. [Concepts](concepts.md#child-designs) explains the two ways to build children.

## Coordinating the builds

Once the required designs are known, the scheduler puts their kernels in build order. Children come first so their packages are available when their parents need them. Matching completed child builds can also supply those packages without another build.

The [execution core](../tessera/core.py) carries out this schedule, one kernel at a time. It divides the work into **steps**, such as source generation or logic synthesis. Each step prepares its inputs, runs its operation, and records its results.

For a kernel with several designs, the core runs the current step across those designs before it starts the next step. Designs can run in parallel within that step, subject to available resources and tool licenses. Designs that lack required earlier results cannot proceed. [Using Tessera](usage.md) explains how to select stages, resume work, and rebuild designs.

## Building each design

Once Tessera selects a design and resolves its children, the build turns that configuration into hardware. It first prepares and verifies the C++ implementation, then generates and verifies RTL. The RTL can serve as a reusable component or continue through synthesis to obtain metrics for the target hardware.

The diagram follows this progression. Each step supplies files and results that the next step needs. [Using Tessera](usage.md) explains how to stop at an intermediate stage or continue an existing build.

![Design flow from kernel sources and child packages through verification, synthesis, and power analysis](figures/design_flow.png)

### Prepare the implementation and test inputs

Generation applies the selected parameters to the reusable kernel implementation. Tessera creates the source wrappers and tool scripts that define the design's interface and build configuration. For packaged children, it supplies their RTL, ports, and timing information so the parent can use them as existing components.

The kernel's sample generator also produces test inputs and expected outputs from the reference models. These establish the behavior that the C++ and RTL implementations must reproduce for those inputs.

### Verify the C++ implementation and generate RTL

The Siemens Catapult step begins with C++ verification. It runs the kernel's testbench on the generated inputs, and Tessera compares the outputs with the reference results. This checks the configured implementation before conversion to RTL.

Siemens Catapult then performs high-level synthesis (HLS). It converts the C++ operations into hardware using the requested clock period and throughput target. The result includes RTL and initial area, latency, and delay estimates.

Siemens QuestaSim simulates the generated RTL through the Siemens Catapult verification flow. Tessera compares its outputs with the expected results for the same samples. This checks that the generated hardware reproduces the expected behavior. [Verification](verification.md) describes the checks and sample coverage.

Tessera collects the RTL, interface, timing constraints, and HLS metrics into a package. At this point, another parent design can reuse the hardware, or the build can continue to logic synthesis.

### Map the RTL to the target hardware

For ASIC targets, Synopsys DC maps the RTL to gates from the selected cell library. The output is a **gate netlist**: the circuit expressed as library cells and their connections. Its area and timing metrics describe that mapped circuit. Tessera can select designs for this step using their HLS estimates, so detailed synthesis can focus on selected alternatives.

For FPGA targets, AMD Vivado maps the RTL to FPGA resources and reports resource use and timing. This synthesis runs within the Siemens Catapult step. The current FPGA flow ends here. The remaining steps use the ASIC gate netlist.

### Verify the gate netlist and record activity

Logic synthesis changes how the circuit is implemented, so the next step verifies the mapped circuit. Tessera substitutes the gate netlist for the RTL in the verification testbench. Siemens QuestaSim simulates it with the cell library's simulation models and checks the test results.

The simulation also records **switching activity**: how signals change as the circuit processes the test inputs. This provides the activity data needed to estimate power for that simulation.

### Estimate power from the simulated activity

Synopsys PrimePower combines the recorded activity with the gate netlist, cell library, and timing constraints. It estimates power for the mapped circuit under those conditions. The result therefore depends on both the hardware and the activity produced by the test inputs.

Tessera adds the power metrics to the package manifest, alongside the results from earlier steps. The design retains its RTL and accumulated metrics for reuse. [Packaging](packaging.md) describes these outputs and how to use them.
