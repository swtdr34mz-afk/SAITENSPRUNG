# HANDOFF - SAITENSPRUNG (strings, all computed, no samples)

## State (23.12.2026)
- Sound engine only: no plugin shell, no panel, no PR yet. Listening round 1 (nine examples) is out, verdict open.
- First the sound, then the panel (quality of NACHTEULE / PUSTEKUCHEN). Everything the listener rejected in the brass is watched here: beginnings, changes, endings, players that are not alike.

## Code
- `dsp/string.h` one string and one bow: waves for bending and twisting, friction with stick and slip, at twice the sample rate. The sawtooth of a bowed string, scratching and bow noise come out of it by themselves.
- `dsp/player.h` two hands: strings, slurs, string crossings, bow direction and bow length (a long note turns the bow round), opening of a stroke, hair noise (`rub`), vibrato, spiccato, tremolo, pizzicato.
- `dsp/wood.h` + `wood.inc` the body: measured curve, small resonances made up per instrument, minimum phase, stereo. One filter per wood, not per player.
- `dsp/engine.h` the orchestra: soloists and sections of single players on three woods each. `room.h` from the sisters (stage, SAG, reverb, guard).

## Tools (`sh tools/build.sh` first)
- `demos.py [1-9]` examples. `check.py` wrong notes and clicks in the solos. `speak.py` does every note on every instrument speak.
- `single.py` real single notes against ours: colour, noise, rise time. `closeup.py` beginnings and changes as pictures. `truth.py` a real violinist's part against ours.
- `body.py VSCO/Strings body.pkl`, then `wood.py body.pkl ../dsp/wood.inc`: measure the wood again. Source: github.com/sgossner/VSCO-2-CE (CC0), folder Strings.
- The real part is AuSep_1_vn_12_Spring_01 (github.com/midi-ddsp/midi-ddsp.github.io). Licence unclear: only for comparing, nothing of it in repo or plugin.

## Learned
- String and wood together miss the recordings by 2.3 dB rms; the measured violin shows its known resonances (air 280 Hz, wood 530 Hz, bridge hill 2.5-5 kHz).
- Force must stay under about .7 of the Schelleng limit, otherwise loud notes scratch. V0 of the friction follows the bow speed, so soft and loud speak alike.
- Beginnings were too perfect: real strokes rustle for 40-80 ms before the tone is in order, and need 50-200 ms to open.
- The guard at the output must never work while playing: groups need a much lower level than soloists.

## Open
- Solo viola and solo cello use the wood of their sections (no free recording of a soloist found). Muted strings (`sord`) are built, not yet heard.
- CPU: 60 players with 1.6 times real time on two slow cores; spiccato of the full orchestra is the worst case (slower than real time here). Has to get lighter before the plugin.
- Plugin shell from PUSTEKUCHEN (`src/`), panel, manual, card.
