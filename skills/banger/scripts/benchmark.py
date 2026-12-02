#!/usr/bin/env python3
"""benchmark.py LYRICS_FILE [--hook "TEXT"]
Sets a lyric beside our two best songs, HELLO WORLD and THE NEXT PAGE (TETSUO SI, 2026; reference/hits_study.md).
Their numbers were measured the same way from their exact Suno lyric boxes and are stored in HITS below; the lyrics
themselves are not published. Prints the numbers side by side, then which of the two songs' moves the draft makes.
It is never a gate: the songs are a bar to compare with, never a form to copy. song_check.py runs it after the
expert checks. The hook comes from --hook, else the TITLE: line."""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from meter_check import load_dict, syllables, verdict  # noqa: E402

# measure() below, run on each song's exact lyric box (names and returning images are counted, not listed)
HITS = [
    ('HELLO WORLD', dict(
        words=470, lines=62, header=0, choruses=2, hook_count=10, hook_first='line 3 (spoken, 5 words in)',
        verse_syl=14.9, verse_spread='12-17', chorus_syl=5.5, i_per100=9.4, you_per100=7.9, we_per100=0.2,
        you_lines=48, gallop=4, spoken=True, gap='between lines', flip=3, last_title=True, numbers=11,
        proper='2 names', bookend='2 words',
        sections='intro spoken verse pre pre chorus post verse pre chorus bridge spoken gap final chorus post outro')),
    ('THE NEXT PAGE', dict(
        words=507, lines=51, header=5, choruses=3, hook_count=8, hook_first='line 3 (intro, 21 words in)',
        verse_syl=11.9, verse_spread='11-12', chorus_syl=10.2, i_per100=5.5, you_per100=6.3, we_per100=0.4,
        you_lines=47, gallop=89, spoken=True, gap='a wordless section', flip=2, last_title=True, numbers=6,
        proper='4 names', bookend='5 words',
        sections='intro verse pre chorus spoken verse gap chorus bridge build gap final chorus outro')),
]
I_W = {"i", "me", "my", "mine", "myself", "i'm", "i've", "i'll", "i'd"}
YOU_W = {"you", "your", "yours", "yourself", "you're", "you've", "you'll", "you'd"}
WE_W = {"we", "us", "our", "ours", "we're", "we've", "we'll", "let's"}
NUM_W = set('''one two three four five six seven eight nine ten eleven twelve thirteen fifteen twenty thirty forty fifty
sixty seventy eighty ninety hundred thousand million billion trillion'''.split())
STOP = set('''a an the and or but nor of to in on at for with by from as is am are was were be been being it its this that
these those there here what who whom whose which how why where when then than so if not no yes all any each every some
just only still even also too very more most much many one ones up out off into onto over under again ever never
always about after before down back away like have has had do does did done will would shall should can could may
might must got get gets let make made say said know see seen look come came go went gone take took give gave keep
thing things something nothing anything everything someone anyone everyone time times way ways right left whole same
own another other others such well okay yeah till until while because hear heard asked want need feel felt think
believe watch watched read write find found love loved live leave stay start stop turn call tell told tried show
mean meant seem become bring hold held help helped stand choose chose wait walk wish better little good last first
next through though across around'''.split()) | I_W | YOU_W | WE_W


def kind(tag):
    name = re.split(r'[:|]', tag.strip('[] '), maxsplit=1)[0].strip().lower()
    if 'final chorus' in name or 'last chorus' in name:
        return 'final chorus'
    if name.startswith('post'):
        return 'post'
    if name.startswith('pre'):
        return 'pre'
    if 'chorus' in name:
        return 'chorus'
    if 'verse' in name:
        return 'verse'
    if 'breakdown' in name or 'bridge' in name:
        return 'bridge'
    if any(k in name for k in ('spoken', 'narrat', 'countdown', 'monologue', 'speech')):
        return 'spoken'
    if 'drop' in name or 'hook' in name:
        return 'post'
    if 'build' in name:
        return 'build'
    if 'intro' in name:
        return 'intro'
    if 'outro' in name:
        return 'outro'
    if any(k in name for k in ('silence', 'breath', 'pause', 'break', 'stop')):
        return 'gap'
    if name.startswith('end'):
        return 'end'
    return 'other'


def norm(s):
    return re.sub(r'\s+', ' ', re.sub(r"[^a-z' ]", ' ', s.lower())).strip()


def toks(s):
    return [t.strip("'") for t in re.findall(r"[a-z']+", s.lower()) if t.strip("'")]


def stem(w):
    w = re.sub(r"'s$", '', w)
    return w[:-1] if len(w) > 4 and w.endswith('s') and not w.endswith('ss') else w


def parse(path):
    text = open(path).read()
    m = re.search(r'^TITLE:\s*(.+?)\s*(\(.*\))?\s*$', text, re.M)
    title = m.group(1) if m else ''
    if re.search(r'^LYRICS:?\s*$', text, re.M):
        text = re.split(r'^LYRICS:?\s*$', text, maxsplit=1, flags=re.M)[1]
    secs = []
    for raw in text.splitlines():
        s = raw.strip()
        if not s:
            continue
        if s.startswith('['):
            secs.append(dict(tag=s, kind=kind(s), lines=[]))
        else:
            if not secs:
                secs.append(dict(tag='[untagged]', kind='other', lines=[]))
            secs[-1]['lines'].append(s)
    first = next((i for i, s in enumerate(secs) if s['lines']), 0)
    return title, secs[:first], secs[first:]   # header tags (before the first sung line), then the sections


def measure(path, hook=None, cmu=None):
    title, header, secs = parse(path)
    hook = hook or title
    lines = [(s['kind'], l) for s in secs for l in s['lines']]
    sung = [l for _, l in lines]
    words = [t for l in sung for t in toks(l)]
    nt = norm(hook)
    blob = ' '.join(norm(l) for l in sung)
    count = len(re.findall(rf'(?<![a-z]){re.escape(nt)}(?![a-z])', blob)) if nt else 0
    first_i = next((i for i, l in enumerate(sung) if nt and nt in norm(l)), None)
    first_kind = lines[first_i][0] if first_i is not None else None
    first_verse = next((i for i, (k, _) in enumerate(lines) if k == 'verse'), len(lines))
    words_before = sum(len(toks(l)) for l in sung[:first_i]) if first_i is not None else None
    syl = lambda l: len(syllables(l, cmu))
    verse = [syl(l) for k, l in lines if k == 'verse']
    chorus = [syl(l) for k, l in lines if k in ('chorus', 'final chorus')]
    ch = [s for s in secs if s['kind'] in ('chorus', 'final chorus') and s['lines']]
    fc = next((s for s in reversed(ch) if s['kind'] == 'final chorus'), ch[-1] if len(ch) > 1 else None)
    flip = None
    if ch and fc is not None and fc is not ch[0]:
        base = {norm(l) for l in ch[0]['lines']}
        flip = [l for l in fc['lines'] if norm(l) not in base]
    gap = None
    if fc is not None:
        k = secs.index(fc)
        for s in secs[max(0, k - 2):k]:
            if s['kind'] == 'gap':
                gap = 'between lines' if s['lines'] else 'a wordless section'
    empty = [s['tag'] for s in secs if not s['lines'] and s['kind'] in ('verse', 'pre', 'chorus', 'final chorus', 'post', 'bridge', 'spoken')]
    third = max(1, len(sung) // 3)
    tw = set(toks(hook))
    hookish = {stem(t) for k, l in lines if k in ('chorus', 'final chorus', 'post') for t in toks(l)}
    words_of = lambda l: [re.sub(r"'s$", '', t) for t in re.findall(r"[a-z']+", l.lower())]
    content = lambda ls: {stem(t) for l in ls for t in words_of(l)
                          if len(t) >= 4 and "'" not in t and t not in STOP and t not in tw and t not in NUM_W} - hookish
    bookend = sorted(content(sung[:third]) & content(sung[-third:]))
    nums = [t for t in words if t in NUM_W or t.isdigit()]
    proper = set()
    for l in sung:
        for mm in re.finditer(r"(?<![.?!]\s)(?<!^)\b([A-Z][a-z]+)\b", l):
            w = mm.group(1)
            if mm.start() > 0 and w.lower() not in I_W | YOU_W | STOP:
                proper.add(w)
    scored = [verdict(syllables(l, cmu))[0] for k, l in lines if k in ('verse', 'pre', 'bridge') and syl(l) >= 8]
    gallop = round(100 * sum(v != 'OFF' for v in scored) / len(scored)) if scored else None
    n = max(1, len(words))
    return dict(
        hook=hook, words=len(words), lines=len(sung), sections=' '.join(s['kind'] for s in secs),
        header=len(header), choruses=len(ch), hook_count=count,
        hook_first=f'line {first_i + 1} ({first_kind}, {words_before} words in)' if first_i is not None else 'never',
        cold_open=first_i is not None and first_i < first_verse, verse_syl=round(sum(verse) / len(verse), 1) if verse else None,
        chorus_syl=round(sum(chorus) / len(chorus), 1) if chorus else None,
        verse_spread=f'{min(verse)}-{max(verse)}' if verse else None,
        i_per100=round(100 * sum(t in I_W for t in words) / n, 1), you_per100=round(100 * sum(t in YOU_W for t in words) / n, 1),
        we_per100=round(100 * sum(t in WE_W for t in words) / n, 1),
        you_lines=round(100 * sum(any(t in YOU_W for t in toks(l)) for l in sung) / max(1, len(sung))),
        spoken=any(s['kind'] == 'spoken' and s['lines'] for s in secs), gap=gap, empty=empty,
        flip=len(flip) if flip is not None else None, flip_lines=flip or [],
        outro_title=bool(secs) and any(nt and nt in norm(l) for l in secs[-1]['lines'] + ([] if secs[-1]['lines'] else [''])),
        last_title=bool(sung) and nt in norm(' '.join(sung[-2:])),
        bookend=bookend[:8], numbers=len(nums), proper=sorted(proper), gallop=gallop)


ROWS = [('sung words', 'words'), ('sung lines', 'lines'), ('header tags (not sung)', 'header'),
        ('sung choruses', 'choruses'), ('hook sung', 'hook_count'), ('hook first heard', 'hook_first'),
        ('verse syllables a line', 'verse_syl'), ('verse line spread', 'verse_spread'), ('chorus syllables a line', 'chorus_syl'),
        ('I / me per 100 words', 'i_per100'), ('you per 100 words', 'you_per100'), ('we / us per 100 words', 'we_per100'),
        ('lines with "you" (%)', 'you_lines'), ('verse gallop (%)', 'gallop'), ('spoken line', 'spoken'),
        ('gap before last chorus', 'gap'), ('last chorus lines changed', 'flip'), ('title in the last two lines', 'last_title'),
        ('numbers', 'numbers'), ('names (places, days)', 'proper'), ('bookend words (first/last third)', 'bookend')]


def show(v):
    if isinstance(v, bool):
        return 'yes' if v else 'no'
    if isinstance(v, list):
        return ', '.join(v) if v else '-'
    return '-' if v is None else str(v)


def main():
    path = sys.argv[1]
    hook = sys.argv[sys.argv.index('--hook') + 1] if '--hook' in sys.argv else None
    d = measure(path, hook, load_dict())
    hits = HITS
    w = [34, 30] + [30] * len(hits)
    print(f'{"":{w[0]}s} {"this lyric":{w[1]}s} ' + ' '.join(f'{n:{w[1]}s}' for n, _ in hits))
    for label, key in ROWS:
        cells = [show(d[key])] + [show(h[key]) for _, h in hits]
        print(f'{label:{w[0]}s} ' + ' '.join(f'{c[:w[1] - 1]:{w[1]}s}' for c in cells))
    print('\nsections:', d['sections'])
    for name, h in hits:
        print(f'  {name}: {h["sections"]}')
    print('\nTheir moves (a bar, not a form; reference/hits_study.md):')
    vs = d['verse_syl'] or 0
    cs = d['chorus_syl'] or 0
    moves = [
        (d['cold_open'], 'the title is heard before verse 1 (both songs, at 0:13 and 0:16)'),
        (d['hook_count'] >= 6, f'the hook is sung 6+ times ({d["hook_count"]}; their lyric boxes: 10 and 8, and Suno sang HELLO WORLD\'s 15 times)'),
        (bool(vs) and bool(cs) and cs <= 0.9 * vs, f'the chorus lines run shorter than the verse lines ({cs} against {vs} syllables; '
                                                  'both songs: 5.5 against 15, and 10.2 against 12 with the chorus sung 6 semitones '
                                                  'higher and a quarter slower; past 75 % of the verse, the chorus tag asks for '
                                                  'held high notes)'),
        (d['you_lines'] >= 40, f'the song talks to "you": {d["you_lines"]} % of lines (both songs: 48 % and 47 %)'),
        (d['spoken'], 'a spoken line turns the story (a countdown by a second voice; the singer\'s own aside)'),
        (d['gap'] == 'between lines', 'a silence tag sits between two lines just before the last chorus '
                                      '(Suno honoured HELLO WORLD\'s; THE NEXT PAGE\'s wordless one became a 3 s dip)'),
        (d['flip'] is not None and 1 <= d['flip'] <= 3, f'the last chorus changes 1-3 lines ({show(d["flip"])})'),
        (d['last_title'], 'the song ends on the title'),
        (bool(d['bookend']), f'an image from the first third comes back in the last third ({show(d["bookend"])})'),
        (d['numbers'] + len(d['proper']) >= 4, f'concrete markers: {d["numbers"]} numbers, {len(d["proper"])} names '
                                              '(both songs: 11 and 6 numbers, 2 and 4 names)'),
    ]
    for ok, text in moves:
        print(f'  {"HAS " if ok else "NO  "} {text}')
    for t in d['empty']:
        print(f'  WARN {t} has no lines under it: Suno skips it (HELLO WORLD\'s "[Chorus + post-chorus: same]" was never sung)')
    print(f'{sum(ok for ok, _ in moves)} of {len(moves)} moves')


if __name__ == '__main__':
    main()
