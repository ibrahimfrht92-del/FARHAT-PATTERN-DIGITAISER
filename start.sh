#!/bin/sh
set -eu
cd "$(dirname "$0")"
echo 'Farahat Pattern Digitizer   http://127.0.0.1:8731'
exec .venv/bin/python app.py
