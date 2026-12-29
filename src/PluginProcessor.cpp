/* SPDX-License-Identifier: GPL-3.0-or-later
 * Copyright (C) 2026 swtdr34mz (SAITENSPRUNG) */
#include "PluginProcessor.h"
#include "PluginEditor.h"
using namespace sp;
namespace { constexpr int RING = 8192, TAP = 32, PHASE = 512; }

juce::String sp::shownAs(int p, float v)
{
    const int i = juce::roundToInt(v);
    if (p == INST) return instName(i);
    if (p == STROKE) { const char *n[] = { "ARCO", "SPICCATO", "TREMOLO", "PIZZICATO" }; return n[juce::jlimit(0, 3, i)]; }
    if (p == MODE) return v > .5f ? "ON" : "OFF";
    if (p == MPE) return v > .5f ? "ON" : "OFF";
    if (p == SEATS) return v > .5f ? "CONCERT SEATING" : "MODERN SEATING";
    if (p == PLAYERS) return i <= 1 ? juce::String("1") : i >= 16 ? juce::String("ALL") : juce::String(i);
    if (p == VOL) return (v > .05f ? "+" : "") + juce::String(v, 1) + " dB";
    return juce::String(juce::roundToInt(v * 100));
}
juce::AudioProcessorValueTreeState::ParameterLayout StringsProcessor::layout()
{
    juce::AudioProcessorValueTreeState::ParameterLayout l;
    for (int p = 0; p < NPARAM; p++) {
        auto &d = DEF[p]; const juce::ParameterID id { d.id, 1 }; const auto name = juce::String(d.name).toLowerCase();
        if (isChoice(p)) { juce::StringArray a; for (int i = 0; i <= (int)d.hi; i++) a.add(shownAs(p, (float)i)); l.add(std::make_unique<juce::AudioParameterChoice>(id, name, a, (int)d.def)); continue; }
        l.add(std::make_unique<juce::AudioParameterFloat>(id, name, juce::NormalisableRange<float>(d.lo, d.hi, p == PLAYERS ? 1.f : 0.f), d.def, juce::AudioParameterFloatAttributes()
            .withStringFromValueFunction([p](float v, int) { return shownAs(p, v); })
            .withValueFromStringFunction([p](const juce::String &t) { return p == PLAYERS && t.containsIgnoreCase("all") ? 16.f : t.getFloatValue() * (p == VOL || p == PLAYERS ? 1.f : .01f); })));
    }
    return l;
}
StringsProcessor::StringsProcessor()
    : AudioProcessor(BusesProperties().withOutput("Output", juce::AudioChannelSet::stereo(), true)), apvts(*this, nullptr, "SAITENSPRUNG", layout())
{
    for (int p = 0; p < NPARAM; p++) { params[p] = apvts.getParameter(DEF[p].id); raw[p] = apvts.getRawParameterValue(DEF[p].id); }
}
bool StringsProcessor::isBusesLayoutSupported(const BusesLayout &l) const { auto o = l.getMainOutputChannelSet(); return o == juce::AudioChannelSet::mono() || o == juce::AudioChannelSet::stereo(); }
int StringsProcessor::need() const
{
    const int i = choice(INST), n = juce::jmax(1, choice(PLAYERS)); using namespace ss; static const int SEC[] = { ss::BASS, CELLI, VIOLAS, VIOLINS };
    if (i == sp::ALL) return n == 1 ? 1 << ss::BASS | 1 << ss::CELLO | 1 << ss::VIOLA | 1 << ss::VIOLIN | 1 << VIOLIN2 : (1 << NI) - 1;
    return 1 << i | (n > 1 && i == sp::VIOLIN ? 1 << VIOLIN2 : 0) | (n > 5 ? 1 << SEC[i] : 0);
}
void StringsProcessor::prepareToPlay(double sr, int)
{
    tones->need(need()); made = false; band = std::make_unique<ss::Band>(); band->prepare(&tones->tank, &tones->rooms);      /* all its memory now, none while it plays */ same = std::abs(sr - 48000.0) < .5; stepBy = 48000.0 / sr; for (auto &r : ring) r.assign(RING, 0.f); wrote = 0; readAt = 0;
    const double cut = juce::jmin(1.0, sr / 48000.0) * .94; sincs.assign((PHASE + 1) * TAP, 0.f);
    for (int p = 0; p <= PHASE; p++) { double sum = 0; for (int t = 0; t < TAP; t++) { const double x = t - (TAP / 2 - 1) - (double)p / PHASE, y = juce::MathConstants<double>::pi * x * cut, w = .5 + .5 * std::cos(juce::MathConstants<double>::pi * juce::jlimit(-1.0, 1.0, x / (TAP / 2))); const double v = (std::abs(y) < 1e-9 ? 1.0 : std::sin(y) / y) * w; sincs[(size_t)(p * TAP + t)] = (float)v; sum += v; } for (int t = 0; t < TAP; t++) sincs[(size_t)(p * TAP + t)] /= (float)sum; }
    cc2 = cc11 = 1; wheel = press1 = 0; guard.prepare((float)sr, .74f); vol = juce::Decibels::decibelsToGain(value(VOL), -30.0f); hall = value(HALL); instNow = choice(INST); playersNow = juce::jmax(1, choice(PLAYERS)); strokeNow = choice(STROKE); asleep = 1 << 20;
    setLatencySamples((int)(sr * .002) + (same ? 0 : (int)(TAP / 2 / stepBy))); controls(true);
}
void StringsProcessor::controls(bool now)
{
    auto g = [now](float &a, float b) { a = now ? b : a + (b - a) * .06f; }; auto &b = *band; auto &s = b.s;
    g(s.bite, value(BITE)); g(s.hair, value(HAIR)); g(s.place, value(PLACE)); g(s.vib, value(VIB)); g(s.slide, value(SLIDE)); g(s.sloppy, value(SLOPPY)); g(s.wheel, wheel); g(hall, value(HALL)); g(b.expr, juce::jlimit(0.f, 1.f, cc2 * cc11)); g(b.push, press1);
    b.room = hall; b.legato = value(MODE) > .5f; b.mpe = value(MPE) > .5f; b.concert = value(SEATS) > .5f; s.stroke = strokeNow; static const float G[4] = { .084f, .066f, .058f, .040f }; b.inst = instNow; b.players = playersNow; g(gain, G[b.kind()]);
}
/* 64 more samples of the players */
void StringsProcessor::more(float a, float b)
{
    float L[ss::Q], R[ss::Q]; bool any = band->ns > 0; for (auto &d : band->desk) any |= d.on; if (any) asleep = 0; else if (asleep < 1 << 20) asleep++;
    controls(false); if (!made || asleep > 750 * 6) { std::fill(L, L + ss::Q, 0.f); std::fill(R, R + ss::Q, 0.f); for (int i = 0; i < 4; i++) { shown[i] = 0; for (auto &q : strung[i]) q = 0; } }
    else { band->render(L, R); for (int i = 0; i < 4; i++) { shown[i] = band->show[i]; bows[i] = band->arm[i].at; for (int k = 0; k < 4; k++) strung[i][k] = band->arm[i].string[k]; } }
    for (int i = 0; i < ss::Q; i++) { const float f = gain * (a + (b - a) * (float)i / ss::Q); const auto k = (size_t)((wrote + i) & (RING - 1)); ring[0][k] = L[i] * f; ring[1][k] = R[i] * f; if (!std::isfinite(L[i]) || !std::isfinite(R[i])) { ring[0][k] = ring[1][k] = 0; asleep = -1; } }
    wrote += ss::Q; if (asleep < 0) { band->prepare(&tones->tank, &tones->rooms); asleep = 0; }
}
/* other players, or another stroke: before the block's notes, so that the first one already belongs to it */
void StringsProcessor::choose()
{
    if (!made && tones->there()) { band->prepare(&tones->tank, &tones->rooms); made = true; }
    const int in = choice(INST), n = juce::jmax(1, choice(PLAYERS)); strokeNow = band->s.stroke = choice(STROKE);
    if (in == instNow && n == playersNow) return;
    tones->ask(need()); auto kind = [](int i, int k) { return i < sp::ALL ? (k == 1 ? 0 : k < 6 ? 1 : 2) : k == 1 ? 3 : 4; };
    if (in != instNow || kind(in, n) != kind(instNow, playersNow)) { if (made && asleep == 0) { for (int i = 0; i < 4; i++) more(1 - .25f * (float)i, .75f - .25f * (float)i); band->silence(); for (auto &c : band->solo) c.clear(); for (auto &c : band->bus) c.clear(); band->hall.clear(); } else if (made) band->silence(); }
    instNow = band->inst = in; playersNow = band->players = n;      /* at once: the next note may be in this very block */
}
void StringsProcessor::handle(const juce::MidiMessage &m)
{
    if (!made) return; auto &b = *band; const int ch = juce::jlimit(1, 16, m.getChannel()); const bool own = b.mpe && ch > 1;
    if (m.isNoteOn()) { if (tuning.skips(m.getNoteNumber())) return; b.on(m.getNoteNumber(), m.getFloatVelocity(), ch); }
    else if (m.isNoteOff()) b.off(m.getNoteNumber());
    else if (m.isPitchWheel()) { const float x = (float)(m.getPitchWheelValue() - 8192) / 8192.f; if (own) b.bend[ch & 15] = 48 * x; else b.bendAll = 2 * x; }
    else if (m.isChannelPressure()) { const float x = (float)m.getChannelPressureValue() / 127.f; if (own) b.press[ch & 15] = x; else press1 = x; }
    else if (m.isAftertouch()) press1 = (float)m.getAfterTouchValue() / 127.f;
    else if (m.isAllSoundOff()) b.silence();
    else if (m.isAllNotesOff()) b.allOff();
    else if (m.isController()) { const float x = (float)m.getControllerValue() / 127.f; switch (m.getControllerNumber()) { case 1: wheel = x; break; case 2: cc2 = .05f + 1.05f * x; break; case 11: cc11 = x; break; case 64: b.foot(x >= .5f); break; case 121: b.foot(false); break; default: break; } }
}
void StringsProcessor::processBlock(juce::AudioBuffer<float> &buf, juce::MidiBuffer &midi)
{
    juce::ScopedNoDenormals nd; const int n = buf.getNumSamples(); if (band == nullptr) { buf.clear(); return; } tuning.update(); band->semis = tuning.semis; if (isNonRealtime() && !loaded()) tones->wait(need(), 30000);
    choose(); float *l = buf.getNumChannels() > 0 ? buf.getWritePointer(0) : nullptr, *r = buf.getNumChannels() > 1 ? buf.getWritePointer(1) : nullptr; if (l == nullptr) return; const float to = juce::Decibels::decibelsToGain(value(VOL), -30.0f), kv = 1 - std::exp(-1.f / (.02f * (float)getSampleRate()));
    auto out = [&](int from, int till) {
        for (int i = from; i < till; i++) {
            float x, y; if (same) { const auto k = (juce::int64)readAt; while (wrote <= k) more(); x = ring[0][(size_t)(k & (RING - 1))]; y = ring[1][(size_t)(k & (RING - 1))]; readAt += 1; }
            else { const auto k = (juce::int64)readAt; while (wrote <= k + TAP) more(); const double f = (readAt - (double)k) * PHASE; const int p = (int)f; const float w = (float)(f - p); const float *a = &sincs[(size_t)(p * TAP)], *b = p < PHASE ? a + TAP : a; x = y = 0; for (int t = 0; t < TAP; t++) { const float c = a[t] + w * (b[t] - a[t]); const auto q = (size_t)((k + t) & (RING - 1)); x += c * ring[0][q]; y += c * ring[1][q]; } readAt += stepBy; }
            vol += (to - vol) * kv; x *= vol; y *= vol; guard.run(x, y); auto safe = [](float v) { return v > .9f ? .9f + .07f * std::tanh((v - .9f) / .07f) : v < -.9f ? -.9f + .07f * std::tanh((v + .9f) / .07f) : v; }; x = safe(x); y = safe(y); if (r != nullptr) { l[i] = x; r[i] = y; } else l[i] = .5f * (x + y); } };
    int pos = 0; for (const auto meta : midi) { const int at = juce::jlimit(0, n, meta.samplePosition); if (at > pos) { out(pos, at); pos = at; } if (meta.numBytes > 3) continue; const auto m = meta.getMessage(); if (!midiLearn.handle(m, *this, value(MPE) > .5f && m.getChannel() > 1)) handle(m); }
    if (pos < n) out(pos, n); for (int ch = 2; ch < buf.getNumChannels(); ch++) buf.clear(ch, 0, n);
}
void StringsProcessor::setCurrentProgram(int i)
{
    if (i < 0 || i >= getNumPrograms()) return;
    program = i; setUserName({}); float v[NPARAM]; for (int p = 0; p < NPARAM; p++) v[p] = DEF[p].def; for (auto &s : presets()[(size_t)i].set) v[s.p] = s.v; soundInst = juce::roundToInt(v[INST]);
    for (int p = 0; p < NPARAM; p++) if (ofTheSound(p)) params[p]->setValueNotifyingHost(params[p]->convertTo0to1(v[p])); tones->need(need());
}
void StringsProcessor::getStateInformation(juce::MemoryBlock &dest)
{
    auto st = apvts.copyState(); st.setProperty("uiScale", uiScale, nullptr); st.setProperty("program", program.load(), nullptr); st.setProperty("user", userName(), nullptr); st.setProperty("soundInst", soundInst.load(), nullptr); midiLearn.save(st, *this);
    if (auto x = st.createXml()) copyXmlToBinary(*x, dest);
}
void StringsProcessor::setStateInformation(const void *data, int size)
{
    if (auto x = getXmlFromBinary(data, size)) if (x->hasTagName(apvts.state.getType())) { auto t = juce::ValueTree::fromXml(*x); uiScale = (double)t.getProperty("uiScale", 0.0); program = juce::jlimit(0, getNumPrograms() - 1, (int)t.getProperty("program", 0)); setUserName(t.getProperty("user", "").toString()); soundInst = juce::jlimit(0, NINSTR - 1, (int)t.getProperty("soundInst", (int)DEF[INST].def)); midiLearn.load(t, *this); apvts.replaceState(t); tones->need(need()); }
}
juce::AudioProcessorEditor *StringsProcessor::createEditor() { return new StringsEditor(*this); }
juce::AudioProcessor *JUCE_CALLTYPE createPluginFilter() { return new StringsProcessor(); }
