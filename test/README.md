# Regression scripts

Use these scripts to verify changes across multiple kernels. For a change to one kernel, start with a small sweep as described in [Verification](../docs/verification.md).

After [setup](../README.md#install), review the scripts' thread counts and sweep technology entries. Then run them from the repository root in this order:

```sh
./test/hls.sh
./test/syn.sh
```

The first script generates RTL and verifies it. After that script succeeds, the second uses those builds for synthesis, gate-level verification, and power analysis.

The scripts use the repository's `.venv` and the sweeps under `test/sweeps/`. They stop at the first failed command.

## Coverage

Both scripts cover the five l0 kernels, four l1 kernels, and three l2 kernels. Neither includes `l2_point_add_rcb`. The HLS script also runs both quick-start sweeps. The synthesis script includes only the modular-add quick start. A pass covers the selected designs and stages, not every supported combination.

If a sweep changes, review the matching file under `sweeps/` or `test/sweeps/`. See [Using Tessera](../docs/usage.md) for tools and stage selection.
