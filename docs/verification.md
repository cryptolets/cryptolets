# Functional Verification

Tessera checks functional behavior before HLS, after RTL generation, and after ASIC synthesis. Each kernel supplies a Python generator for test inputs and reference outputs, plus a C++ testbench that calls the design. C++ and RTL checks compare outputs with those reference results. Gate-level simulation reuses the testbench to check the synthesized circuit. These checks use simulation, not formal verification.

## Verification setup for a kernel

The kernel's `gen_samples.py` generates inputs for the selected design parameters and computes expected outputs through the [reference library](../reference/). These expected outputs are called **goldens**. The generator defines which inputs and edge cases the checks cover.

The kernel's C++ testbench reads each input row, calls the design, and returns its outputs. It must read the input columns in the order the generator writes them. Its returned outputs must match the golden columns in order and representation. If the design uses a different representation, the testbench converts inputs before the call and converts outputs back for comparison.

Tessera runs the generator during the `gen` stage. It writes the inputs and goldens under `build/<kernel>/<hash>/test/`. Verification then adds the output files:

| File | Contents |
|---|---|
| `samples.csv` | Test inputs, one case per row. |
| `goldens.csv` | Expected outputs for each input row. |
| `outputs_cpp.csv` | Outputs from C++ verification. |
| `outputs_rtl.csv` | Outputs from RTL verification. |

For a new kernel, [Writing Kernels](writing-kernels.md#add-samples-and-a-testbench) shows how to implement the generator and testbench. Existing kernels already provide this setup.

## C++ verification

C++ verification checks the configured implementation before RTL generation. After [setup](../README.md#install), run this command from the repository root:

```bash
tessera run l1_mod_add -s sweeps/quick_start_l1_mod_add.yaml --to cpp
```

This generates the test inputs and goldens, then runs the C++ testbench through Siemens Catapult and OSCI. Tessera compares `outputs_cpp.csv` with `goldens.csv`. If the files differ, the check fails. The command stops before RTL generation and requires a Siemens Catapult license.

## RTL verification

RTL verification checks the hardware produced by high-level synthesis. After the C++ check passes, generate and verify the RTL:

```bash
tessera run l1_mod_add -s sweeps/quick_start_l1_mod_add.yaml --to rtl
```

Siemens Catapult generates the RTL and connects it to the kernel's testbench through SCVerify, its verification flow. Siemens QuestaSim runs the simulation. Tessera compares `outputs_rtl.csv` with `goldens.csv`, so the RTL must reproduce the expected outputs for the test inputs.

## Gate-level simulation (GLS)

Gate-level simulation checks the circuit after logic synthesis maps it to ASIC cells. It requires an existing RTL verification build and the netlist from Synopsys DC. [Using Tessera](usage.md#select-stages) explains how to produce that netlist.

After those stages complete, run GLS with the same sweep:

```bash
tessera run l1_mod_add -s sweeps/quick_start_l1_mod_add.yaml --only gls
```

Tessera substitutes the gate netlist for the RTL in the Siemens Catapult SCVerify testbench. Siemens QuestaSim simulates it with the cell library's simulation models. SCVerify performs the comparison, and Tessera records its pass or fail result from the simulation log.

## Test case coverage

A passing check covers the generated samples for the designs that ran. It does not prove correctness for every input or every sweep combination.

`flags.num_test_samples` controls the requested count. Individual generators add fixed edge cases or exclude unsupported inputs, so the actual row count can differ. The kernel's `gen_samples.py` defines those cases.

[Sweeps](sweeps.md) shows how to set the sample count. After a count change, start the run from `gen` to regenerate the CSV files.

## Investigate a mismatch

Locate the failed design in the run summary. Paths in this section are relative to `build/<kernel>/<hash>/`.

For C++ or RTL failures, open `logs/catapult.tessera.log`. For gate-level failures, open `logs/gls.tessera.log`.

For a C++ or RTL mismatch, enter that design directory. Compare the expected and actual CSV files:

```bash
diff -u test/goldens.csv test/outputs_cpp.csv
diff -u test/goldens.csv test/outputs_rtl.csv
```

Use the command for the failed stage. The header occupies line 1, so the first sample occupies line 2 in each file.

For a mismatch on line 2, inspect the corresponding input row:

```bash
sed -n '2p' test/samples.csv
```

Verify the input column order, output widths, signedness, and representation conversions against the kernel README and testbench. For gate-level failures, read the SCVerify diagnostics in the gate-level log.

If an output file is missing, inspect the tool log first. [Using Tessera](usage.md) lists the run and tool log locations.
