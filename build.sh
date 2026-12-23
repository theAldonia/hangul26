#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p build
kmc build source/ald_hangul26.kmn -o build/ald_hangul26.kmx
for f in kmx js kvk; do test -s "build/ald_hangul26.$f"; done
kmc build source/ald_hangul26.kps -o build/ald_hangul26.kmp
test -s build/ald_hangul26.kmp
printf '\nBuilt: build/ald_hangul26.kmp\n'
