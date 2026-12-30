#!/bin/sh
# Rebuilds web/data from data/raw. tools/align/base holds buildings, roads and places of the first version: they fix the building numbers that the game refers to.
set -e; cd "$(dirname "$0")/.."
python3 tools/bake.py; B="${1:-tools/align/base}"; python3 tools/align/merge.py "$B/buildings.json" "$B/roads.json" "$B/places.json"; python3 tools/bridges.py
