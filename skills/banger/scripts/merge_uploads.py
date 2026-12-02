#!/usr/bin/env python3
"""merge_uploads.py RESULTS.json [RESULTS.json ...] [--date YYYY-MM-DD]
Writes Suno upload-check results ({slug: {"status": "passed|refused|error", "id": ..., "error": ...}}) into
riffs/index.json as each riff's suno_upload, and prints the counts."""
import json, os, sys
SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
args = sys.argv[1:]
date = args[args.index('--date') + 1] if '--date' in args else None
files = [a for a in args if a.endswith('.json')]
p = os.path.join(SKILL, 'riffs', 'index.json')
index = json.load(open(p))
counts = {}
for f in files:
    for slug, r in json.load(open(f)).items():
        if slug not in index:
            print('not in index:', slug)
            continue
        rec = {k: v for k, v in r.items() if v}
        if date:
            rec['checked'] = date
        index[slug]['suno_upload'] = rec
        counts[r.get('status')] = counts.get(r.get('status'), 0) + 1
json.dump(index, open(p, 'w'), indent=1)
print('merged:', counts)
print('library:', {s: sum(1 for r in index.values() if r.get('suno_upload', {}).get('status') == s)
                   for s in ('passed', 'refused', 'error', 'untested')})
