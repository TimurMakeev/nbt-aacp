#!/bin/bash
# NBT AACP build. See BUILD.ru.md for local inputs.
set -euo pipefail
umask 077
cd "$(dirname "$0")"
export PYINSTALLER_CONFIG_DIR="$PWD/build/pyinstaller-cache"
exec python3 -B scripts/build_mac_zig.py "$@"
