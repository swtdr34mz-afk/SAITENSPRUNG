# HANDOFF - SAITENSPRUNG (strings)

## State (27.12.2026)
- **Rounds 1 to 4 (everything computed) were rejected outright.** Same as with the brass sister: computed soloists are always heard as artificial. Do not send them again.
- **Round 5: real, free recordings, moved by a player** (`tools/real/`): "already better". **The orchestra is approved ("very good"): never change it** (`demo.py orchestra`, its players use `ORCH`).
- Wanted then: more bow, fatter, and note changes that are BOWED, not a dull slide like a synth; the violin was the weakest. Round 6 (new stroke at every note): "changes better, but a touch too much attack: in legato the bow stays on the string, it is stroked over to the next one, the attack is a carpet, not a blow". Round 7 (`lay=1`) answers this, verdict open. No plugin shell, no PR yet. Panel design shown, verdict open.

## How it works (`tools/real`, offline Python; recordings expected in /home/claude/ref and /home/claude/work/vsco)
- `bank.py`: takes string and wood apart. Overtone levels of all recordings give the wood curve (plus small made-up resonances), every tone is stored without its wood. The player bends only the string; the wood follows behind and stands still. A held tone stays exactly the recording, vibrato glitters, slides keep their colour.
- `spieler.py`: chooses the string, the bow, the recording; slides, fingers, string crossings, bow turns; new recording enters in step with the sounding wave; recorded vibrato made deeper or shallower along its own curve; `haze` = the bow noise out of the same recording (comb between the overtones); open strings ring along; every note equally loud through wood and colour (`ear`); `quick` = how fast it speaks.
- `sieb.py` sorts out rough takes. `gegen.py fit v2 vn va cb` fits the colour (`farbe.pkl`, measured values) to the references. `demo.py` the example. Order: bank, sieb, biss, gegen fit, demo.
- Checks: `gegen.py w from to` picture real above ours (LOOK AT IT), `ordnung.py` tone against noise, `pruef.py` tuning, evenness, response, `klick.py`, `mess.py` what the reference players do.

- Note changes (`stroke=1`): no pitch slide at all. The bow almost stops, the old string rings, the hair scratches for 100 ms, the new note starts with its own real beginning plus the upper part of a real short stroke (`biss.py`). `wechsel.py` measures the moment of the change: in the references the hair rises by 5 (cello) to 11 dB (violin) from 50 ms before to 100 ms after, the tone dips 3 to 5 dB.
- Legato (`lay=1`): the bow lies on the string. No new beginning and no bite, the next tone comes out of the middle of a stroke, both tones pass into each other (45-70 ms on one string, 85-135 ms across), the new one grows for 130-220 ms, the hair runs through as a carpet. Bites only where a phrase begins, and softly. `weich.py` compares the hardness of the beginnings with the references (violin the same within .1 dB), `weich_demo.py` hammered against lying.
- Fat: `fett()` in `demo.py` (belly, density), takes of stronger strokes made darker (`push`), more hair between the overtones (`haze`).

## Sources (credits for readme, manual, card)
- Cello: karoryfer-bigcat.cello (CC0). Bass: dsmolken.double-bass (CC0). Violin and sections: VSCO 2 CE (CC0). Viola and second violin: Sonatina Symphonic Orchestra (CC Sampling Plus 1.0).
- Better still: TinySOL (zenodo 3685367, CC BY 4.0) has every half tone in three strengths for violin, viola, cello, bass; zenodo cannot be reached from here, the owner has to load it.
- The owner's eight reference recordings are for measuring only: never in the repo, the plugin or an example.

## Examples for the owner
One file at a time, say what is where, single and bound notes, never an original recording.

## Learned
- His "belly": 100 to 300 Hz 10 dB more than the dry recording, 1.5 to 2.5 kHz 10 dB less. His "hair": noise between the overtones (cello 29 / 14 / 8 dB below low, mid, high).
- Vibrato of the references: cello 4-14 cents at 5-6 Hz, viola 9-25 at 6.5-7, violin 11-17 at 5. Violin and viola do slide on one string over large leaps, but our slides were heard as a synth: leave them out, at most a knob later.
- Averages hide everything; pictures and note by note numbers do not.

## Panel (15 x 9.6 units, 1500 x 960; family of FLUEGELSCHLAG, NACHTEULE, HEILANDZACK)
- Window: bass, cello, viola, violin before a velvet curtain at night. What sounds glows out of the f-holes, its bow leaves the hook and moves as in the engine (direction, speed, turn), the strings blur.
- `tools/design/shape.py` outline, f-holes, arching, varnish as pictures; `scene.py OUT PERCENT SAMPLES night|glowN|bowN|restN|map` the layers (`map` writes scene.json: where bridge, strings and bow are); `front.py OUT 100 36 panel|key|knob [turns]`; `preview.py` puts them together (still, film), `film.py` its music. Finished layers: `res/design/`. All knob turns (0-95) still to render. About 50 minutes on two cores for everything.
- picture = film(bloom(night + glow * level)), linear light, `grade.py`; bows with alpha on top. Later one bow, one glow per instrument to repaint, never the whole window.
- Columns `PX(i) = 82 + 1336/13 * (i + .5)`, y 818. Four strokes (ARCO SPICCATO TREMOLO PIZZICATO), then BITE HAIR PLACE | VIBRATO SLIDE | PLAYERS SLOPPY | HALL VOLUME. PLAYERS 1 = a soloist. SLOPPY = `Hands::life`. Click on an instrument chooses it (to be built). MUTE (`sord`) has no place yet: idea, a click on the bridge puts a mute on it.

## Next
- Approved: port `spieler.py` to C++ (model: `dsp/flow.h` of HEILIGS BLECHLE), pack the tones, shell from there, Windows test version. Spiccato, tremolo, pizzicato from the same libraries.
- `dsp/` and the tools directly in `tools/` belong to the rejected computed engine; the room and the colours can still be used.
