/* SPDX-License-Identifier: GPL-3.0-or-later
 * Copyright (C) 2026 swtdr34mz (SAITENSPRUNG) */
#pragma once
#include <juce_audio_processors/juce_audio_processors.h>
#include <atomic>
#include "Tones.h"
#include "guard.h"
#include "SwtdMidiLearn.h"
#include "SwtdTuning.h"

namespace sp {
enum Param { INST, MODE, STROKE, BITE, HAIR, PLACE, VIB, SLIDE, PLAYERS, SLOPPY, HALL, VOL, MPE, SEATS, NPARAM };
enum { BASS, CELLO, VIOLA, VIOLIN, ALL, NINSTR };
juce::String shownAs(int param, float value);
inline const char *instName(int i) { static const char *n[] = { "DOUBLE BASS", "CELLO", "VIOLA", "VIOLIN", "ALL FOUR" }; return n[juce::jlimit(0, 4, i)]; }
inline bool ofTheSound(int p) { return p != VOL && p != MPE && p != SEATS; }
inline bool isChoice(int p) { return p == INST || p == MODE || p == STROKE || p == MPE || p == SEATS; }
struct Def { const char *id, *name; float lo, hi, def; };
inline const Def DEF[NPARAM] = {
    { "inst", "INSTRUMENT", 0, NINSTR - 1, CELLO }, { "mode", "LEGATO", 0, 1, 1 }, { "stroke", "STROKE", 0, 3, 0 },
    { "bite", "BITE", 0, 1, .5f }, { "hair", "HAIR", 0, 1, .5f }, { "place", "PLACE", 0, 1, .5f }, { "vib", "VIBRATO", 0, 1, .5f }, { "slide", "SLIDE", 0, 1, 0 },
    { "players", "PLAYERS", 1, 16, 1 }, { "sloppy", "SLOPPY", 0, 1, .5f }, { "hall", "HALL", 0, 1, .3f }, { "vol", "VOLUME", -30, 12, 0 }, { "mpe", "MPE", 0, 1, 0 }, { "seats", "CONCERT", 0, 1, 0 } };
struct Set { int p; float v; };
struct Preset { const char *name; std::vector<Set> set; };
inline const std::vector<Preset> &presets()
{
    static const std::vector<Preset> p {
        { "INIT", {} },
        { "NIGHT SECTION", { { INST, ALL }, { PLAYERS, 16 }, { MODE, 0 }, { HALL, .55f } } },
        { "STRING QUARTET", { { INST, ALL }, { PLAYERS, 1 }, { MODE, 0 }, { HALL, .42f } } },
        { "LOW CELLO", { { INST, CELLO }, { HAIR, .62f }, { PLACE, .42f }, { VIB, .4f }, { HALL, .36f } } } };
    return p;
}
}
class StringsProcessor : public juce::AudioProcessor, public swtd::MidiLearnHost
{
public:
    swtd::MidiLearn midiLearn;
    swtd::MidiLearn &getMidiLearn() override { return midiLearn; }
    StringsProcessor();
    void prepareToPlay(double, int) override;
    void releaseResources() override {}
    bool isBusesLayoutSupported(const BusesLayout &) const override;
    void processBlock(juce::AudioBuffer<float> &, juce::MidiBuffer &) override;
    using AudioProcessor::processBlock;
    juce::AudioProcessorEditor *createEditor() override;
    bool hasEditor() const override { return true; }
    const juce::String getName() const override { return "SAITENSPRUNG"; }
    bool acceptsMidi() const override { return true; }
    bool producesMidi() const override { return false; }
    bool isMidiEffect() const override { return false; }
    bool supportsMPE() const override { return true; }
    double getTailLengthSeconds() const override { return 6.0; }
    int getNumPrograms() override { return (int)sp::presets().size(); }
    int getCurrentProgram() override { return program; }
    void setCurrentProgram(int) override;
    const juce::String getProgramName(int i) override { return i >= 0 && i < getNumPrograms() ? sp::presets()[(size_t)i].name : ""; }
    void changeProgramName(int, const juce::String &) override {}
    void getStateInformation(juce::MemoryBlock &) override;
    void setStateInformation(const void *, int) override;
    juce::RangedAudioParameter *param(int p) const { return params[p]; }
    float value(int p) const { return raw[p]->load(); }
    int choice(int p) const { return juce::roundToInt(value(p)); }
    float soundOf(int g) const { return shown[g].load(); }      /* how loud bass, cello, viola, violin are, for the picture */
    float bowOf(int g) const { return bows[g].load(); }         /* and where their bows are, -1..1 */
    float stringOf(int g, int k) const { return strung[g][k].load(); }      /* how loud each string is, 0: the lowest */
    int need() const;                                            /* the recordings this sound plays */
    bool loaded() const { return tones->ready(need()); }
    juce::String userName() const { const juce::ScopedLock l(nameLock); return user; }
    void setUserName(const juce::String &n) { const juce::ScopedLock l(nameLock); user = n; }
    float passed() const { return guard.g; }      /* what the guard lets through, 1: everything */
    juce::SharedResourcePointer<Tones> tones;
    double uiScale = 0.0;
    std::atomic<int> program { 0 }, soundInst { sp::CELLO };
    juce::AudioProcessorValueTreeState apvts;
private:
    swtd::Tuning tuning;                                                /* M1CR0 or another MTS-ESP master sets the scale */
    static juce::AudioProcessorValueTreeState::ParameterLayout layout();
    void handle(const juce::MidiMessage &);
    void more(float fadeFrom = 1, float fadeTo = 1); void controls(bool now); void choose();
    std::unique_ptr<ss::Band> band; bool made = false; ss::Guard guard; int instNow = sp::CELLO, playersNow = 1, strokeNow = 0, asleep = 1 << 20;
    /* the players work at 48 kHz; what the host wants is read from their sound with a 32 point filter */
    std::vector<float> ring[2]; juce::int64 wrote = 0; double readAt = 0, stepBy = 1; std::vector<float> sincs; bool same = true;
    float cc2 = 1, cc11 = 1, wheel = 0, press1 = 0, vol = 1, gain = .08f, hall = .3f;
    juce::RangedAudioParameter *params[sp::NPARAM] {}; std::atomic<float> *raw[sp::NPARAM] {}; std::atomic<float> shown[4] {}, bows[4] {}; std::atomic<float> strung[4][4] {};
    juce::CriticalSection nameLock; juce::String user;
    JUCE_DECLARE_NON_COPYABLE_WITH_LEAK_DETECTOR(StringsProcessor)
};
