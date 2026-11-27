"Generate samples for a kernel"
import csv
import random
import importlib.util
from pathlib import Path

from tessera.const import GOLDENS_PATH, SAMPLES_PATH
from tessera.structs.field import SEED
from tessera.models.ports import fixed_member

def get_rng(seed=SEED):
    return random.Random(seed)


def _write_csv(path, header, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def write_csvs(samples, goldens, design_build_dir):
    samples_header = [f"i{i}" for i in range(len(samples[0]))]
    goldens_header = [f"o{i}" for i in range(len(goldens[0]))]
    _write_csv(design_build_dir / SAMPLES_PATH, samples_header, samples)
    _write_csv(design_build_dir / GOLDENS_PATH, goldens_header, goldens)


def write_test_samples(design, kernel, run_inst):
    "Calls the gen_samples module for the given kernel"
    # Load by file path: the installed tessera command does not put the repo root,
    # and so the kernels folder, on the import path
    spec = importlib.util.spec_from_file_location(
        f"{kernel.path.name}_gen_samples", kernel.path / "gen_samples.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.generate(design, run_inst.sweep_flags)


def get_q(design):
    field = design.design["field"]
    return int(design.structs[field]["q"]["val"], 16)


def get_rc(design):
    field = design.design["field"]
    const = fixed_member("rc", design.design)
    return int(design.structs[field][const]["val"], 16)


def get_coef(design, name):
    "A curve coefficient (a, d, k or b3), in the form the design multiplies by"
    field = design.design["field"]
    const = fixed_member(name, design.design)
    return int(design.structs[field][const]["val"], 16)


def get_cmul_const(design):
    struct = design.get_param_struct("cmul_const")
    return struct["w"], int(struct["val"], 16)