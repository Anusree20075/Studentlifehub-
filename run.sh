#!/bin/sh
set -e
cd "$(dirname "$0")"
[ -d .venv ] || python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
echo "Open http://127.0.0.1:5000"
.venv/bin/python app.py
