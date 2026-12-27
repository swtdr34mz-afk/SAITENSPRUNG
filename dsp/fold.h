/* SPDX-License-Identifier: MPL-2.0
 * SAITENSPRUNG - long filters (the wood, the room) without delay: the past of a signal is kept as spectra and folded piece by piece. */
#pragma once
#include <cmath>
#include <vector>
namespace ss
{
struct Fft {      /* real, N a power of two */
    int N = 0, M = 0; std::vector<float> c, s, tc, ts; std::vector<int> rev; mutable std::vector<float> a, b;
    explicit Fft(int n) : N(n), M(n / 2) {
        for (int len = 2; len <= M; len *= 2) for (int i = 0; i < len / 2; ++i) { c.push_back((float)std::cos(-6.283185307179586 * i / len)); s.push_back((float)std::sin(-6.283185307179586 * i / len)); }
        for (int i = 0; i <= M; ++i) { tc.push_back((float)std::cos(-6.283185307179586 * i / N)); ts.push_back((float)std::sin(-6.283185307179586 * i / N)); }
        int bits = 0; while ((1 << bits) < M) ++bits; rev.resize((size_t)M); for (int i = 0; i < M; ++i) { int r = 0; for (int k = 0; k < bits; ++k) if (i >> k & 1) r |= 1 << (bits - 1 - k); rev[(size_t)i] = r; } a.resize((size_t)M + 1); b.resize((size_t)M + 1); }
    void turn(float *x, float *y) const { const float *C = c.data(), *S = s.data(); for (int len = 2; len <= M; len *= 2) { const int h = len / 2; for (int i = 0; i < M; i += len) { float *p = x + i, *q = y + i, *u = p + h, *v = q + h; for (int k = 0; k < h; ++k) { const float r = u[k] * C[k] - v[k] * S[k], t = u[k] * S[k] + v[k] * C[k]; u[k] = p[k] - r; v[k] = q[k] - t; p[k] += r; q[k] += t; } } C += h; S += h; } }
    void fwd(const float *x, float *re, float *im) const {
        for (int i = 0; i < M; ++i) { a[(size_t)rev[(size_t)i]] = x[2 * i]; b[(size_t)rev[(size_t)i]] = x[2 * i + 1]; } turn(a.data(), b.data()); a[(size_t)M] = a[0]; b[(size_t)M] = b[0];
        for (int k = 0; k <= M; ++k) { const float ar = a[(size_t)k], ai = b[(size_t)k], br = a[(size_t)(M - k)], bi = -b[(size_t)(M - k)], er = .5f * (ar + br), ei = .5f * (ai + bi), dr = .5f * (ai - bi), di = -.5f * (ar - br); re[k] = er + tc[(size_t)k] * dr - ts[(size_t)k] * di; im[k] = ei + tc[(size_t)k] * di + ts[(size_t)k] * dr; } }
    void inv(const float *re, const float *im, float *x) const {
        for (int k = 0; k < M; ++k) { const float br = re[M - k], bi = -im[M - k], er = .5f * (re[k] + br), ei = .5f * (im[k] + bi), hr = .5f * (re[k] - br), hi = .5f * (im[k] - bi), dr = hr * tc[(size_t)k] + hi * ts[(size_t)k], di = hi * tc[(size_t)k] - hr * ts[(size_t)k]; const size_t j = (size_t)rev[(size_t)k]; a[j] = er - di; b[j] = -(ei + dr); }
        turn(a.data(), b.data()); const float g = 1.f / (float)M; for (int i = 0; i < M; ++i) { x[2 * i] = a[(size_t)i] * g; x[2 * i + 1] = -b[(size_t)i] * g; } }
};
/* a filter cut into pieces of B samples, as spectra */
struct Spec { int B = 0, parts = 0; std::vector<float> re, im;
    void make(const float *h, int n, int block) { B = block; parts = (n + B - 1) / B; const Fft f(2 * B); re.assign((size_t)parts * (size_t)(B + 1), 0.f); im = re; std::vector<float> x((size_t)(2 * B)); for (int p = 0; p < parts; ++p) { std::fill(x.begin(), x.end(), 0.f); for (int i = 0; i < B && p * B + i < n; ++i) x[(size_t)i] = h[p * B + i]; f.fwd(x.data(), &re[(size_t)p * (size_t)(B + 1)], &im[(size_t)p * (size_t)(B + 1)]); } } };
/* the past of a signal as spectra */
struct Past { int B = 0, parts = 0, at = 0; std::vector<float> re, im, last;
    void prepare(int block, int n) { B = block; parts = n; at = 0; re.assign((size_t)parts * (size_t)(B + 1), 0.f); im = re; last.assign((size_t)(2 * B), 0.f); }
    void clear() { std::fill(re.begin(), re.end(), 0.f); std::fill(im.begin(), im.end(), 0.f); std::fill(last.begin(), last.end(), 0.f); }
    void push(const Fft &f, const float *x) { for (int i = 0; i < B; ++i) { last[(size_t)i] = last[(size_t)(B + i)]; last[(size_t)(B + i)] = x[i]; } at = at == 0 ? parts - 1 : at - 1; f.fwd(last.data(), &re[(size_t)at * (size_t)(B + 1)], &im[(size_t)at * (size_t)(B + 1)]); }
    /* pieces from..to of the filter, added to (r, i) */
    void fold(const Spec &h, int from, int to, float *__restrict r, float *__restrict i) const {
        const int n = B + 1; for (int p = from; p < to && p < h.parts && p < parts; ++p) { int q = at + p; if (q >= parts) q -= parts; const float *__restrict a = &re[(size_t)q * (size_t)n]; const float *__restrict b = &im[(size_t)q * (size_t)n]; const float *__restrict c = &h.re[(size_t)p * (size_t)n]; const float *__restrict d = &h.im[(size_t)p * (size_t)n]; for (int k = 0; k < n; ++k) { r[k] += a[k] * c[k] - b[k] * d[k]; i[k] += a[k] * d[k] + b[k] * c[k]; } } } };
/* one filter of moderate length: what goes in comes out in the same block */
struct Wood { Past past; std::vector<float> r, i, x; void prepare(int B, int parts) { past.prepare(B, parts); r.resize((size_t)B + 1); i = r; x.resize((size_t)(2 * B)); }
    void run(const Fft &f, const Spec &h, const float *in, float *out) { past.push(f, in); std::fill(r.begin(), r.end(), 0.f); std::fill(i.begin(), i.end(), 0.f); past.fold(h, 0, h.parts, r.data(), i.data()); f.inv(r.data(), i.data(), x.data()); for (int k = 0; k < past.B; ++k) out[k] = x[(size_t)(past.B + k)]; } };
}
