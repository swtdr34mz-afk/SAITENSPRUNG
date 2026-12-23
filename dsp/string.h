/* SPDX-License-Identifier: MPL-2.0
 * SAITENSPRUNG - one string under one bow. Nothing is recorded: the string is two pairs of travelling waves (bending and
 * twisting) between the finger and the bridge. The ribbon is not even: rosin, thick and thin
 * places pass over the string as fast as the bow moves, and that trembling grip is the grain of a bowed tone.
 * (Three bundles of hair side by side were tried: the string loses its one corner per wave.)
 * Speeds in m/s, forces divided by the string's impedance. Runs at twice the rate of the plugin. */
#pragma once
#include "base.h"
namespace ss
{
struct Str {
    Delay nut, br, tn, tb;                 /* bending: finger side and bridge side; twisting: the same */
    float fs = 96000, T = 200, T2 = 200, x = 1, dx = 0, beta = .1f; float zn = 0, zb = 0, ztn = 0, ztb = 0, an = .3f, ab = .3f, gn = .995f, gb = .99f; bool slip = true; float tw = .32f, rough = 0, n1 = 0, out = 0, heat = 0, lagN = 0, lagB = 0; float gainSlip = 0;
    Rng hr; float hf = 0, hs = 0, gr = 0, fine = 0, grain = 0, grainK = .001f;   /* fine: the scales of the hair; grain: rosin and thick places */
    /* the string moves already as it does under a good stroke: one corner that runs round. v: speed of the bow */
    void seed(float v) { const float dB = std::max(1.02f, beta * T), dN = T - dB; const int nN = (int)dN + 3, nB = (int)dB + 3; const float s = -v / dB, soft = clampf(T * .035f, 1.5f, 40.f); auto L = [&](float t) { t -= T * std::floor(t / T); const float x = t < T - soft ? t : (T - soft) * (T - t) / soft; return s * (x - .5f * (T - soft)); }; for (int i = nN; i > 0; --i) nut.push(L(T * .55f - i)); for (int i = nB; i > 0; --i) br.push(-L(T * .55f - i - dN)); }
    static constexpr float MUS = .8f, MUD = .3f; float V0 = .09f;   /* V0: how fast the hair lets go, follows the speed of the bow */
    void init(float rate, float lowest) { fs = rate; const int n = (int)(rate / lowest) + 32; nut.init(n); br.init(n * 2 / 5); tn.init(n / 4); tb.init(n / 10 + 8); }
    void hush(float g) { for (auto *d : {&nut, &br, &tn, &tb}) for (float &v : d->b) v *= g; zn *= g; zb *= g; ztn *= g; ztb *= g; out *= g; }
    void clear() { nut.clear(); br.clear(); tn.clear(); tb.clear(); zn = zb = ztn = ztb = 0; slip = true; out = 0; }
    /* the delay of a one-pole low-pass for the ground tone, in samples */
    static float lag(float a, float w) { return std::atan2(a * std::sin(w), 1 - a * std::cos(w)) / w; }
    /* cutN / cutB: where finger and bridge start to swallow the highs (Hz). t60: how long the free string rings */
    void material(float hz, float cutN, float cutB, float t60) {
        an = std::exp(-TAU * cutN / fs); ab = std::exp(-TAU * cutB / fs); const float w = TAU * hz / fs; lagN = lag(an, w); lagB = lag(ab, w);
        const float g = std::pow(10.f, -3.f / (hz * t60)); auto loss = [&](float a) { return (1 - a) / std::sqrt(1 - 2 * a * std::cos(w) + a * a); }; gn = std::sqrt(g) / loss(an); gb = std::sqrt(g) / loss(ab); gn = std::min(gn, .99995f); gb = std::min(gb, .99995f); }
    void pitch(float hz) { T = fs / hz - lagN - lagB; }
    /* the finger comes down somewhere else: the old length fades into the new one within `sec` */
    void hop(float hz, float sec) { T2 = T; pitch(hz); x = 0; dx = 1 / (sec * fs); }
    /* body: what the other strings do to the bridge at this moment */
    float run(float vb, float fb, float body = 0) {
        const float dB = std::max(1.02f, beta * T), dN = std::max(1.02f, T - dB);
        float a = nut.read(dN - 1); if (x < 1) { x += dx; a = a * x + nut.read(std::max(1.02f, T2 - dB) - 1) * (1 - x); }
        const float b = br.read(dB - 1); zn = a * (1 - an) + zn * an; zb = b * (1 - ab) + zb * ab; const float fromN = -gn * zn, fromB = -gb * zb + body;
        const float tB = std::max(1.02f, dB * .19f), tN = std::max(1.02f, dN * .19f); ztn += .55f * (tn.read(tN - 1) - ztn); ztb += .55f * (tb.read(tB - 1) - ztb); const float uN = -.86f * ztn, uB = -.80f * ztb;
        const float vh = fromN + fromB + uN + uB; float F = 0;
        if (fb > 1e-6f) {
            hf += .42f * (hr.bi() - hf); hs += .02f * (hf - hs); gr += grainK * (hr.bi() - gr); const float hold = std::max(.25f, 1 + gr * grain), grit = 1 + (hf - hs) * fine;
            const float Y = .5f + .5f * tw, D = vb - vh, s = D < 0 ? -1.f : 1.f, d = std::fabs(D), lim = Y * fb * MUS * hold; bool st = slip ? false : d <= lim; float u = 0;
            if (!st) { const float A = d - Y * fb * MUD * grit * hold, B = Y * fb * (MUS - MUD) * grit * hold, p = V0 - A, q = V0 * (B - A), disc = p * p - 4 * q; if (disc >= 0) { u = .5f * (-p + std::sqrt(disc)); st = u <= 0; } else st = true; }
            slip = !st; F = st ? D / Y : s * (d - u) / Y; }
        else slip = true;
        const float f2 = .5f * F, t2 = .5f * tw * F; nut.push(fromB + f2); br.push(fromN + f2); tn.push(uB + t2); tb.push(uN + t2);
        return out = b; }
};
}
