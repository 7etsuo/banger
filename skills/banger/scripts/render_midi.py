#!/usr/bin/env python3
"""render_midi.py MIDI OUT.wav: render a piano MIDI to a 44.1 kHz WAV.
Uses FluidSynth with the SoundFont in BANGER_SF2 (any General MIDI piano .sf2; the Salamander Grand Piano sounds
best) when the `fluidsynth` command exists; otherwise falls back to pretty_midi's plain built-in synth so the
pipeline still runs."""
import os, shutil, subprocess, sys

mid, out = sys.argv[1], sys.argv[2]
sf2 = os.environ.get('BANGER_SF2', '')
if shutil.which('fluidsynth') and sf2 and os.path.exists(sf2):
    subprocess.run(['fluidsynth', '-ni', '-g', '0.8', '-r', '44100', '-F', out, sf2, mid], check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
else:
    import numpy as np, pretty_midi, soundfile as sf
    print('render_midi: no fluidsynth + BANGER_SF2, using the plain built-in synth', file=sys.stderr)
    audio = pretty_midi.PrettyMIDI(mid).synthesize(fs=44100)
    audio = audio / (np.abs(audio).max() + 1e-9) * 0.8
    sf.write(out, np.stack([audio, audio], axis=1), 44100)
