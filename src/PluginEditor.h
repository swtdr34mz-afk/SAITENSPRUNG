/* SPDX-License-Identifier: GPL-3.0-or-later
 * Copyright (C) 2026 swtdr34mz (SAITENSPRUNG) */
/* The night: double bass, cello, viola and violin close up, one lamp on the left, heavy velvet behind them. What sounds glows out
 * of its f-holes, its bow leaves the hook, its string swings. The front is the belly of an old cello. All parts are rendered 3D models (tools/design), this code only turns, moves and lights them. */
#pragma once
#include "../common/SwtdPicture.h"
#include "PluginProcessor.h"
#include "Pictures.h"
#include "Velvet.h"
#include "SwtdKofi.h"
#include "SwtdHelp.h"
#include "SwtdWelcome.h"
#include "SectionZoom.h"

namespace ss_ui {
class Panel;
class Control : public juce::Component      /* a knob */
{
public:
    Control(Panel &p, int param);
    void paint(juce::Graphics &) override;
    void amber(juce::Graphics &);
    bool hitTest(int, int) override;
    void mouseDown(const juce::MouseEvent &) override;
    void mouseDrag(const juce::MouseEvent &) override;
    void mouseUp(const juce::MouseEvent &) override;
    void mouseDoubleClick(const juce::MouseEvent &) override;
    void mouseWheelMove(const juce::MouseEvent &, const juce::MouseWheelDetails &) override;
    void mouseEnter(const juce::MouseEvent &) override;
    void mouseExit(const juce::MouseEvent &) override;
    const int param; float drawn = -1;
private:
    void wear(int size);
    Panel &panel; float start = 0; bool open = false; const float shade; juce::Image made; int madeFor = 0;
};
class Key : public juce::Component        /* a stroke: a black button, its sign lit from behind */
{
public:
    Key(Panel &p, int which);
    void paint(juce::Graphics &) override;
    bool hitTest(int, int) override;
    void mouseDown(const juce::MouseEvent &) override;
    bool on() const; void tick(float dt); void fit(int size);
    const int which;
private:
    Panel &panel; juce::Image dark, lit; float glow = -1, shown = -1;
};
class Lamp : public juce::Component       /* LEGATO, CONCERT and MPE: a small amber jewel in the rail, its name beside it */
{
public:
    Lamp(Panel &p, int param);
    void paint(juce::Graphics &) override;
    void mouseDown(const juce::MouseEvent &) override;
    void tick(float dt);
    const int param;
private:
    Panel &panel; float glow = -1, shown = -1;
};
class Stage : public juce::Component      /* bass, cello, viola, violin close up before a curtain; what sounds glows, its string swings, its bow moves, rosin rises, the velvet sways */
{
public:
    explicit Stage(Panel &);
    void paint(juce::Graphics &) override;
    void mouseMove(const juce::MouseEvent &) override;
    void mouseExit(const juce::MouseEvent &) override;
    void mouseDown(const juce::MouseEvent &) override;
    void step(float dt);
    void fit(int w, int h);
    static int who(juce::Point<int>);        /* the instrument there; the curtain: all four */
    float light(int i) const { return s[i].l; }
    const velvet::Cloth &curtain() const { return cloth; }
    static constexpr int W = 1500, H = 660, VW = 1000, VH = 440;
private:
    struct State { float l = 0, b = 0, p = 0, swing[4] {}; };
    struct Grain { float x = 0, y = 0, u = 0, v = 0, age = 9, life = 1, r = 1, a = 1; };      /* a speck of rosin */
    juce::Rectangle<float> bowAt(int i, const State &) const, restAt(int i, const State &) const; juce::Rectangle<int> dustAt(int i) const; static juce::Rectangle<int> box(const int *b) { return { b[0], b[1], b[2] - b[0], b[3] - b[1] }; }
    void weave(); Panel &panel; juce::Image velvetNow, front, ahead[2], ember[4], glow[4], strings[4][4], bow[4], rest[4], lip; State s[4], drawn[4]; float wait[4] {}, due = 0, loudNow[4] {}, cloud[4] {}, cloudShown[4] {}; static constexpr int GRAINS = 110; Grain dust[4][GRAINS]; float more[4] {}; juce::Random dice { 5 }; int hover = -1; bool first = true;
    velvet::Cloth cloth; velvet::Sight sight; std::vector<uint8_t> hidden;
};
class Help : public swtd::HelpButton
{
public:
    using swtd::HelpButton::HelpButton;
    void paint(juce::Graphics &) override;
};
class Panel : public juce::Component, private juce::Timer
{
public:
    static constexpr int W = 1500, H = 960;
    explicit Panel(StringsProcessor &);
    void paint(juce::Graphics &) override;
    void paintOverChildren(juce::Graphics &) override;
    void mouseDown(const juce::MouseEvent &) override;
    void step(int dir);
    void askName();
    juce::String at(juce::Point<int>) const;
    juce::String soundName() const { const int in = juce::roundToInt(proc.value(sp::INST)); if (in != proc.soundInst) return sp::instName(in); const auto u = proc.userName(); return u.isNotEmpty() ? u : proc.getProgramName(proc.program); }
    void fit(double scale, double near = 0);     /* near: the size under a section zoom, 0: none */
    static std::vector<szoom::Section> sections();
    void show(int p); void say(const juce::String &t, double ms = 1300);
    void choose(int inst);                  /* the same again: all four, and back */
    void tick(float dt);
    StringsProcessor &proc;
    juce::OwnedArray<Control> controls; juce::OwnedArray<Key> keys; juce::OwnedArray<Lamp> lamps;
    Stage window;
    swtd::KofiButton kofi; Help help { "saitensprung" };
    struct Look { juce::Image back, ring; std::vector<juce::Image> knob; int knobSize = 0; double px = 0; };      /* the front, made for one size */
    const Look &look() const { return zoomed && closer.px > 0 ? closer : plain; }
    juce::Image tag; void repaintDisplay(int p); juce::Typeface::Ptr face;
private:
    static void make(Look &, double s);
    Look plain, closer; bool zoomed = false;
    void timerCallback() override;
    void menu(); void done(bool keep);
    juce::TextEditor entry; int shown = -1, last4 = sp::CELLO; juce::String seen, note; double noteEnd = 0, last = 0;
};
}
class StringsEditor : public juce::AudioProcessorEditor, private juce::Timer
{
public:
    explicit StringsEditor(StringsProcessor &);
    ~StringsEditor() override;
    void paint(juce::Graphics &g) override { g.fillAll(juce::Colour(0xff0b0a0a)); }
    void resized() override;
    void sharp() { stopTimer(); timerCallback(); timerCallback(); }
    ss_ui::Panel panel;
    szoom::Driver zoom;                      /* (after the panel: gone before it) */
    juce::Component *welcomeCard() const { return card.get(); }
private:
    void timerCallback() override;
    std::unique_ptr<swtd::Tips> tips; std::unique_ptr<swtd::ValueEntry> values; std::unique_ptr<welcome::Card> card;
    double wanted() const;
    StringsProcessor &proc; bool ready = false; double nearBefore = 0;
    swtd::SoftWindow softWindow { *this };      /* Windows: drawn in software (SwtdPicture.h) */
    JUCE_DECLARE_NON_COPYABLE_WITH_LEAK_DETECTOR(StringsEditor)
};
