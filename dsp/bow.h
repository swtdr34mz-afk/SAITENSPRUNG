/* SPDX-License-Identifier: MPL-2.0
 * SAITENSPRUNG - the players. Real recorded tones, taken apart once (tools/real): what the string does, and the wood in front of it.
 * A player moves the string part only: pitch, vibrato, hair, strength, the way from one note to the next. The wood stands still behind it.
 * tools/real/spieler.py is the approved model; this is the same player without knowing what comes next.
 * Bound notes: the bow stays on the strings and is drawn over to the next one, the new note begins like a carpet and not like a blow. */
#pragma once
#include <algorithm>
#include <atomic>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <memory>
#include <vector>
#include "fold.h"
namespace ss
{
constexpr int Q = 64; constexpr float SR = 48000.f, DT = Q / SR, PI = 3.14159265f, TAU = 6.2831853f;
enum { BASS, CELLO, VIOLA, VIOLIN, VIOLIN2, CELLI, VIOLAS, VIOLINS, NI };
enum { SUS, STAC, PIZZ, TREM };      /* what was recorded */
enum { ARCO, SPICCATO, TREMOLO, PIZZICATO };      /* what is played */
static const char *const FILE_[NI] = { "bass", "cello", "viola", "violin", "violin2", "celli", "violas", "violins" };
inline float clampf(float x, float a, float b) { return x < a ? a : x > b ? b : x; }
inline float smo(float x) { x = clampf(x, 0, 1); return x * x * (3 - 2 * x); }
inline float dB(float x) { return std::exp(x * .11512925f); }
inline float mtof(float m) { return 440.f * std::exp2((m - 69.f) / 12.f); }
struct Rng { uint32_t s = 0x9e3779b9u; float bi() { s ^= s << 13; s ^= s >> 17; s ^= s << 5; return (float)(int32_t)s * (1.f / 2147483648.f); } float one() { return .5f + .5f * bi(); } float bell() { return (bi() + bi() + bi() + bi()) * .87f; } };

/* one recorded tone: its pitch and strength, where its bow bites, how much of it is hair */
struct Take { float k, v, up; int art; int at, len, on, body; float half, gain, m0, mr, hh, rise, fault, rough; int tab, ntab; float mark[6], part[24]; };
struct Tones { std::vector<Take> t; std::vector<int8_t> tab; float c[5][8], ear[432]; int rate = 48000; float low = 0; std::vector<int16_t> pcm; std::atomic<const int16_t *> ready { nullptr };
    /* the colour this instrument has at this key and strength, above against below */
    float colour(float k, float v) const { const float u = (k - 60) / 12, x[5] = { 1, u, u * u, v, v * u }; float o[8]; for (int b = 0; b < 8; ++b) { o[b] = 0; for (int i = 0; i < 5; ++i) o[b] += x[i] * c[i][b]; } return .5f * (o[5] + o[6]) - o[2]; }
    /* how loud the wood makes this recording at this pitch */
    float heard(const Take &q, float k) const { const float f = mtof(k); float a = 1e-9f, b = 1e-9f; for (int h = 0; h < 24; ++h) { const float e = q.part[h] * q.part[h], x = clampf(48 * std::log2(f * (float)(h + 1) / 24), 0, 430.9f); const int i = (int)x; a += e * (ear[i] + (x - (float)i) * (ear[i + 1] - ear[i])); b += e; } return std::pow(a, .4f) * std::pow(b, .1f); } };
constexpr int HOP = 480, GUARD = 1024;
struct Tank {      /* everything recorded, once for all windows of the plugin */
    Tones in[NI]; Spec solo[NI], crowd[NI], four; int woods = 0;
    bool parse(const void *data, size_t size) {
        const char *p = (const char *)data, *e = p + size; int32_t h[3]; if (size < 16 || std::memcmp(p, "STS1", 4) != 0) return false; std::memcpy(h, p + 4, 12); p += 16; if (h[0] != NI) return false;
        for (auto &q : in) { int32_t n[3]; std::memcpy(n, p, 12); p += 12; q.rate = n[2]; q.t.resize((size_t)n[0]);
            for (auto &t : q.t) { float f[48]; std::memcpy(f, p, sizeof f); p += sizeof f; t.k = f[0]; t.v = f[1]; t.up = f[2]; t.art = (int)f[3]; t.at = (int)f[4]; t.len = (int)f[5]; t.on = (int)f[6]; t.body = (int)f[7]; t.half = f[8]; t.gain = f[9]; t.m0 = f[10]; t.mr = f[11]; t.hh = f[12]; t.rise = f[13]; t.fault = f[14]; t.rough = f[15]; t.tab = (int)f[16]; t.ntab = (int)f[17]; std::memcpy(t.mark, f + 18, 24); std::memcpy(t.part, f + 24, 96); }
            q.tab.resize((size_t)n[1] * 4); std::memcpy(q.tab.data(), p, q.tab.size()); p += q.tab.size(); std::memcpy(q.c, p, sizeof q.c); p += sizeof q.c; std::memcpy(q.ear, p, sizeof q.ear); p += sizeof q.ear; }
        std::vector<float> f((size_t)h[2]); auto next = [&](Spec &s) { std::memcpy(f.data(), p, f.size() * 4); p += f.size() * 4; s.make(f.data(), h[2], Q); };
        if (p + (size_t)h[1] * (size_t)h[2] * 4 > e) return false; for (int i = 0; i < NI; ++i) { next(solo[i]); next(crowd[i]); } next(four); woods = solo[0].parts; return true; } };

/* reading between the samples: 16 points */
struct Sinc { float t[1026][16]; Sinc() { auto i0 = [](double x) { double s = 1, q = 1; for (int k = 1; k < 30; ++k) { q *= (x / (2 * k)) * (x / (2 * k)); s += q; } return s; };
        for (int p = 0; p <= 1025; ++p) { double sum = 0; for (int i = 0; i < 16; ++i) { const double x = i - 7 - p / 1024., y = x * .94, z = (i + 1) / 8.5 - 1; t[p][i] = (float)((std::fabs(y) < 1e-9 ? 1 : std::sin(3.14159265358979 * y) / (3.14159265358979 * y)) * i0(7 * std::sqrt(std::max(0., 1 - z * z)))); sum += t[p][i]; } for (auto &q : t[p]) q /= (float)sum; } }
    float at(const int16_t *x, double p) const { const int k = (int)(p + 4096) - 4096; const float f = (float)(p - k) * 1024; const int j = (int)f; const float w = f - (float)j; const float *a = t[j], *b = t[j + 1]; const int16_t *y = x + k - 7; float s = 0; for (int i = 0; i < 16; ++i) s += (float)y[i] * (a[i] + w * (b[i] - a[i])); return s * (1.f / 32768); } };
inline const Sinc &sinc() { static const Sinc s; return s; }
struct Pass { float b0 = 1, b1 = 0, b2 = 0, a1 = 0, a2 = 0, z1 = 0, z2 = 0;      /* second order */
    void high(float hz, float q = .70710678f) { const float w = TAU * std::min(hz, 20000.f) / SR, c = std::cos(w), a = std::sin(w) / (2 * q), n = 1 / (1 + a); b0 = b2 = .5f * (1 + c) * n; b1 = -(1 + c) * n; a1 = -2 * c * n; a2 = (1 - a) * n; }
    void low(float hz, float q = .70710678f) { const float w = TAU * std::min(hz, 20000.f) / SR, c = std::cos(w), a = std::sin(w) / (2 * q), n = 1 / (1 + a); b0 = b2 = .5f * (1 - c) * n; b1 = (1 - c) * n; a1 = -2 * c * n; a2 = (1 - a) * n; }
    float run(float x) { const float y = b0 * x + z1; z1 = b1 * x - a1 * y + z2; z2 = b2 * x - a2 * y; return y; } void clear() { z1 = z2 = 0; } };
/* a wandering hand: smooth noise */
struct Wander { float p[4] {}, u = 0; void seed(Rng &r) { for (auto &q : p) q = r.bell(); u = r.one(); } float next(Rng &r, float every) { u += DT / every; while (u >= 1) { u -= 1; p[0] = p[1]; p[1] = p[2]; p[2] = p[3]; p[3] = r.bell(); } return p[1] + .5f * u * (p[2] - p[0] + u * (2 * p[0] - 5 * p[1] + 4 * p[2] - p[3] + u * (3 * (p[1] - p[2]) + p[3] - p[0]))); } };

/* how an instrument is played: the approved settings (tools/real/gegen.py STYLE, demo.py ORCH) */
struct Style { float haze, hair, bite, push, vib, vibHz; bool own;  /* own: the recording's own vibrato is followed */ float turn, quick, soft, t1, dip, ring, ringT, level; float glide; bool lay; };
inline Style style(int in, bool crowd) {
    static const Style S[NI] = {
        { 2.2f, .60f, .40f, .12f, 7, 5.0f, false, 1.3f, .100f, .050f, 1.7f, .26f, 1.f, 1.3f, 5.25f, 0, true },
        { 1.9f, .75f, .34f, .20f, 10, 5.4f, false, 1.15f, .060f, .034f, 1.4f, .34f, 2.2f, 3.2f, 5.84f, 0, true },
        { 1.6f, 1.5f, .26f, .06f, 19, 6.6f, false, 1, .075f, .024f, 1.1f, .27f, 1.6f, 1.8f, 2.11f, 0, true },
        { .6f, 1.55f, .36f, .20f, 14, 5.0f, true, 1, .055f, .016f, .8f, .46f, 1.f, 1.1f, 2.28f, 0, true },
        { .6f, 1.55f, .36f, .06f, 14, 5.3f, true, 1, .055f, .016f, .8f, .46f, 1.f, 1.1f, 1.04f, 0, true },
        { 0, 0, 0, .06f, 0, 5, false, 1, .150f, .10f, .8f, .3f, .4f, 1.1f, 1.30f, 0, false }, { 0, 0, 0, .06f, 0, 5, false, 1, .150f, .10f, .8f, .3f, .4f, 1.8f, .84f, 0, false }, { 0, 0, 0, .06f, 0, 5, false, 1, .150f, .10f, .8f, .3f, .4f, 1.1f, 1.16f, 0, false } };
    Style s = S[in]; if (crowd && in < CELLI) { static const float H[5] = { 1.8f, .95f, .85f, .2f, .2f }, G[5] = { 0, .35f, .7f, .6f, .5f }, L[5] = { 6.03f, 5.55f, 1.49f, 1.42f, .66f }; s.haze = H[in]; s.glide = G[in]; s.level = L[in]; s.hair = s.bite = 0; s.push = .06f; s.lay = false; } return s; }
static const float OPEN[NI][5] = { { 28, 33, 38, 43, 48 }, { 36, 43, 50, 57, 0 }, { 48, 55, 62, 69, 0 }, { 55, 62, 69, 76, 0 }, { 55, 62, 69, 76, 0 }, { 36, 43, 50, 57, 0 }, { 48, 55, 62, 69, 0 }, { 55, 62, 69, 76, 0 } };
inline int nstr(int in) { return in == BASS ? 5 : 4; }
/* every stroke as loud as a bowed note */
inline float even(int in, int stroke) { static const float S[NI] = { .95f, 1, 1, .66f, .74f, 1, .92f, 1 }, T[NI] = { 1.02f, 1.07f, 1.07f, 1.07f, 1.10f, 1.07f, 1.03f, 1.13f }, P[NI] = { .80f, .72f, .64f, .50f, .62f, .70f, .66f, .80f }; return stroke == SPICCATO ? S[in] : stroke == TREMOLO ? T[in] : stroke == PIZZICATO ? P[in] : 1.f; }
struct Knobs { float bite = .5f, hair = .5f, place = .5f, vib = .5f, slide = 0, sloppy = .5f; int stroke = ARCO; float wheel = 0; };

/* one recording under the bow */
struct Head {
    enum { NEW, LAID, CROSS, TURN }; enum { STAYS, ROLLED, LET, TURNED };
    bool on = false; const Take *k = nullptr; const int16_t *x = nullptr; const Tones *tn = nullptr; double pos = 0; float rate = 1, div = 1; int how = NEW, leave = STAYS;
    float key = 60, v = .7f, t = 0, tA = 0, tl = 0, roll = .1f, grow = .15f, back = 3, hq = 1, hw = 1, off = 0, vd = 0, vw = .3f, vamp = 1, attack = .02f, fit = 0, xf = .07f, norm = 1, bal = 1, sg = 1, tilt = 0, dp = 0, dw = .02f, t1 = .1f, t2 = .04f, rg = .1f, rt = .1f, lroll = .1f, lhq = 0, lA = 0, gfrom = 0, gto = 0, gw = 0, gt = 0, gl = 0, trp = 0, trs = 1; bool open = false, other = false;
    float g = 0, ga = 0, gb = 0, gh = 0, gu = 1, gr = 0, lp = 0, sh = 0; Pass hp; bool first = true;
    float table(int c, float at) const { const float p = clampf(at / HOP, 0, (float)k->ntab - 1.01f); const int i = (int)p; const int8_t *q = &tn->tab[(size_t)(k->tab + i) * 4]; const float f = p - (float)i; return (float)q[c] * (1 - f) + (float)q[c + 4] * f; }
    float level0(float at) const { return (table(2, at - 9600) + table(2, at) + table(2, at + 9600)) * (.5f / 3); }
    float place() const { return (float)pos * div; }      /* in samples at 48 kHz from the start of the take */
    float left() const { return ((float)(k->body) - place()) / (rate * div * SR); }      /* seconds until the recording ends */
};
/* how hair and strings sound through one instrument: the strings that ring along, the wood, then full and dense */
struct Chain {
    std::vector<float> b[5]; int w[5] {}, len[5] {}; float fr[5] {}, l[5] {}, gn[5] {}; int n = 0; Wood wood; Pass a1, a2; float e1 = 0, e2 = 0, kb = 0, ka = 0; int quiet = 1 << 20; int in = -1; float edge[Q] {};
    void prepare(int parts) { wood.prepare(Q, parts); in = -1; quiet = 1 << 20; }
    void set(int i, const Style &s) { if (i == in) return; in = i; n = nstr(i); for (int j = 0; j < n; ++j) { const float P = SR / mtof(OPEN[i][j]), p = P - .5f; len[j] = (int)p; fr[j] = p - (float)len[j]; b[j].assign((size_t)len[j] + 2, 0.f); w[j] = 0; l[j] = 0; gn[j] = std::pow(10.f, -3 * P / SR / s.ringT); } static const float H[5] = { 33, 50, 105, 165, 165 }; const float hz = i < 5 ? H[i] : 30; a1.high(hz, .54119610f); a2.high(hz, 1.3065630f); clear(); const float c = std::tan(PI * 9 / SR); kb = c / (1 + c); ka = (c - 1) / (c + 1); }
    void clear() { for (auto &q : b) std::fill(q.begin(), q.end(), 0.f); for (auto &q : l) q = 0; a1.clear(); a2.clear(); e1 = e2 = 0; if (wood.past.B) wood.past.clear(); }
    void run(const Fft &f, const Spec &h, const float *x, float *out, float ring, float level, bool dense) {
        float y[Q], pk = 0; for (int i = 0; i < Q; ++i) pk = std::max(pk, std::fabs(x[i])); if (pk > 1e-5f) { if (quiet > 750 * 6) clear(); quiet = 0; } else if (quiet < 1 << 20) ++quiet; if (quiet > 750 * 6) { std::fill(out, out + Q, 0.f); return; }
        std::copy(x, x + Q, y); for (int j = 0; j < n; ++j) { float *m = b[j].data(); const int N = len[j] + 2, L = len[j]; int p = w[j]; float s = l[j]; const float in_ = .19f * (1 - gn[j]), fb = gn[j], q = fr[j]; for (int i = 0; i < Q; ++i) { int r = p - L; if (r < 0) r += N; int r1 = r - 1; if (r1 < 0) r1 += N; const float v = (1 - q) * m[r] + q * m[r1]; s = .5f * v + .5f * s; m[p] = in_ * x[i] + fb * s + 1e-18f; y[i] += ring * s; if (++p == N) p = 0; } w[j] = p; l[j] = s; }
        wood.run(f, h, y, out); const float g = 1 / level; if (!dense) { for (int i = 0; i < Q; ++i) out[i] *= g; return; }
        for (int i = 0; i < Q; ++i) { const float z = out[i] * g, u = z * z; e2 = kb * (u + e1) - ka * e2; e1 = u; const float e = std::sqrt(std::max(e2, 1e-6f)); float d = .75f * z / std::max(e, .16f); d = std::tanh(d) * 1.3333f; out[i] = a2.run(a1.run(z * .72f + d * .40f * std::min(1.f, e * 20))); } } };

struct Player {
    static constexpr int H = 5;
    bool on = false, gate = false, crowd = false; int in = CELLO, key = 60; const float *semis = nullptr; /* the scale of the session */ float own = 0, tune = 0, life = 1, late = 0, vel = .7f; Style st; Head h[H]; int cur = 0, str = 0; float since = 9, lastDur = 9; Rng r; Wander w1, w2, w3, w4, w5, w6; const Take *used[4] {}; bool bowUp = false; float E = .7f, Eto = .7f, swell = .1f, peak = .5f, tn = 0, vph = 0, level = 0; Head bt; Pass bh, bl; float bg = 0;
    int waitN = 0; struct Next { bool on = false, bind = false; int key = 60; float v = .7f; int art = ARCO; } todo; float bowAt = 0, bowDir = 1; int artNow = ARCO;
    void seed(uint32_t s) { r.s = s * 2654435761u | 1u; for (int i = 0; i < 7; ++i) r.bi(); w1.seed(r); w2.seed(r); w3.seed(r); w4.seed(r); w5.seed(r); w6.seed(r); vph = r.one(); }
    void silence() { on = gate = false; todo.on = false; for (auto &q : h) q = Head(); bt = Head(); level = 0; }
    /* which string takes the note: near the last place of the hand, not too high up, seldom an empty string */
    int string(int k, bool fresh) { int b = -1; float best = 1e9f; for (int j = 0; j < nstr(in); ++j) { const float p = (float)k - OPEN[in][j]; if (p < 0 && !(j == 0)) continue; float c = .12f * std::max(0.f, p - 7) + (p == 0 && j > 0 ? .8f : 0) + (p > 22 ? 9 : 0); if (!fresh) { const float pp = (float)key - OPEN[in][str], sp = clampf(.42f / std::max(.05f, since), .35f, 6); c += j != str ? .55f * (float)std::abs(j - str) + .10f * sp * std::max(0.f, std::fabs(p - pp) - 4) : .09f * sp * std::max(0.f, std::fabs(p - pp) - 3); } if (c < best) { best = c; b = j; } } return std::max(0, b); }
    const Take *pick(const Tones &tn_, float k, float v, int art) {
        const Take *b = nullptr; float best = 1e9f; for (auto &q : tn_.t) if (q.art == art) { float c = std::fabs(q.k - k) * 1.5f + std::fabs(q.v - std::min(v + (art == SUS ? st.push : .05f), .97f)) * (art == SUS ? 7.f : 4.f) + (q.v < v - .1f ? 1.f : 0) + r.one() * .5f; for (auto *u : used) if (u == &q) c += 3; if (art == SUS) { c += ((q.up > .5f) != bowUp ? .4f : 0) + q.fault * .8f + .16f * q.rough + std::max(0.f, 2.2f - (float)(q.body - q.on) / SR) * 2.2f; for (float m : q.mark) if (m < 1.6f) c += 1.2f; } if (c < best) { best = c; b = &q; } }
        for (int i = 3; i > 0; --i) used[i] = used[i - 1]; used[0] = b; return b; }
    Head &fresh(const Tones &t, const int16_t *x, const Take *k) { int f = -1; for (int i = 0; i < H; ++i) if (!h[i].on) f = i; if (f < 0) { f = 0; float w = 1e9f; for (int i = 0; i < H; ++i) if (i != cur && std::fabs(h[i].g) < w) { w = std::fabs(h[i].g); f = i; } } h[f] = Head(); Head &q = h[f]; cur = f; q.on = true; q.k = k; q.tn = &t; q.x = x + GUARD + k->at; q.div = SR / (float)t.rate; return q; }
    void colour(Head &q, float v) { q.bal = clampf(q.tn->heard(*q.k, q.k->k) / q.tn->heard(*q.k, q.key + tune), .25f, 4.f); q.tilt = .75f * (q.tn->colour(q.key, std::min(v, 1.f)) - q.tn->colour(q.k->k, q.k->v)); }
    void note(Head &q, const Knobs &s, float v) { q.key = (float)key; q.v = v; q.open = (float)key == OPEN[in][str]; q.off = q.open ? 0 : r.bell() * .055f * life; q.vd = .10f + .10f * r.one(); q.vw = .22f + .2f * r.one(); q.vamp = .75f + .5f * r.one(); q.hw = .75f + .5f * r.one(); q.hq = (.65f + .7f * r.one()) * (r.one() < .22f ? .45f : 1); q.t1 = .11f * (q.open ? 1.6f : 1) * st.t1; q.t2 = q.t1 * .38f; colour(q, v); q.hp.high(std::max(450.f, 3.2f * mtof((float)key))); (void)s; }
    void arch(float v, bool bound) { vel = v; swell = 2.2f / 17 * (.6f + .8f * r.one()) * (crowd ? 1.18f : 1); peak = .35f + .40f * r.one(); tn = 0; if (!bound) { E = Eto = v - .02f - .55f * swell; } }
    int recorded(const Tones &t, int art) const { const int want = art == SPICCATO ? STAC : art == PIZZICATO ? PIZZ : art == TREMOLO ? TREM : SUS; for (auto &q : t.t) if (q.art == want) return want; return SUS; }
    void strike(const Tank &tk, int k, float v, const Knobs &s) {
        const Tones &t = tk.in[in]; const int16_t *x = t.ready.load(std::memory_order_acquire); if (!x) return; const bool cold = !on || since > 2; for (auto &q : h) if (q.on && q.leave == Head::STAYS) let(q); str = string(k, cold); key = k; tune = own + (semis ? semis[k & 127] : 0.f); on = gate = true; bowUp = !bowUp; bowDir = -bowDir; artNow = s.stroke; const int rec = recorded(t, s.stroke);
        arch(v, false); const Take *b = pick(t, (float)k + tune, v, rec); if (!b) return; Head &q = fresh(t, x, b); note(q, s, v); q.how = Head::NEW; q.sg = ss::even(in, s.stroke); lastDur = since; since = 0;
        const float quick = st.quick * (1.5f - .7f * v) * (.8f + .5f * r.one()); double at = b->on - .004 * SR + std::max(0.f, (b->half - quick) * SR); if (rec != SUS) at = b->on - .004 * SR; q.pos = at / q.div; q.attack = rec == SUS ? (st.soft + .06f * (1 - v) * (.5f + .6f * r.one())) / (st.lay ? 1.9f : 1.f) * (1.6f - 1.2f * s.bite) : rec == TREM ? .03f : .003f;
        if (rec == SUS && st.bite > 0 && s.stroke == ARCO) bite(t, x, q, v, s); }
    /* how the hair takes the string, from a real short stroke; only its upper part, the tone itself is already there */
    void bite(const Tones &t, const int16_t *x, const Head &m, float v, const Knobs &s) {
        const Take *b = nullptr; float best = 1e9f; for (auto &q : t.t) if (q.art == STAC) { const float c = std::fabs(q.k - (float)key) * 1.4f + std::fabs(q.v - std::min(.95f, v + .1f)) * 3 + (&q == bt.k ? 4.f : 0) + r.one() * .8f; if (c < best) { best = c; b = &q; } } if (!b) return;
        bt = Head(); bt.on = true; bt.k = b; bt.tn = &t; bt.x = x + GUARD + b->at; bt.div = SR / (float)t.rate; bt.pos = ((float)b->on + std::max(-.005f, b->rise - .028f) * SR) / bt.div; const float f = mtof((float)key); bh.high(std::max(500.f, 2.2f * f)); bh.clear(); bl.low(in == BASS ? 2600.f : in <= VIOLA ? 4200.f : 6500.f); bl.clear(); bg = m.k->hh / std::max(1e-4f, b->hh) * m.bal * st.bite * (.6f + .8f * r.one()) * .32f * 4 * s.bite * s.bite; }
    static void let(Head &q) { if (q.leave == Head::STAYS) { q.leave = Head::LET; q.tl = 0; } }
    /* the next note of a bound phrase */
    void bind(const Tank &tk, int k, float v, const Knobs &s) {
        const Tones &t = tk.in[in]; const int16_t *x = t.ready.load(std::memory_order_acquire); if (!x) return; Head &o = h[cur]; if (!on || !o.on || o.k->art != SUS || s.stroke != ARCO) { strike(tk, k, v, s); return; }
        const int os = str, ok = key; str = string(k, false); const bool other = str != os; const float dur = since, iv = std::fabs((float)(k - ok)); key = k; tune = own + (semis ? semis[k & 127] : 0.f); gate = true; arch(v, true); lastDur = since; since = 0; bowUp = !bowUp; if (r.one() < .4f) bowDir = -bowDir;
        const Take *b = pick(t, (float)k + tune, v, SUS); if (!b) return; const float len = (float)(b->body - b->on) / SR; Head &q = fresh(t, x, b); Head &p = o; note(q, s, v); q.other = other;
        const float at = len > 1.2f ? (float)b->on + (std::max(.20f, b->half) + .22f * r.one()) * SR : (float)b->on + .12f * SR; q.pos = at / q.div;
        float slide = 0; if (s.slide > .02f) slide = (.035f + .012f * iv) * (.7f + .7f * r.one()) * (.5f + 2.2f * s.slide); else if (!st.lay && r.one() < st.glide && iv >= 2 && !other) slide = (.035f + .012f * iv) * (.7f + .7f * r.one()); slide *= clampf(dur / .38f, .3f, 1);
        if (st.lay) { const float fast = clampf(dur / .42f, .55f, 1.2f) * (1.18f - .3f * v); q.how = Head::LAID; q.roll = (other ? .085f + .050f * r.one() : .045f + .025f * r.one()) * fast; q.grow = (.13f + .09f * r.one()) * fast * st.turn; q.back = 2.4f + 2.2f * r.one(); q.tA = .45f * q.roll; p.leave = Head::ROLLED; p.tl = 0; p.lroll = q.roll * 1.15f; p.rg = other ? .30f : .10f; p.rt = other ? .16f : .05f; p.lhq = q.hq; p.lA = q.tA; }
        else { q.how = Head::CROSS; q.tA = .014f; q.xf = (.030f + .02f * r.one()) * (in >= CELLI ? 3.f : 1.f); q.dp = std::min(.55f, (.10f + .055f * std::min(iv, 7.f)) * (.4f + 1.1f * r.one()) * life); q.dw = (.016f + .014f * r.one()) * (in == BASS ? 1.7f : in == CELLO ? 1.35f : 1); p.leave = Head::LET; p.tl = 0; p.t1 = .05f * (in >= CELLI ? 2.f : 1.f) * st.t1 * (p.open ? 1.6f : 1); p.t2 = p.t1 * .38f; }
        if (slide > 0) { q.gfrom = (float)(ok - k); q.gto = 0; p.gfrom = 0; p.gto = (float)(k - ok); q.gw = p.gw = slide; q.gt = p.gt = 0; if (st.lay) { q.roll = std::max(q.roll, slide * .8f); q.tA = .45f * q.roll; p.lroll = q.roll; } } }
    /* a long note: the bow turns, another recording enters in step with the wave that is sounding */
    void turn(const Tank &tk, const Knobs &s) {
        Head &o = h[cur]; const Tones &t = *o.tn; const int art = o.k->art; bowUp = !bowUp; bowDir = -bowDir; const Take *b = art == TREM ? o.k : pick(t, o.key + tune, vel, art); if (!b) return; Head &q = fresh(t, o.x - o.k->at - GUARD, b); Head &p = o; note(q, s, vel); q.key = p.key; q.off = 0; q.sg = p.sg; q.how = Head::TURN; q.tA = 0; q.xf = art == TREM ? .16f : in >= CELLI ? .22f : .07f; q.gfrom = q.gto = 0; colour(q, vel);
        const float len = (float)(b->body - b->on) / SR; const float at = len > 1.2f ? (float)b->on + (.22f + .25f * r.one()) * SR : (float)b->on + .12f * SR; double best = at / q.div; q.rate = std::exp2((p.key + tune - b->k) / 12) / q.div; const double per = (double)t.rate / mtof(b->k); const Sinc &c = sinc(); float ref[400], re = 1e-9f; const double hop = std::max(2., per * 5 / 400); const double hop0 = hop / q.rate * p.rate; for (int i = 0; i < 400; ++i) { ref[i] = c.at(p.x, p.pos + i * hop0); re += ref[i] * ref[i]; }
        float bc = -9; if (p.pos + 400 * hop0 < p.k->len) for (int n = 0; n < 96; ++n) { const double z0 = at / q.div + per * 1.5 * n / 96; float z = 0, e = 1e-9f; for (int i = 0; i < 400; ++i) { const float a = c.at(q.x, z0 + i * hop); z += a * ref[i]; e += a * a; } z /= std::sqrt(e * re); if (z > bc) { bc = z; best = z0; } }
        q.fit = art == TREM ? 0 : std::max(0.f, bc); q.pos = best; p.leave = Head::TURNED; p.tl = 0; p.xf = q.xf; p.fit = q.fit; }
    void release() { gate = false; todo.on = false; }
    void render(const Tank &tk, float *out, const Knobs &s, float expr, float push, float bend) {
        if (todo.on && --waitN <= 0) { todo.on = false; if (todo.bind) bind(tk, todo.key, todo.v, s); else strike(tk, todo.key, todo.v, s); }
        if (!on) return; tune = own + (semis ? semis[key & 127] : 0.f); const float dt = DT; since += dt; tn += dt; Head &c = h[cur]; if (c.on && gate && c.leave == Head::STAYS && (c.k->art == SUS || c.k->art == TREM) && c.left() < (in >= CELLI || c.k->art == TREM ? .30f : .11f)) turn(tk, s); if (!gate && h[cur].on) { if (h[cur].k->art == PIZZ) { if (h[cur].leave == Head::STAYS) { h[cur].t1 = .22f; h[cur].t2 = .10f; } let(h[cur]); } else if (h[cur].k->art != STAC) let(h[cur]); }
        /* strength: every note is an arch, a phrase breathes */
        const float lifeN = life * 2 * s.sloppy, v = clampf(vel * (.15f + .85f * expr) + push * (1.02f - vel * expr), 0, 1.05f), a = tn / peak; float arc = a < 1 ? -.55f + 1.10f * smo(a) : .55f - .65f * smo((tn - peak) / 1.2f); if (h[cur].how == Head::LAID && a < 1) arc = -.15f + .70f * smo(a);
        const float want = v + swell * arc + .028f * lifeN * w3.next(r, .33f) + .011f * lifeN * w4.next(r, .09f); Eto = want; E += (Eto - E) * (1 - std::exp(-dt / .045f)); 
        const float d1 = w1.next(r, .4f), d2 = w2.next(r, .07f); vph += dt * st.vibHz * (1 + .05f * w5.next(r, .5f)); vph -= std::floor(vph); const float vb = std::sin(TAU * vph) + .12f * std::sin(2 * TAU * vph + .6f) - .25f, depth = 2 * s.vib + .9f * s.wheel;
        float peakNow = 0; const Sinc &sc = sinc(); const float kshelf = 1 - std::exp(-TAU * 1100 / SR), klp = 1 - std::exp(-TAU * 700 / SR);
        for (auto &q : h) if (q.on) {
            q.t += dt; const bool art = q.k->art == SUS; const float at = q.place(), ta = q.t - q.tA; if (q.leave != Head::STAYS) q.tl += dt;
            float dep = q.how == Head::TURN ? .9f : smo((ta - q.vd) / q.vw) * q.vamp; if (q.leave == Head::ROLLED || q.leave == Head::LET) dep *= 1 - .8f * smo(q.tl / .06f);
            const float wob = q.table(0, at) * (1 / 150.f), slow = q.table(1, at) * (1 / 150.f); float ks = q.key + own + (semis ? semis[(int)q.key & 127] : 0.f) + bend + q.off * std::exp(-std::max(0.f, ta) / .09f) + .035f * lifeN * d1 + .012f * lifeN * d2; if (q.gw > 0) { q.gt += dt; ks += q.gfrom + (q.gto - q.gfrom) * smo(std::pow(clampf(q.gt / q.gw, 0, 1), 1.2f)); }
            if (art) { ks -= .7f * slow; if (st.own) ks += (std::min(1.35f, dep) * 1.5f * depth - 1) * wob; else if (!q.open) ks += st.vib * .01f * dep * depth * vb + std::min(0.f, depth - 1) * wob; }
            const float rt = std::exp2((ks - q.k->k) / 12) / q.div, r0 = q.first ? rt : q.rate, dr = (rt - r0) / Q; q.rate = rt;
            /* the hair: how much of what lies between the overtones, more of it round every change */
            const float haze = st.haze * 2 * s.hair; float up = 0; if (art && st.hair > 0) { const float z = ta - .010f, wd = z < 0 ? .048f * 1.75f : .075f * 1.75f; up = q.how == Head::TURN ? .5f * std::exp(-(z * z) / (.06f * .06f * 3)) : .8f * std::exp(-(z * z) / (wd * wd)); up *= (1 + st.haze) * st.hair * q.hw * 2 * s.hair; }
            float g = dB(17 * (E - 1)) * smo(expr / .06f) * q.sg * q.bal * q.k->gain; const float P = (float)q.tn->rate / mtof(q.k->k + wob + slow);
            if (art || q.k->art == TREM) { const float l = clampf(-.85f * q.level0(q.how == Head::NEW ? std::max(at, (float)q.k->on + .35f * SR) : at), -7, 9); q.norm = q.first ? dB(l) : q.norm + (dB(l) - q.norm) * .05f; g *= q.norm; }      /* a held note stays, though the recorded stroke swells and ends */
            if (q.how == Head::NEW) g *= smo(q.t / q.attack); else if (q.how == Head::LAID) g *= smo(q.t / q.roll) * dB(-q.back * (1 - smo((ta + .02f) / q.grow))); else if (q.how == Head::CROSS) g *= smo(q.t / q.xf) * (1 - q.dp * std::exp(-(ta / q.dw) * (ta / q.dw))); else { const float u = smo(q.t / q.xf), w = 1 - u; g *= u / std::sqrt(std::max(u * u + w * w + 2 * q.fit * u * w, 1e-9f)); if (art && in < CELLI) g *= 1 - .30f * std::exp(-(q.t / .022f) * (q.t / .022f)); }
            auto hole = [&](float z, float hq) { const float wd = z < 0 ? .062f : .095f; return 1 - std::min(.62f, st.dip * .5f * hq) * std::exp(-(z / wd) * (z / wd)); }; if (q.how == Head::LAID) g *= hole(ta - .006f, q.hq);
            float gu = 1, gr = 0; if (q.leave == Head::ROLLED) { const float u = smo(q.tl / q.lroll); gu = 1 - u; gr = u * q.rg * std::exp(-q.tl / q.rt); g *= hole(q.tl - q.lA - .006f, q.lhq); if (q.tl > q.lroll + 5 * q.rt) q.on = false; } else if (q.leave == Head::LET) { gu = std::exp(-q.tl / q.t2); gr = std::exp(-q.tl / q.t1) - gu; if (q.tl > 8 * q.t1) q.on = false; } else if (q.leave == Head::TURNED) { const float w = smo(q.tl / q.xf), u = 1 - w; g *= u / std::sqrt(std::max(u * u + w * w + 2 * q.fit * u * w, 1e-9f)); if (w >= 1) q.on = false; }
            if (art && haze > 0) {      /* more hair must not mean louder: the shape of the recorded stroke stays */
                const float e0 = dB(q.table(2, at) * .5f), er = dB(q.table(3, at) * .66667f), tot = haze + .7f * up, x = er / std::max(e0, 1e-3f), xm = q.k->mr / std::max(q.k->m0, 1e-5f), R = std::sqrt(1 + x * x * (1.333f * tot + tot * tot)), M = std::sqrt(1 + xm * xm * (1.333f * haze + haze * haze)), g1 = clampf(M / R * 1.06f, .25f, 1.06f), e9 = e0 * R * g1 * q.norm, s9 = M * (ta < .45f ? 1.0f : 1.15f); g *= g1 * (e9 > s9 ? std::pow(s9 / e9, .85f) : 1.f) / M; }
            if (artNow == TREMOLO && art) {      /* where no tremolo was recorded, the bow is drawn to and fro */
                q.trp += dt * 11.5f * q.trs * (.9f + .2f * vel); if (q.trp >= 1) { q.trp -= 1; q.trs = 1 + .16f * r.bell() * (.4f + 1.2f * s.sloppy); q.hw = .75f + .5f * r.one(); } g *= .30f + .85f * std::pow(std::max(0.f, std::sin(PI * clampf(q.trp, 0, 1))), .7f) * q.hw; up += 1.1f * (1 + st.haze) * s.hair * std::exp(-(q.trp / .16f) * (q.trp / .16f)); }
            if (q.k->art == STAC) g *= 1 + (s.bite - .5f) * 1.4f * std::exp(-q.t / .025f); if (q.k->art == PIZZ) g *= 1 + (s.bite - .5f) * std::exp(-q.t / .012f);
            const float tilt = clampf(q.tilt + 17 * .55f * clampf(E - q.v, -.4f, .4f) + (s.place - .5f) * 15, -16, 14), sh = dB(tilt); g *= dB(-.30f * tilt * smo(((float)q.key - 30) / 40));
            const float ga = art ? haze : 0, gb = art ? up : 0; if (q.first) { q.g = q.how == Head::NEW && q.attack > .004f ? 0 : g; if (q.how != Head::NEW) q.g = 0; q.ga = ga; q.gb = gb; q.gu = gu; q.gr = gr; q.gh = sh; q.first = false; }
            const float kq = 1.f / Q, dg = (g - q.g) * kq, da = (ga - q.ga) * kq, db = (gb - q.gb) * kq, du = (gu - q.gu) * kq, dl = (gr - q.gr) * kq, ds = (sh - q.gh) * kq; const double end = q.k->len - 12; double p = q.pos; float rr = r0; float z, pk = 0; float lpv = q.lp, shv = q.sh;
            const bool hair = art && (st.haze > 0); const bool fading = q.leave == Head::ROLLED || q.leave == Head::LET;
            for (int i = 0; i < Q; ++i) {
                if (p >= end) { q.on = false; break; }
                z = sc.at(q.x, p); if (hair) { const float n = z - .5f * (sc.at(q.x, p - P) + sc.at(q.x, p + P)); z += q.ga * n + q.gb * q.hp.run(n); q.ga += da; q.gb += db; }
                lpv += klp * (z - lpv); if (fading) z = z * q.gu + lpv * q.gr; q.gu += du; q.gr += dl;
                shv += kshelf * (z - shv); z = shv + (z - shv) * q.gh; q.gh += ds; z *= q.g; q.g += dg; out[i] += z; pk = std::max(pk, std::fabs(z)); rr += dr; p += rr; }
            q.pos = p; q.lp = lpv; q.sh = shv; peakNow = std::max(peakNow, pk); }
        if (bt.on) { const double rt = std::exp2(((float)key + tune + h[cur].off - bt.k->k) / 12) / bt.div; const float g = bg * dB(17 * (E - 1)) * smo(expr / .06f) * bt.k->gain; for (int i = 0; i < Q; ++i) { bt.t += 1 / SR; const float e = smo(1 - (bt.t - .055f) / .10f) * smo(bt.t / .004f); out[i] += bl.run(bh.run(sc.at(bt.x, bt.pos) * e)) * g; bt.pos += rt; } if (bt.t > .17f || bt.pos > bt.k->len - 40) bt.on = false; }
        level += (peakNow - level) * (peakNow > level ? .5f : .06f); if (gate) { const float sp = (artNow == TREMOLO ? 0.f : (artNow == ARCO ? .35f + .5f * E : 0.f)); bowAt = clampf(bowAt + bowDir * sp * dt, -1, 1); if (std::fabs(bowAt) >= 1) bowDir = bowAt > 0 ? -1.f : 1.f; }
        bool any = bt.on || todo.on; for (auto &q : h) any |= q.on; if (!any) { on = false; level = 0; } }
};
}
