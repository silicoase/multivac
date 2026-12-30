#!/bin/sh
set -eu
chess wait
for move in ${MOVES:?}; do
    chess move "$move"
done
