#!/bin/bash
# Clean runs must exit 0; every planted fault must exit 1 (at least one check fails).
SPG="$1"; cd "$(dirname "$0")"
for r in deck perp; do python3 -I validate.py "$SPG" --rule $r > logs/clean_$r.txt; echo "clean rule=$r exit=$?"; done
for p in flip_left no_yflip c3_identity c0_leak c3_moves_points classify_any_part; do
  python3 -I validate.py "$SPG" --rule deck --plant $p > logs/plant_$p.txt; echo "plant=$p exit=$? failed: $(grep '^FAIL ' logs/plant_$p.txt | cut -d'|' -f1 | tr '\n' ';')"
done
