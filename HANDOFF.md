# SAITENSPRUNG - handoff

## State (27 Dec 2026)
- First playable plugin (branch `test/first-sound`, PR with `test` + `hold`: builds Windows only). Nothing released. All tests green on Linux.
- Sound approved step by step: real recordings moved by a player (single tones "better", orchestra "very good", bound notes "ok good"). Four rounds of a computed engine were rejected and are only in the history.
- Next: the panel gets a rework (darker, a velvet curtain that moves with the playing, closer, rosin dust, only the played string swings); picture first, then build it in. After the okay: release, homepage card, manual, thumbnail.

## How it sounds (keep)
- Each recording is split once into string and wood (`tools/real/bank.py`). The player moves only the string; one fixed filter per instrument is the wood.
- Legato: the bow lies on the strings and rolls over (45-70 ms on one string, 85-135 ms across), no new beginning, no bite. Attack like a carpet, never a blow. No pitch slides unless SLIDE is up.
- The orchestra mixture is approved: do not change its balance without asking. Reference recordings of the owner never go into repo, plugin or an example; only measured values.

## Code
- `dsp/bow.h` tank of tones, one player (heads, hair, strength, string choice), chain (ringing strings, wood, dense). `dsp/band.h` who plays what, seating, room. `dsp/fold.h` long filters. `dsp/guard.h` output guard. Everything runs at 48 kHz in blocks of 64; the processor resamples.
- `src/` shell and panel (from HEILIGS BLECHLE). `src/Places.h` is written by `tools/design/assets.py`.
- INST + PLAYERS choose: soloist (1), friends (2-5), section (6-16); ALL FOUR: quartet (1), orchestra (2-16).

## Tones
- `tools/real/pack.py` writes `res/tones/*.ogg` and `bank.bin` (needs the banks: order bank, sieb, biss, gegen fit, eich, pack; sources in the scripts' heads). `eich.py` measures the constants of the approved examples.
- Viola: only 13 bowed tones in one strength; its short strokes and plucks are the neighbours' behind its own wood. Cello and viola tremolo are made from bowed tones.

## Panel
- `tools/design/`: `scene.py` window layers, `front.py` front, keys, knobs (all 96 turns, about 10 min), `assets.py KNOBDIR` cuts them for the plugin (`res/gui`).
- Layers over the night picture: swinging strings, glow, hanging bow, bow with shadow. Only what changed is painted.

## Test
- `cmake -B build -G Ninja -DST_TOOLS=ON -DST_FORMATS=VST3 && cmake --build build --target st_test && xvfb-run -a st_test shots`
- Engine alone: `g++ -O3 -ffast-math -fno-finite-math-only -std=c++17 tools/live.cpp`, events see its head; `tools/real/live.py` plays the approved phrases on it.
