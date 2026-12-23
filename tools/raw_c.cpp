#include "../dsp/player.h"
using namespace ss;
/* one player, one phrase, only the force on the bridge (no wood) */
extern "C" void phrase(int in, int nn, const float *notes, const float *hp, int art, int n, float *o) {
    static Player p; p = Player(); p.prepare(96000, 3); Hands h; h.vib = hp[0]; h.attack = hp[1]; h.grit = hp[2]; h.life = hp[3]; h.tone = hp[4]; h.slide = hp[5]; h.art = art; std::fill(o, o + n, 0.f); int k = 0;
    for (int i = 0; i + 64 <= n; i += 64) { const float t = i / 96000.f; for (int j = 0; j < nn; ++j) if (t >= notes[j * 4 + 1] && t - 64 / 96000.f < notes[j * 4 + 1] && !(j + 1 < nn && notes[j * 4 + 4] <= notes[j * 4 + 1] + 1e-4f)) p.stop(); while (k < nn && t >= notes[k * 4]) { const bool b = p.on && p.gate; p.start(in, (int)notes[k * 4 + 2], notes[k * 4 + 3], h, b, 0); ++k; } if (p.on) { p.hands(h, p.vel, 0); p.run(o + i, 64, h); } } }
