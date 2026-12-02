# Lyrics in expert mode

The rules every lyric follows, in order of authority: house/RULES.md if it exists, then the house rules (section 0);
then the hook, meter, rhyme and structure rules from the study (great_songs_study.md) and the Suno research
(suno_lyrics_research.md); then the lyric-box format. `scripts/song_check.py LYRICS_FILE` runs every check before a
lyric is shown or sent.

## 0. House rules (defaults; house/RULES.md wins)

- Catchy first, and it rhymes. Every couplet rhymes, the chorus too.
- One lead voice unless the brief asks for more. No chants, gang vocals, crowd shouts or call-and-response written
  into the lyrics; if a style asks for backing voices, the style does it, never the lyric.
- Feeling over plot: no lore terms, no stacked props, no jargon lists, no meme lists.
- Whole conversational sentences: a setup, then a punchline. No telegraphic fragments, no runs of "You ..." lines, no
  "And ... And ..." chains.
- Lyrics for everyone: leave out gendered or relationship-specific details unless the story needs them.
- Show a feeling in one image instead of stating it; stated reassurance ("it's okay, we made it") reads as cheese.
- Spell numbers and acronyms the way they are sung ("S I" for SI, "twenty twenty-six").
- A reference song gives the shape only (section order, word count, instrumental passages), never its title, images
  or subject.
- Cut filler lines. Reread for any echo of a reference and any line that sounds machine-written.

## 1. The hook (no song without one)

1. Write it first. When the song is new, offer 3-4 candidate hooks with a one-line premise each; when the user
   said go, pick the strongest and say which.
2. The title is the hook. It is a phrase people already say, with a twist ("Take your time / I've got all of it").
3. 3-8 syllables, common words, open vowels on the long notes, starting on the downbeat (falling rhythm: DUM-da).
4. It sits in the chorus's first or last line (or both) and lands on a perfect rhyme.
5. It is sung 6 or more times in the song (half of 2024's #1s sang the title 6-10 times).
6. Something hooky arrives in the first 10 seconds: open on the hook line, or let the riff state it in the intro.
   The first chorus starts by about 0:45.
7. It chops: one or two words of it can carry a drop or a post-chorus on their own.
8. The last chorus turns it: one changed word or line that pays off what the first chorus set up ("You said when").
9. The test, all four: a stranger could sing it back after one listen; people already say it; the last chorus
   twists it; it chops.

## 2. Meter: galloping verses, a different chorus

The study's verdict: anapestic tetrameter is the right default for verses in mid- and up-tempo 4/4 songs and the
wrong one for the whole song or the hook. Example verse line, four beats: "we were LIGHT on the ROOF when the CI-ty
went DARK"; loosened: "LIGHT on the ROOF when the CI-ty went DARK"; a chorus line: "DON'T let it END".

- Verses: four beats a line, about 11-13 syllables, two light syllables before each stress, loosened like speech
  (0-2 light syllables between beats, the first pickup sometimes dropped). Half-time feel: stresses on beats 1 and 3,
  one line fills two bars.
- The light slots carry real words ("we were", "in the"), never the same conjunction line after line. Sentences run
  across line ends and break inside lines. Almost never start a line with "And".
- Never keep the meter by mis-stressing a word: stressed syllables on the strong beats, content words stressed,
  function words light.
- Pre-chorus: keep the gallop but shorten the lines, or add an odd fifth line, so it leans forward.
- Chorus: change meter. 4-8 words a line, longer notes, a downbeat start (trochee or dactyl), lots of air.
- `meter_check.py`: verses should score 75 % or more anapestic or near. A chorus is not scored.
- Iambic (da-DUM) also suits conversational verses; triplet flow (three syllables a beat) is for rap verses only.

## 3. Rhyme

- Every couplet rhymes. The title lands on a perfect rhyme.
- Unsettled before the hook, settled on it: the pre-chorus can use slant rhyme, an odd line count or ABBA; the chorus
  uses perfect AABB or ABAB.
- A good slant rhyme keeps the vowel and swaps one close consonant (home/stone; m/n is the commonest swap).
- Spend internal and multisyllabic rhyme in the verses; give the hook one strong end rhyme.
- At most one stock rhyme pair per song: fire/desire, heart/apart/start, night/light/fight/sight, tears/fears/years,
  love/dove/above.

## 4. Structure and energy

- 2:30-3:30, three choruses, each bigger than the last; the last one twisted by a lyric flip or an overlay, never a
  key change.
- A busy verse and a simple chorus. Every verse keeps the same line shape (Suno reuses the verse melody).
- One scene per verse, each from a new angle; the chorus general enough to take in every verse, so it means more each
  time it comes back.
- The pre-chorus withdraws and climbs. In dance styles the build strips the kick and bass, then everything returns
  on the drop.
- A post-chorus or drop carries one or two words of the hook, chopped.
- The bridge shifts the viewpoint, the time or the speaker; the deep line goes where the music thins out.

## 5. Lines and images

- Concrete, sensory, everyday detail; one central metaphor per song.
- Verse lines 10-13 syllables (12-14 over a 174 BPM half-time grid); hook lines 4-8. At 122 BPM a two-bar line holds
  at most 14 syllables.
- A 3-minute dance song: about 150-250 words. A ballad can run longer. v6 sings the same lyric about a sixth longer
  than v5.5 did. The lyric field takes 5,000 characters; aim well under 3,000.

## 6. The lyric box (Suno v6)

- Every section gets a tag on its own line: `[Verse 1: close vocal, filter opening]`. Number the verses.
- At most two cues per tag: one for the voice, one for the arrangement. Longer chains get ignored or sung. Say what
  you want; things you don't want go in Exclude, never in a cue.
- Write every chorus and hook out in full, identical wherever the melody should return; change only the last chorus.
- Never put an instruction in parentheses: Suno sings parentheses (as backing vocals). Leave parentheses out unless
  you want a backing echo.
- An instrumental section names the instrument, its job and its length, with no words under it:
  `[Piano Solo: 8 bars, the riff]`.
- Delivery cues go only where they apply (a whispered bridge); a vocoder or effect cue stays on until another cue
  changes it. Extreme vocal sounds belong in the style.
- End on a resolved line, then `[End]` on its own line. A bad ending is fixed with a v6 section edit or a crop.
- Spell words as they are sung; respell only a word that fails. A repeated vowel holds a note ("nooow"); commas give
  breaths; capitals for one peak at most, usually none.

## 7. Banned cliché families

Ban the whole family; Suno and other models swap in near-synonyms. From a comparison of 60,000 Suno lyrics with
40,000 human ones and community guides:

neon, echoes, shadows, silhouettes, whispers, embers, ashes, phoenix, flames, fire as an image, dust, storms, crown,
throne, kingdom, halo, wings, angels, ghosts, chains, mirrors, silence, endless, eternal, hollow, broken, shattered,
fading, crimson, golden, empty, frozen, gentle, softly, laughter, destiny; "ghost in the machine", "rise from the
ashes", "against all odds", "broken heart", "lost in the darkness", "my world fell apart", "broke my chains", "spread
my wings", "rise above the storm", "a new dawn", "chasing dreams", "broken inside".

A banned word can stay only when it is literal and specific to the story (a real golden hour in a scene) and nobody
would hear it as filler.

## 8. Before it is shown or sent

`python3 scripts/song_check.py LYRICS_FILE` runs, in one go:
- any extra checker named in the BANGER_EXTRA_CHECK environment variable (for example your own banned-word list);
- meter_check.py on the verses;
- the cliché families above;
- the lyric-box lint (numbered verses, at most two cues a tag, no parentheses, `[End]` at the close, the title sung 6+
  times).
Fix every warning or keep it on purpose and say why.
