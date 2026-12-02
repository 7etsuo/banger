#!/usr/bin/env bash
# build.sh SONGS.json: turn songs you have the rights to use into 8 s piano riffs (riffs/wav, riffs/midi, index.json).
# Needs: pip install -r requirements-riffs.txt (repo root), ffmpeg, and yt-dlp for URLs or searches.
# Set BANGER_PY to pick the Python (default python3), BANGER_WORK for the work folder (default ~/.cache/banger).
set -e
H=$(dirname "$(readlink -f "$0")"); L="$1"; PY="${BANGER_PY:-python3}"
for step in dl hooks p2p cut render index; do
  echo "== $step"
  "$PY" "$H/riff_build.py" "$step" "$L"
done
echo "build done $(date +%T)"
