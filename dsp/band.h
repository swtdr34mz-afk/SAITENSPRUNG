/* SPDX-License-Identifier: MPL-2.0
 * SAITENSPRUNG - who plays what, where they sit, and the room.
 * One instrument and one player: a soloist. More players: friends of the same kind, from six on the real section with a few players one can make out.
 * All four together: a quartet, or with more players the orchestra (the approved mixture of tools/real/demo.py). */
#pragma once
#include "bow.h"
namespace ss
{
constexpr int LONG = 1024, NEAR = 32;      /* the room: the first 2048 samples in short pieces, the rest in long ones that are worked off in the meantime */
struct Rooms {      /* two rooms, four places in each, both ears */
    Spec head[2][4][2], tail[2][4][2]; int parts = 0;
    static std::vector<float> wall(float t60, float size, uint32_t seed) {
        Rng r; r.s = seed * 2654435761u | 1u; for (int i = 0; i < 9; ++i) r.bi(); const int n = (int)((t60 * 1.25f + .2f) * SR); std::vector<float> o((size_t)n, 0.f), e((size_t)n, 0.f); static const float F[5][3] = { { 0, 250, 1.12f }, { 250, 900, 1.f }, { 900, 2600, .80f }, { 2600, 6000, .52f }, { 6000, 16000, .28f } };
        for (auto &f : F) { Pass a, b; if (f[0] > 0) a.high(f[0]); b.low(f[1]); const float fall = std::exp(-6.9078f / (t60 * f[2] * SR)); float g = 1; for (int i = 0; i < n; ++i) { float x = r.bell() * 1.0f; if (f[0] > 0) x = a.run(x); o[(size_t)i] += b.run(x) * g; g *= fall; } }
        const float pre = .012f; double s = 0; for (int i = 0; i < n; ++i) { const float u = clampf(((float)i / SR - pre * size) / (.045f * size), 0, 1); o[(size_t)i] *= std::pow(u, 1.3f); s += o[(size_t)i] * o[(size_t)i]; } const float k = (float)(1 / std::sqrt(s)); for (auto &x : o) x *= k;
        for (int i = 0; i < 14; ++i) { const float q = pre * size * (.5f + .2f * r.one()) + .055f * size * std::pow(r.one(), 1.2f); e[(size_t)(q * SR)] += (r.bi() > 0 ? 1.f : -1.f) * .55f * std::pow(.012f / (q + .006f), .6f); }
        float z = 0; s = 0; const float kl = 1 - std::exp(-TAU * 5200 / SR); for (auto &x : e) { z += kl * (x - z); x = z; s += z * z; } const float m = (float)(.55 / std::sqrt(s)); for (int i = 0; i < n; ++i) o[(size_t)i] += m * e[(size_t)i]; return o; }
    void make() { for (int k = 0; k < 2; ++k) for (int g = 0; g < 4; ++g) for (int c = 0; c < 2; ++c) { const auto h = wall(k ? 2.6f : 2.05f, k ? 1.5f : 1.05f, (uint32_t)(11 + 7 * g + 97 * k + 31 * c)); head[k][g][c].make(h.data(), NEAR * Q, Q); tail[k][g][c].make(h.data() + NEAR * Q, (int)h.size() - NEAR * Q, LONG); parts = std::max(parts, tail[k][g][c].parts); } } };
struct Hall {
    const Rooms *w = nullptr; Fft fa { 2 * Q }, fb { 2 * LONG }; Past a[4], b[4]; std::vector<float> in[4], out[2], next[2], re[2], im[2]; int step = 0, kind = 0, idle = 1 << 20;
    void prepare(const Rooms *r) { w = r; for (int g = 0; g < 4; ++g) { a[g].prepare(Q, NEAR); b[g].prepare(LONG, std::max(1, r->parts)); in[g].assign(LONG, 0.f); } for (int c = 0; c < 2; ++c) { out[c].assign(LONG, 0.f); next[c].assign(2 * LONG, 0.f); re[c].assign(LONG + 1, 0.f); im[c] = re[c]; } step = 0; idle = 1 << 20; }
    void clear() { for (int g = 0; g < 4; ++g) { a[g].clear(); b[g].clear(); std::fill(in[g].begin(), in[g].end(), 0.f); } for (int c = 0; c < 2; ++c) { std::fill(out[c].begin(), out[c].end(), 0.f); std::fill(next[c].begin(), next[c].end(), 0.f); std::fill(re[c].begin(), re[c].end(), 0.f); std::fill(im[c].begin(), im[c].end(), 0.f); } }
    /* x[4]: what each place plays; adds what comes back from the walls */
    void run(const float x[4][Q], float *L, float *R) {
        float pk = 0; for (int g = 0; g < 4; ++g) for (int i = 0; i < Q; ++i) pk = std::max(pk, std::fabs(x[g][i])); if (pk > 1e-6f) idle = 0; else if (idle < 1 << 20) ++idle; if (idle > 750 * 5) { if (idle == 750 * 5 + 1) clear(); return; }
        float *o[2] = { L, R }; float r[2][Q + 1] {}, m[2][Q + 1] {}; for (int g = 0; g < 4; ++g) { a[g].push(fa, x[g]); std::memcpy(&in[g][(size_t)(step * Q)], x[g], sizeof(float) * Q); for (int c = 0; c < 2; ++c) a[g].fold(w->head[kind][g][c], 0, NEAR, r[c], m[c]); }
        float y[2 * Q]; for (int c = 0; c < 2; ++c) { fa.inv(r[c], m[c], y); for (int i = 0; i < Q; ++i) o[c][i] += y[Q + i] + out[c][(size_t)(step * Q + i)]; }
        const int P = b[0].parts, S = LONG / Q, f0 = P * step / S, f1 = P * (step + 1) / S; for (int g = 0; g < 4; ++g) for (int c = 0; c < 2; ++c) b[g].fold(w->tail[kind][g][c], f0, f1, re[c].data(), im[c].data());
        if (++step == S) { step = 0; for (int c = 0; c < 2; ++c) { fb.inv(re[c].data(), im[c].data(), next[c].data()); std::memcpy(out[c].data(), next[c].data() + LONG, sizeof(float) * LONG); std::fill(re[c].begin(), re[c].end(), 0.f); std::fill(im[c].begin(), im[c].end(), 0.f); } for (int g = 0; g < 4; ++g) b[g].push(fb, in[g].data()); } } };
/* a wooden instrument does not shine from one point */
struct Shine { std::vector<float> d; int at = 0, tap[2][9]; float g[2][9]; void prepare(uint32_t seed) { Rng r; r.s = seed * 2654435761u | 1u; for (int i = 0; i < 5; ++i) r.bi(); d.assign(2048, 0.f); at = 0; for (int c = 0; c < 2; ++c) for (int i = 0; i < 9; ++i) { tap[c][i] = (int)((.0007f + .020f * std::pow(r.one(), 1.6f)) * SR); g[c][i] = r.bell() * .45f; } }
    void run(const float *x, float *L, float *R, float width, float l, float r) { for (int i = 0; i < Q; ++i) { d[(size_t)at] = x[i]; float a = x[i], b = x[i]; for (int k = 0; k < 9; ++k) { a += width * g[0][k] * d[(size_t)((at - tap[0][k]) & 2047)]; b += width * g[1][k] * d[(size_t)((at - tap[1][k]) & 2047)]; } at = (at + 1) & 2047; L[i] += l * a; R[i] += r * b; } } };

enum { ALL = 4 };      /* the instrument: BASS, CELLO, VIOLA, VIOLIN or all four */
struct Band {
    enum { SOLOS = 12, CROWD = 44, NP = SOLOS + CROWD, MAXP = 7, ND = 24 };
    const Tank *tank = nullptr; Player p[NP]; float gain[NP] {}, gnow[NP] {}; Chain solo[SOLOS], bus[NI]; Hall hall; Shine shine[NI]; Wood four[2]; Fft f { 2 * Q }; Knobs s; Rng dice; int inst = CELLO, players = 1; bool legato = true, mpe = false, tuned = false;
    float expr = 1, push = 0, bendAll = 0, press[17] {}, bend[17] {}, room = .3f; const float *semis = nullptr; float show[4] {}, bow[4] {}; int lastRoom = 0; float fade = 1;
    struct Part { int in; float g; bool alone; float late, tune, life; };
    struct Desk { bool on = false, gate = false, kept = false; int key = 60, n = 0, ch = 1; int who[MAXP] {}; float age = 9, rel = 0; } desk[ND];
    struct Down { int key; float v; int ch; } down[32]; int nd = 0; bool pedal = false;
    void prepare(const Tank *t, const Rooms *r) { tank = t; for (int i = 0; i < NP; ++i) { p[i] = Player(); p[i].seed((uint32_t)(i * 53 + 7)); gain[i] = gnow[i] = 0; } for (auto &c : solo) c.prepare(90); for (auto &c : bus) c.prepare(90); hall.prepare(r); for (int i = 0; i < NI; ++i) shine[i].prepare((uint32_t)(5 + 3 * i)); for (auto &w : four) w.prepare(Q, 90); for (auto &d : desk) d = Desk(); nd = 0; pedal = false; dice.s = 0x51ed270bu; }
    void silence() { for (auto &q : p) q.silence(); for (auto &d : desk) d = Desk(); nd = 0; pedal = false; }
    int kind() const { return inst < ALL ? (players == 1 ? 0 : 1) : players == 1 ? 2 : 3; }      /* soloist, group, quartet, orchestra */
    int parts(int k, Part *o) {
        int n = 0; auto add = [&](int in, float g, bool alone, float late = 0, float tune = 0, float life = 1) { if (n < MAXP && g > .01f) o[n++] = { in, g, alone, late, tune, life }; }; const float sl = .3f + 1.4f * s.sloppy; auto one = [&](int in, float g) { add(in, g, false, .030f * dice.one() * sl, .05f * dice.bell() * std::min(1.f, sl), 1.5f); };
        const int K = kind(); static const int SEC[4] = { BASS, CELLI, VIOLAS, VIOLINS };
        if (K == 0) add(inst, 1, true);
        else if (K == 1) { if (players < 6) for (int i = 0; i < players; ++i) one(inst == VIOLIN && (i & 1) ? VIOLIN2 : inst, 1.15f / std::sqrt((float)players)); else { const float q = (float)(players - 6) / 10; if (inst == BASS) for (int i = 0; i < 3 + (int)(2.9f * q); ++i) one(BASS, 1.f / std::sqrt(3 + 2.9f * q)); else { add(SEC[inst], .8f + .3f * q, false, .008f * dice.one(), 0, .5f); one(inst, .55f - .20f * q); one(inst == VIOLIN ? VIOLIN2 : inst, .45f - .18f * q); } } }
        else if (K == 2) { const int in = k < 36 ? BASS : k < 52 ? CELLO : k < 60 ? VIOLA : k < 69 ? VIOLIN2 : VIOLIN; static const float G[5] = { 1.f, 1.05f, .85f, 1.f, .76f }; add(in, G[in], true, .010f * dice.one() * sl, .012f * dice.bell() * sl); }
        else { const float x = (float)k, w = (float)(players - 2) / 14; auto up = [](float a, float b, float q) { return clampf((q - a) / (b - a), 0, 1); }; const float b = 1.05f * (1 - .5f * up(33, 37, x)) * (1 - up(38, 47, x)), c = up(34, 36, x) * (1 - up(57, 63, x)), v = .74f * up(47, 54, x) * (1 - up(66, 71, x)), h = up(57, 61, x) * (.66f + .34f * up(62, 69, x)); const int main = c >= v && c >= h ? CELLO : v >= h ? VIOLA : VIOLIN;
            if (b > .02f) for (int i = 0; i < (b > .7f ? 3 : 2); ++i) one(BASS, b * (b > .7f ? 1.f : 1.2f)); auto sec = [&](int in, float g) { if (g > .03f) add(SEC[in], g * (.75f + .25f * w), false, .008f * dice.one(), 0, .5f); }; sec(CELLO, c); sec(VIOLA, v); sec(VIOLIN, h); if (x >= 36) { const float g = std::max({ c, v, h }) * (1.15f - .3f * w); one(main, .40f * g); one(main == VIOLIN && k < 80 ? VIOLIN2 : main, .30f * g); } }
        return n; }
    int find(bool alone) { const int a = alone ? 0 : SOLOS, b = alone ? SOLOS : NP; int f = -1; float w = -1; for (int i = a; i < b; ++i) { if (!p[i].on && !p[i].todo.on) return i; const float q = p[i].since + (p[i].gate ? 0.f : 1000.f); if (q > w) { w = q; f = i; } } for (auto &d : desk) for (int j = 0; j < d.n; ++j) if (d.on && d.who[j] == f) d.who[j] = -1; return f; }
    void order(int i, bool bound, int key, float v, float late) { Player &q = p[i]; q.todo = { true, bound, key, v, s.stroke }; q.waitN = (int)(late / DT); if (!q.on) { q.on = true; q.since = 9; } }
    bool same(const Desk &d, const Part *o, int n) const { if (d.n != n) return false; for (int i = 0; i < n; ++i) if (d.who[i] < 0 || p[d.who[i]].in != o[i].in) return false; return true; }
    float strength(float vel) const { return .36f + .60f * vel; }
    void press_(int key, float vel, int ch) {
        if (key < 24 || key > 100) return; const float v = strength(vel); Part o[MAXP]; const int n = parts(key, o), K = kind(); Desk *d = nullptr; float best = 99; bool bound = false;
        for (auto &q : desk) if (q.on && q.key == key) { d = &q; break; }      /* the same key again: the same players, a new stroke */
        if (d && !same(*d, o, n)) { letGo(*d); d = nullptr; }
        if (!d && s.stroke == ARCO) { const float reach = K == 0 ? 40.f : K == 1 ? 12.f : 5.f; for (auto &q : desk) if (q.on && same(q, o, n)) { const float iv = std::fabs((float)(q.key - key)); if (legato && q.gate && q.age > .040f && iv <= reach && iv < best) { best = iv; d = &q; } if (!q.gate && q.rel < .090f && iv <= std::min(reach, 12.f) && iv + 20 < best) { best = iv + 20; d = &q; } } bound = d != nullptr; }
        if (!d) { float old = -1; for (auto &q : desk) { if (!q.on) { d = &q; break; } const float w = q.age + (q.gate ? 0 : 1000.f); if (w > old) { old = w; d = &q; } } if (d->on) letGo(*d); *d = Desk(); d->n = n; for (int i = 0; i < n; ++i) { const int w = find(o[i].alone); d->who[i] = w; Player &q = p[w]; if (q.in != o[i].in || q.crowd == o[i].alone) { q.silence(); q.in = o[i].in; } q.crowd = !o[i].alone; q.st = style(q.in, q.crowd); q.gate = true; if (!q.on) { q.on = true; q.since = 9; } q.todo.on = true; q.waitN = 9999; } }
        d->on = d->gate = true; d->kept = false; d->key = key; d->ch = ch; d->age = 0; d->rel = 0;
        for (int i = 0; i < d->n; ++i) if (d->who[i] >= 0) { const int w = d->who[i]; p[w].tune = o[i].tune + (semis ? semis[key & 127] : 0.f); p[w].life = o[i].life; gain[w] = o[i].g; if (!bound) gnow[w] = o[i].g; order(w, bound, key, v, o[i].late); } }
    void letGo(Desk &d) { d.gate = false; d.rel = 0; for (int i = 0; i < d.n; ++i) if (d.who[i] >= 0) { Player &q = p[d.who[i]]; if (q.todo.on) { q.gate = false; } else q.release(); } }
    void on(int key, float vel, int ch = 1) { for (int i = 0; i < nd; ++i) if (down[i].key == key) { for (int j = i + 1; j < nd; ++j) down[j - 1] = down[j]; --nd; break; } if (nd == 32) { for (int j = 1; j < nd; ++j) down[j - 1] = down[j]; --nd; } down[nd++] = { key, vel, ch }; press_(key, vel, ch); }
    void off(int key) {
        int k = 0; for (int i = 0; i < nd; ++i) if (down[i].key != key) down[k++] = down[i]; nd = k;
        for (auto &d : desk) if (d.on && d.gate && d.key == key) { if (pedal) { d.kept = true; return; }
            if (legato && s.stroke == ARCO) for (int i = nd - 1; i >= 0; --i) { bool sounding = false; for (auto &q : desk) sounding |= q.on && q.gate && q.key == down[i].key; Part o[MAXP]; if (!sounding && std::abs(down[i].key - key) <= (kind() == 0 ? 40 : 12)) { const int n = parts(down[i].key, o); if (same(d, o, n)) { d.key = down[i].key; d.age = 0; for (int j = 0; j < d.n; ++j) { gain[d.who[j]] = o[j].g; order(d.who[j], true, d.key, strength(down[i].v), o[j].late); } return; } } }
            letGo(d); return; } }
    void foot(bool dn) { pedal = dn; if (!dn) for (auto &d : desk) if (d.on && d.gate && d.kept) { d.kept = false; letGo(d); } }
    void allOff() { nd = 0; pedal = false; for (auto &d : desk) if (d.on) letGo(d); }
    /* 64 samples at 48 kHz */
    void render(float *L, float *R) {
        std::fill(L, L + Q, 0.f); std::fill(R, R + Q, 0.f); const int K = kind(); float slot[NI][Q] {}, crowd[NI][Q] {}; bool any[NI] {}; for (auto &d : desk) if (d.on) { d.age += DT; if (!d.gate) d.rel += DT; bool a = false; for (int i = 0; i < d.n; ++i) a |= d.who[i] >= 0 && p[d.who[i]].on; if (!a) d.on = false; }
        for (int g = 0; g < 4; ++g) show[g] *= .90f; float chb[NP], chp[NP]; std::fill(chb, chb + NP, bendAll); std::fill(chp, chp + NP, push); if (mpe) for (auto &d : desk) if (d.on && d.ch > 1) for (int i = 0; i < d.n; ++i) if (d.who[i] >= 0) { chb[d.who[i]] += bend[d.ch & 15]; chp[d.who[i]] = std::max(push, press[d.ch & 15]); }
        static const int G[NI] = { 0, 1, 2, 3, 3, 1, 2, 3 };
        for (int i = 0; i < NP; ++i) { float y[Q] {}; const bool was = p[i].on; if (was) { p[i].render(*tank, y, s, expr, chp[i], chb[i]); const float g0 = gnow[i]; gnow[i] += (gain[i] - g0) * .02f; const float dg = (gnow[i] - g0) / Q; for (int k = 0; k < Q; ++k) y[k] *= g0 + dg * (float)k; const int g = G[p[i].in]; if (p[i].level * gnow[i] > show[g]) { show[g] = p[i].level * gnow[i]; bow[g] = p[i].bowAt; } }
            if (i < SOLOS) { Chain &c = solo[i]; if (was) c.set(p[i].in, p[i].st); if (c.in >= 0 && (was || c.quiet < 750 * 6)) { float z[Q]; const Style st = style(c.in, false); c.run(f, tank->solo[c.in], y, z, st.ring, st.level, true); for (int k = 0; k < Q; ++k) slot[c.in][k] += z[k]; any[c.in] = true; } }
            else if (was) { const float g = 1 / p[i].st.level; for (int k = 0; k < Q; ++k) crowd[p[i].in][k] += y[k] * g; } }
        for (int i = 0; i < NI; ++i) { bus[i].set(i, style(i, true)); if (bus[i].quiet < 750 * 6 || std::any_of(crowd[i], crowd[i] + Q, [](float v) { return std::fabs(v) > 1e-5f; })) { float z[Q]; bus[i].run(f, tank->crowd[i], crowd[i], z, style(i, true).ring, 1, false); const float g = K == 1 ? 1.f : 1.f; for (int k = 0; k < Q; ++k) slot[i][k] += g * z[k]; any[i] = true; } }
        static const float PQ[NI] = { .60f, .75f, .36f, -.75f, -.38f, 0, 0, 0 }, PO[NI] = { .62f, .72f, .20f, -.75f, -.10f, .52f, .24f, -.46f }; const float width = K == 0 ? .3f : K == 2 ? .5f : .6f; float in[4][Q] {};
        for (int i = 0; i < NI; ++i) if (any[i]) { const float pan = K < 2 ? (K == 1 ? .5f * PO[i] : 0.f) : K == 2 ? PQ[i] : PO[i], a = std::cos((pan + 1) * PI / 4) * 1.41421356f, b = std::sin((pan + 1) * PI / 4) * 1.41421356f; shine[i].run(slot[i], L, R, width, a, b); for (int k = 0; k < Q; ++k) in[G[i]][k] += slot[i][k] * room * (K == 3 ? .62f : .42f); }
        hall.kind = K == 0 || K == 2 ? 0 : 1; hall.run(in, L, R);
        if (K == 2) { four[0].run(f, tank->four, L, L); four[1].run(f, tank->four, R, R); } }
};
}
