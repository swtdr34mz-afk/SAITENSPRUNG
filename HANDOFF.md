# HANDOFF - SAITENSPRUNG (strings)

## State (27.12.2026)
- **Rounds 1 to 4 (everything computed) were rejected outright.** Same as with the brass sister: computed soloists are always heard as artificial. Do not send them again.
- **Round 5: real, free recordings, moved by a player** (`tools/real/`). One example is out (single notes, bound notes, a melody for cello, violin, viola, bass; quartet; orchestra), verdict open. No plugin shell, no PR yet. Panel design shown, verdict open.

## How it works (`tools/real`, offline Python; recordings expected in /home/claude/ref and /home/claude/work/vsco)
- `bank.py`: takes string and wood apart. Overtone levels of all recordings give the wood curve (plus small made-up resonances), every tone is stored without its wood. The player bends only the string; the wood follows behind and stands still. A held tone stays exactly the recording, vibrato glitters, slides keep their colour.
- `spieler.py`: chooses the string, the bow, the recording; slides, fingers, string crossings, bow turns; new recording enters in step with the sounding wave; recorded vibrato made deeper or shallower along its own curve; `haze` = the bow noise out of the same recording (comb between the overtones); open strings ring along; every note equally loud through wood and colour (`ear`); `quick` = how fast it speaks.
- `sieb.py` sorts out rough takes. `gegen.py fit v2 vn va cb` fits the colour (`farbe.pkl`, measured values) to the references. `demo.py` the example. Order: bank, sieb, gegen fit, demo.
- Checks: `gegen.py w from to` picture real above ours (LOOK AT IT), `ordnung.py` tone against noise, `pruef.py` tuning, evenness, response, `klick.py`, `mess.py` what the reference players do.

## Sources (credits for readme, manual, card)
- Cello: karoryfer-bigcat.cello (CC0). Bass: dsmolken.double-bass (CC0). Violin and sections: VSCO 2 CE (CC0). Viola and second violin: Sonatina Symphonic Orchestra (CC Sampling Plus 1.0).
- Better still: TinySOL (zenodo 3685367, CC BY 4.0) has every half tone in three strengths for violin, viola, cello, bass; zenodo cannot be reached from here, the owner has to load it.
- The owner's eight reference recordings are for measuring only: never in the repo, the plugin or an example.

## Examples for the owner
One file at a time, say what is where, single and bound notes, never an original recording.

## Learned
- His "belly": 100 to 300 Hz 10 dB more than the dry recording, 1.5 to 2.5 kHz 10 dB less. His "hair": noise between the overtones (cello 29 / 14 / 8 dB below low, mid, high).
- Vibrato of the references: cello 4-14 cents at 5-6 Hz, viola 9-25 at 6.5-7, violin 11-17 at 5. Violin and viola slide on ONE string over large leaps, a fast bass crosses strings and never slides.
- Averages hide everything; pictures and note by note numbers do not.

## Panel (15 x 9.6 units, 1500 x 960; family of FLUEGELSCHLAG, NACHTEULE, HEILANDZACK)
- Window: bass, cello, viola, violin before a velvet curtain at night. What sounds glows out of the f-holes, its bow leaves the hook and moves as in the engine (direction, speed, turn), the strings blur.
- `tools/design/shape.py` outline, f-holes, arching, varnish as pictures; `scene.py OUT PERCENT SAMPLES night|glowN|bowN|restN|map` the layers (`map` writes scene.json: where bridge, strings and bow are); `front.py OUT 100 36 panel|key|knob [turns]`; `preview.py` puts them together (still, film), `film.py` its music. Finished layers: `res/design/`. All knob turns (0-95) still to render. About 50 minutes on two cores for everything.
- picture = film(bloom(night + glow * level)), linear light, `grade.py`; bows with alpha on top. Later one bow, one glow per instrument to repaint, never the whole window.
- Columns `PX(i) = 82 + 1336/13 * (i + .5)`, y 818. Four strokes (ARCO SPICCATO TREMOLO PIZZICATO), then BITE HAIR PLACE | VIBRATO SLIDE | PLAYERS SLOPPY | HALL VOLUME. PLAYERS 1 = a soloist. SLOPPY = `Hands::life`. Click on an instrument chooses it (to be built). MUTE (`sord`) has no place yet: idea, a click on the bridge puts a mute on it.

## Next
- Approved: port `spieler.py` to C++ (model: `dsp/flow.h` of HEILIGS BLECHLE), pack the tones, shell from there, Windows test version. Spiccato, tremolo, pizzicato from the same libraries.
- `dsp/` and the tools directly in `tools/` belong to the rejected computed engine; the room and the colours can still be used.
