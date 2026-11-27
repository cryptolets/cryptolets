# Writing a new kernel

When you need an operation that the library does not provide, add a kernel. Tessera organizes kernels in a hierarchy: simple arithmetic kernels form the building blocks for more complex operations. A new kernel can implement an operation directly or combine existing kernels and reuse their optimizations.

This step-by-step guide creates a small unsigned adder, shows how to reuse a child kernel, then verifies the C++ and RTL implementations. You supply the implementation, reference outputs, and testbench. Tessera generates the design wrappers and runs the selected tools through the same build flow as existing kernels.

## Create the scaffold

After [setup](../README.md#install), create the kernel from the repository root:

```bash
tessera new l0_demo_add l0
```

The command creates `kernels/l0/l0_demo_add/`. Use a different name and level for your own kernel.

The scaffold creates five files and an empty `examples/` directory:

| File under `kernels/l0/l0_demo_add/` | Author responsibility |
| --- | --- |
| `impl/l0_demo_add_impl.h` | Implement the arithmetic and declare its interface. |
| `kernel.yaml` | Declare design identity and Siemens Catapult directives. |
| `gen_samples.py` | Generate inputs and reference outputs. |
| `l0_demo_add_tb.cpp` | Call the design and return comparable outputs. |
| `README.md` | Describe the arithmetic, interface, and supported cases. |

The scaffold contains placeholders for the arithmetic and expected outputs, called **goldens**. Complete these before verification.

Tessera generates each design under `build/<kernel>/<hash>/`. Changes belong in the kernel sources because generation replaces build files.

## Declare the kernel

The kernel declaration tells Tessera which parameters define a design and which designs compute the same operation. Replace `kernel.yaml` with:

```yaml
design_key: [bitwidth, tech_type, period, io_delay, ii]
kernel_key: [bitwidth]
states:
  compile: |
    directive set -PIPELINE_INIT_INTERVAL $ii
```

`design_key` names parameters that distinguish hardware builds. `kernel_key` names the arithmetic contract used to group comparable designs. Every `kernel_key` entry must also belong to `design_key`.

For additional declaration fields, see [KernelConfig](../tessera/models/kernel.py).

## Write the implementation

Each implementation uses a C++ template class so one source can describe designs with different widths or algorithm choices. The `run` method defines the operation and its input and output ports. Its body can compute the result directly or call child kernels, as the next section shows.

Use these conventions so Tessera can generate the design wrapper:

- Keep one template class, named `<kernel>_impl`, in `impl/<kernel>_impl.h`.
- Define a public `void run(...)` method. Pass inputs by value and outputs by reference.
- Use template parameters such as `_BITWIDTH` for design choices. Tessera maps this name to the sweep parameter `bitwidth`.
- Use explicit widths and signedness in the port types. For example, `ac_int<_BITWIDTH, false>` is an unsigned integer.

This implementation adds two inputs and keeps the carry bit in the output. Replace `impl/l0_demo_add_impl.h` with:

```cpp
#ifndef L0_DEMO_ADD_IMPL_H
#define L0_DEMO_ADD_IMPL_H

#include <ac_int.h>
#include "params.h"

template<int _BITWIDTH>
class l0_demo_add_impl {
public:
    void run(const ac_int<_BITWIDTH, false> x,
             const ac_int<_BITWIDTH, false> y,
             ac_int<_BITWIDTH + 1, false> &z) {
        z = x + y;
    }
};

#endif
```

Tessera reads the class signature and generates the top wrapper. It also generates `params.h` with concrete parameters, enumeration values, and constant structs. The implementation uses `_BITWIDTH`, while the generated wrapper and testbench use the concrete `BITWIDTH` value.

New sweep parameter names also need declarations in the [Sweep model](../tessera/models/sweep.py). Unknown sweep keys cause validation errors.

For field kernels, the wrapper can replace `q`, `rc`, and supported coefficient ports with fixed values. `coef_ports` declares coefficients controlled by `coef_type`. The supported mappings are in [ports.py](../tessera/models/ports.py).

The kernel README defines each port's width, signedness, and representation. Montgomery conversion belongs to the caller or testbench unless the implementation explicitly provides it.

## Compose child kernels

When existing kernels provide the operations your function needs, reuse them. This also reuses their implementation choices and optimizations. For example, replace the class above with this child-based implementation and add its include:

```cpp
#include "l0_int_add_impl.h"

template<int _BITWIDTH>
class l0_demo_add_impl {
    l0_int_add_impl<_BITWIDTH> adder;
public:
    void run(const ac_int<_BITWIDTH, false> x,
             const ac_int<_BITWIDTH, false> y,
             ac_int<_BITWIDTH + 1, false> &z) {
        adder.run(x, y, z);
    }
};
```

The child's template arguments define the arithmetic parameters it needs. Tessera derives the required child designs from the parent implementation.

Children remain inline unless the sweep names them under `flags.blackbox`. [Concepts](concepts.md) explains this choice. [Sweeps](sweeps.md) describes child timing constraints and package selection.

## Add samples and a testbench

The sample generator supplies inputs and expected outputs. The testbench runs the implementation on those same inputs. In the generated `gen_samples.py`, import the reference function:

```python
from reference import integer
```

Replace the placeholder goldens with:

```python
goldens = [(integer.add(x, y),) for x, y in samples]
```

Keep the generated `generate(design, sweep_flags)` entry point and `write_csvs` call. They read the design parameters and write the sample and golden CSV files.

Each input row matches the column order that `run_per_row` reads. Each golden row matches the output order that this function returns. Samples must contain at least one row.

The scaffold testbench already matches the addition example:

```cpp
vector<string> run_per_row(vector<string>& samples_row) {
    ac_int<BITWIDTH, false> x = parse_ac_int<BITWIDTH>(samples_row[0]);
    ac_int<BITWIDTH, false> y = parse_ac_int<BITWIDTH>(samples_row[1]);
    ac_int<BITWIDTH + 1, false> result;
    CCS_DESIGN(l0_demo_add_top) dut;
    dut.run(x, y, result);
    return {result.to_string(AC_DEC)};
}
```

Retain the generated `CCS_MAIN` entry point and `run_tb` call. For a different interface, update the input parsing, design call, and returned output columns.

[Verification](verification.md) explains comparisons, reference models, and coverage limits. Existing kernel generators provide examples of field constraints and coordinate conversion.

## Run the first verification

Save a minimal sweep as `sweeps/l0_demo_add.yaml`:

```yaml
sweep:
  bitwidth: [8]
  tech_type: [gf12_highperf]
  period: [1.0]
  ii: [1]
flags:
  syn_sel: all
  num_test_samples: 100
```

Replace `gf12_highperf` with a technology from your `config.yaml`. Run C++ verification:

```bash
tessera run l0_demo_add -s sweeps/l0_demo_add.yaml --to cpp
```

This command uses Siemens Catapult and OSCI. It stops after the C++ comparison and does not produce an RTL package. Child implementations run as C++, without child RTL builds.

After the C++ check passes, generate and verify the RTL:

```bash
tessera run l0_demo_add -s sweeps/l0_demo_add.yaml --to rtl
```

This command also needs Siemens QuestaSim and the configured technology library. A successful run creates an RTL package under `build/l0_demo_add/<hash>/package/`. Compare the available metrics with:

```bash
tessera analyze l0_demo_add
```

[Using Tessera](usage.md) describes stage selection, reruns, and resource limits.

## Complete the kernel documentation

Use the [integer-add README](../kernels/l0/l0_int_add/README.md) as a compact format example. State the arithmetic, supported inputs, port contract, parameter choices, dependencies, and sample strategy. Include formula references and excluded cases where applicable.

List only example packages that exist, and create them with `tessera pack ... --rtl-only`. [Packaging](packaging.md) describes archive creation.
