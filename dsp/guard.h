/* SPDX-License-Identifier: MPL-2.0
 * The ear's guard at the output (from HEILIGS BLECHLE): it looks 2 ms ahead and only turns down what would be too loud. */
#pragma once
#include <algorithm>
#include <cmath>
#include <utility>
#include <vector>
namespace ss
{
struct Guard {
    std::vector<float> d[2]; int at = 0, count = 0, win = 1920; float now = 1, before = 1, to = 1, g = 1, rel = .0001f, ceil = .7f;
    void prepare(float sr, float ceiling) { d[0].assign((size_t)std::max(8.f, sr * .002f), 0.f); d[1] = d[0]; at = count = 0; win = (int)(sr * .04f); now = before = to = g = 1; rel = 1 - std::exp(-1 / (.30f * sr)); ceil = ceiling; }
    void run(float &l, float &r) {
        const float pk = std::max(std::fabs(l), std::fabs(r)), need = pk > ceil ? ceil / pk : 1.f; now = std::min(now, need); if (++count >= win) { count = 0; before = now; now = need; }
        const float want = std::min(now, before); to = want < to ? want : to + (want - to) * rel; g += (to - g) * .035f;
        std::swap(l, d[0][(size_t)at]); std::swap(r, d[1][(size_t)at]); if (++at >= (int)d[0].size()) at = 0; l *= g; r *= g; }
};
}
