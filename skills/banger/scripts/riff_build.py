#!/usr/bin/env python3
"""riff_build.py: build 8 s piano riffs from songs you have the rights to use: get the audio, time the hook,
transcribe with Pop2Piano, cut the hook, render. build.sh runs the steps in order. SONGS.json is a list of
[slug, source, [[title words], ...]] where source is a local audio file, a URL, or a search phrase for yt-dlp.
  dl     SONGS.json   the audio -> WORK/src/<slug>.wav (44.1 kHz mono) + <slug>.info.txt
  hooks  SONGS.json   faster-whisper: first title-phrase onset after 30 s in the first 150 s; no
                      phrase (or an instrumental) -> the loudest 8 s between 30 and 150 s  -> WORK/work/hooks.json
  p2p    SONGS.json   Pop2Piano styles 1, 5, 10 over the whole song -> WORK/midi/<slug>_cNN.mid
  cut    SONGS.json   start snapped to the beat nearest (hook - 4 s), 8 s window, the style whose chroma
                      follows the original best, tune lifted over the chords -> RIFFS/midi/<slug>.mid + WORK/work/cards.json
  render SONGS.json   render_midi.py (or BANGER_RENDER), 8.0 s with a 0.8 s fade -> RIFFS/wav/<slug>.wav
  index  SONGS.json   merge the cards into RIFFS/index.json
WORK=$BANGER_WORK (default ~/.cache/banger), RIFFS=<skill>/riffs. Every step skips work already done."""
import json, os, re, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
RIFFS = os.path.join(os.path.dirname(HERE), 'riffs')
WORK = os.environ.get('BANGER_WORK', os.path.expanduser('~/.cache/banger'))
for _d in ('src', 'midi', 'work'):
    os.makedirs(os.path.join(WORK, _d), exist_ok=True)
DEVICE = os.environ.get('BANGER_DEVICE') or ('cuda' if shutil.which('nvidia-smi') else 'cpu')
BLIP = 8.0
step, songs = sys.argv[1], json.load(open(sys.argv[2]))

def norm(w):
    return re.sub(r'[^a-z]', '', w.lower())

if step == 'dl':
    def one(s):
        slug, src = s[0], s[1]
        out = f'{WORK}/src/{slug}.wav'
        if os.path.exists(out):
            return f'{slug}: have'
        if os.path.exists(os.path.expanduser(src)):
            r = subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-y', '-i', os.path.expanduser(src),
                                '-ar', '44100', '-ac', '1', out], capture_output=True, text=True)
            open(f'{WORK}/src/{slug}.info.txt', 'w').write(f'{os.path.basename(src)} | | {src}')
        else:
            target = src if re.match(r'https?://', src) else f'ytsearch1:{src}'
            r = subprocess.run(['yt-dlp', '-q', '--no-warnings', '--no-playlist', *os.environ.get('BANGER_YTDLP_ARGS', '').split(),
                                '-x', '--audio-format', 'wav', '--postprocessor-args', 'ffmpeg:-ar 44100 -ac 1',
                                '-o', f'{WORK}/src/{slug}.%(ext)s', '--print-to-file', '%(title)s | %(duration)s | %(webpage_url)s',
                                f'{WORK}/src/{slug}.info.txt', target], capture_output=True, text=True)
        return f'{slug}: ' + ('ok' if os.path.exists(out) else 'FAILED ' + r.stderr[-200:])
    with ThreadPoolExecutor(6) as ex:
        for line in ex.map(one, songs):
            print(line, flush=True)

elif step == 'hooks':
    import numpy as np
    from faster_whisper import WhisperModel
    path = f'{WORK}/work/hooks.json'
    hooks = json.load(open(path)) if os.path.exists(path) else {}
    m = WhisperModel(os.environ.get('BANGER_WHISPER', 'large-v3'), device=DEVICE, compute_type='float16' if DEVICE == 'cuda' else 'int8')
    for slug, q, phrases in songs:
        if slug in hooks or not os.path.exists(f'{WORK}/src/{slug}.wav'):
            continue
        raw = subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-t', '150', '-i', f'{WORK}/src/{slug}.wav',
                              '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout
        a16 = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
        t, how = None, 'loudest'
        if phrases:
            segs, _ = m.transcribe(a16, language='en', word_timestamps=True, vad_filter=False)
            words = [(norm(w.word), w.start) for s in segs for w in (s.words or []) if norm(w.word)]
            for ph in phrases:
                hits = [words[i][1] for i in range(len(words) - len(ph) + 1)
                        if all(words[i + k][0] == ph[k] or (len(ph) == 1 and ph[0] in words[i][0]) for k in range(len(ph)))]
                after = [x for x in hits if x >= 30]
                if after:
                    t, how = after[0], 'phrase ' + ' '.join(ph)
                    break
        if t is None:  # loudest 8 s between 30 and 150 s
            hop = 1600
            rms = np.sqrt(np.convolve(a16 ** 2, np.ones(hop) / hop, 'same')[::hop])
            win = int(BLIP * 16000 / hop)
            lo, hi = int(30 * 16000 / hop), max(int(30 * 16000 / hop) + 1, len(rms) - win)
            sm = np.convolve(rms, np.ones(win), 'valid')
            i = lo + int(np.argmax(sm[lo:hi])) if hi > lo else lo
            t = i * hop / 16000 + BLIP / 2
        hooks[slug] = {'t': round(float(t), 2), 'how': how}
        print(slug, hooks[slug], flush=True)
        json.dump(hooks, open(path, 'w'), indent=1)

elif step == 'p2p':
    import librosa, torch
    from transformers import Pop2PianoForConditionalGeneration, Pop2PianoProcessor
    model = Pop2PianoForConditionalGeneration.from_pretrained('sweetcocoa/pop2piano').to(DEVICE).eval()
    proc = Pop2PianoProcessor.from_pretrained('sweetcocoa/pop2piano')
    for slug, q, ph in songs:
        if os.path.exists(f'{WORK}/midi/{slug}_c10.mid') or not os.path.exists(f'{WORK}/src/{slug}.wav'):
            continue
        audio, sr = librosa.load(f'{WORK}/src/{slug}.wav', sr=44100, mono=True)
        inputs = proc(audio=audio, sampling_rate=sr, return_tensors='pt')
        for c in (1, 5, 10):
            torch.manual_seed(0)
            with torch.no_grad():
                ids = model.generate(input_features=inputs['input_features'].to(DEVICE), composer=f'composer{c}')
            pm = proc.batch_decode(token_ids=ids.cpu(), feature_extractor_output=inputs)['pretty_midi_objects'][0]
            pm.write(f'{WORK}/midi/{slug}_c{c:02d}.mid')
        print(slug, 'p2p done', flush=True)

elif step == 'cut':
    import librosa, numpy as np, pretty_midi
    hooks = json.load(open(f'{WORK}/work/hooks.json'))
    cpath = f'{WORK}/work/cards.json'
    cards = json.load(open(cpath)) if os.path.exists(cpath) else {}
    MAJ = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88])
    MIN = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])
    NAMES = 'C C# D D# E F F# G G# A A# B'.split()
    for slug, q, ph in songs:
        if slug not in hooks or not os.path.exists(f'{WORK}/midi/{slug}_c10.mid'):
            continue
        t = hooks[slug]['t']
        y, sr = librosa.load(f'{WORK}/src/{slug}.wav', sr=22050, mono=True, offset=max(0, t - 16), duration=32)
        off = max(0, t - 16)
        tempo, beats = librosa.beat.beat_track(y=y, sr=sr, units='time')
        tempo = float(np.atleast_1d(tempo)[0])
        want = t - BLIP / 2
        bt = [b + off for b in beats]
        s = min(bt, key=lambda b: abs(b - want)) if bt and min(abs(b - want) for b in bt) < 0.7 else want
        s = max(0.0, s)
        e = s + BLIP
        y2, _ = librosa.load(f'{WORK}/src/{slug}.wav', sr=22050, mono=True, offset=s, duration=BLIP)
        ref = librosa.feature.chroma_cqt(y=librosa.effects.harmonic(y2), sr=sr, hop_length=2205)
        best = None
        for c in (1, 5, 10):
            ch = pretty_midi.PrettyMIDI(f'{WORK}/midi/{slug}_c{c:02d}.mid').get_chroma(fs=10)[:, int(s * 10):int(e * 10)]
            n = min(ch.shape[1], ref.shape[1])
            x = ch[:, :n] / (np.linalg.norm(ch[:, :n], axis=0) + 1e-9); r = ref[:, :n] / (np.linalg.norm(ref[:, :n], axis=0) + 1e-9)
            sc = float(np.mean(np.sum(x * r, axis=0))) if n else 0.0
            if best is None or sc > best[1]:
                best = (c, sc)
        src = pretty_midi.PrettyMIDI(f'{WORK}/midi/{slug}_c{best[0]:02d}.mid')
        notes = sorted([n for i in src.instruments for n in i.notes if s <= n.start < e - 0.05], key=lambda n: n.start)
        out = pretty_midi.PrettyMIDI(initial_tempo=120)
        inst = pretty_midi.Instrument(program=0, name='piano')
        i = 0
        while i < len(notes):  # lift the top note of each chord (the tune), soften the rest
            j = i
            while j + 1 < len(notes) and notes[j + 1].start - notes[i].start < 0.04:
                j += 1
            grp = notes[i:j + 1]
            top = max(grp, key=lambda n: n.pitch)
            for n in grp:
                v = 90 if (n is top and n.pitch >= 60) else (58 if n.pitch < 55 else 66)
                inst.notes.append(pretty_midi.Note(v, n.pitch, n.start - s, min(n.end, e + 0.6) - s))
            i = j + 1
        out.instruments.append(inst)
        out.write(f'{RIFFS}/midi/{slug}.mid')
        chm = ref.mean(axis=1)
        key = max([(np.corrcoef(np.roll(MAJ, k), chm)[0, 1], NAMES[k] + ' major') for k in range(12)] +
                  [(np.corrcoef(np.roll(MIN, k), chm)[0, 1], NAMES[k] + ' minor') for k in range(12)])[1]
        info = open(f'{WORK}/src/{slug}.info.txt').read().strip().split(' | ') if os.path.exists(f'{WORK}/src/{slug}.info.txt') else ['', '', '']
        cards[slug] = {'slug': slug, 'source_title': info[0], 'source_url': info[-1], 'query': q,
                       'window_s': [round(s, 2), round(e, 2)], 'hook_found_by': hooks[slug]['how'],
                       'tempo_bpm': round(tempo, 1), 'key_guess': key, 'pop2piano_style': best[0],
                       'chroma_vs_original': round(best[1], 3), 'notes': len(inst.notes),
                       'wav': f'riffs/wav/{slug}.wav', 'midi': f'riffs/midi/{slug}.mid'}
        print(slug, cards[slug]['tempo_bpm'], key, 'style', best[0], round(best[1], 3), flush=True)
        json.dump(cards, open(cpath, 'w'), indent=1)

elif step == 'render':
    for slug, q, ph in songs:
        mid, wav = f'{RIFFS}/midi/{slug}.mid', f'{RIFFS}/wav/{slug}.wav'
        if not os.path.exists(mid) or os.path.exists(wav):
            continue
        raw = f'{WORK}/work/{slug}_raw.wav'
        cmd = os.environ.get('BANGER_RENDER')
        if cmd:
            subprocess.run(cmd.format(midi=mid, out=raw), shell=True)
        else:
            subprocess.run([sys.executable, os.path.join(HERE, 'render_midi.py'), mid, raw])
        if not os.path.exists(raw):
            print(slug, 'RENDER FAILED', flush=True)
            continue
        subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-y', '-i', raw, '-t', str(BLIP), '-af',
                        f'afade=t=in:d=0.02,afade=t=out:st={BLIP - 0.8}:d=0.8', '-ar', '44100', '-ac', '2',
                        '-c:a', 'pcm_s16le', wav])
        print(slug, 'rendered', flush=True)

elif step == 'index':
    ipath = f'{RIFFS}/index.json'
    index = json.load(open(ipath)) if os.path.exists(ipath) else {}
    cards = json.load(open(f'{WORK}/work/cards.json'))
    for slug, c in cards.items():
        if os.path.exists(os.path.join(os.path.dirname(RIFFS), c['wav'])):
            index.setdefault(slug, {}).update(c)
    json.dump(index, open(ipath, 'w'), indent=1)
    print('index entries:', len(index))
