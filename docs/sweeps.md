# Sweeps

A sweep describes the design choices you want to compare, such as algorithms, operand widths, clock periods, and throughput targets. Tessera expands those choices into individual designs and derives their required child designs.

This guide starts with one sweep, then shows how to restrict combinations and reuse child RTL. Each [kernel README](kernels.md) explains its supported parameters. The [sweep model](../tessera/models/sweep.py) defines the complete schema.

## Start with one sweep

This example compares two clock periods and two initiation intervals (II) for one arithmetic configuration. Save it as `sweeps/example.yaml`. Replace `gf12_highperf` with an ASIC technology entry from your `config.yaml`.

```yaml
sweep:
  bitwidth: [254]
  tech_type: [gf12_highperf]
  period: [1.0, 2.0]
  ii: [1, 2]
  field: [bn254_base]
  q_type: [fixed_q]
  rc_type: [var_rc]
  mred: [mred_mont]
  mul_type: [mul_nor]
  base_mul_width:
    254: [254]
  kar_base_mul_width:
    254: [254]

flags:
  syn_sel: all
  blackbox:
    l1_mod_mul: [l0_int_cmul]
```

From the repository root, generate and verify the RTL:

```bash
tessera run l1_mod_mul -s sweeps/example.yaml --to rtl
```

This example expands to four target designs: two periods crossed with two initiation intervals. Child designs are additional builds. A named field sets the effective width, but the YAML still requires `bitwidth`.

The `sweep` block holds parameter lists. The `flags` block controls the run. Use [Analyze](analyze.md) to compare the resulting designs:

```bash
tessera analyze l1_mod_mul
```

## Vary an implementation choice

To compare two recursive multiplier configurations, replace the multiplier entries under `sweep` with:

```yaml
  mul_type: [mul_kar]
  base_mul_width:
    254: [63]
  kar_base_mul_width:
    254: [127, 254]
```

Each design uses the map entries for its effective width. This change gives eight target designs before variants: two periods, two initiation intervals, and two Karatsuba base widths.

Tessera normalizes unused widths, filters invalid combinations, and removes duplicate designs. For example, `mul_nor` uses the full width regardless of the supplied base widths. See the [kernel READMEs](kernels.md) for parameter meanings and [expansion rules](../tessera/sweep.py) for the filters.

## Select combinations with variants

To request only two period/II pairs, add this top-level block to the original example:

```yaml
variants:
  - period: [1.0]
    ii: [1]
  - period: [2.0]
    ii: [2]
```

Each variant replaces the keys it names. Tessera crosses the remaining lists within that variant. The original example now produces two target designs. With the width-map change, it produces four.

![Cartesian sweep and selected variant pairs](figures/sweep-variants.svg)

*The original sweep requests all four cells. The variants request only the two highlighted pairs.*

## Configure child designs

Separate child packages let multiple parents reuse the same RTL. The example selects a child with `flags.blackbox`. Other children remain inline within the parent build. See [Concepts](concepts.md#child-designs) for the distinction.

To derive child timing from the parent, add these entries under `sweep`:

```yaml
  dep_period_ratio: [0.8]
  dep_io_ratio: [0.4]
```

The child period is the parent period times `dep_period_ratio`. The I/O delay is the child period times `dep_io_ratio`. These ratios apply again at each level of child dependencies.

To set explicit times for one child, add:

```yaml
  deps:
    l0_int_cmul:
      period: [0.8]
      io_delay: [0.32]
```

These values are in nanoseconds and override the ratios for this child. They stay fixed across parent periods. Use variants for different parent/child timing pairs.

### Pin a built child

Pin a child to reuse a specific implementation across parent builds. First build or [import](packaging.md#unpack-into-tessera) a compatible child package. Replace `<child-hash>` with its hash from `design.yaml`. Then add this block under `sweep`:

```yaml
  deps:
    l0_int_cmul:
      use: ["<child-hash>"]
```

This snippet replaces the explicit timing block. Keep the child in `flags.blackbox`. The value must be a quoted hash, not an archive path.

Tessera compares the compiled child parameters and `tech_type` with the selected package. Its period and II can differ, but the parent schedule still needs to accommodate them. A pin keeps its own timing, so `use` cannot share a child entry with `period` or `io_delay`.

## Set directives and run flags

To change a Siemens Catapult directive for the target, add under `sweep`:

```yaml
  catapult:
    l1_mod_mul:
      CLOCK_OVERHEAD: [0]
```

The [directive catalog](../tessera/tcl/catapult/directives.yaml) lists supported names and values. Child directives apply only to children built as separate packages.

To synthesize only selected designs and set the verification sample count, update these entries under `flags`:

```yaml
  syn_sel: pareto
  syn_passes: 2
  num_test_samples: 200
```

`syn_sel: pareto` selects designs by area and latency within comparable arithmetic groups. `small_fast` selects the smallest and fastest designs. `all` selects every design. Selection uses Siemens Catapult estimates.

`syn_passes` sets the number of Synopsys DC passes: one full pass, then incremental passes. `num_test_samples` controls sample generation. See [Verification](verification.md) for sample coverage.

To schedule parents with synthesized child metrics, set:

```yaml
  bb_syn_metrics: true
```

This entry belongs under `flags`. Use `--to syn` with `syn_sel: all` so children produce Synopsys DC metrics before the parent needs them. FPGA sweeps do not support this mode.

`blackbox`, `syn_passes`, and `bb_syn_metrics` contribute to the design hash. Changes to these flags can create new build folders.
