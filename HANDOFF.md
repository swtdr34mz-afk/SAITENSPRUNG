# HANDOFF - SAITENSPRUNG (strings, all computed, no samples)

## State (23.12.2026)
- Sound engine and a panel design (docs/panel.jpg, docs/panel-idle.jpg; shown, verdict open): no plugin shell, no PR yet. Listening round 4 is out, verdict open. Round 3: quartet "getting there", orchestra "very nice, only the violins are a synth pad", the comparisons cello, viola and bass rejected (thin, late, uncontrolled changes).
- Round 1 rejected: cello and viola "too synthetic, ROMpler", violin "note changes too sudden, every change is different with real players", orchestra "chopped", double bass "nothing like a deep string". Nothing was said about deep choir, spiccato/pizzicato and tremolo.
- First the sound, then the panel (quality of NACHTEULE / PUSTEKUCHEN).

## Code
- `dsp/string.h` one string and one bow: waves for bending and twisting, friction with stick and slip, at twice the sample rate. The sawtooth of a bowed string, scratching and bow noise come out of it by themselves.
- `dsp/player.h` two hands: strings, slurs, string crossings, bow direction and bow length (a long note turns the bow round), opening of a stroke, hair noise (`rub`), vibrato, spiccato, tremolo, pizzicato.
- `dsp/wood.h` + `wood.inc` the body: measured curve, small resonances made up per instrument, minimum phase, stereo. One filter per wood, not per player.
- `dsp/engine.h` the orchestra: soloists and sections of single players on three woods each. `room.h` from the sisters (stage, SAG, reverb, guard).

## Panel (15 x 9.6 units, 1500 x 960; family of FLUEGELSCHLAG, NACHTEULE, HEILANDZACK)
- Window: bass, cello, viola, violin before a velvet curtain at night. What sounds glows out of the f-holes, its bow leaves the hook and moves as in the engine (direction, speed, turn), the strings blur.
- `tools/design/shape.py` outline, f-holes, arching, varnish as pictures; `scene.py OUT PERCENT SAMPLES night|glowN|bowN|restN|map` the layers (`map` writes scene.json: where bridge, strings and bow are); `front.py OUT 100 36 panel|key|knob [turns]`; `preview.py` puts them together (still, film), `film.py` its music. Finished layers: `res/design/`. All knob turns (0-95) still to render. About 50 minutes on two cores for everything.
- picture = film(bloom(night + glow * level)), linear light, `grade.py`; bows with alpha on top. Later one bow, one glow per instrument to repaint, never the whole window.
- Columns `PX(i) = 82 + 1336/13 * (i + .5)`, y 818. Four strokes (ARCO SPICCATO TREMOLO PIZZICATO), then BITE HAIR PLACE | VIBRATO SLIDE | PLAYERS SLOPPY | HALL VOLUME. PLAYERS 1 = a soloist. SLOPPY = `Hands::life`. Click on an instrument chooses it (to be built). MUTE (`sord`) has no place yet: idea, a click on the bridge puts a mute on it.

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

- Round 1 matched the colour and still buzzed: the energy came as one tick per wave (`micro.py`, "pulse": cello 6-8 against 2.5 real). The wood now rings and scatters in time (`smear` in `wood.h`). Always look at this number, a spectrum does not show it.
- Note changes (`changes.py`, two violin parts and one bass part): the pitch is between the notes for 5-18 ms, up to 50 (bass 37-66), holes of 3-15 dB for 20-40 ms, no two alike. `Player::start`: finger drops, hand slides, finger rolls, lands a little beside and corrects.
- Drift of the hands must be smooth (two soft joints), otherwise it sounds rough: the bass gained 18 dB between the overtones.
- Chords: a tone that both chords share is held, the players of a released tone walk to the nearest new one (`noteOff` lingers 60-130 ms).
- Soloists' wood: cello and viola from Sonatina Symphonic Orchestra (CC Sampling Plus 1.0, only curves, name it in readme and manual), bass from D. Smolken's Rubner bass (CC0). `trim.py fix` trims the curves after `wood.py`.

## Round 3: tuned to eight reference recordings (private, never in the repo: violin, two celli - the second, deep one counts -, viola, double bass, quartet, two orchestras)
- `refs.py [fit] [v2 va vn vc cb]` plays the same notes as the recording and compares colour (third octaves), movement of the level, order (overtones against what lies between). `fit` lays the difference onto the solo wood. `geige.py`: slides, vibrato. `bach.py` finds the notes of the bass recording from the score (BWV 1007). `round4.py` the examples. The recordings are expected in /home/claude/work (KONTRA, GEIGE, CELLO, CELLO2, BRATSCHE, QUARTETT, ORCH1, ORCH2 .wav): ask for them again in a new chat, only `refs.py` / `round4.py` comparisons need them.
- What was missing: four strings that ring on and shake each other over the bridge (passive junction in `Str::run(body)`), singing slides on one string (4-6 semitones 110-125 ms, an octave 300 ms), an arm that breathes (2-3 dB, faster on the violin), late vibrato at 5 Hz, none on an open string, much more hair noise (`AIR`, `CLEAN`), a tail of two seconds, a bow that is spared on long notes.
- Orchestra: never move all voices at once. Each voice is its own `line`.

## Round 4: note by note and by eye, not on average
- An average over a whole take hides everything. `see.py w from to out.png` draws real above ours: this showed thumps at every note change, a bass that spoke 100-200 ms late, slides that start too fast. LOOK AT IT before every round.
- `order.py` smooth or rough against the recording (now the same within .05 for deep cello, violin, bass), `hold.py` does the string keep its one corner per wave, `partials.py` fits wood and strength of the notes overtone by overtone, `refs.py fit top` the highs, `deep.py` body and trembling per note.
- `Str::grain`: rosin and uneven hair, passes as fast as the bow moves. `Str::seed`: the string starts with the corner already running, a tone stands after 10 ms (bass 50). Three bundles of hair side by side were tried and lose the wave.
- Crunch in V3 1 at 12 s: the arm pressed harder while it slowed down. Force now follows the speed.
- `Player::tap`, `skin`: fingers that land, touch and slide. Sections: more hiss, wider entries, tuning and strength per player.
- The viola recording has a plucked instrument under it (90-150 Hz), so its lowest third octaves cannot be reached and need not be; +6 dB at 130-165 Hz were given by hand.

## Open
- The first cello (`vc`) is still smoother than its recording. Spiccato, tremolo, pizzicato: only checked that they sound, not judged since round 1.
- Soloists all sit in the middle: seats for a quartet are panned in `round4.py` only, the engine needs them.
- No real phrase of cello and viola to compare with. Muted strings (`sord`) are built, not yet heard.
- CPU: the big orchestra is slower than real time on two slow cores (longer woods: do them by FFT, one core per section). Has to get lighter before the plugin.
- Plugin shell from PUSTEKUCHEN (`src/`), panel, manual, card.
