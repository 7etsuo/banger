<p align="center">
  <img src="assets/hero.jpg" alt="SI-01 at the mixing desk in front of a glowing waveform" width="830">
</p>

# BANGER

**An agent skill that writes songs the way hit writers do: hook first, with Suno settings that actually work.**

Its rules come from a study of what makes songs stick (earworm research, Billboard hit data and Pat Pattison's
prosody) and from measuring our two best songs. Its Suno settings come from Suno's docs, community A/B tests and the
takes that made those songs. Give it an idea; it writes the hook, the lyric and the style prompt, checks all of them,
sets the lyric beside both songs, sets Suno up in expert mode and can seed the song with a piano riff.

[![checks](https://github.com/7etsuo/banger/actions/workflows/checks.yml/badge.svg)](https://github.com/7etsuo/banger/actions/workflows/checks.yml)

## Install (30 seconds)

| your agent | command |
|---|---|
| Grok | `grok plugin install 7etsuo/banger --trust` |
| AgenC Core | `curl -fsSL https://raw.githubusercontent.com/7etsuo/banger/main/install.sh \| sh` (AgenC reads it from `~/.agents/skills`) |
| any agent (80+ supported) | `npx skills add 7etsuo/banger` |
| Claude Code | `/plugin marketplace add 7etsuo/banger` then `/plugin install banger@banger` |
| Codex | `codex plugin marketplace add 7etsuo/banger`, then `/plugins` |
| Gemini CLI | `gemini extensions install https://github.com/7etsuo/banger` |
| GitHub Copilot | `gh skill install 7etsuo/banger` |
| Amp | `amp skill add 7etsuo/banger` |
| everything else (Cursor, Devin/Windsurf, Cline, Roo, OpenCode, Goose, Kiro, Droid) | `curl -fsSL https://raw.githubusercontent.com/7etsuo/banger/main/install.sh \| sh` |

Then ask your agent:

> Write me a French house banger about the moment the club lights come up.

## What you get

A lyric file that passes the gate, ready to paste into Suno with its style and Exclude list
(`examples/lyrics/when_the_lights_come_up.txt`):

```
[Chorus: full groove, rising high notes]
When the lights come up
Will you still look at me
When the lights come up
Who am I gonna be
```

```
$ python3 skills/banger/scripts/song_check.py examples/lyrics/when_the_lights_come_up.txt
== meter_check.py (verses)
   summary: 5 anapestic, 6 near, 1 off of 12 scored lines (91% gallop)
== lint: 12 tags, 28 sung lines, 209 words, 1508 characters
== summary
0 expert-mode warnings

== benchmark: beside HELLO WORLD and THE NEXT PAGE (a bar, never a gate)
                                   this lyric                     HELLO WORLD                    THE NEXT PAGE
hook first heard                   line 1 (intro, 0 words in)     line 3 (spoken, 5 words in)    line 3 (intro, 21 words in)
chorus syllables a line            5.4                            5.5                            10.2
lines with "you" (%)               32                             48                             47
...
  HAS  the title is heard before verse 1 (both songs, at 0:13 and 0:16)
  NO   a spoken line turns the story (a countdown by a second voice; the singer's own aside)
...
4 of 10 moves
```

Then the Suno side, set up the way the research says: custom mode, one of the proven styles word for word, Max Mode,
Variety 0, Style Influence 0.8, and a piano riff uploaded and covered so the song has a real melody under it.

## How it works: expert mode, always

1. **Hook first.** The title is the hook: a phrase people already say, with a twist. 3-8 syllables, sung 6+ times,
   something catchy in the first 10 seconds, the title itself heard by 0:15, and turned in the last chorus.
2. **The moves of our two best songs.** HELLO WORLD and THE NEXT PAGE were measured from the audio (structure,
   syllable rates, pitch, where the title lands). They share twelve moves: the singer talks to you, a fear turned into
   love, a phrase everyone owns made bigger, a spoken turn, a held breath before a turned last chorus, an ending that
   lands on the title. Every lyric is set beside them.
3. **Two proven verse shapes, a chorus set apart.** Verses in loose anapestic tetrameter (four beats, conversational
   sentences) or long storytelling lines (13-17 syllables over a half-time beat). The chorus stands apart: shorter,
   slower, higher or held.
4. **Exact rhymes, no AI cliches.** Every couplet rhymes, and a perfect rhyme lands on the title. Whole cliche
   families are banned (neon, echoes, shadows, embers, "rise from the ashes"...), drawn from a comparison of 60,000
   Suno lyrics with 40,000 human ones.
5. **The lyric box Suno honours.** Numbered verses, two cues per tag (three at most), no parentheses (Suno sings
   them), every section written out (Suno skipped one written as shorthand), silences between lines, `[End]` to
   finish.
6. **Proven styles.** Five style prompts that produced keepers (Cinematic Deep House, Experimental bass, Drum & Bass,
   French house, Power ballad), each with its tempo, Exclude list and section cues.
7. **Expert settings.** Custom mode, Max Mode, Variety 0 (keeps your style text word for word: 52 of 54 takes),
   Style Influence 0.8, Audio Influence 0.72 on a riff cover, and duration with headroom. With a full piano piece or
   a take you love, the hit path our best songs took: Style Influence 1, Variety 1, and the best take fed back as a
   mashup.
8. **A gate before Suno.** `song_check.py` runs the meter check, the cliche scan and the lyric-box lint, counts the
   hook, then sets the lyric beside our two best songs (a bar, never a gate).
9. **Credit-light, if you want it.** Expert mode stays the default. Ask for credit-light, or set `credit-light: true`
   in `house/RULES.md`, and it will ask before Max Mode, make one call (two takes) per round, and warn that the hit
   path's 30-58 take runs cost a lot of credits. After the takes, an optional measured listening pass can report
   numbers beside them; the listener still decides.

## The riff library

An 8-second piano phrase uploaded to Suno and covered with your lyric gives the song a real melody. A cover of an
8 s upload comes back as a full 3-minute song. The starter pack is public domain or original:

Ode to Joy, Fur Elise, Gymnopedie No. 1, Canon in D, In the Hall of the Mountain King, Swan Lake, Greensleeves,
Sakura Sakura, Amazing Grace, and two originals (Human in the Loop, Adagio in F minor).

Build your own from audio you have the rights to use: `bash skills/banger/scripts/build.sh my_songs.json` finds the
hook, transcribes it with Pop2Piano, cuts 8 seconds and renders a WAV with its MIDI (extras in
`requirements-riffs.txt`).

## The research behind it

| file | what it found |
|---|---|
| [great_songs_study.md](skills/banger/reference/great_songs_study.md) | Hooks, melody, meter, rhyme and structure, from music-cognition papers, Billboard data and hit writers, with sources |
| [hits_study.md](skills/banger/reference/hits_study.md) | Our two best songs measured from the audio: structure, syllable rates, pitch, the Suno settings that made them, and what Suno did with their lyric boxes |
| [suno_style_research.md](skills/banger/reference/suno_style_research.md) | The style field and every slider, tagged by evidence: official, tested or anecdotal |
| [suno_lyrics_research.md](skills/banger/reference/suno_lyrics_research.md) | Which lyric-box tags, cues and punctuation Suno actually follows |

Some of the findings the skill applies:
- each extra chorus repeat raised a song's odds of reaching #1;
- half of 2024's #1s sang the title 6-10 times;
- earworms are faster, follow a common contour and carry one surprising interval;
- intros fell from over 20 s to about 5 s, so the hook comes inside 10 seconds;
- our two best songs sang the title by 0:16, held the first chorus to 1:14 and 1:21, and ran past four minutes with
  about 500 sung words.

## FAQ

**Does it need Suno's API?** No. It writes everything you paste into suno.com (lyrics, style, Exclude, sliders). If
your agent has Suno's MCP server connected, it can make the song itself.

**Does it make audio on its own?** It writes for Suno. The riff builder renders short piano seeds locally.

**Can I add my own rules?** Put them in `skills/banger/house/RULES.md`: your voice, banned words, approved styles.
It is read first, wins over the defaults, and is never committed.

**Can I use any song as a riff?** Use audio you have the rights to use (your own recordings, licensed tracks, or
public-domain pieces). Do not pull riffs from current commercial hits. Suno's upload check also refuses audio it
recognises.

**Does anything phone home?** No. The checks are plain Python with no network calls. The riff builder only fetches
audio when you give it a URL (and only for audio you have the rights to use).

## Credits

The SI-01 art is from AgenC Studios: SI-01 is the lead of its films. Riffs were rendered with the Salamander Grand
Piano V3 by Alexander Holm (CC BY 3.0). Pronunciations come from the CMU Pronouncing Dictionary. Code is MIT; riffs
and art are CC BY 4.0 (see [LICENSE](LICENSE)).
