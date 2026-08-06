#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

pdflatex -interaction=nonstopmode -halt-on-error main.tex
pdflatex -interaction=nonstopmode -halt-on-error main.tex

printf '\nCreated: %s/main.pdf\n' "$(pwd)"

if [[ "${1:-}" == "--open" ]]; then
  open main.pdf
fi
