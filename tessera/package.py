"""
Pack a built design into one archive, unpack it into the build tree, and load
a built design so a parent can use it as a child.

An archive holds the design's package (manifest, RTL, SDC and, after DC, the
netlist) and its design.yaml. The kernel's C++ stays in kernels/.
"""
import logging
import shutil
import tarfile
import tempfile
from pathlib import Path

import yaml

from tessera.const import DONE_DIR
from tessera.models.design import Design
from tessera.models.kernel import Kernel

ARCHIVE_SUFFIX = ".tar.gz"


def archive_name(kernel_name, design_hash):
    return f"{kernel_name}-{design_hash}{ARCHIVE_SUFFIX}"


def pack(kernel_name, design_hash, out_dir=".", rtl_only=False):
    "Write the archive of a built design, and return its path"
    build_dir = Kernel(kernel_name).build_dir / design_hash
    manifest_path = build_dir / "package" / "manifest.yaml"
    if not manifest_path.exists():
        raise Exception(f"{build_dir} has no package: build it at least --to rtl first")

    if yaml.safe_load(manifest_path.read_text()).get("met_all") is not True:
        logging.warning(f"{build_dir.name} has no DC sign-off (met_all is not true)")

    root = f"{kernel_name}-{design_hash}"
    out = Path(out_dir) / archive_name(kernel_name, design_hash)
    out.parent.mkdir(parents=True, exist_ok=True)
    with tarfile.open(out, "w:gz") as tar:
        tar.add(build_dir / "design.yaml", arcname=f"{root}/design.yaml")
        # The netlist is only needed to reuse the DC result, so it can stay out
        exclude = (lambda info: None if "/package/syn" in info.name else info) if rtl_only else None
        tar.add(build_dir / "package", arcname=f"{root}/package", filter=exclude)
    return out


def _safe_members(tar):
    "Only plain files and folders under one root folder, so nothing lands outside it"
    members = tar.getmembers()
    roots = {Path(m.name).parts[0] for m in members}
    if len(roots) != 1:
        raise Exception("archive must hold one root folder")
    for m in members:
        parts = Path(m.name).parts
        if Path(m.name).is_absolute() or ".." in parts or not (m.isfile() or m.isdir()):
            raise Exception(f"archive entry not allowed: {m.name}")
    return members, roots.pop()


def unpack(archive):
    "Install an archive as a finished build, and return its build folder"
    with tempfile.TemporaryDirectory() as tmp:
        with tarfile.open(archive, "r:gz") as tar:
            members, root = _safe_members(tar)
            tar.extractall(tmp, members=members)
        src = Path(tmp) / root

        meta = yaml.safe_load((src / "design.yaml").read_text())
        kernel = Kernel(meta["kernel"])
        # The hash must still name these settings, or the package is from a
        # framework whose hash differs and a parent would link the wrong build
        design_hash = Design(meta["params"]).get_hash(kernel.config.design_key)
        if design_hash != meta["hash"]:
            raise Exception(f"{archive}: its settings hash to {design_hash}, not {meta['hash']}")

        dest = kernel.build_dir / design_hash
        manifest = src / "package" / "manifest.yaml"
        if dest.exists():
            existing = dest / "package" / "manifest.yaml"
            if existing.exists() and existing.read_bytes() == manifest.read_bytes():
                logging.info(f"{dest} already holds this package")
                return dest
            raise Exception(f"{dest} already holds a different build")

        dest.mkdir(parents=True)
        shutil.copy2(src / "design.yaml", dest / "design.yaml")
        shutil.copytree(src / "package", dest / "package")

    # Done markers, so every step treats it as built and a parent reuses it
    done = dest / DONE_DIR
    done.mkdir()
    steps = ["gen", "hls"] + (["syn"] if (dest / "package" / "syn").exists() else [])
    for step in steps:
        (done / f"{step}.done").touch()
    return dest


def load_built(kernel, design_hash):
    """
    A built design as a Design, from its hash. The design is attached to the
    kernel, so its build folder is the one that holds it.
    """
    if "/" in design_hash or design_hash.endswith(ARCHIVE_SUFFIX):
        raise Exception(f"use takes a hash: run tessera unpack {design_hash} first")
    build_dir = kernel.build_dir / design_hash
    if not (build_dir / "package" / "manifest.yaml").exists():
        raise Exception(f"{build_dir} is not a packaged build of {kernel.name}")

    meta = yaml.safe_load((build_dir / "design.yaml").read_text())
    design = Design(meta["params"])
    design.attach(kernel)
    if design.build_dir != build_dir:
        raise Exception(f"{build_dir}: its design.yaml hashes to {design.build_dir.name}")
    return design
