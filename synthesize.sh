#!/bin/bash
set -eu
cd "$(dirname "$0")"
if [[ "${1:-}" == "--edge" ]]; then
  shift
  exec .online/bin/python speech.py "$@"
fi
exec .phonon/bin/python phonon_fr.py "$@"
