#!/bin/sh
set -eu
exec python3 /solution/player.py "${POLICY:?}"
