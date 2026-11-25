import sys
from datetime import datetime
from pathlib import Path
import click
import yaml
import logging

from tessera import analyze, core
from tessera.const import BUILD_DIR, RUN_CONFIG_FILE, RUNS_DIR
from tessera.steps import STAGES
from tessera import scaffold
from tessera import package

# Use defaults from config.yaml
run_conf = yaml.safe_load(Path(RUN_CONFIG_FILE).read_text())

LOG_FORMAT = logging.Formatter("%(asctime)s [%(levelname)s] %(message)s", datefmt="%H:%M:%S")

# Set up logging to the screen; only a run also keeps a log beside the builds
logging.basicConfig(level=logging.INFO, handlers=[logging.StreamHandler()])
logging.getLogger().handlers[0].setFormatter(LOG_FORMAT)

CONTEXT_SETTINGS = {"help_option_names": ["-h", "--help"]}


@click.group(context_settings=CONTEXT_SETTINGS)
def app():
    pass

@app.command()
@click.argument('kernel')
@click.option('--threads', '-t', default=run_conf.get('total_threads', 8), type=int, help='Total number of threads.')
@click.option('--threads-per-process', '-p', default=run_conf.get('threads_per_process', 1), type=int, help='Threads per process.')
@click.option('--sweep', '-s', type=str, required=True, help='Sweep file.')
@click.option('--from', 'frm', type=click.Choice(STAGES), default=run_conf.get('frm', 'gen'),
              help='The stage to start at, reusing what an earlier run built.')
@click.option('--to', type=click.Choice(STAGES), default=run_conf.get('to', 'rtl'),
              help='The stage to stop after.')
@click.option('--only', type=click.Choice(STAGES), default=None,
              help='Run one stage alone, reusing what an earlier run built.')
@click.option('--resume', is_flag=True,
              help='Redo only the designs a step did not finish, the target kernel included.')
@click.option('--verbose', '-v', is_flag=True, help='Show debug logging.')
def run(kernel, threads, threads_per_process, sweep, frm, to, only, resume, verbose):
    if verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    RUNS_DIR.mkdir(parents=True, exist_ok=True)
    log_file = logging.FileHandler(RUNS_DIR / f"run_{datetime.now():%Y%m%d_%H%M%S}.log")
    log_file.setFormatter(LOG_FORMAT)
    logging.getLogger().addHandler(log_file)
    ok = core.run(
        kernel=kernel,
        threads=threads,
        threads_per_process=threads_per_process,
        sweep=sweep,
        frm=frm,
        to=to,
        only=only,
        resume=resume,
    )
    # A failed design shows in the exit code, not only in the log
    if not ok:
        sys.exit(1)

@app.command("analyze")
@click.argument('kernel')
@click.option('--where', '-w', multiple=True, metavar='PARAM=VALUE',
              help='Only show designs with this parameter, repeatable.')
@click.option('--csv', type=click.Path(), help='Also write the rows to this file.')
@click.option('--all-columns', is_flag=True, help='Show columns that hold nothing.')
@click.option('--build', default=str(BUILD_DIR), type=click.Path(),
              help='Build directory to read, for keeping older runs aside.')
def analyze_cmd(kernel, where, csv, all_columns, build):
    "Show what a sweep measured, one row per design"
    rows = analyze.run(kernel, where, csv, all_columns, build)

    click.echo(analyze.table(rows))
    if rows:
        click.echo(f"\n{len(rows)} design{'s' if len(rows) > 1 else ''}")
    if csv:
        click.echo(f"CSV written to {csv}")


@app.command()
@click.argument('kernel')
@click.argument('level')
@click.option('--force', '-f', is_flag=True, help='Overwrite existing kernel.')
def new(kernel, level, force):
    scaffold.new(kernel, level, force)

@app.command("pack")
@click.argument('kernel')
@click.argument('design_hash')
@click.option('--out', '-o', default=".", type=click.Path(), help='Folder for the archive.')
@click.option('--rtl-only', is_flag=True, help='Leave out the DC netlist, for a small archive.')
def pack_cmd(kernel, design_hash, out, rtl_only):
    "Write one archive of a built design: its package and design.yaml"
    click.echo(package.pack(kernel, design_hash, out, rtl_only))


@app.command("unpack")
@click.argument('archive', type=click.Path(exists=True))
def unpack_cmd(archive):
    "Install an archive as a finished build that parents reuse"
    click.echo(package.unpack(archive))


def main():
    app()

if __name__ == "__main__":
    main()
