#!/usr/bin/env bash
set -euo pipefail
export FDL_CREATE=public
exec "$(dirname "$0")/../shared/scripts/build-fdl.sh" "$@"
