/* SPDX-License-Identifier: GPL-3.0-or-later
 * Copyright (C) 2026 swtdr34mz (SAITENSPRUNG) */
/* The curtain. It hangs like real heavy cloth: every strip is a chain whose tension comes from the weight below it, neighbours pull each
 * other a little, the air slows it down. The sound pushes it from where it comes: a low note with a big, slow hand. What one sees is the
 * rendered velvet, its folds moved sideways and lit again, because velvet shines by the way it faces. */
#pragma once
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <vector>
namespace velvet {
constexpr int GX = 66, GY = 26; constexpr float TALL = 5.2f, TOP = 1.0f, SEEN = 2.75f, WIDE = 6.25f;      /* metres: cloth, above the picture, in the picture; width */
struct Cloth {
    float w[2][GY][GX] {}, v[2][GY][GX] {}; float wind[4][3] {}, aim[4][3] {}, until[4] {}, last[4] {}; uint32_t seed = 77; float still = 0;      /* w[0]: towards us, w[1]: sideways */
    float rnd() { seed ^= seed << 13; seed ^= seed >> 17; seed ^= seed << 5; return (float)(int32_t)seed * (1.f / 2147483648.f); }
    void step(float dt, const float *loud, const float *at, const float *weight) {
        float push[2][GX] {}; for (int i = 0; i < 4; ++i) {
            until[i] -= dt; if (until[i] <= 0) { until[i] = .45f + .5f * std::fabs(rnd()); for (auto &a : aim[i]) a = rnd(); } for (int k = 0; k < 3; ++k) wind[i][k] += (aim[i][k] - wind[i][k]) * std::min(1.f, dt * 2.6f);
            const float l = loud[i], hit = std::max(0.f, l - last[i]) / std::max(dt, 1e-3f); last[i] += (l - last[i]) * std::min(1.f, dt * 9); const float a = 1.35f * weight[i] * (l * (1.5f * wind[i][0] + .35f) + std::min(6.f, hit) * .16f), b = 1.35f * weight[i] * l * 1.5f * wind[i][1];
            for (int x = 0; x < GX; ++x) { const float d = ((float)x / (GX - 1) * WIDE - at[i] * WIDE) / (.55f + .5f * weight[i]), g = std::exp(-d * d); push[0][x] += a * g * (1 + .5f * wind[i][2] * std::sin(d * 3)); push[1][x] += b * g - .5f * a * g * d; } }
        const float dy = TALL / (GY - 1), dx = WIDE / (GX - 1), G = 9.81f; const int n = std::max(1, (int)std::ceil(dt / .0084f)); const float h = dt / (float)n; float most = 0;
        for (int k = 0; k < n; ++k) for (int c = 0; c < 2; ++c) {
            auto &W = w[c]; auto &V = v[c]; for (int y = 1; y < GY; ++y) { const float t0 = G * (TALL - ((float)y - .5f) * dy) / (dy * dy), t1 = y < GY - 1 ? G * (TALL - ((float)y + .5f) * dy) / (dy * dy) : 0, deep = (float)y / (GY - 1), hand = std::sin(3.14159f * std::min(1.f, deep * .95f)); for (int x = 0; x < GX; ++x) { const float s = W[y][x], l = W[y][std::max(0, x - 1)], r = W[y][std::min(GX - 1, x + 1)]; const float a = t0 * (W[y - 1][x] - s) + (y < GY - 1 ? t1 * (W[y + 1][x] - s) : 0) + .55f / (dx * dx) * (l + r - 2 * s) * .35f - 1.05f * V[y][x] + push[c][x] * hand; V[y][x] += h * a; } }
            for (int y = 1; y < GY; ++y) for (int x = 0; x < GX; ++x) { V[y][x] = std::max(-3.f, std::min(3.f, V[y][x])); W[y][x] += h * V[y][x]; most = std::max(most, std::fabs(V[y][x]) + std::fabs(W[y][x]) * .5f); } }
        still = most < .0035f && loud[0] + loud[1] + loud[2] + loud[3] < .01f ? still + dt : 0; if (still > .6f) { std::memset(w, 0, sizeof w); std::memset(v, 0, sizeof v); } }
    bool moves() const { return still <= .6f; }
};
/* the picture of it */
struct Sight {
    int W = 0, H = 0, NW = 0, NH = 0; std::vector<uint8_t> rgb; struct Way { float x, y, z, s; }; std::vector<Way> way; float nap[33][33]; uint8_t gam[1025][256];
    void prepare(const uint8_t *c, int w, int h, const uint8_t *n, int nw, int nh, const float look[24][24]) {      /* c: rgb, n: rg = which way x, y */
        W = w; H = h; NW = nw; NH = nh; rgb.assign(c, c + (size_t)(w * h * 3)); for (int j = 0; j < 33; ++j) for (int i = 0; i < 33; ++i) { const float a = (float)i / 32 * 23, b = std::max(0.f, std::min(23.f, ((float)j / 32 * 2 - 1 + .6f) / 1.2f * 23)); const int x = std::min(22, (int)a), y = std::min(22, (int)b); const float u = a - (float)x, v = b - (float)y; nap[j][i] = (look[y][x] * (1 - u) + look[y][x + 1] * u) * (1 - v) + (look[y + 1][x] * (1 - u) + look[y + 1][x + 1] * u) * v; }
        way.resize((size_t)(nw * nh)); for (size_t k = 0; k < way.size(); ++k) { const float a = (float)n[k * 2] * (2 / 255.f) - 1, b = (float)n[k * 2 + 1] * (2 / 255.f) - 1; way[k] = { a, b, std::sqrt(std::max(.02f, 1 - a * a - b * b)), shine(a, b) }; }
        for (int k = 0; k <= 1024; ++k) { const float g = std::exp(((float)k / 1024 - .5f) * 4.f * .5f); for (int p = 0; p < 256; ++p) gam[k][p] = (uint8_t)std::min(255.f, (float)p * g + .5f); } }
    float shine(float x, float y) const { const float a = std::max(0.f, std::min(31.99f, (x + 1) * 16)), b = std::max(0.f, std::min(31.99f, (y + 1) * 16)); const int i = (int)a, j = (int)b; const float u = a - (float)i, v = b - (float)j; return (nap[j][i] * (1 - u) + nap[j][i + 1] * u) * (1 - v) + (nap[j + 1][i] * (1 - u) + nap[j + 1][i + 1] * u) * v; }
    /* one line of the picture; put(x, r, g, b) */
    template <class F> void line(const Cloth &c, int y, const uint8_t *skip, F put) const {
        const float metre = (float)W / WIDE, gy = (TOP + (float)y / (float)H * SEEN) / TALL * (GY - 1); const int j = std::min(GY - 2, (int)gy); const float v = gy - (float)j, ky = (float)(GY - 1) / TALL, kx = (float)(GX - 1) / WIDE; float D[GX], S[GX], T[GX]; for (int x = 0; x < GX; ++x) { D[x] = c.w[0][j][x] * (1 - v) + c.w[0][j + 1][x] * v; S[x] = c.w[1][j][x] * (1 - v) + c.w[1][j + 1][x] * v; T[x] = (c.w[0][j + 1][x] - c.w[0][j][x]) * ky; }
        const int ny = std::min(NH - 1, y * NH / H); const Way *nl = &way[(size_t)(ny * NW)]; const uint8_t *cl = &rgb[(size_t)(y * W * 3)]; const float ns = (float)NW / (float)W;
        for (int x = 0; x < W; ++x) { if (skip[x]) continue;
            const float gx = (float)x / (float)W * (GX - 1); const int i = std::min(GX - 2, (int)gx); const float u = gx - (float)i; const float side = S[i] * (1 - u) + S[i + 1] * u, a0 = i > 0 ? D[i + 1] - D[i - 1] : D[i + 1] - D[i], a1 = i < GX - 2 ? D[i + 2] - D[i] : D[i + 1] - D[i], sx = .5f * kx * (a0 * (1 - u) + a1 * u), sy = T[i] * (1 - u) + T[i + 1] * u;
            float p = (float)x - side * metre * .55f; p = std::max(0.f, std::min((float)W - 1.01f, p)); const int q = (int)p; const float f = p - (float)q; const Way &m = nl[std::min(NW - 1, (int)(p * ns))]; float b0 = m.x - sx * 2.3f * m.z, b1 = m.y + sy * 1.7f * m.z; const float len = 1.5f - .5f * (b0 * b0 + b1 * b1 + m.z * m.z) > .4f ? 1 / std::sqrt(b0 * b0 + b1 * b1 + m.z * m.z) : .5f; b0 *= len; b1 *= len;
            const float e = std::max(-1.99f, std::min(1.99f, shine(b0, b1) - m.s)); const uint8_t *g = gam[(int)((e * .25f + .5f) * 1024)]; const uint8_t *z = cl + 3 * q; const int k = (int)(f * 256); put(x, g[(z[0] * (256 - k) + z[3] * k) >> 8], g[(z[1] * (256 - k) + z[4] * k) >> 8], g[(z[2] * (256 - k) + z[5] * k) >> 8]); } }
};
}
