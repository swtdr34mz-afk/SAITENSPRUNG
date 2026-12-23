/* SPDX-License-Identifier: MPL-2.0
 * Small tools */
#pragma once
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <vector>
namespace ss
{
constexpr float PI = 3.14159265358979f, TAU = 6.28318530717959f;
inline float clampf(float x, float a, float b) { return x < a ? a : x > b ? b : x; }
inline float mtof(float m) { return 440.0f * std::exp2((m - 69.0f) / 12.0f); }
inline float sm(float x) { x = clampf(x, 0, 1); return x * x * (3 - 2 * x); }
struct Rng { uint32_t s = 0x9e3779b9u; float bi() { s ^= s << 13; s ^= s >> 17; s ^= s << 5; return (float)(int32_t)s * (1.0f / 2147483648.0f); } float uni() { return bi() * .5f + .5f; } };
struct Delay {
    std::vector<float> b; uint32_t mask = 0, w = 0;
    void init(int n) { uint32_t k = 16; while ((int)k < n) k <<= 1; b.assign(k, 0.f); mask = k - 1; w = 0; }
    void clear() { std::fill(b.begin(), b.end(), 0.f); }
    void push(float x) { b[w] = x; w = (w + 1) & mask; }
    float tap(int d) const { return b[(w - 1u - (uint32_t)d) & mask]; }
    /* d >= 1: between the samples, third order Lagrange */
    float read(float d) const {
        const int i = (int)d; const float f = d - (float)i, a = tap(i - 1), x = tap(i), y = tap(i + 1), z = tap(i + 2);
        const float f1 = f + 1, f2 = f - 1, f3 = f - 2;
        return -a * f * f2 * f3 * (1 / 6.f) + x * f1 * f2 * f3 * .5f - y * f1 * f * f3 * .5f + z * f1 * f * f2 * (1 / 6.f); }
};
}
