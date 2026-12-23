/* SPDX-License-Identifier: MPL-2.0
 * SAITENSPRUNG - the orchestra: soloists and sections, each section made of single players on three different woods */
#pragma once
#include "player.h"
#include "room.h"
#include "wood.h"
namespace ss
{
struct Set { float volume = .5f, room = .25f, size = .45f, stage = .4f, sag = .4f, sord = 0; Hands h; };
struct Orchestra {
    static constexpr int N = 160, WOODS = 16; Player p[N]; Wood w[WOODS]; Half half[WOODS]; bool live[WOODS]{}; int quiet[WOODS]{}; float woodL[WOODS]{}, woodR[WOODS]{}; Set s; float sr = 48000, expr = 1, bend = 0, sordNow = -1; uint32_t clock = 0; Rng dice; Reverb rev; Guard guard; Stage stage; Sag sag; float hz1[WOODS]{}, hz2[WOODS]{}; float bus[WOODS][CB * 2]{}, bl[CB]{}, br[CB]{}; int at = CB;
    /* wood 0-3: the four soloists; 4-15: three per section */
    void prepare(float r) { sr = r; for (int i = 0; i < N; ++i) p[i].prepare(2 * r, i); dice.s = 0x51b7c3u; rev.init(r); guard.prepare(r, .7f); stage.prepare(r); sag.prepare(r); build(); }
    void build() {
        sordNow = s.sord; const float *solo[4] = {W_VIOLIN_SOLO, W_VIOLA_SOLO, W_CELLO_SOLO, W_BASS_SOLO}, *all[4] = {W_VIOLIN_ALL, W_VIOLA_ALL, W_CELLO_ALL, W_BASS_ALL}; static const float SMEAR[4] = {.0022f, .0032f, .0050f, .0070f}; static const float PAN[4] = {-.52f, .22f, .42f, .60f}, GAIN[4] = {.80f, .95f, 1.f, 1.05f};
        const int L = (int)(sr * .042f); for (int i = 0; i < 4; ++i) { w[i].make(solo[i], sr, 1, 31u + (uint32_t)i, .75f, s.sord, L, SMEAR[i]); woodL[i] = woodR[i] = GAIN[i]; }
        for (int i = 0; i < 4; ++i) for (int j = 0; j < 3; ++j) { const int k = 4 + i * 3 + j; w[k].make(all[i], sr, 1 + .022f * (j - 1), 101u + (uint32_t)k * 7, 1, s.sord, (int)(sr * .032f), SMEAR[i]); const float q = clampf(PAN[i] + .24f * (j - 1), -.9f, .9f), a = (q + 1) * PI / 4; woodL[k] = GAIN[i] * 1.41f * std::cos(a); woodR[k] = GAIN[i] * 1.41f * std::sin(a); } }
    Who chair(int in, int n, bool solo) { Rng q; q.s = 0x9e37u * (uint32_t)(in * 131 + n * 17 + 77) + 0x51u; for (int i = 0; i < 6; ++i) q.bi(); const float a = (.35f + 1.3f * s.h.life) * (solo ? .4f : 1.f); Who h; h.late = solo ? 0 : a * (.014f * q.uni() + .034f * dice.uni() * dice.uni()); h.tune = a * (4.2f * q.bi() + 4.0f * dice.bi()); h.vibR = 1 + .15f * a * q.bi(); h.vibD = clampf(1 + .45f * a * q.bi(), .3f, 1.7f); h.force = 1 + .10f * a * q.bi() + .06f * a * dice.bi(); h.place = 1 + .14f * a * q.bi(); h.quick = 1 + .25f * a * q.bi() + .1f * a * dice.bi(); h.dyn = a * (.05f * q.bi() + .06f * dice.bi()); h.bright = .35f * a * q.bi(); return h; }
    /* who: 0 = soloist, else how many players. line: this voice may bind its notes (0 = no, else its number) */
    struct Voice { int in = 0, key = -1, who = 0, line = 0; bool gate = false; int pl[12]{}; uint32_t age = 0; float rel = 9; } vo[48];
    void noteOn(int in, int key, float vel, int who, int line, float late = 0) {
        ++clock; const int n = std::max(1, std::min(12, who)); Voice *v = nullptr;
        if (line) for (auto &q : vo) if (q.key >= 0 && q.in == in && q.line == line && q.who == who && (q.gate || q.rel < .07f)) v = &q;
        if (v) { const bool bound = v->gate; for (int i = 0; i < n; ++i) { Player &a = p[v->pl[i]]; if (!a.on) { a.prepareVoice(); } const Who c = chair(in, i + line * 3, who == 0); a.who = c; a.queue(in, key, vel, bound, late + c.late); } v->key = key; v->gate = true; v->age = clock; return; }
        for (auto &q : vo) if (q.key < 0) { v = &q; break; } if (!v) { v = &vo[0]; for (auto &q : vo) if (q.age < v->age) v = &q; }
        if (who && !line && s.h.art == ARCO) { Voice *w0 = nullptr; int bd = 8; for (auto &q : vo) if (q.key >= 0 && !q.gate && q.rel < .09f && q.in == in && q.who == who && q.line == 0) { const int d = std::abs(q.key - key); if (d < bd) bd = d, w0 = &q; }
            if (w0) { v = w0; v->key = key; v->gate = true; v->age = clock; v->rel = 9; for (int i = 0; i < n; ++i) { Player &a = p[v->pl[i]]; a.who = chair(in, i + (key / 5), false); a.queue(in, key, vel, a.on && dice.uni() < .70f, late + a.who.late + s.h.life * (.020f + .15f * dice.uni() * dice.uni()) * (1.15f - .7f * vel)); } return; } }
        *v = Voice(); v->in = in; v->key = key; v->who = who; v->line = line; v->gate = true; v->age = clock;
        for (int i = 0; i < n; ++i) { int b = -1; for (int k = 0; k < N; ++k) if (!p[k].busy()) { b = k; break; } if (b < 0) { float lo = 1e9f; for (int k = 0; k < N; ++k) { const float q = (p[k].gate ? 100.f : 0) + p[k].peak + (float)p[k].age * 1e-9f; if (q < lo) lo = q, b = k; } }
            Player &a = p[b]; a.on = false; a.age = clock; a.solo = who == 0; a.bus = who == 0 ? in : 4 + in * 3 + i % 3; a.who = chair(in, i + key * (line ? 0 : 5) + line * 3, who == 0); v->pl[i] = b; a.queue(in, key, vel, false, late + a.who.late); } }
    void noteOff(int in, int key) { Voice *v = nullptr; for (auto &q : vo) if (q.key == key && q.in == in && q.gate && (!v || q.age < v->age)) v = &q; if (!v) return; v->gate = false; v->rel = 0; const int n = std::max(1, std::min(12, v->who)); for (int i = 0; i < n; ++i) p[v->pl[i]].queueOff(v->who ? (s.h.art == ARCO ? .09f + .13f * dice.uni() : .004f + .02f * dice.uni()) : 0); }
    void block() {
        const float dt = CB / sr; if (s.sord != sordNow) build(); for (auto &v : vo) if (v.key >= 0 && !v.gate && (v.rel += dt) > .5f) v.key = -1;
        bool used[WOODS]{}; for (auto &a : p) { if (a.qT >= 0) { a.qT -= dt; if (a.qT < 0) a.start(a.qIn, a.qKey, a.qVel, s.h, a.qBound && a.on, 0); } if (a.qOff >= 0) { a.qOff -= dt; if (a.qOff < 0) { a.stop(); } } if (!a.on) continue; if (!used[a.bus]) { used[a.bus] = true; if (true) std::fill(bus[a.bus], bus[a.bus] + CB * 2, 0.f); } a.hands(s.h, clampf(a.vel * expr, 0, 1.05f), bend * 100); a.run(bus[a.bus], CB * 2, s.h); }
        std::fill(bl, bl + CB, 0.f); std::fill(br, br + CB, 0.f); for (int k = 0; k < WOODS; ++k) { if (!used[k]) { if (quiet[k] > (int)(.05f * sr)) continue; quiet[k] += CB; std::fill(bus[k], bus[k] + CB * 2, 0.f); } else quiet[k] = 0; float d[CB]; for (int i = 0; i < CB; ++i) d[i] = half[k].run(bus[k][2 * i], bus[k][2 * i + 1]); { const int fam = k < 4 ? k : (k - 4) / 3; static const float LO[4] = {145, 88, 42, 27}; const float c = 1 - std::exp(-TAU * LO[fam] / sr); for (int i = 0; i < CB; ++i) { hz1[k] += c * (d[i] - hz1[k]); float v = d[i] - hz1[k]; hz2[k] += c * (v - hz2[k]); d[i] = v - hz2[k]; } } w[k].run(d, bl, br, CB, woodL[k], woodR[k]); }
        at = 0; }
    void render(float *l, float *r, int n) {
        rev.set(sr, s.size, .35f, .55f, .42f); sag.set(s.sag); const float vol = s.volume * .22f; for (int i = 0; i < n; ++i) { if (at >= CB) block(); float a = bl[at] * vol, b = br[at] * vol; ++at; sag.run(a, b);
            if (s.stage > 0) { const float x[2] = {a, b}; float y[2]; stage.run(x, y); a += y[0] * s.stage; b += y[1] * s.stage; } float ra, rb; rev.run(a, b, ra, rb, 1); a += ra * s.room; b += rb * s.room; if (!(std::fabs(a) < 1e3f && std::fabs(b) < 1e3f)) a = b = 0; guard.run(a, b); l[i] = a; r[i] = b; } }
};
}
