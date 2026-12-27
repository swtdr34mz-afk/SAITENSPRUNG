/* The plugin films itself: film EVENTS OUT.f32 | ffmpeg (raw rgb24, 1500x960, 30 a second)   events as in tools/live.cpp: "t on key vel", "t off key", "t prog n", "t set id value" */
#include "../src/PluginEditor.h"
#include <fstream>
#include <iostream>
#include <sstream>
int main(int argc, char **argv)
{
    if (argc < 3) return 1; juce::ScopedJuceInitialiser_GUI gui; StringsProcessor p; p.setPlayConfigDetails(0, 2, 48000, 1600); p.prepareToPlay(48000, 1600); p.tones->wait(255, 60000); welcome::seen("SAITENSPRUNG");
    struct E { double t; std::string w, n; double x = 0, y = 0; }; std::vector<E> ev; double end = 0; { std::ifstream f(argv[1]); std::string l; while (std::getline(f, l)) { std::istringstream s(l); E e; s >> e.t >> e.w; if (e.w == "set") s >> e.n >> e.x; else s >> e.x >> e.y; ev.push_back(e); end = juce::jmax(end, e.t); } } std::stable_sort(ev.begin(), ev.end(), [](auto &a, auto &b) { return a.t < b.t; });
    std::unique_ptr<juce::AudioProcessorEditor> e(p.createEditor()); auto &ed = dynamic_cast<StringsEditor &>(*e); e->setSize(1500, 960); ed.sharp(); std::ofstream snd(argv[2], std::ios::binary); juce::AudioBuffer<float> b(2, 1600); size_t at = 0; std::vector<uint8_t> row(1500 * 3);
    for (int k = 0; k < (end + 3.5) * 30; k++) {
        juce::MidiBuffer m; const double t = k / 30.0; while (at < ev.size() && ev[at].t < t + 1 / 30.0) { const E &q = ev[at++]; const int s = juce::jlimit(0, 1599, (int)((q.t - t) * 48000)); if (q.w == "on") m.addEvent(juce::MidiMessage::noteOn(1, (int)q.x, (float)q.y), s); else if (q.w == "off") m.addEvent(juce::MidiMessage::noteOff(1, (int)q.x), s); else if (q.w == "prog") p.setCurrentProgram((int)q.x); else for (int i = 0; i < sp::NPARAM; i++) if (q.n == sp::DEF[i].id) p.param(i)->setValueNotifyingHost(p.param(i)->convertTo0to1((float)q.x)); }
        p.processBlock(b, m); for (int i = 0; i < 1600; i++) { const float x[2] = { b.getSample(0, i), b.getSample(1, i) }; snd.write((const char *)x, 8); }
        ed.panel.tick(1.0f / 30); const auto im = e->createComponentSnapshot(e->getLocalBounds(), true, 1.0f).convertedToFormat(juce::Image::RGB); const juce::Image::BitmapData d(im, juce::Image::BitmapData::readOnly); for (int y = 0; y < 960; y++) { for (int x = 0; x < 1500; x++) { const auto c = *(const juce::PixelRGB *)d.getPixelPointer(x, y); row[(size_t)x * 3] = c.getRed(); row[(size_t)x * 3 + 1] = c.getGreen(); row[(size_t)x * 3 + 2] = c.getBlue(); } std::cout.write((const char *)row.data(), (std::streamsize)row.size()); } }
    return 0;
}
