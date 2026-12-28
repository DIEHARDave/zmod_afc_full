#!/bin/sh
# Update the vendored AFC-Klipper-Add-On: ./sync_afc.sh <AFC-Klipper-Add-On clone> [commit]
set -e
SRC=$1
REV=${2:-HEAD}
DST=$(cd "$(dirname "$0")" && pwd)/AFC
[ -e "$SRC/.git" ] || { echo "usage: $0 <AFC-Klipper-Add-On clone> [commit]"; exit 1; }
COMMIT=$(git -C "$SRC" rev-parse "$REV")
# Newer AFC keeps part of its code in lib/src/afc_lib
LIB=
if git -C "$SRC" cat-file -e "$COMMIT:lib/src/afc_lib" 2>/dev/null; then LIB=lib/src/afc_lib; fi
rm -rf "$DST/extras" "$DST/lib"
git -C "$SRC" -c core.autocrlf=false archive "$COMMIT" extras LICENSE $LIB | tar xf - -C "$DST"
echo "$COMMIT" > "$DST/AFC_COMMIT"
echo "AFC $COMMIT"
