# Genre trainer

A public ear-training game: the backend generates a two-bar loop as data, the browser synthesizes it with
Tone.js, and the user guesses the genre (Hard) or the family (Easy). Nothing is stored server-side.

## Backend — `yanay_tevet_backend/genre_trainer/`

- One generator per genre in `generators/`, registered in `genre_generator_registry.py`, keyed by
  `enums/genre_type.py`. A generator is pools of layer dicts (`_cfg(...)` in `base_track_generator.py`)
  plus `_generate_layers()`, which picks from them and ends with `_apply_key_coherence` (transposes every
  melodic layer onto one root).
- A layer is 32 sixteenth-note steps (64 with `subdivision='32n'`) — two bars, looped. Optional per layer:
  velocities, `slides` (303 glides), `entry_loop`, `dropout_prob`, `loop_modulo`, `pan`, `sidechain`
  (overrides the role's duck depth), and `automation` of an effect parameter over each loop.
- Per genre: `BPM_RANGE`, `SWING`, `KEY_ROLES` (the part that defines the genre; the reveal stars it),
  `SIDECHAIN_DEPTH` and `SIDECHAIN_RELEASE` (in beats), `LEVEL_DB`, and `PROFILE` — what to listen for
  (drums, bass, signature sound, mood, which of them is the genre's `key_trait`) plus two hidden rhythm
  tags, `kick_pattern` and `bass_pattern`. The genres endpoint serves the profiles with the tempo taken
  from `BPM_RANGE`; a profile must describe what the generator actually plays.
- `generate(root_pc)` makes a track in a given key (the reveal's comparison track is made in the key of
  the track it is played against); every track reports its `root`. Selection lives in
  `managers/genre_catalog_manager.py`.
- `LEVEL_DB` is a measured output trim that keeps every genre near −18 dB RMS, so loudness is not a
  giveaway. It is cut-only (applied after the limiter, where a boost would clip). To re-measure, render
  three tracks of the genre with `GenreTrainerAudioService.renderWav` (in the browser console, via
  `ng.getComponent` on `app-genre-trainer-player`), take the RMS of the WAV with `LEVEL_DB` at 0, and set
  `LEVEL_DB = min(0, −18 − rms)`. Renders slow to a crawl while the tab is hidden.
- `tests/test_generators.py` is the rhythm grammar each genre must keep — psy kicks strictly
  four-on-the-floor, no bass on a kick step in four-on-the-floor genres (acid techno excepted), drum & bass
  and jungle keep the snare on 2 and 4, and so on. A pattern that breaks one of these teaches the ear the
  wrong cue, so a new pool entry has to pass them.
- Genre ids outlive their meaning: `hightek` is hi-tech psytrance, `psy_bass` is halftime psybass bass
  music, and `psytrance` is the plain genre beside `full_on` (squelches and zaps, no big tune). The
  frontend's labels (`shared/string-display/genre-type-display.ts`) say what they are now, along with
  the families.
- The genre list, the tempo ranges and what each genre should sound like follow the user's Psy Style
  Key (a Claude artifact) and the `what-am-i-hearing` skill. Several generators share pools on purpose:
  forest uses the forest pools in `dark_psy_generator.py`, full-on and twilight use psytrance's kicks
  and hats, Zenonesque uses progressive's drums, psytech uses techno's hats and stabs, psycore uses
  hi-tech's hats. Ambient has no drums and so no layer with id `kick`.

## Tuning by measurement

The sounds are checked against the hearing model the skill uses (Essentia's Discogs styles): render
tracks with `renderWav`, loop each to a minute with ffmpeg, and run
`~/dev/open-lineups/open-lineups-hearing/discogs_styles.py` on them. It reads our two-bar loops well
enough to steer by, and it is the only ear in the loop, so measure before and after changing a voice.

- **The psy bass is a gated saw** (`_psy_bass` and `_GATE` in `base_track_generator.py`). On kick, bass
  and hats alone, a bass that decays like a pluck read as Goa Trance (Psy-Trance 0.3); the same line
  gated read as Psy-Trance (0.9). Gate and saw both matter; level and effects after it barely do. Goa
  keeps its plucks, which is what tells it from the rest, and a test holds both sides of that.
- **Above about 160 BPM** the same voice scores lower. A real kick (decay near 0.2 s, not a tick), a
  bass whose filter stays more than half open, and a lead bring it back (0.39 to 0.75 at 170).
- **A resonant, sliding lead reads as Goa.** Twilight's riffs are squares and FM for that reason.
- The model cannot split twilight, forest and dark, or progressive, Zenonesque and psytech (the skill
  says the same of real records). Those are told apart by the key's by-ear words only.
- Renders stop when the page reloads, and `ng serve` reloads it on any frontend edit: don't edit the
  frontend while a batch of renders is running.

## Frontend — `yanay-tevet-web/src/app/genre-trainer/`

- `GenreTrainerAudioService` owns playback: one track at a time on the global transport. Things that are
  easy to break:
  - **Loop counting** uses the transport's `loop` event. A repeat scheduled at `'2m'` never fires, because
    the transport wraps to 0 when it reaches `loopEnd`; an animation frame stops in a background tab.
  - **Sidechain** is a duck triggered by each hit of the layer with id `kick`, not a free-running LFO, so it
    stays on the kick whatever the pattern and however long the reverbs took to build.
  - **Slides**: the note before a slide chain is held to the chain's end, and each slide step calls
    `setNote` with portamento instead of retriggering.
  - `play()` is async (reverbs render impulse responses); a play or stop that arrives mid-build makes the
    older build dispose itself.
- `GenreTrainerService` holds the game state: adaptive next-genre pick (unseen, often-missed and
  often-confused genres come up more), per-genre stats and confusions in `localStorage`, and the reveal's
  comparison. `genre_trainer_stats_version` resets stats for genres whose meaning changed.
- On a miss the reveal explains it (in easy mode, against the guessed family's genre closest in
  tempo): a verdict (same family and overlapping tempo = Very close, one of them = Close), the style
  key's question where the two genres part with the answer that leads to each, and the traits side by
  side. The key is `genre-key.ts`: a tree of questions whose answers lead to another question or a
  genre; its text is `GENRE_STRINGS.key.nodes`, answers in the same order as the targets. A new genre
  has to be added to the tree, or its misses fall back to the old computed line (the trait that tells
  them apart: a tempo gap of 5 BPM or more, else a different kick pattern, and so on), which also
  still picks the starred row and the tip. "Compare A/B" alternates the two tracks every two
  loops (`GenreTrainerAudioService.playAlternating`).
