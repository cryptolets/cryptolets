# Analyze & Monitor

Use `tessera analyze` to compare design parameters with area, timing, and power metrics. During a run, the same command shows available results and the last completed step for each packaged design. This guide shows how to monitor progress, compare candidates, and select designs for synthesis.

## See the results

After the [quick start](../README.md#quick-start), run this command from the repository root:

```bash
tessera analyze l1_mod_add
```

The table has one row per package in `build/l1_mod_add/`. Each row combines the design's parameters with its available metrics. After RTL generation, the table shows Siemens Catapult estimates. Synopsys DC synthesis and Synopsys PrimePower results appear after those stages run.

## Monitor a run

In another terminal, rerun the same command to see new results. To refresh the table every five seconds, use `watch`:

```bash
watch -n 5 tessera analyze l1_mod_add
```

The `done` column shows the last completed execution step. Designs appear only after their packages exist, so the table does not list every queued or active design. For current tool activity, use the run and tool logs described in [Using Tessera](usage.md).

## Filter and export

To compare only designs with a 1 ns period and II of 1, apply both filters:

```bash
tessera analyze l1_mod_add -w period=1.0 -w ii=1
```

Use column names in filters. Repeat `-w` to require several matches. To export the same selection for a spreadsheet or plotting tool:

```bash
tessera analyze l1_mod_add -w period=1.0 -w ii=1 --csv results.csv
```

For other display and build-directory options, see `tessera analyze --help`.

## Select designs for synthesis

ASIC synthesis can take longer than HLS. Pareto selection uses Siemens Catapult area and latency estimates to choose candidates before Synopsys DC runs. It helps explore the tradeoff between smaller hardware and faster results.

For the quick-start sweep with RTL packages, change `syn_sel` under `flags` in `sweeps/quick_start_l1_mod_add.yaml`:

```yaml
flags:
  syn_sel: pareto
```

Then run synthesis with that sweep and compare the results:

```bash
tessera run l1_mod_add -s sweeps/quick_start_l1_mod_add.yaml --only syn
tessera analyze l1_mod_add
```

Tessera compares designs within the arithmetic groups defined by `kernel_key` in each kernel's `kernel.yaml`. Use one technology per sweep for comparable area estimates. The selector orders candidates by area and retains each design whose latency matches or improves the best latency so far. Equal-latency candidates can remain. Latency is cycles times period for sequential designs, or delay for combinational designs.

To synthesize only the smallest and fastest candidates, use `syn_sel: small_fast`. To synthesize every design, use `syn_sel: all`. These choices control synthesis selection. The analysis table still shows all available packages, including those without synthesis results.

[Sweeps](sweeps.md) explains how to configure the designs and other run flags.

## Where the results come from

Each build stage records its metrics in `build/<kernel>/<hash>/package/manifest.yaml`. The analyzer combines these metrics with parameters from `design.yaml` and completion markers from `done/`. A blank metric means no result is available.

The manifest also describes the RTL module, ports, and child designs. See [Packaging](packaging.md#what-is-inside) for the package contents. Two manifest fields help assess synthesis results beyond the table: `met_dc` records the design's timing and design-check verdict, and `met_all` includes its children. Each verdict is `true`, `false`, or `null`. A completed synthesis step alone does not mean the design met its constraints.

The [analyzer](../tessera/analyze.py) defines the displayed metrics and unit conversions.
