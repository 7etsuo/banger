#!/usr/bin/env python3
"""pick_riff.py [--bpm N] [--tol 6] [--key "C major"] [--status passed] [--text WORD]
Lists riffs from riffs/index.json that fit: tempo within --tol BPM of --bpm (or of half/double it), key, a Suno upload
status you recorded (optional), or a word in the slug, title or source. Prints slug, tempo, key, status and the WAV."""
import argparse, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
ap = argparse.ArgumentParser()
ap.add_argument('--bpm', type=float)
ap.add_argument('--tol', type=float, default=6)
ap.add_argument('--key')
ap.add_argument('--status')
ap.add_argument('--text')
a = ap.parse_args()
index = json.load(open(os.path.join(SKILL, 'riffs', 'index.json')))
rows = []
for slug, r in sorted(index.items()):
    t = r.get('tempo_bpm') or 0
    if a.bpm and not any(abs(t * m - a.bpm) <= a.tol for m in (0.5, 1, 2)):
        continue
    key = r.get('key') or r.get('key_guess') or ''
    if a.key and key.lower() != a.key.lower():
        continue
    st = (r.get('suno_upload') or {}).get('status', '-')
    if a.status and st != a.status:
        continue
    if a.text and a.text.lower() not in ' '.join([slug, r.get('title', ''), r.get('source', ''), r.get('source_title', '')]).lower():
        continue
    rows.append((slug, t, key, st, (r.get('suno_upload') or {}).get('id', ''),
                 os.path.join(SKILL, r.get('wav', ''))))
for row in rows:
    print(f'{row[0]:20s} {row[1]:6.1f} BPM  {row[2]:24s} {row[3]:8s} {row[5]}')
print(f'{len(rows)} riffs')
