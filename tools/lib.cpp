#include "../dsp/engine.h"
using namespace ss;
/* events: time, kind (0 off, 1 on, 2 set), a, b, c, d, e */
extern "C" void render(const float *ev, int ne, int n, float *l, float *r, float *worst) {
    static Orchestra o; o = Orchestra(); int k = 0; bool ready = false; float w = 1;
    for (int i = 0; i < n; i += 64) { const float t = i / 48000.f; for (; k < ne && ev[k * 7] <= t; ++k) { const float *e = ev + k * 7; const int kind = (int)e[1];
            if (kind == 2) { const float v = e[3]; switch ((int)e[2]) { case 0: o.s.volume = v; break; case 1: o.s.room = v; break; case 2: o.s.size = v; break; case 3: o.s.stage = v; break; case 4: o.s.sag = v; break; case 5: o.s.sord = v; break; case 6: o.s.h.vib = v; break; case 7: o.s.h.vibHz = v; break; case 8: o.s.h.life = v; break; case 9: o.s.h.attack = v; break; case 10: o.s.h.slide = v; break; case 11: o.s.h.grit = v; break; case 12: o.s.h.tone = v; break; case 13: o.s.h.place = v; break; case 14: o.s.h.art = (int)v; break; case 15: o.expr = v; break; case 16: o.bend = v; } continue; }
            if (!ready) { o.prepare(48000); ready = true; } if (kind == 1) o.noteOn((int)e[2], (int)e[3], e[4], (int)e[5], (int)e[6]); else o.noteOff((int)e[2], (int)e[3]); }
        if (!ready) { o.prepare(48000); ready = true; } o.render(l + i, r + i, std::min(64, n - i)); w = std::min(w, o.guard.g); } *worst = w; }
extern "C" void space(const float *a, const float *b, int n, float room, float size, float stage, float *l, float *r) { static Reverb v; static Stage g; static Guard d; v = Reverb(); g = Stage(); d = Guard(); v.init(48000); g.prepare(48000); d.prepare(48000, .98f); v.set(48000, size, .35f, .55f, .42f); for (int i = 0; i < n; ++i) { float x[2] = {a[i], b[i]}, y[2]; g.run(x, y); const float p = x[0] + y[0] * stage, q = x[1] + y[1] * stage; float s, t; v.run(p, q, s, t, 1); l[i] = p + s * room; r[i] = q + t * room; } }
