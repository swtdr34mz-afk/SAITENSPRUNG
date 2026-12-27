# SAITENSPRUNG - handoff

## State (27 Dec 2026)
- First playable plugin (branch `test/first-sound`, PR with `test` + `hold`: builds Windows only). Nothing released. All tests green on Linux.
- Sound approved step by step: real recordings moved by a player (single tones "better", orchestra "very good", bound notes "ok good"). Four rounds of a computed engine were rejected and are only in the history.
- Panel reworked on request (dark, close up, moving velvet curtain, rosin, only the played string swings), film shown. The panel is approved ("very good"); waiting for the verdict on the sound of the live player. After the okay: release, homepage card, manual, thumbnail.

## How it sounds (keep)
- Each recording is split once into string and wood (`tools/real/bank.py`). The player moves only the string; one fixed filter per instrument is the wood.
- Legato: the bow lies on the strings and rolls over (45-70 ms on one string, 85-135 ms across), no new beginning, no bite. Attack like a carpet, never a blow. No pitch slides unless SLIDE is up.
- The orchestra mixture is approved: do not change its balance without asking. Reference recordings of the owner never go into repo, plugin or an example; only measured values.

## Code
- `dsp/bow.h` tank of tones, one player (heads, hair, strength, string choice), chain (ringing strings, wood, dense). `dsp/band.h` who plays what, seating, room. `dsp/fold.h` long filters. `dsp/guard.h` output guard. Everything runs at 48 kHz in blocks of 64; the processor resamples.
- `src/` shell and panel (from HEILIGS BLECHLE). `src/Places.h` is written by `tools/design/assets.py`.
- For the eye every instrument has ONE bow (`Band::arm`), however many players sound; its strings show all that is played. (Showing the loudest player's bow made the picture jump in chords: tested in st_test.)
- STRING QUARTET: `Band::seat` gives every note of a chord its own instrument; keys are gathered for 6 ms.
- INST + PLAYERS choose: soloist (1), friends (2-5), section (6-16); ALL FOUR: quartet (1), orchestra (2-16).

## Tones
- `tools/real/pack.py` writes `res/tones/*.ogg` and `bank.bin` (needs the banks: order bank, sieb, biss, gegen fit, eich, pack; sources in the scripts' heads). `eich.py` measures the constants of the approved examples.
- Viola: only 13 bowed tones in one strength; its short strokes and plucks are the neighbours' behind its own wood. Cello and viola tremolo are made from bowed tones.

## Panel
- `tools/design/`: `stage.py` the stage (bass, cello, viola, violin; layers body, bare, only1, only3, normal, glow, bow, rest, map; 100 % needs about 35 min on two cores), `front.py` the front (panel, ring, key, knob: 15 min), `assets.py RENDERDIR KNOBDIR` cuts all for the plugin (`res/gui`, `src/Places.h`). The renders themselves are not in the repo.
- `src/Velvet.h`: the curtain is a simulated cloth (hanging chains, pushed by the sound), its picture is moved and lit again by the rule `nap()` in assets.py. It stops completely when nothing sounds.
- Stage::paint goes from the back to the front; cello and violin are drawn once more so that the bows of bass and viola pass behind them.
- `film EVENTS OUT.f32 | ffmpeg` (tools/film.cpp): the plugin films itself.

## Test
- `cmake -B build -G Ninja -DST_TOOLS=ON -DST_FORMATS=VST3 && cmake --build build --target st_test && xvfb-run -a st_test shots`
- Engine alone: `g++ -O3 -ffast-math -fno-finite-math-only -std=c++17 tools/live.cpp`, events see its head; `tools/real/live.py` plays the approved phrases on it.
