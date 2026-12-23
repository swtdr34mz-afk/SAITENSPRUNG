/* SPDX-License-Identifier: MPL-2.0
 * SAITENSPRUNG - the players. Each one has an instrument with real strings, a bow of real length and two hands that are not
 * machines. A bound note is another finger on the same bow, a far one is another string, and when the bow is used up the
 * player has to turn it round, everybody at another moment. */
#pragma once
#include "string.h"
namespace ss
{
enum { VIOLIN, VIOLA, CELLO, BASS, NINST };
enum { ARCO, SPICCATO, TREMOLO, PIZZ, NART };
static const int OPEN[NINST][4] = {{55, 62, 69, 76}, {48, 55, 62, 69}, {36, 43, 50, 57}, {28, 33, 38, 43}};
static const int LOW[NINST] = {55, 48, 36, 24}, HIGH[NINST] = {103, 93, 84, 67};
constexpr int CB = 32;      /* a hand moves every 32 samples, between them in a straight line */
struct Hands { float vib = .5f, vibHz = 5.0f, life = .5f, attack = .5f, slide = .5f, grit = .5f, tone = .5f, place = .5f; int art = ARCO; bool mute = false; };
struct Who { float late = 0, tune = 0, vibR = 1, vibD = 1, force = 1, place = 1, quick = 1, dyn = 0, bright = 0; };
struct Player {
    static constexpr int NS = 4; Str s[NS]; float kF[NS]{}, kT[NS]{}, kTd[NS]{}, kFd[NS]{}, open[NS]{}, hzOf[NS]{}, ring[NS]{}, sum = 0; float handPos = 3; int cur = 0; bool on = false, gate = false, solo = true; int in = 0, key = 60, bus = 0, strNo = 0, id = 0; uint32_t age = 0; Rng r; Who who; float fs = 96000;
    float vel = .7f, dyn = .7f, late = 0, t = 0, tNote = 0, tRel = 0, dir = 1, v = 0, vd = 0, vNow = 0, fNow = 0, used = 0, lift = 0, turn = 0, turnT = .06f, accT = .05f, crossT = 0, gain = 0, gd = 0, lp = 0, lpA = 1, hair = 0, hair2 = 0, bendTo = 0, vph = 0, vRate = 1, vDep = 1, dV = 0, dF = 0, dP = 0, glideC = 0, glideK = 0, dip = 0, level = 0, over = 0, tremT = 0, reach = 0, bite = 0, peak = 0; int ch = 1; bool turning = false; float pend = -1; int pKey = 0; float pVel = 0;
    void prepare(float f2, int n) { fs = f2; id = n; for (auto &q : s) q.init(fs, 22); r.s = 0x9e3779b9u ^ (uint32_t)(n * 7919 + 13); for (int i = 0; i < 6; ++i) r.bi(); }
    bool wake = false; float dipN = 0;
    float knock = 0, knockK = .99f, knockL = 0, skin = 0, skinTo = 0, tapIn = -1; /* the left hand can be heard: a finger lands on the fingerboard, skin runs along the string, the frog touches the wood */
    void tap(float a) { knock = std::max(knock, a); knockK = std::exp(-1.f / ((.003f + .005f * r.uni()) * (in >= CELLO ? 1.6f : 1.f) * fs)); }
    static int stringFor(int in, int key) { int q = 0; for (int i = 0; i < 4; ++i) if (OPEN[in][i] < key) q = i; return q; }
    /* where a hand would take this key: near to where it is, a wide leap rather on another string, open strings only in passing */
    int choose(int in_, int key_, int last, int leap) const { int b = 0; float best = 1e9f; for (int i = 0; i < 4; ++i) { const float pos = (float)(key_ - OPEN[in_][i]); if (pos < 0 && i > 0) continue; float c = pos == 0 ? 2.2f : .22f * std::fabs(pos - handPos); c += .20f * std::max(0.f, pos - 11) + (last >= 0 && i == last && leap >= 5 ? 3.5f : 0) + (last >= 0 && leap <= 2 && i != last ? 1.2f : 0) + (last >= 0 && std::abs(i - last) > 1 ? .8f : 0); if (c < best) best = c, b = i; } return b; }
    /* the string and where the hair touches it: a high finger brings the bow nearer to the middle of what is left */
    void lay(int k, int key_, int st, const Hands &h) {
        static const float CUT[NINST] = {7200, 5600, 4300, 3000}, RING[NINST] = {.75f, .85f, 1.5f, 2.6f}; const float hz = mtof((float)key_), up = std::max(0, key_ - OPEN[in][st]); Str &q = s[k]; const float bright = std::exp2(.45f * (h.tone - .5f) * 2);
        open[k] = (float)OPEN[in][st]; hzOf[k] = hz; q.material(hz, CUT[in] * bright * (1 + .10f * st), CUT[in] * 1.6f * bright, h.art == PIZZ ? RING[in] * 1.3f * std::exp2(-up / 14.f) : RING[in] * std::exp2(-up / 20.f)); q.beta = clampf((in == BASS ? .095f : .088f) * (1.45f - .9f * h.place) * who.place * std::exp2(std::min(up, 14.f) / 16.f), .055f, .21f); q.tw = .32f; }
    void start(int in_, int key_, float vel_, const Hands &h, bool bound, float lateS) {
        const bool was = on; const int oldKey = key, st0 = strNo;
        if (!was || in_ != in) { for (auto &q : s) q.clear(); cur = 0; for (int q = 0; q < NS; ++q) kF[q] = kFd[q] = ring[q] = 0; sum = 0; handPos = 3; opened(h, in_); vNow = fNow = v = 0; used = .1f + .15f * r.uni(); dir = r.uni() < .5f ? -1.f : 1.f; gain = 0; lp = 0; vph = r.uni(); dV = dF = dP = shade = pace = breath = 0; std::memset(walk, 0, sizeof walk); hair = hair2 = 0; bound = false; }
        in = in_; key = key_; vel = vel_; on = gate = true; late = lateS; t = bound ? t : 0; held = was ? tNote : 0; tNote = 0; tOff = was ? (tRel > 0 ? tRel : 0) : 9; tRel = 0; lift = 0; pend = -1; vRate = 1 + .06f * r.bi(); vDep = 1 + .2f * r.bi() * h.life; reach = solo ? .22f + .30f * r.uni() : .12f + .22f * r.uni(); over = bound ? 0.f : 1.f; tremT = 0;
        const float hz = mtof((float)key); const int leap = std::abs(key - oldKey);
        if (h.art == PIZZ) { bound = false; strNo = choose(in, key, was ? st0 : -1, std::abs(key - oldKey)); for (float &z : kFd) z = 0; cur = strNo; lay(cur, key, strNo, h); s[cur].hush(ring[cur] > 1e-4f ? .08f : 0.f); s[cur].pitch(hz); T0(cur); s[cur].x = 1; pluck(h); return; }
        const bool sing = bound && solo && held > .30f && leap >= 3 && h.art == ARCO && r.uni() < clampf(.25f + 1.3f * h.slide + .04f * (leap - 3), 0, .97f) * (in == BASS ? .30f : in == CELLO ? .6f : 1.f);   /* a singing leap: the finger stays on the string and travels */
        const float there = (float)(key - OPEN[in][st0]); const int st = sing && there > 0 && there < 24 ? st0 : choose(in, key, was ? st0 : -1, leap); const bool slides = sing && st == st0;
        if (bound && st == st0) {      /* another finger, the bow goes on */
            lay(cur, key, st, h); const float slow = std::pow(clampf(262 / hz, .5f, 6.f), .35f), quick = h.attack > .7f ? .75f : 1.f, H = .35f + 1.3f * h.life; const float far = clampf((leap - 2) / 7.f, 0, 1), from = clampf((float)(oldKey - key), -12, 12) * 100 + trav; s[cur].hop(hz, (.004f + .008f * r.uni()) * slow); kT[cur] = s[cur].T;
            /* three ways to the next note, never twice the same: the next finger drops, the hand slides over, or the finger rolls */
            static const float HAND[NINST] = {1.15f, 1.25f, 1.45f, 1.7f}; const float roll = r.uni(); travT = (.007f + .030f * std::pow(r.uni(), 1.8f) * H) * slow * quick * HAND[in]; travA = from * (.15f + .45f * r.uni());
            if (roll < .30f + .35f * far + .4f * h.slide) { travA = from * (.55f + .45f * r.uni()); travT = (.022f + .040f * r.uni() + .030f * far + .09f * h.slide * r.uni()) * slow * quick * HAND[in]; } else if (roll > .82f) { travA = from; travT *= 1.6f; }
            if (!solo) { travT *= 1.3f; } travP = 0; if (slides) { travA = from; travT = (.080f + .017f * leap) * (.75f + .55f * r.uni()) * (.6f + .9f * h.slide) * slow * (in >= CELLO ? 1.25f : 1.f); travP = 1; } else if (leap <= 2 && held > .3f && r.uni() < .6f) { travA = from; travT = (.030f + .055f * r.uni() * r.uni() + .04f * h.slide * r.uni()) * slow * HAND[in]; }
            { const float u = r.uni(); tap((.05f + .34f * u * u) * (.5f + h.life)); } travU = 0; miss = (r.bi() * 15 + (key > oldKey ? -6 : 5)) * H; missT = .045f + .09f * r.uni(); glideC = 0; dip = .10f + .28f * r.uni() + .22f * far; dipG = (1.5f + 6.f * r.uni() * r.uni() + 3 * far); dipT = (.020f + .030f * r.uni()) * slow; if (held < .35f) { const float q = held / .35f; travT *= .30f + .70f * q; miss *= .4f + .6f * q; dipG *= .35f + .65f * q; dip *= .4f + .6f * q; } if (slides) dipG = 3.f + 4.5f * r.uni(), dipT = travT * .55f, dip *= .5f; if (!solo) dipG *= .5f, dip *= .6f; if (r.uni() < .22f * H && used > BOW() * .2f) turnNow(); }
        else {                          /* another string (or a new stroke): the old one rings on by itself */
            { const float u = r.uni(); if (key > OPEN[in][st]) tap((.04f + .26f * u * u) * (.5f + h.life)); } cur = st; if (st != st0) kF[cur] = 0; strNo = st; lay(cur, key, st, h); if (!was || ring[cur] < 1e-4f) { s[cur].pitch(hz); s[cur].x = 1; } else s[cur].hop(hz, .006f); kT[cur] = s[cur].T; wake = h.art == ARCO && (!was || st != st0 || ring[cur] < .01f); glideC = 0; travU = 1; trav = 0; if (bound && solo && held > .3f && leap >= 3 && key > OPEN[in][st] && h.art == ARCO && r.uni() < .35f + .5f * h.slide) { travU = 0; travP = 1; travA = (oldKey > key ? 1.f : -1.f) * (90 + 190 * r.uni()) * (.5f + h.slide); travT = (.06f + .07f * r.uni()) * (in >= CELLO ? 1.3f : 1.f); } miss = r.bi() * 11 * (.35f + 1.3f * h.life); missT = .04f + .08f * r.uni(); dip = bound ? .15f + .2f * r.uni() : 0; dipG = bound ? 1 + 4 * r.uni() : 0; dipT = .02f + .02f * r.uni(); crossT2 = bound ? .012f + .035f * r.uni() : .009f; if (bound) over = .3f; }
        strNo = st; if (key > OPEN[in][st]) handPos += ((float)(key - OPEN[in][st]) - handPos) * .6f; const bool near = was && tOff < .10f; if (!bound) tOff = 9;
        if (!bound) { dir = -dir; if (was) turning = false; used = clampf(used < .3f ? used : BOW() - used, .02f, BOW() * .5f); }
        else if (used > BOW() * (.55f + .25f * r.uni())) turnNow();
        const float per = 1 / hz; accT = clampf(per * (6.f + 6 * r.uni()) * (1.6f - 1.2f * h.attack) / who.quick, .006f, .14f) + (1 - h.attack) * .055f * (1.2f - vel); if (in == BASS && key < 42) accT = std::min(accT, per * (4 + 2 * r.uni())); if (h.art == SPICCATO) accT = clampf(per * 5, .005f, .06f); bite = h.attack * h.attack * (.4f + vel) * 1.1f;
        if (!bound) { const float soft = (1.25f - h.attack) * (1.25f - .55f * vel); openA = h.art == ARCO ? clampf((solo ? 13.f : 17.f) * soft * (.8f + .4f * r.uni()), 0, 22) * (near ? (.35f + .25f * r.uni()) * (solo ? 1.f : .5f) : solo ? 1.f : .8f) : 0; openT = (solo ? .045f : .085f) * (in >= CELLO ? 1.25f : 1.f) * (.75f + .5f * r.uni()) * (1.3f - .5f * h.attack); }
        const float lowR = std::pow(clampf(262 / hz, .4f, 6.f), .3f); if (!bound) { tStroke = 0; rub = (.75f + .5f * r.uni()) * (h.art == ARCO ? 1.f : .7f); rubT = (.024f + .020f * r.uni()) * lowR; } else { rub = std::max(rub, .22f + .25f * r.uni()); rubT = (.012f + .008f * r.uni()) * lowR; }
        arc = (.6f + 2.2f * r.uni()) * h.life * 2; arcT = .18f + .35f * r.uni(); arcD = (.5f + 1.8f * r.uni()) * h.life * 2; }
    /* the strings nobody has touched yet are open and answer softly */
    void opened(const Hands &h, int in_) { const int k0 = in; in = in_; for (int k = 0; k < NS; ++k) { lay(k, OPEN[in][k], k, h); s[k].pitch(hzOf[k]); s[k].x = 1; kT[k] = s[k].T; kTd[k] = 0; s[k].hr.s = r.s ^ (uint32_t)(k * 7717 + 99); } in = k0; }
    void T0(int k) { kT[k] = s[k].T; }
    float BOW() const { static const float L[NINST] = {.62f, .60f, .56f, .52f}; return L[in]; }
    void turnNow() { turning = true; turn = 0; turnT = (.030f + .030f * r.uni()) * (in >= CELLO ? 1.25f : 1.f); }
    void pluck(const Hands &h) {      /* a finger pulls the string aside and lets go: a corner that runs both ways */
        Str &q = s[cur]; const int n = std::max(8, (int)q.T); const float pos = .17f + .05f * r.bi(), a = 1.5f * (.25f + vel); const int dB = std::max(2, (int)(q.beta * n)), dN = n - dB; const int soft = std::max(1, (int)(n * (.060f - .035f * vel) * (1.3f - .5f * h.tone)));
        /* the speed waves of a string let go at `pos`: two boxes. Smoothed by the width of the fingertip */
        std::vector<float> w((size_t)n); for (int i = 0; i < n; ++i) { const float x = (float)i / n; w[(size_t)i] = x < pos ? a * (1 - pos) : -a * pos; } for (int pass = 0; pass < 2; ++pass) { auto c = w; float sum = 0; for (int i = -soft; i <= soft; ++i) sum += c[(size_t)((i + n * 4) % n)]; for (int i = 0; i < n; ++i) { w[(size_t)i] = sum / (2 * soft + 1); sum += c[(size_t)((i + soft + 1) % n)] - c[(size_t)((i - soft + n * 4) % n)]; } }
        for (int i = 0; i < dN; ++i) q.nut.push(w[(size_t)i]); for (int i = 0; i < dB; ++i) q.br.push(-w[(size_t)(dN + i)]); hair = 0; bite = .5f; }
    void stop() { if (gate) { gate = false; tRel = 0; } }
    /* one hand movement: where everything has to be 32 samples from now */
    void hands(const Hands &h, float dynTo, float bendC) {
        const float dt = CB * 2 / fs; t += dt; tNote += dt; tStroke += dt; rub *= std::exp(-dt / rubT); if (!gate) tRel += dt; const float life = h.life; dyn += (clampf(dynTo + who.dyn, .02f, 1.05f) - dyn) * (t < .02f ? 1.f : 1 - std::exp(-dt / .045f));
        int wi = 0; const float calm = in == BASS ? .55f : in == CELLO ? .8f : 1.f;
        /* a hand drifts, it does not tremble: the random walk goes through two soft joints */
        auto wander = [&](float &x, float tau, float amt) { const float k = std::exp(-dt / tau), q = 1 - std::exp(-dt / (tau * .35f)); float *w = walk[wi++]; w[0] = w[0] * k + r.bi() * amt * calm * 1.5f * std::sqrt(3 * (1 - k * k)); w[1] += (w[0] - w[1]) * q; x += (w[1] - x) * q; }; wander(dV, .16f, .075f * (.3f + life)); wander(dF, .22f, .10f * (.3f + life)); wander(dP, .30f, 1.7f * (.3f + life));
        dip *= std::exp(-dt / .022f); glideC *= glideK; miss *= std::exp(-dt / missT); dipG *= std::exp(-dt / dipT); if (travU < 1) { travU = std::min(1.f, travU + dt / travT); trav = travA * (travP > 0 ? 1 - sm(std::pow(travU, 1.25f)) : 1 - sm(travU)); } else trav = 0; static const float ARM[NINST] = {2.6f, 2.4f, 1.35f, 1.1f}, SWAY[NINST] = {.085f, .09f, .17f, .16f}; wander(breath, SWAY[in], (solo ? ARM[in] : 2.6f) * (.25f + 1.2f * life)); wander(shade, .11f, .34f * (.3f + life)); wander(pace, .5f, .07f * (.4f + life)); over *= std::exp(-dt / .07f);
        const float vt = .17f * std::pow(2.6f, dyn) * (in == BASS ? 1.25f : 1.f); float want = vt * (1 + dV) * (1 - dip) * (1 + .22f * over * bite) * (1 - .022f * openA), force = 1; Str &q = s[cur]; for (auto &z : s) z.V0 = .30f * vt;
        if (h.art == TREMOLO) { tremT -= dt; if (tremT <= 0) { dir = -dir; tremT = (.062f + .014f * r.uni()) * (in >= CELLO ? 1.22f : 1.f); } want *= .85f; }
        if (h.art == SPICCATO) { const float len = clampf(5.f / mtof((float)key), .035f, .11f) * (1 + .5f * (1 - vel)); if (tNote > accT + len) gate = false, force = 0, lift = 1; }
        skinTo = travU < 1 && travT > .03f ? .050f * std::sin(PI * travU) * (.4f + h.life) * std::min(1.f, std::fabs(travA) / 300) : 0; if (gate && h.art == ARCO && r.uni() < dt * .22f * (.3f + 1.4f * h.life)) tap(.03f + .13f * r.uni() * r.uni());   /* fingers that wait and touch */
        if (!turning && h.art == ARCO && gate && used > BOW() * (.93f + .05f * who.quick)) turnNow();
        if (turning) { turn += dt; const float u = turn / turnT; if (u > .5f && u - dt / turnT <= .5f) { rub = .6f + .4f * r.uni(); rubT = .022f + .015f * r.uni(); dir = -dir; used = BOW() * .04f; } want *= std::fabs(std::cos(PI * std::min(u, 1.f))) * .85f + .15f; force *= 1 - .18f * std::sin(PI * std::min(u, 1.f)); if (u >= 1) turning = false; }
        if (h.art != PIZZ && tStroke < accT * 1.5f) force *= (in == BASS && key < 42 ? .75f : .40f) + (in == BASS && key < 42 ? .25f : .60f) * sm(tStroke / (accT * 1.5f));
        if (!gate) { const float T = (solo ? .080f : .20f) * (in >= CELLO ? 1.4f : 1.f); const float u = h.art == SPICCATO ? 1.f : sm(tRel / T); want *= 1 - .75f * u; force *= 1 - std::min(1.f, u * 1.3f); }
        used += std::fabs(vNow) * dt * (h.art == ARCO ? .75f - .47f * sm((tNote - .3f) / .8f) : 1.f);   /* on a long note the player saves his bow */ if (wake) { wake = false; const float v0 = vt * (.45f + .15f * vel); if (vNow * dir < v0) vNow = v0 * dir; s[cur].seed(vNow * .85f); kF[cur] = .30f * 2 * vt / (.5f * s[cur].beta); }
        const float goal = want * dir, step = vt * dt / (h.art == TREMOLO ? .018f : turning ? .012f : std::max(.004f, accT)); vd = (vNow + clampf(goal - vNow, -step, step) - vNow) / (CB * 2);
        const float rel = clampf((.42f + .07f * dyn) * (in == BASS ? (key < 40 ? 1.25f : 1.05f) : 1.f) * who.force * (1 + dF) * (1 + .45f * over * bite), .22f, .72f), fmax = 2 * vt * clampf(1 + dV, .6f, 1.4f) / (.5f * q.beta);   /* an arm that slows down also presses less */ const float fTo = h.art == PIZZ ? 0 : rel * fmax * force;
        for (int k = 0; k < NS; ++k) { ring[k] *= .97f; const float to = k == cur ? fTo : 0; const float tau = to > kF[k] ? .004f : k != cur ? crossT2 : .009f; kFd[k] = ((to - kF[k]) * (1 - std::exp(-dt / tau))) / (CB * 2); }
        /* the left hand: vibrato starts when the finger has settled, below the note rather than above it */
        static const float WIDE[NINST] = {20, 15, 13, 6}, RATE[NINST] = {1.03f, .99f, .94f, .84f}; vph += dt * h.vibHz * RATE[in] * vRate * who.vibR * (1 + pace) * (.84f + .16f * sm(tNote / .7f)); if (vph >= 1) { vph -= 1; vRate = 1 + .07f * r.bi() * (.3f + life); vDep = 1 + .30f * r.bi() * (.2f + life); }
        const bool bare = key == OPEN[in][strNo];   /* no finger, no vibrato */
        const float sv = bare ? 0.f : h.art == SPICCATO || h.art == TREMOLO ? .25f : 1.f, vib = h.vib * 2 * WIDE[in] * who.vibD * vDep * sv * sm((tNote - .10f) / (reach * 2)) * (.65f + .5f * dyn) * (gate ? 1 : std::exp(-tRel / .15f)); const float cents = who.tune + dP + bendC + glideC + trav + miss + vib * (std::sin(TAU * vph) + .12f * std::sin(2 * TAU * vph + .5f) - .25f) - 8 * std::exp(-tNote / .03f) * bite;
        q.pitch(hzOf[cur] * std::exp2(cents / 1200)); const float target = q.T; q.T = kT[cur]; for (float &z : kTd) z = 0; kTd[cur] = (target - kT[cur]) / (CB * 2);
        /* strength: the bow does a part of it, the rest is how much of the sound the string gives to the wood */
        openA *= std::exp(-dt / openT); const float swell = h.art == ARCO ? arc * sm(tNote / arcT) - (arc + arcD) * sm((tNote - arcT) / 1.4f) : 0; dipN += (dipG - dipN) * (1 - std::exp(-dt / .010f)); level = -17 + 17 * dyn - openA + swell - dipN + (h.art == ARCO ? breath * sm(tNote / .12f) : 0); const float g = std::pow(10.f, level / 20); gd = (g - gain) / (CB * 2); if (t <= dt * 1.5f && gain == 0) { gain = g * .3f; }
        static const float FA[NINST] = {1050, 800, 640, 480}, FB[NINST] = {3.2f, 3.6f, 3.8f, 3.8f}; const float fc = clampf(FA[in] * std::exp2(FB[in] * dyn + who.bright + shade - .05f * openA - .05f * dipN + (h.tone - .5f) * 1.6f) * (h.art == PIZZ ? .8f : 1.f), 600, 24000); lpA = 1 - std::exp(-TAU * fc / fs);
        if (!gate) { const bool pz = h.art == PIZZ; const float hold = pz ? .02f : solo ? .15f : .20f; const float tail = in >= CELLO ? 1.1f : .55f; damp = tRel > hold ? std::exp(-dt / (pz ? .10f : tRel > hold + (solo ? 2.2f : .35f) ? .08f : solo ? tail : .20f)) : 1; if (tRel > hold + .1f && peak < 6e-4f) damp = std::exp(-dt / .004f); if (tRel > hold && peak < 2e-5f) on = false; } else damp = 1;
        peak *= .94f; }
    /* a section does not move as one: everybody has his own moment */
    float travA = 0, travT = .02f, travU = 1, trav = 0, miss = 0, missT = .06f, dipG = 0, dipT = .02f, shade = 0, crossT2 = .012f, pace = 0;
    float rub = 0, rubT = .03f, rubD = 0, tStroke = 0;                /* the hair on the string before it has found its order */
    float openA = 0, openT = .06f, arc = 0, arcT = .3f, arcD = 0;   /* how a stroke opens, and the small swell inside every note */
    float held = 0, breath = 0, travP = 0; float tOff = 9, walk[6][2]{};
    float qT = -1, qOff = -1, qVel = 0; int qKey = 0, qIn = 0; bool qBound = false;
    void queue(int in_, int k, float v_, bool b, float sec) { qT = std::max(0.f, sec); qIn = in_; qKey = k; qVel = v_; qBound = b; qOff = -1; }  /* (a new note cancels the end of the old one) */
    void prepareVoice() { gate = false; }
    void queueOff(float sec) { qOff = std::max(0.f, sec); }
    bool busy() const { return on || qT >= 0; }
    float damp = 1, ringG = 1;
    static constexpr float GRAIN[NINST] = {.09f, .15f, .14f, .07f};

    /* adds n samples at the double rate */
    void run(float *o, int n, const Hands &h) {
        static const float CLEAN[NINST] = {1, 1.2f, 1.8f, .9f}, AIR[NINST] = {1.3f, 1.1f, 2.0f, 4.0f}; const float grit = (.03f + .16f * h.grit) * CLEAN[in]; float g = gain; if (damp < 1) ringG *= damp; else ringG = 1; const float rg = ringG; const float rubNow = h.art == PIZZ ? 0 : ((solo ? AIR[in] : (in <= VIOLA ? 1.f : .6f) * AIR[in]) + 2.1f * rub * std::exp2(openA * .10f)) * h.grit * 2 * (in == BASS ? .45f : 1.f) * s[cur].V0 * (gate ? 1.f : std::exp(-tRel / .03f)), rough = 1 + 3.f * std::min(1.f, rub); Str &a = s[cur]; const int c = cur; { static const float SCALE[NINST] = {.0022f, .0024f, .0028f, .0034f}; const float k = clampf(std::fabs(vNow) / SCALE[in] / fs, 2e-4f, .02f); for (auto &z : s) { z.fine = grit * rough; z.grainK = k; z.grain = GRAIN[in] * (solo ? std::min(1.f, .22f + hzOf[c] / 185) : 1.4f) * 2 * h.grit / std::sqrt(k / 6); } } int o_[NS], no = 0; for (int k = 0; k < NS; ++k) if (k != c && (kF[k] > 1e-5f || ring[k] > 2e-4f || solo)) o_[no++] = k; const float al = solo ? .007f : 0.f;
        for (int i = 0; i < n; ++i) { vNow += vd; kF[c] += kFd[c]; kT[c] += kTd[c]; a.T = kT[c]; hair += .42f * (r.bi() - hair); hair2 += .02f * (hair - hair2);             const float body = al * sum; float x = a.run(vNow, kF[c], body); ring[c] = std::max(ring[c], std::fabs(x)); for (int q = 0; q < no; ++q) { const int k = o_[q]; kF[k] = std::max(0.f, kF[k] + kFd[k]); const float w = s[k].run(vNow, kF[k], body); ring[k] = std::max(ring[k], std::fabs(w)); x += w; } sum = x; knockL += .035f * (hair - knockL); knock *= knockK; skin += .0008f * (skinTo - skin); x += rubNow * (hair - hair2) + knock * knockL * 9 + skin * (hair - hair2) * 2; g += gd; lp += lpA * (x - lp); const float y = lp * g * rg; o[i] += y; peak = std::max(peak, std::fabs(y)); }
        gain = g; }
};
}
