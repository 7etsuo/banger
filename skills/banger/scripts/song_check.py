#!/usr/bin/env python3
"""song_check.py LYRICS_FILE [--hook "TEXT"] [--allow-cliche word,word] [--strict]
The expert-mode gate every lyric passes before it is shown or sent to Suno (reference/lyrics_expert.md section 8).
Runs, in one go:
  1. an extra checker of your own when BANGER_EXTRA_CHECK names one (a command; the lyric file is appended), for
     example a banned-word list kept in house/;
  2. meter_check.py on the verse-type sections (target: 75 % anapestic or near; long-line verses get a note instead);
  3. the banned cliché families;
  4. lyric-box lint: numbered verses, at most three cues a tag (two is the aim; a header block of tags before the
     first sung line is left alone), no sung-section tag without lines under it, no parentheses, [End] at the close,
     the hook sung 6+ times (punctuation ignored);
  5. benchmark.py: the lyric beside our two best songs, HELLO WORLD and THE NEXT PAGE (never a gate).
The hook comes from --hook, else the TITLE: line of the file. Prints WARN lines and a summary; it never refuses
unless --strict, which exits 1 when there is any warning (for CI)."""
import os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from benchmark import kind, measure, load_dict  # noqa: E402  (shared with the benchmark)
EXTRA = os.environ.get('BANGER_EXTRA_CHECK', '')
CLICHE_WORDS = '''neon echoes echo shadows shadow silhouettes silhouette whispers embers ashes phoenix flames dust storms
storm crown throne kingdom halo wings angels angel ghosts ghost chains mirrors mirror silence endless eternal hollow
broken shattered fading crimson golden empty frozen gentle softly laughter destiny'''.split()
CLICHE_PHRASES = ['ghost in the machine', 'rise from the ashes', 'against all odds', 'broken heart', 'lost in the darkness',
                  'my world fell apart', 'broke my chains', 'spread my wings', 'rise above the storm', 'a new dawn',
                  'chasing dreams', 'broken inside', 'set my soul on fire', 'fire inside']
STOCK_PAIRS = [{'fire', 'desire'}, {'heart', 'apart', 'start'}, {'night', 'light', 'fight', 'sight'},
               {'tears', 'fears', 'years'}, {'love', 'dove', 'above'}]

def main():
    path = sys.argv[1]
    args = sys.argv[2:]
    hook = args[args.index('--hook') + 1] if '--hook' in args else None
    allow = set(args[args.index('--allow-cliche') + 1].split(',')) if '--allow-cliche' in args else set()
    text = open(path).read()
    if not hook:
        m = re.search(r'^TITLE:\s*(.+?)\s*(\(.*\))?\s*$', text, re.M)
        hook = m.group(1) if m else None
    body = re.split(r'^LYRICS:?\s*$', text, maxsplit=1, flags=re.M)[1] if re.search(r'^LYRICS:?\s*$', text, re.M) else text
    lines = [l.rstrip() for l in body.splitlines()]
    tags = [l.strip() for l in lines if l.strip().startswith('[')]
    sung = [l.strip() for l in lines if l.strip() and not l.strip().startswith('[')]
    warns = []

    # 1. extra checker
    if EXTRA:
        out = subprocess.run(EXTRA.split() + [path], capture_output=True, text=True)
        print('== ' + EXTRA)
        for l in (out.stdout + out.stderr).splitlines():
            print('   ' + l)

    # 2. meter
    out = subprocess.run([sys.executable, os.path.join(HERE, 'meter_check.py'), path], capture_output=True, text=True).stdout
    summ = [l for l in out.splitlines() if l.startswith('summary')]
    print('== meter_check.py (verses)\n   ' + (summ[0] if summ else 'no verse lines scored'))
    m = re.search(r'\((\d+)% gallop\)', summ[0]) if summ else None
    vmean = measure(path, hook, load_dict())['verse_syl'] or 0
    if m and int(m.group(1)) < 75 and vmean >= 13.5:
        print(f'   NOTE  long-line verses (mean {vmean} syllables): HELLO WORLD\'s shape, 13-17 syllables to a bar of a '
              'half-time beat, so the gallop target does not apply; keep every verse line to the same span '
              '(lyrics_expert.md section 2)')
    elif m and int(m.group(1)) < 75:
        warns.append(f'meter: verses are {m.group(1)}% anapestic or near (target 75 %); see meter_check.py output')
        for l in out.splitlines():
            if l.startswith('OFF'):
                print('   ' + l)

    # 3. clichés
    low = '\n'.join(sung).lower()
    for w in CLICHE_WORDS:
        if w not in allow and re.search(rf'\b{w}\b', low):
            warns.append(f'cliché family: "{w}"')
    for p in CLICHE_PHRASES:
        if p in low:
            warns.append(f'cliché phrase: "{p}"')
    ends = [re.sub(r'[^a-z]', '', (l.split() or [''])[-1].lower()) for l in sung]
    used = [pair for pair in STOCK_PAIRS if len(pair & set(ends)) >= 2]
    if len(used) > 1:
        warns.append(f'{len(used)} stock rhyme families used (at most one): ' + '; '.join('/'.join(sorted(p)) for p in used))

    # 4. lyric-box lint
    if any(re.match(r'\[\s*verse\s*[\]|:]', t, re.I) for t in tags):
        warns.append('a [Verse] tag has no number (number them: Suno can reuse one verse melody)')
    first_sung = next((i for i, l in enumerate(lines) if l.strip() and not l.strip().startswith('[')), len(lines))
    header = [l.strip() for l in lines[:first_sung] if l.strip().startswith('[')][:-1]
    if header:
        print(f'== header: {len(header)} tags before the first sung line, left as production notes '
              '(THE NEXT PAGE opened on five; none was sung)')
    for t in tags:
        if t in header:
            continue
        inner = t.strip('[]')
        cues = re.split(r'[|:]', inner, maxsplit=1)
        if len(cues) == 2 and len([c for c in cues[1].split(',') if c.strip()]) > 3:
            warns.append(f'more than three cues in {t} (two is the aim; long chains get ignored or sung)')
    sections, cur = [], None
    for l in lines[first_sung:] if first_sung < len(lines) else []:
        st = l.strip()
        if st.startswith('['):
            cur = [st, 0]
            sections.append(cur)
        elif st and cur:
            cur[1] += 1
    if first_sung < len(lines):
        intro_tag = [l.strip() for l in lines[:first_sung] if l.strip().startswith('[')][-1:]
        sections[:0] = [[intro_tag[0], 1]] if intro_tag else []
    for t, n in sections:
        if n == 0 and kind(t) in ('verse', 'pre', 'chorus', 'final chorus', 'post', 'bridge', 'spoken'):
            warns.append(f'{t} has no lines under it: write the section out (HELLO WORLD\'s "[Chorus + post-chorus: same]" '
                         'was never sung)')
    for l in sung:
        if '(' in l or ')' in l:
            warns.append(f'parentheses get sung: "{l}"')
    if not tags or not re.match(r'\[\s*end\s*\]', tags[-1], re.I):
        warns.append('no [End] tag after the last line')
    if hook:
        flat = lambda x: re.sub(r'\s+', ' ', re.sub(r"[^a-z' ]", ' ', x.lower())).strip()
        n = len(re.findall(rf"(?<![a-z']){re.escape(flat(hook))}(?![a-z'])", flat(low)))
        if n < 6:
            warns.append(f'the hook "{hook}" is sung {n} times (hits sing the title 6+ times)')
    words = len(re.findall(r"[A-Za-z']+", '\n'.join(sung)))
    print(f'== lint: {len(tags)} tags, {len(sung)} sung lines, {words} words, {len(body.strip())} characters')

    print('== summary')
    for w in warns:
        print('WARN  ' + w)
    print(f'{len(warns)} expert-mode warnings' + (' (plus the extra checker above)' if EXTRA else ''))

    # 5. the benchmark: beside our two best songs (reference/hits_study.md); a bar, never a gate
    cmd = [sys.executable, os.path.join(HERE, 'benchmark.py'), path] + (['--hook', hook] if hook else [])
    print('\n== benchmark: beside HELLO WORLD and THE NEXT PAGE (a bar, never a gate)')
    bench = subprocess.run(cmd, capture_output=True, text=True)
    print(bench.stdout.rstrip())
    if bench.returncode:
        print(bench.stderr.rstrip())
    if '--strict' in args and (warns or bench.returncode):
        sys.exit(1)

if __name__ == '__main__':
    main()
