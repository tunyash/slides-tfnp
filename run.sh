#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"

if [[ $# -eq 0 ]]; then
    echo "Usage: ./run.sh <command> [arguments...]" >&2
    exit 1
fi

if [[ -x .venv/bin/python ]]; then
    PYTHON_BIN="$ROOT_DIR/.venv/bin"
elif [[ -x .tools/reference-venv/bin/python ]]; then
    PYTHON_BIN="$ROOT_DIR/.tools/reference-venv/bin"
else
    echo "The Python environment is missing. Follow the setup steps in README.md." >&2
    exit 1
fi

TEX_BIN="$ROOT_DIR/.tools/TinyTeX/bin/universal-darwin"
if [[ -x "$TEX_BIN/latex" ]]; then
    export TEXMFVAR="${TEXMFVAR:-$ROOT_DIR/.tools/texmf-var}"
    export TEXMFCONFIG="${TEXMFCONFIG:-$ROOT_DIR/.tools/texmf-config}"
fi

export PATH="$PYTHON_BIN:$TEX_BIN:/Library/TeX/texbin:$PATH"
exec "$@"
