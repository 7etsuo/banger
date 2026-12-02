# Suno in expert mode

How every Suno call is made. Sources and evidence tags: suno_style_research.md (style field and controls) and
suno_lyrics_research.md (lyric box). Suno has no feature named "expert mode"; expert mode is this skill's standard,
defined in SKILL.md, and it is always on.

## 1. Every call

| field | value | why |
|---|---|---|
| mode | custom: `lyrics` + `style` + `negative_style` | a real song is never Simple mode |
| `model` | omit (the plan default is `v6`; all our takes ran v6) | v6 is the most complete; v6-wild only to explore a blend, then finish on v6 |
| `max_mode` | `true` | expert mode; Suno advises it for songs over two minutes, close covers and steady vocals |
| `controls.variety` | `0` | keeps the style word for word (52 of 54 takes at 0; 30 of 30 rewritten at Normal) |
| `controls.style_influence` | `0.8` (0.75-0.9) for a detailed style; about `0.4` for a three-word fusion | detailed prompts need strong adherence |
| `controls.audio_influence` | `0.72` on a riff cover (0.65-0.85; higher stays closer to the riff) | scored best of six takes in our tests |
| `controls.weirdness` | leave unset | default 50 % is normal |
| `duration` | what the lyric needs plus about 30 s: about 200-220 for a 150-250-word dance lyric | our covers at 180 came back 178.7-180.0 s, so they likely hit the cap; a clip that hits it can end abruptly |
| `vocal_gender` | `female` on audio-create when the song has one female lead | covers take the voice from the style text |
| takes | one call (two songs) per song unless asked for more | one call already gives two takes to choose from |

## 2. Writing a style (when none in styles.md fits)

Use an approved style from styles.md whenever one fits; write a new one only for a new sound, and add it to
styles.md once it has produced a keeper.

- Prose sentences beat tag piles: in a 50-song v5 test, prose scored 7.9 against 5.8 for style accuracy, and style
  words were sung as lyrics 4 % of the time against 36 %.
- Order: lead genre (one, with extras that each have a job; era or region makes a sharper anchor), then groove and
  tempo (a BPM with a feel word), then the singer as a whole performer (register, projection, grain, ornament), then
  instruments by role and action (lead, support, texture; "bass follows the kick"), then the energy arc (say it
  outright: v6 thins verses to save energy for the chorus), then the mix described physically (dry close-miked lead
  in front, open low-mids, clear highs), then an ending clause ("every lyric sung, then a short outro and a hard
  stop").
- About 550-900 characters. Nobody has shown that filling all 1,000 helps.
- No artist, track or label names (Suno removes them); no verdicts or loudness figures ("professional", "-14 LUFS"):
  they do nothing.
- Room words (reverb, hall, arena, atmospheric) make the mix wet; leave them out for a dry, upfront sound.
- Effects such as vocoder and filter stay on until a cue in the lyrics says where they stop.
- Never write "no X" in the style: it plants X. Negatives go in Exclude.
- Tempo and key are suggestions; Suno can run a few BPM fast. When a video is cut to the song, measure the take
  (audio-analysis or the song map), never the prompt.

## 3. Exclude (`negative_style`)

- Bare nouns, comma-separated, never "-" prefixes: `male vocals, choir, rap`.
- Pair each with a positive in the style that fills the gap (Exclude `choir` + "one female lead" in the style).
- It lowers the odds; it never guarantees. Keep Variety at 0, or Suno's rewrite can bring back what you excluded.
- The standard Exclude for each approved style is in styles.md.

## 4. Covering a riff from the library

1. Pick a riff whose tempo fits the style (`scripts/pick_riff.py --bpm 122`).
2. Upload the riff's WAV to Suno, then `audio-covers-create` with `id` = that upload, our lyrics (API covers drop the lyrics otherwise),
   the style, the Exclude list and the section 1 settings.
3. The cover keeps the riff's melody and tempo feel and builds the song around it; an 8 s blip is enough for a full
   song.
4. Not used in expert mode: Extend from a blip (it returns only the continuation, joined by audio-full-song; untested
   by us), and MIDI uploads (`midi_upload_id`), which need v6-wild in simple mode with no lyrics or style.

## 5. Intros, drops and endings

- Intro: put the first sung line under `[Intro]`, or write `[Instrumental Intro: 4 bars, the piano riff]` and name the
  instruments in the style. An undefined opening invites noise.
- Build and drop: `[Build: the kick and bass drop out, rising]`, then `[Drop: bass and drums return, chopped hook]`.
  The size comes from contrast, not from the word "louder".
- Ending: the final chorus, then `[Instrumental Outro: 4 bars]` (optional), then `[End]`. If a take still ends badly,
  fix it with a v6 section edit or a crop and fade in the Song Editor, not a re-roll.

## 6. After the takes

- Hand over every take's link at once. People listen; no audio model judges a song.
- Downloads can use suno.com download credits: ask before spending them.
- Measure tempo, key and word timing only when a video will be cut to the song.
- Log the song: the lyric file (TITLE, SOURCE, STYLE, EXCLUDE, LYRICS) and the take ids.

## 7. Where sources disagree

- Max Mode: Suno promises consistency; some users report worse sound or genre jumps. Expert mode keeps it on.
- Variety: some testers like higher settings for surprise. We hold 0 because the approved styles must survive word
  for word.
- Bare `[Instrumental]` tags can last a second or a few bars, and `[End]` works often but not always. Name the
  instrument, its job and the bar count, and keep the editor fix in reserve.
