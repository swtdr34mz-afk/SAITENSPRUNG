/* SPDX-License-Identifier: MPL-2.0
 * The wood: a box that answers every frequency differently. That is why a vibrato on a violin shimmers: each overtone
 * slides over its own hills. The big hills are measured (wood.inc), the small ones are made up new for every instrument. */
#pragma once
#include <complex>
#include "base.h"
namespace ss
{
#include "wood.inc"
using Cx = std::complex<double>;
inline void fft(std::vector<Cx> &a, bool inv) { const size_t n = a.size(); for (size_t i = 1, j = 0; i < n; ++i) { size_t b = n >> 1; for (; j & b; b >>= 1) j ^= b; j ^= b; if (i < j) std::swap(a[i], a[j]); } for (size_t len = 2; len <= n; len <<= 1) { const double g = 2 * 3.14159265358979323846 / (double)len * (inv ? 1 : -1); const Cx wl(std::cos(g), std::sin(g)); for (size_t i = 0; i < n; i += len) { Cx w(1); for (size_t j = 0; j < len / 2; ++j) { const Cx u = a[i + j], v = a[i + j + len / 2] * w; a[i + j] = u + v; a[i + j + len / 2] = u - v; w *= wl; } } } if (inv) for (auto &x : a) x /= (double)n; }
struct Wood {
    static constexpr int MAXN = 2048; int n = 1536; std::vector<float> h[2], x; int at = 0; float energy = 0; bool awake = false;
    /* curve: one of W_...; size: 1 = as measured, 1.03 = a slightly smaller box; seed: which instrument; wide: how differently it shines to both sides; mute: a clip on the bridge */
    void make(const float *curve, float fs, float size, uint32_t seed, float wide, float mute, int len, float smear) {
        n = len; const int F = 8192; const int H = F / 2; Rng r; r.s = seed * 2654435761u + 17; for (int i = 0; i < 5; ++i) r.bi();
        struct M { double f, bw, a, b; }; std::vector<M> m; for (double f = 330; f < 17000;) { m.push_back({f, f / (26 + 22 * r.uni()) , r.bi() > 0 ? .5 + r.uni() : -.5 - r.uni(), r.bi() > 0 ? .5 + r.uni() : -.5 - r.uni()}); f += (38 + 50 * r.uni()) * (1 + f / 5000); }
        for (int c = 0; c < 2; ++c) {
            std::vector<double> fine((size_t)H + 1); for (int i = 0; i <= H; ++i) { const double f = (double)i * fs / F; Cx s(0); for (auto &q : m) { if (std::fabs(q.f - f) > 30 * q.bw) continue; const double w = std::min(1., std::max(0., (q.f - 500) / 1500)) * wide, a = q.a * (1 - w) + (c ? q.b : q.a) * w; s += a * q.bw / Cx(q.bw, 2 * (f - q.f)); } fine[(size_t)i] = 10 * std::log10(std::norm(s) + 1e-3); }
            std::vector<double> sum((size_t)H + 2); for (int i = 0; i <= H; ++i) sum[(size_t)i + 1] = sum[(size_t)i] + fine[(size_t)i];
            std::vector<Cx> a((size_t)F); for (int i = 0; i <= H; ++i) { const double f = std::max(8., (double)i * fs / F), q = std::min((double)NW - 1.001, std::max(0., std::log2(f / size / 30) * 12)); const int j = (int)q; double db = curve[j] + (curve[j + 1] - curve[j]) * (q - j); db = std::max(db, -38.); if (f < 34) db -= 30 * std::log2(34 / f);
                const int w = std::max(6, i / 7), lo = std::max(0, i - w), hi = std::min(H, i + w); const double mean = (sum[(size_t)hi + 1] - sum[(size_t)lo]) / (hi - lo + 1), d = std::min(6., std::max(-11., (fine[(size_t)i] - mean) * .75)) * std::min(1., std::max(0., (f - 300) / 500)); db += d;
                if (mute > 0) { const double o = std::log2(f / 700); db -= mute * (o > 0 ? 11 * (1 - std::exp(-o * 1.1)) + (f > 1200 ? 1.5 : 0) : 0); }
                if (f > 15000) db -= 24 * std::log2(f / 15000); const double L = db * .115129254649702; a[(size_t)i] = L; if (i && i < H) a[(size_t)(F - i)] = L; }
            /* no answer before the question: the smallest phase that belongs to this curve */
            fft(a, true); for (int i = 1; i < H; ++i) a[(size_t)i] *= 2.; for (int i = H + 1; i < F; ++i) a[(size_t)i] = 0; fft(a, false); for (auto &z : a) z = std::exp(z);
            /* the plates ring on and answer from everywhere at once: every frequency comes out a little later and at its own time.
               Same colour, but the sharp tick in every wave (the buzz of a synthesizer) is gone, as in the real box */
            { Rng q; q.s = seed * 7919u + 5; for (int i = 0; i < 6; ++i) q.bi(); Rng q2 = q; for (int i = 0; i < 3 + c * 4; ++i) q2.bi(); std::vector<Cx> u((size_t)F), v((size_t)F); const int m0 = std::min(F / 2, (int)(smear * 6 * fs)); for (int i = 0; i < m0; ++i) { const double e = std::exp(-i / (smear * fs)); u[(size_t)i] = q.bi() * e; v[(size_t)i] = q2.bi() * e; } u[0] += .9; v[0] += .9; fft(u, false); fft(v, false);
              for (int i = 0; i <= H; ++i) { const double f = (double)i * fs / F, w = std::min(1., std::max(0., (f - 350) / 900)) * wide; Cx z = u[(size_t)i] / (std::abs(u[(size_t)i]) + 1e-12); if (c) { z = z * (1 - w) + v[(size_t)i] / (std::abs(v[(size_t)i]) + 1e-12) * w; z /= std::abs(z) + 1e-12; } a[(size_t)i] *= z; if (i && i < H) a[(size_t)(F - i)] = std::conj(a[(size_t)i]); } }
            fft(a, true);
            h[c].assign((size_t)n, 0.f); for (int i = 0; i < n; ++i) { const float w = i < n * 2 / 3 ? 1.f : .5f + .5f * std::cos(PI * (i - n * 2 / 3) / (n / 3.f)); h[c][(size_t)(n - 1 - i)] = (float)a[(size_t)i].real() * w; } }
        x.assign((size_t)n * 2, 0.f); at = 0; energy = 0; }
    void clear() { std::fill(x.begin(), x.end(), 0.f); awake = false; energy = 0; }
    void run(const float *in, float *l, float *r, int cnt, float gl, float gr) {
        for (int s = 0; s < cnt; ++s) { x[(size_t)at] = x[(size_t)(at + n)] = in[s]; at = at + 1 == n ? 0 : at + 1; const float *p = &x[(size_t)at], *a = h[0].data(), *b = h[1].data(); float u = 0, v = 0; for (int i = 0; i < n; ++i) { u += p[i] * a[i]; v += p[i] * b[i]; } l[s] += u * gl; r[s] += v * gr; } }
};
/* from the double rate down: half-band */
struct Half { float z[64]{}; int at = 0; float c[32]; Half() { float s = 0; for (int i = 0; i < 32; ++i) { const float t = (i - 15.5f) * .5f; c[i] = std::sin(PI * t * .94f) / (PI * t) * (.42f - .5f * std::cos(TAU * (i + .5f) / 32) + .08f * std::cos(2 * TAU * (i + .5f) / 32)); s += c[i]; } for (float &q : c) q /= s; }
    float run(float a, float b) { push(a); push(b); const float *p = &z[at]; float y = 0; for (int i = 0; i < 32; ++i) y += p[i] * c[i]; return y; } void push(float v) { z[at] = z[at + 32] = v; at = (at + 1) & 31; } };
}
