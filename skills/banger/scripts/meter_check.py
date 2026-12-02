#!/usr/bin/env python3
"""meter_check.py LYRICS_FILE [--sections Verse,Pre-Chorus,Bridge] [--all]
Marks how close each sung line runs to anapestic tetrameter (four beats, two light syllables before each stress:
da-da-DUM da-da-DUM da-da-DUM da-da-DUM), the verse meter of hit-style lyrics (reference/great_songs_study.md section 3).
Stresses come from the CMU pronouncing dictionary; one-syllable function words (the, a, and, to, I, you...)
count as light, other one-syllable words as stressed. It is an estimate for the writer, never a gate: singers move
stresses, and chorus hook lines are meant to break the meter (short and punchy), so only verse-type sections are
scored unless --all.

It tries every four-beat anapestic reading (0-2 light syllables before the first beat, 2 light syllables between
beats with one gap allowed to be 1 or 3, 0-2 after the last) and scores how badly the words' own stresses fight it:
a stressed syllable of a long word sung light, or an unstressed one put on a beat, costs most. Per line it prints the
syllables, the cost, the best reading (/ beat, . light) and a verdict:
  ANAPESTIC  cost <= 2     NEAR  cost <= 4     OFF  worse, or no four-beat reading fits the syllable count
plus WARN for a line that starts with "And" (line after line of it makes the storybook gallop)."""
import re, sys, os

DICT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'cmudict.dict')
LIGHT = set('''a an the and or but nor of to in on at for with by from as is am are was were be been being i you he she
it we they me him her us them my your his its our their mine yours that this these those if so than then when while
will would shall should can could may might must do does did have has had not no yes there here what who whom whose
which how why where up out off into onto upon over just all some any each own such too very i'm i'll i'd i've you're
you'll you'd you've he's she's it's we're we'll we've they're they'll they've that's there's what's who's let's don't
can't won't isn't aren't wasn't weren't didn't doesn't haven't hasn't hadn't couldn't wouldn't shouldn't gonna wanna
till 'til 'cause like oh yeah'''.split())
VERSEY = ('verse', 'pre-chorus', 'pre chorus', 'bridge', 'rap')

def load_dict():
    d = {}
    for line in open(DICT, encoding='latin-1'):
        parts = line.strip().split()
        if not parts:
            continue
        w = re.sub(r'\(\d+\)$', '', parts[0].lower())
        if w not in d:
            d[w] = [int(p[-1]) for p in parts[1:] if p[-1].isdigit()]
    return d

def guess(word):  # unknown word: vowel groups, stress on the first syllable
    n = max(1, len(re.findall(r'[aeiouy]+', word.rstrip('e'))))
    return [1] + [0] * (n - 1)

LIGHT2 = set('''without about into onto upon before after over under around again against because maybe until unless
within along among across between beneath beyond'''.split())

def syllables(line, d):
    """Each syllable typed: P primary stress of a longer word, S secondary, U unstressed part of a longer word,
    C one-syllable content word, F one-syllable (or listed) function word."""
    out = []
    for raw in re.findall(r"[a-zA-Z']+", line):
        w = raw.lower()
        st = d.get(w) or d.get(w.strip("'")) or guess(w.strip("'"))
        if w in LIGHT2:
            out.extend('F' * len(st))
        elif len(st) == 1:
            out.append('F' if w in LIGHT or w.strip("'") in LIGHT else 'C')
        else:
            out.extend('P' if x == 1 else ('S' if x == 2 else 'U') for x in st)
    return out

BEAT = {'P': 0, 'C': 0, 'S': 0.5, 'F': 1, 'U': 3}     # cost of a syllable carrying a beat
SLACK = {'U': 0, 'F': 0, 'S': 0.5, 'C': 1, 'P': 3}    # cost of a syllable sung light

def fit(syl):
    """Best four-beat anapestic reading: lead 0-2 light syllables, gaps of 2 (one gap may be 1 or 3), tail 0-2."""
    best = (99, None)
    n = len(syl)
    for lead in (2, 1, 0):
        for gaps in [(2, 2, 2)] + [g for g in {(a, b, c) for a in (1, 2, 3) for b in (1, 2, 3) for c in (1, 2, 3)}
                                   if sorted(g).count(2) == 2]:
            beats = [lead, lead + gaps[0] + 1]
            beats += [beats[1] + gaps[1] + 1]
            beats += [beats[2] + gaps[2] + 1]
            tail = n - beats[3] - 1
            if tail < 0 or tail > 2:
                continue
            cost = (0 if lead == 2 else 0.5) + sum(1 for g in gaps if g != 2) + 0.3 * tail
            cost += sum(BEAT[syl[i]] if i in beats else SLACK[syl[i]] for i in range(n))
            if cost < best[0]:
                best = (cost, beats)
    return best

def verdict(syl):
    cost, beats = fit(syl)
    if beats is None:
        return 'OFF', cost, None
    return ('ANAPESTIC' if cost <= 2 else 'NEAR' if cost <= 4 else 'OFF'), cost, beats

def main():
    path = sys.argv[1]
    want_all = '--all' in sys.argv
    secs = VERSEY
    if '--sections' in sys.argv:
        secs = tuple(s.strip().lower() for s in sys.argv[sys.argv.index('--sections') + 1].split(','))
    text = open(path).read()
    if re.search(r'^LYRICS:?\s*$', text, re.M):
        text = re.split(r'^LYRICS:?\s*$', text, maxsplit=1, flags=re.M)[1]
    d = load_dict()
    section, counts = '', {'ANAPESTIC': 0, 'NEAR': 0, 'OFF': 0}
    for n, line in enumerate(text.splitlines(), 1):
        s = line.strip()
        if not s:
            continue
        if s.startswith('['):
            section = s[1:].split('|')[0].strip(' ]').lower()
            continue
        if not want_all and not section.startswith(secs):
            continue
        syl = syllables(s, d)
        if len(syl) < 8:
            print(f'SHORT     {len(syl):2d} syl  (a short punch line, not scored) {s}')
            continue
        v, cost, beats = verdict(syl)
        counts[v] += 1
        warn = '  WARN starts with "And"' if re.match(r'^\s*and\b', s, re.I) else ''
        mark = ''.join('/' if beats and i in beats else '.' for i in range(len(syl))) if beats else '?' * len(syl)
        print(f'{v:9s} {len(syl):2d} syl  cost {cost:4.1f}  {mark:16s} {s}{warn}')
    total = sum(counts.values()) or 1
    print(f'summary: {counts["ANAPESTIC"]} anapestic, {counts["NEAR"]} near, {counts["OFF"]} off of {total} scored lines '
          f'({100 * (counts["ANAPESTIC"] + counts["NEAR"]) // total}% gallop)')

if __name__ == '__main__':
    main()
