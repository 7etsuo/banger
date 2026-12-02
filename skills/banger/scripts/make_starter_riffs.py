#!/usr/bin/env python3
"""make_starter_riffs.py OUT_DIR: the public starter pack: 8 s piano riffs of public-domain and traditional melodies
plus two originals, written as notes (MELODY 'NOTE:BEATS', bars split by |, r = rest), with a left hand of held chords
('NOTE.NOTE.NOTE:BEATS') or an explicit line. Writes OUT/midi/<slug>.mid and OUT/riffs.json."""
import json, os, sys
import pretty_midi
OUT = sys.argv[1]
NAMES = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
def pitch(n):
    n = n.strip(); acc = 0; i = 1
    while i < len(n) and n[i] in '#b':
        acc += 1 if n[i] == '#' else -1; i += 1
    return 12 * (int(n[i:]) + 1) + NAMES[n[0]] + acc
def events(s):
    t, out = 0.0, []
    for tok in s.replace('|', ' ').split():
        what, beats = tok.rsplit(':', 1); beats = float(beats)
        if what != 'r':
            out.append((t, beats, [pitch(p) for p in what.split('.')]))
        t += beats
    return out
RIFFS = [
 dict(slug='ode_to_joy', title='Ode to Joy (Symphony No. 9)', source='Ludwig van Beethoven, 1824 (public domain)', bpm=120, key='D major',
      mel='F#5:1 F#5:1 G5:1 A5:1 | A5:1 G5:1 F#5:1 E5:1 | D5:1 D5:1 E5:1 F#5:1 | F#5:1.5 E5:0.5 E5:2',
      lh='D3.A3.D4:4 | A2.E3.C#4:4 | D3.A3.F#4:4 | A2.E3.C#4:4'),
 dict(slug='fur_elise', title='Fur Elise', source='Ludwig van Beethoven, 1810 (public domain)', bpm=200, key='A minor',
      mel='E5:0.5 D#5:0.5 | E5:0.5 D#5:0.5 E5:0.5 B4:0.5 D5:0.5 C5:0.5 | A4:1 r:0.5 C4:0.5 E4:0.5 A4:0.5 | B4:1 r:0.5 E4:0.5 G#4:0.5 B4:0.5 | C5:1 r:0.5 E4:0.5 E5:0.5 D#5:0.5 | E5:0.5 D#5:0.5 E5:0.5 B4:0.5 D5:0.5 C5:0.5 | A4:1 r:0.5 C4:0.5 E4:0.5 A4:0.5 | B4:1 r:0.5 E4:0.5 C5:0.5 B4:0.5 | A4:3',
      lh='r:1 | r:3 | A2:0.5 E3:0.5 A3:0.5 r:1.5 | E2:0.5 E3:0.5 G#3:0.5 r:1.5 | A2:0.5 E3:0.5 A3:0.5 r:1.5 | r:3 | A2:0.5 E3:0.5 A3:0.5 r:1.5 | E2:0.5 E3:0.5 G#3:0.5 r:1.5 | A2:0.5 E3:0.5 A3:2'),
 dict(slug='gymnopedie_no1', title='Gymnopedie No. 1', source='Erik Satie, 1888 (public domain)', bpm=92, key='D major',
      mel='r:1 F#5:1 A5:1 | G5:1 F#5:1 C#5:1 | B4:1 C#5:1 D5:1 | A4:3',
      lh='G2:1 B3.D4.F#4:2 | D2:1 A3.C#4.F#4:2 | G2:1 B3.D4.F#4:2 | D2:1 A3.C#4.F#4:2'),
 dict(slug='canon_in_d', title='Canon in D', source='Johann Pachelbel, c. 1680 (public domain)', bpm=120, key='D major',
      mel='F#5:2 E5:2 | D5:2 C#5:2 | B4:2 A4:2 | B4:2 C#5:2',
      lh='D2.A3.D4:2 A2.E3.C#4:2 | B2.F#3.D4:2 F#2.C#3.A3:2 | G2.D3.B3:2 D2.A3.F#3:2 | G2.D3.B3:2 A2.E3.C#4:2'),
 dict(slug='mountain_king', title='In the Hall of the Mountain King', source='Edvard Grieg, 1875 (public domain)', bpm=132, key='B minor', staccato=True,
      mel='B4:0.5 C#5:0.5 D5:0.5 E5:0.5 F#5:0.5 D5:0.5 F#5:1 | F5:0.5 C#5:0.5 F5:1 E5:0.5 C5:0.5 E5:1 | B4:0.5 C#5:0.5 D5:0.5 E5:0.5 F#5:0.5 D5:0.5 F#5:0.5 B5:0.5 | A5:0.5 F#5:0.5 D5:0.5 F#5:0.5 A5:2',
      lh='B2:0.5 r:0.5 B2:0.5 r:0.5 B2:0.5 r:0.5 B2:0.5 r:0.5 | C#3:0.5 r:0.5 C#3:0.5 r:0.5 C3:0.5 r:0.5 C3:0.5 r:0.5 | B2:0.5 r:0.5 B2:0.5 r:0.5 B2:0.5 r:0.5 B2:0.5 r:0.5 | F#2:0.5 r:0.5 F#2:0.5 r:0.5 F#2.F#3:2'),
 dict(slug='swan_lake', title='Swan Lake (Scene)', source='Pyotr Ilyich Tchaikovsky, 1876 (public domain)', bpm=120, key='B minor',
      mel='F#5:4 | B4:0.5 C#5:0.5 D5:0.5 E5:0.5 F#5:1.5 D5:0.5 | F#5:1.5 D5:0.5 F#5:1.5 B4:0.5 | D5:0.5 B4:0.5 G4:0.5 D5:0.5 B4:2',
      lh='B2.F#3.B3.D4:4 | B2.F#3.D4:4 | B2.F#3.D4:2 G2.D3.B3:2 | G2.D3.B3:2 B2.F#3.D4:2'),
 dict(slug='greensleeves', title='Greensleeves', source='traditional English, 16th century (public domain)', bpm=170, key='A minor',
      mel='A4:1 | C5:2 D5:1 | E5:1.5 F5:0.5 E5:1 | D5:2 B4:1 | G4:1.5 A4:0.5 B4:1 | C5:2 A4:1 | A4:1.5 G#4:0.5 A4:1 | B4:2 G#4:1 | E4:2',
      lh='r:1 | A2.E3.A3:3 | C3.G3.C4:3 | G2.D3.B3:3 | E2.B2.G3:3 | A2.E3.C4:3 | A2.E3.C4:1.5 E2.B2.G#3:1.5 | E2.B2.G#3:3 | E2.B2.G#3:2'),
 dict(slug='sakura', title='Sakura Sakura', source='traditional Japanese (public domain)', bpm=112, key='A minor (miyako-bushi)',
      mel='A4:1 A4:1 B4:2 | A4:1 A4:1 B4:2 | A4:1 B4:1 C5:1 B4:1 | A4:1 B4:0.5 A4:0.5 F4:2',
      lh='A2.E3:4 | A2.E3:4 | F2.C3:4 | E2.B2:4'),
 dict(slug='amazing_grace', title='Amazing Grace (New Britain)', source='traditional American hymn tune, 1829 (public domain)', bpm=96, key='G major',
      mel='D4:1 | G4:2 B4:0.5 G4:0.5 | B4:2 A4:1 | G4:2 E4:1 | D4:2 D4:1',
      lh='r:1 | G2.D3.B3:3 | G2.D3.B3:3 | C3.G3.C4:3 | G2.D3.B3:3'),
 dict(slug='human_in_the_loop', title='Human in the Loop (chorus hook)', source='original, AgenC Studios 2026', bpm=116, key='D major',
      mel='r:1 D5:0.5 E5:0.5 F#5:1 F#5:0.5 E5:0.5 | A5:2 r:2 | r:1 F#5:0.5 E5:0.5 D5:1 B4:1 | A4:2 r:2',
      lh='G2.D3.B3:4 | A2.E3.G3.C#4:4 | B2.F#3.A3.D4:4 | D2.A3.F#4:4'),
]
os.makedirs(f'{OUT}/midi', exist_ok=True)
meta = {}
for r in RIFFS:
    spb = 60.0 / r['bpm']
    pm = pretty_midi.PrettyMIDI(initial_tempo=r['bpm'])
    inst = pretty_midi.Instrument(0, name='piano')
    art = 0.55 if r.get('staccato') else 0.98
    for t, b, ps in events(r['mel']):
        for p in ps:
            inst.notes.append(pretty_midi.Note(88, p, t * spb, (t + b * art) * spb))
    lh = events(r['lh'])
    for t, b, ps in lh:
        for p in ps:
            inst.notes.append(pretty_midi.Note(60 if p >= 48 else 64, p, t * spb, (t + b * (0.55 if r.get('staccato') else 0.98)) * spb))
    if not r.get('staccato'):  # legato pedal: lift at each left-hand change +5 ms, press +85 ms
        for t, b, ps in lh:
            inst.control_changes.append(pretty_midi.ControlChange(64, 0, t * spb + 0.005))
            inst.control_changes.append(pretty_midi.ControlChange(64, 100, t * spb + 0.085))
    pm.instruments.append(inst)
    pm.write(f"{OUT}/midi/{r['slug']}.mid")
    meta[r['slug']] = {k: r[k] for k in ('slug', 'title', 'source', 'bpm', 'key')}
json.dump(meta, open(f'{OUT}/riffs.json', 'w'), indent=1)
print(len(meta), 'riffs written')
