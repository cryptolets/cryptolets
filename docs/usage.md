# Using Tessera

Use `tessera run` to build the designs in a sweep. You can stop at RTL verification, continue to synthesis and power analysis, or retry unfinished work.

After [setup](../README.md#install), run commands from the repository root. This example builds through RTL verification:

```bash
tessera run l1_mod_add -s sweeps/quick_start_l1_mod_add.yaml --to rtl
```

Each design gets a folder under `build/<kernel>/<hash>/`, with its RTL package, reports, and logs. Use [Analyze](analyze.md) to monitor progress and compare the available metrics:

```bash
tessera analyze l1_mod_add
```

Each run writes a log under `build/runs/`. The final summary reports a success count for each execution step. Individual tool logs are under `build/<kernel>/<hash>/logs/`.

## Select stages

After the RTL build, run logic synthesis to map the design to your ASIC cell library:

```bash
tessera run l1_mod_add -s sweeps/quick_start_l1_mod_add.yaml --only syn
```

Then verify the synthesized circuit and estimate power from its simulation activity:

```bash
tessera run l1_mod_add -s sweeps/quick_start_l1_mod_add.yaml --from gls --to pwr
```

`--to` includes the named stage. `--from` starts at the named stage and requires its earlier build files. `--only` selects one stage. Without these options, `frm` and `to` in `config.yaml` set the stage range.

![ASIC and FPGA stages and their tool groups](figures/run-stages.svg)

*Later stages use results from earlier stages. FPGA synthesis runs within Siemens Catapult.*

The stages are `gen → cpp → hls → rtl → syn → gls → pwr`:

| Stage | Purpose | Current tool integration |
|---|---|---|
| `gen` | Generate source wrappers, samples, and tool scripts. | Tessera |
| `cpp` | Compare C++ outputs with reference outputs. | Siemens Catapult |
| `hls` | Convert C++ to RTL through high-level synthesis. | Siemens Catapult |
| `rtl` | Verify the generated RTL with the testbench. | Siemens QuestaSim through Siemens Catapult |
| `syn` | Map ASIC RTL to a cell library. | Synopsys DC |
| `gls` | Verify the synthesized circuit. | Siemens QuestaSim |
| `pwr` | Estimate power from simulation activity. | Synopsys PrimePower |

Siemens Catapult groups `cpp`, `hls`, and `rtl` into one execution step. Use `--to cpp` for the C++ check alone. Use `--to rtl` for HLS with RTL verification. Packaged children also need the DesignWare simulation models from a Synopsys DC installation.

For FPGA sweeps, use `--to syn` from `gen`, `cpp`, or `hls`. AMD Vivado runs inside Siemens Catapult. The FPGA flow rejects standalone `--only syn`, `gls`, `pwr`, and `bb_syn_metrics: true`.

See `tessera run --help` for all options.

## Retry unfinished work

An interrupted run can leave some designs unfinished. To retry only the unfinished work, add `--resume`:

```bash
tessera run l1_mod_add -s sweeps/quick_start_l1_mod_add.yaml --to rtl --resume
```

Tessera records a completion marker after each successful execution step. With `--resume`, it skips those completed steps for both the requested kernel and its children.

The Siemens Catapult stages share one execution step. A successful `--to hls` run can leave `hls.done` without RTL verification. To add that verification, repeat `--to rtl` without `--resume`.

## Rebuild after changes

After changing source files, tool scripts, or library contents, rebuild from `gen` without `--resume`. This repeats the selected steps for the requested kernel. Child designs still reuse completed steps, so rebuild affected children as targets before their parents.

Source and tool changes do not affect the design hash. A rerun from `gen` moves previous design files into the design's `prior/` folder.

To change the design list in the sweep, start from `gen` again. Later-stage runs read the stored list in `build/<kernel>/flattened_sweep_config.json`, along with flags from the current sweep file.

## Control parallelism

Use a thread budget to limit how many tool jobs run at once:

```bash
tessera run l1_mod_add -s sweeps/quick_start_l1_mod_add.yaml --to rtl -t 8 -p 2
```

`-t` sets the total thread budget. `-p` sets threads per process for tools that support them. Here, those tools get at most four concurrent jobs. Siemens Catapult uses one thread per job, so it can run up to eight jobs. Available tool licenses can reduce these counts.

The thread defaults and memory threshold are in [config.yaml.tmpl](../config.yaml.tmpl).
