#!/usr/bin/env bash
# Create the virtual environment the flow runs in.
set -e

python3 -m venv .venv
.venv/bin/pip install --quiet --upgrade pip
.venv/bin/pip install --quiet -r requirements.txt
# Editable install: adds the tessera command, and code changes apply with no reinstall
.venv/bin/pip install --quiet -e .

echo "Setup done."