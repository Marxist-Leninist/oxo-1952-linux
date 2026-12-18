#!/bin/sh
set -eu
test "$(id -u)" -ne 0 || { echo 'Run from your desktop account, not root.' >&2; exit 2; }
cd "${OXO_HOME:-$HOME/.local/share/oxo-1952}"
exec ./.EdsacLX
