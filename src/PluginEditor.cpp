/* SPDX-License-Identifier: GPL-3.0-or-later
 * Copyright (C) 2026 swtdr34mz (SAITENSPRUNG) */
#include "PluginEditor.h"
#include "SwtdGesture.h"
#include "WindowSize.h"
#include "UserPresets.h"
#include "TipsText.h"
#include "ManualText.h"
#include "Places.h"
using namespace ss_ui; using namespace sp; using juce::Colour;

/* the layout is that of tools/design/front.py */
namespace {
const Colour AMBER(0xffffbe5c), INK(0xffffd68c), CREAM(0xffd9cdb4);      /* one light for everything that shines: lamplight through old varnish */
constexpr int YK = 826, FRAMES = 96, KNOB = 140, KEY = 150, BOARD = 590, LIP = 70, RING = YK - 70;      /* the front begins at BOARD, its curved edge lies over the stage */
constexpr int rowK[9] = { BITE, HAIR, PLACE, VIB, SLIDE, PLAYERS, SLOPPY, HALL, VOL };
int col(int i) { return juce::roundToInt(75 + 1350.0 / 13 * (i + 0.5)); }
const juce::Rectangle<int> WINDOW(0, 0, 1500, 660), DISPLAY(1107, 676, 298, 32), PREV(1107, 676, 34, 32), NEXT(1371, 676, 34, 32), SAVE(1321, 676, 50, 32), NAME(1141, 676, 180, 32);
/* a square picture made for the screen's pixels, put exactly on them (while the window is being resized it only stretches) */
void exact(juce::Graphics &g, const juce::Image &im, const juce::Component &c)
{
    const float s = g.getInternalContext().getPhysicalPixelScaleFactor(), unit = (float)c.getWidth(); g.setOpacity(1.0f);
    auto snap = [s](int v) { const float at = (float)v * s; return (std::round(at) - at) / s; };
    if (std::abs((float)im.getWidth() - unit * s) < 1.0f) g.drawImageTransformed(im, juce::AffineTransform::scale(1.0f / s).translated(snap(c.getX()), snap(c.getY())));
    else g.drawImageTransformed(im, juce::AffineTransform::scale(unit / (float)im.getWidth()));
}
}

Control::Control(Panel &p, int pr) : param(pr), panel(p), shade(0.95f + 0.10f * (float)((pr * 37 + 11) % 26) / 25.0f) { setMouseCursor(juce::MouseCursor::UpDownResizeCursor); setTitle(DEF[pr].name); }
bool Control::hitTest(int x, int y) { const float c = (float)getWidth() * 0.5f - 7.0f; return juce::Point<float>((float)x, (float)y).getDistanceFrom({ c, c }) < 45.0f; }
/* traces of use, each knob its own: hair-thin scratches and a dull thumb mark on the cap, turning with it; dust in the grip */
void Control::wear(int size)
{
    juce::Graphics g(made); const float s = (float)size / KNOB, c = (float)size * 0.5f - 7 * s, cap = 34.0f * s; juce::Random r(param * 7919 + 13); const float turn = juce::degreesToRadians(drawn * 270.0f - 135.0f);
    { juce::Graphics::ScopedSaveState keep(g); juce::Path round; round.addEllipse(c - cap, c - cap, 2 * cap, 2 * cap); g.reduceClipRegion(round); g.addTransform(juce::AffineTransform::rotation(turn, c, c));
      const float a = r.nextFloat() * 6.28f, d = cap * (0.25f + 0.4f * r.nextFloat()), mx = c + d * std::cos(a), my = c + d * std::sin(a), m = cap * (0.45f + 0.35f * r.nextFloat());
      g.setGradientFill(juce::ColourGradient(Colour(0xff8a7a66).withAlpha(0.05f + 0.07f * r.nextFloat()), mx, my, Colour(0x008a7a66), mx + m, my, true)); g.fillEllipse(mx - m, my - m, 2 * m, 2 * m);
      for (int i = 3 + r.nextInt(5); i > 0; i--) { const float b = r.nextFloat() * 6.28f, e = cap * 0.9f * r.nextFloat(), x = c + e * std::cos(b), y = c + e * std::sin(b), w = r.nextFloat() * 6.28f, l = cap * (0.15f + 0.5f * r.nextFloat()); g.setColour((r.nextInt(3) ? juce::Colours::white : juce::Colours::black).withAlpha(0.05f + 0.10f * r.nextFloat())); g.drawLine(x, y, x + l * std::cos(w), y + l * std::sin(w), 0.55f * s); } }
    for (int i = 4 + r.nextInt(7); i > 0; i--) { const float b = r.nextFloat() * 6.28f + turn, e = (37.0f + 5 * r.nextFloat()) * s, q = (0.35f + 0.4f * r.nextFloat()) * s; g.setColour(Colour(0xffb8ab98).withAlpha(0.16f + 0.2f * r.nextFloat())); g.fillEllipse(c + e * std::cos(b) - q, c + e * std::sin(b) - q, 2 * q, 2 * q); }
}
void Control::paint(juce::Graphics &g)
{
    auto *pr = panel.proc.param(param); const float n = pr->getValue();
    if (!panel.look().knob.empty()) {
        if (!made.isValid() || std::abs(n - drawn) > 1e-5f || madeFor != panel.look().knobSize) {      /* between two pictures of the turn: both, by their share */
            drawn = n; madeFor = panel.look().knobSize; const float p = n * (FRAMES - 1); const int a = juce::jlimit(0, FRAMES - 2, (int)p); const int m = juce::roundToInt((p - (float)a) * 256), u = juce::roundToInt(shade * 256);
            const auto &A = panel.look().knob[(size_t)a], &B = panel.look().knob[(size_t)a + 1];
            made = juce::Image(juce::Image::ARGB, madeFor, madeFor, false, juce::SoftwareImageType());
            { juce::Image::BitmapData o(made, juce::Image::BitmapData::writeOnly), x(A, juce::Image::BitmapData::readOnly), y(B, juce::Image::BitmapData::readOnly);
            for (int r = 0; r < madeFor; r++) { auto *d = o.getLinePointer(r); auto *s = x.getLinePointer(r); auto *t = y.getLinePointer(r);
                for (int c = 0; c < madeFor * 4; c += 4) { const int al = t[c + juce::PixelARGB::indexA]; for (int k = 0; k < 4; k++) { const int v = (s[c + k] * (256 - m) + t[c + k] * m) >> 8; d[c + k] = (uint8_t)(k == juce::PixelARGB::indexA ? v : juce::jmin(al, v * u >> 8)); } } } }
            wear(madeFor); made = pics::finished(made);
        }
        exact(g, made, *this);
    }
    if (panel.proc.midiLearn.isLearning(pr->getParameterIndex())) { const float c = (float)getWidth() * 0.5f - 7; g.setColour(AMBER); g.drawEllipse(c - 49, c - 49, 98, 98, 2.5f); }
}
/* the amber as far as it is turned: drawn by the panel after all knobs, so that no neighbour's shadow falls on it */
void Control::amber(juce::Graphics &g)
{
    const float n = panel.proc.param(param)->getValue();
    if (const auto &ring = panel.look().ring; ring.isValid() && n > 0.002f && g.clipRegionIntersects(getBounds())) {      /* the amber as far as it is turned */
            const float cx = (float)getX() + (float)KNOB * 0.5f - 7, cy = (float)getY() + (float)KNOB * 0.5f - 7, a = juce::degreesToRadians(-136.5f), b = juce::degreesToRadians(n * 270.0f - 135.0f + (n > 0.995f ? 1.5f : 0.0f)); juce::Path pie; pie.addPieSegment(cx - 51.5f, cy - 51.5f, 103, 103, a, b, 0.78f); juce::Graphics::ScopedSaveState keep(g); g.reduceClipRegion(pie); const float u = (float)Panel::W / (float)ring.getWidth(); g.setImageResamplingQuality(juce::Graphics::mediumResamplingQuality); g.setOpacity(1); g.drawImageTransformed(ring, juce::AffineTransform::scale(u).translated(0, (float)RING)); }
}
void Control::mouseEnter(const juce::MouseEvent &) { panel.show(param); }
void Control::mouseExit(const juce::MouseEvent &) { if (!open) panel.show(-1); }
void Control::mouseDown(const juce::MouseEvent &e)
{
    auto *p = panel.proc.param(param);
    if (e.mods.isPopupMenu()) { swtd::MidiLearn::showMenuFor(*this, p); return; }
    if (e.mods.isCommandDown()) return;      /* (typing a value: swtd::ValueEntry) */
    start = p->getValue(); open = true; swtd::gestureBegin(p); panel.show(param);
}
void Control::mouseDrag(const juce::MouseEvent &e)
{
    if (!open) return;
    auto *p = panel.proc.param(param); const float v = juce::jlimit(0.0f, 1.0f, start - (float)e.getDistanceFromDragStartY() / (e.mods.isShiftDown() ? 1100.0f : 240.0f));
    if (std::abs(v - p->getValue()) > 1e-6f) p->setValueNotifyingHost(v);
}
void Control::mouseUp(const juce::MouseEvent &) { if (!open) return; open = false; swtd::gestureEnd(panel.proc.param(param)); if (!isMouseOver()) panel.show(-1); }
void Control::mouseDoubleClick(const juce::MouseEvent &e)
{
    if (e.mods.isPopupMenu()) return;
    auto *p = panel.proc.param(param); swtd::gestureTouch(this, p); p->setValueNotifyingHost(p->getDefaultValue()); start = p->getValue();
}
void Control::mouseWheelMove(const juce::MouseEvent &, const juce::MouseWheelDetails &w)
{
    const int s = swtd::wheelSteps(this, w); if (s == 0) return;
    auto *p = panel.proc.param(param); const float v = juce::jlimit(0.0f, 1.0f, p->getValue() + (float)s * 0.02f); if (std::abs(v - p->getValue()) < 1e-6f) return;
    swtd::gestureTouch(this, p); p->setValueNotifyingHost(v);
}


Key::Key(Panel &p, int w) : which(w), panel(p) { setMouseCursor(juce::MouseCursor::PointingHandCursor); setTitle(shownAs(STROKE, (float)w)); }
bool Key::on() const { return panel.proc.choice(STROKE) == which; }
bool Key::hitTest(int x, int y) { const float c = (float)getWidth() * 0.5f - 7.0f; return juce::Point<float>((float)x, (float)y).getDistanceFrom({ c, c }) < 45.0f; }
/* no two buttons are worn alike: a thumb mark and a few hair-thin scratches, the same ones dark and lit */
void Key::fit(int size)
{
    auto worn = [&](const char *kind) {
        auto m = pics::clear("key" + juce::String(which) + kind + "_png", size, size); juce::Graphics g(m); const float s = (float)size / KEY, c = (float)size * 0.5f - 7 * s, cap = 34.0f * s; juce::Random r(which * 6151 + 29);
        juce::Path round; round.addEllipse(c - cap, c - cap, 2 * cap, 2 * cap); g.reduceClipRegion(round);
        for (int i = 0; i < 2; i++) { const float a = r.nextFloat() * 6.28f, d = cap * (0.2f + 0.45f * r.nextFloat()), x = c + d * std::cos(a), y = c + d * std::sin(a), w = cap * (0.4f + 0.35f * r.nextFloat()); g.setGradientFill(juce::ColourGradient(Colour(0xffa08e76).withAlpha(0.07f + 0.08f * r.nextFloat()), x, y, Colour(0x00a08e76), x + w, y, true)); g.fillEllipse(x - w, y - w, 2 * w, 2 * w); }
        for (int i = 5 + r.nextInt(5); i > 0; i--) { const float b = r.nextFloat() * 6.28f, e = cap * 0.9f * r.nextFloat(), x = c + e * std::cos(b), y = c + e * std::sin(b), w = r.nextFloat() * 6.28f, l = cap * (0.15f + 0.6f * r.nextFloat()); g.setColour((r.nextInt(3) ? juce::Colours::white : juce::Colours::black).withAlpha(0.06f + 0.12f * r.nextFloat())); g.drawLine(x, y, x + l * std::cos(w), y + l * std::sin(w), 0.55f * s); }
        return m; };
    dark = pics::finished(worn("0")); lit = pics::finished(worn("1")); repaint();
}
void Key::tick(float dt) { const float to = on() ? 1.0f : 0.0f; glow = glow < 0 ? to : glow + (to - glow) * juce::jmin(1.0f, dt * 16); if (std::abs(glow - to) < 0.01f) glow = to; if (std::abs(glow - shown) > 0.004f || panel.proc.midiLearn.isLearning(panel.proc.param(STROKE)->getParameterIndex())) repaint(); }
void Key::paint(juce::Graphics &g)
{
    shown = glow; if (dark.isValid()) { exact(g, dark, *this); if (glow > 0) { if (glow < 1) { g.beginTransparencyLayer(glow); exact(g, lit, *this); g.endTransparencyLayer(); } else exact(g, lit, *this); } }
    if (panel.proc.midiLearn.isLearning(panel.proc.param(STROKE)->getParameterIndex())) { const float c = (float)getWidth() * 0.5f - 7; g.setColour(AMBER); g.drawEllipse(c - 49, c - 49, 98, 98, 2.5f); }
}
void Key::mouseDown(const juce::MouseEvent &e)
{
    auto *p = panel.proc.param(STROKE); if (e.mods.isPopupMenu()) { swtd::MidiLearn::showMenuFor(*this, p); return; }
    const float to = p->convertTo0to1((float)which); if (std::abs(to - p->getValue()) > 1e-6f) { swtd::gestureTouch(this, p); p->setValueNotifyingHost(to); } panel.say(shownAs(STROKE, (float)which));
}

Lamp::Lamp(Panel &p, int pr) : param(pr), panel(p) { setMouseCursor(juce::MouseCursor::PointingHandCursor); setTitle(DEF[pr].name); }
void Lamp::tick(float dt) { const float to = panel.proc.value(param) > .5f ? 1.0f : 0.0f; glow = glow < 0 ? to : glow + (to - glow) * juce::jmin(1.0f, dt * 14); if (std::abs(glow - to) < 0.01f) glow = to; if (std::abs(glow - shown) > 0.004f || panel.proc.midiLearn.isLearning(panel.proc.param(param)->getParameterIndex())) repaint(); }
void Lamp::paint(juce::Graphics &g)
{
    shown = glow; const float k = juce::jmax(0.0f, glow), y = (float)getHeight() * 0.5f, x = 26; auto disc = [&](float r, juce::ColourGradient q) { g.setGradientFill(q); g.fillEllipse(x - r, y - r, 2 * r, 2 * r); };
    if (k > 0) { juce::ColourGradient halo(AMBER.withAlpha(0.42f * k), x, y, AMBER.withAlpha(0.0f), x + 24, y, true); halo.addColour(0.38, AMBER.withAlpha(0.30f * k)); halo.addColour(0.65, AMBER.withAlpha(0.09f * k)); disc(24, halo); }
    g.setGradientFill(juce::ColourGradient(Colour(0xffe2b36a), x - 5, y - 8, Colour(0xff3b220c), x + 6, y + 8, false)); g.fillEllipse(x - 9, y - 9, 18, 18); g.setColour(Colour(0xff0a0604)); g.fillEllipse(x - 7, y - 7, 14, 14);      /* the brass ring */
    juce::ColourGradient off(Colour(0xff5a3410), x - 2, y - 3, Colour(0xff1d0f05), x + 6, y + 5, true); disc(6.2f, off);
    if (k > 0) { juce::ColourGradient in(Colour(0xfffff2d6).withAlpha(k), x, y, Colour(0xffe27d1c).withAlpha(0.95f * k), x + 6.2f, y, true); in.addColour(0.5, Colour(0xffffc06a).withAlpha(k)); disc(6.2f, in); }
    juce::ColourGradient gloss(juce::Colours::white.withAlpha(0.55f), x - 2.2f, y - 3, juce::Colours::transparentWhite, x + 0.6f, y - 0.4f, true); g.setGradientFill(gloss); g.fillEllipse(x - 4.6f, y - 5.2f, 5.2f, 4.2f);
    g.setFont(juce::Font(juce::FontOptions(panel.face)).withHeight(18).withExtraKerningFactor(0.14f)); const auto t = getLocalBounds().toFloat().withTrimmedLeft(44); g.setColour(juce::Colours::black.withAlpha(0.6f)); g.drawText(DEF[param].name, t.translated(0.8f, 1.1f), juce::Justification::centredLeft, false); g.setColour(CREAM.interpolatedWith(INK, k).withAlpha(0.72f + 0.28f * k)); g.drawText(DEF[param].name, t, juce::Justification::centredLeft, false);
    if (panel.proc.midiLearn.isLearning(panel.proc.param(param)->getParameterIndex())) { g.setColour(AMBER); g.drawRoundedRectangle(getLocalBounds().toFloat().reduced(1), 6, 2); }
}
void Lamp::mouseDown(const juce::MouseEvent &e)
{
    auto *p = panel.proc.param(param); if (e.mods.isPopupMenu()) { swtd::MidiLearn::showMenuFor(*this, p); return; }
    swtd::gestureTouch(this, p); p->setValueNotifyingHost(p->getValue() > .5f ? 0.0f : 1.0f); panel.say((param == SEATS ? juce::String() : juce::String(DEF[param].name) + "   ") + shownAs(param, panel.proc.value(param)));
}

/* ---- the stage */
Stage::Stage(Panel &p) : panel(p) { setOpaque(true); }
/* what the light adds to the dark picture, as a layer of its own: over the night with full strength it is the lit picture, to the pixel */
static juce::Image layer(const pics::Rgb &a, const pics::Rgb &b, juce::Rectangle<int> r, bool bright)
{
    juce::Image im(juce::Image::ARGB, r.getWidth(), r.getHeight(), true, juce::SoftwareImageType()); juce::Image::BitmapData o(im, juce::Image::BitmapData::writeOnly);
    for (int y = 0; y < r.getHeight(); y++) for (int x = 0; x < r.getWidth(); x++) { const size_t k = (size_t)(((r.getY() + y) * a.w + r.getX() + x) * 3); const uint8_t *p = &a.p[k], *q = &b.p[k]; int al = 0; for (int c = 0; c < 3; c++) { int d = q[c] - p[c]; if (std::abs(d) <= 5 || (bright && d < 0)) d = 0; al = juce::jmax(al, d >= 0 ? (d * 255 + 254 - p[c]) / juce::jmax(1, 255 - p[c]) : (-d * 255 + p[c] - 1) / juce::jmax(1, (int)p[c])); } al = juce::jmin(255, al);
        uint8_t v[3]; for (int c = 0; c < 3; c++) v[c] = (uint8_t)juce::jlimit(0, al, q[c] - (p[c] * (255 - al) + 127) / 255); ((juce::PixelARGB *)o.getPixelPointer(x, y))->setARGB((uint8_t)al, v[0], v[1], v[2]); }
    return pics::finished(im);
}
/* a picture and its transparency from two files, at this size */
static juce::Image cut(const pics::Rgb &c, const pics::Rgb &a, int w, int h)
{
    std::vector<uint8_t> t((size_t)(c.w * c.h * 4)), d((size_t)(w * h * 4)); for (size_t k = 0; k < (size_t)(c.w * c.h); k++) { const int al = a.p[k * 3]; for (size_t i = 0; i < 3; i++) t[k * 4 + i] = (uint8_t)(c.p[k * 3 + i] * al / 255); t[k * 4 + 3] = (uint8_t)al; }
    pics::scale(t.data(), c.w, c.h, c.w * 4, d.data(), w, h, 4); juce::Image im(juce::Image::ARGB, w, h, true, juce::SoftwareImageType()); juce::Image::BitmapData b(im, juce::Image::BitmapData::writeOnly); const uint8_t *q = d.data();
    for (int y = 0; y < h; y++) for (int x = 0; x < w; x++, q += 4) ((juce::PixelARGB *)b.getPixelPointer(x, y))->setARGB(q[3], juce::jmin(q[0], q[3]), juce::jmin(q[1], q[3]), juce::jmin(q[2], q[3])); return im;
}
void Stage::fit(int w, int h)
{
    const auto vel = pics::unpack(pics::load("velvet_jpg")), fc = pics::unpack(pics::load("front_jpg")), fa = pics::unpack(pics::load("front_alpha_png")); const double s_ = (double)w / W; const int K = fc.w / W;
    if (!velvetNow.isValid()) {
        const auto v = pics::sized("velvet_jpg", VW, VH), n = pics::unpack(pics::load("velvet_n_png")); std::vector<uint8_t> nor((size_t)(n.w * n.h * 2)); for (size_t k = 0; k < (size_t)(n.w * n.h); k++) { nor[k * 2] = n.p[k * 3]; nor[k * 2 + 1] = n.p[k * 3 + 1]; } sight.prepare(v.p.data(), VW, VH, nor.data(), n.w, n.h, places::NAP);
        std::vector<uint8_t> a((size_t)(VW * VH)), t((size_t)(VW * VH)); { std::vector<uint8_t> one((size_t)(fa.w * fa.h)); for (size_t k = 0; k < one.size(); k++) one[k] = fa.p[k * 3]; pics::scale(one.data(), fa.w, fa.h, fa.w, a.data(), VW, VH, 1); } hidden.assign((size_t)(VW * VH), 0); for (int y = 2; y < VH - 2; y++) for (int x = 2; x < VW - 2; x++) { bool all = true; for (int j = -2; j <= 2 && all; j += 2) for (int i = -2; i <= 2; i += 2) all &= a[(size_t)((y + j) * VW + x + i)] > 252; hidden[(size_t)(y * VW + x)] = all; }
        velvetNow = juce::Image(juce::Image::RGB, VW, VH, true, juce::SoftwareImageType()); weave(); }
    /* the whole picture at rest, for the layers that lie over it */
    pics::Rgb big; big.w = fc.w; big.h = fc.h; { const auto v = pics::sized("velvet_jpg", fc.w, fc.h); big.p.resize(v.p.size()); for (size_t k = 0; k < (size_t)(fc.w * fc.h); k++) { const int al = fa.p[k * 3]; for (size_t c = 0; c < 3; c++) big.p[k * 3 + c] = (uint8_t)juce::jmin(255, (v.p[k * 3 + c] * (255 - al) + fc.p[k * 3 + c] * al + 127) / 255); } }
    auto small = [&](const pics::Rgb &a) { pics::Rgb r; r.w = w; r.h = h; r.p.resize((size_t)(w * h * 3)); pics::scale(a.p.data(), a.w, a.h, a.w * 3, r.p.data(), w, h, 3); return r; }; const auto dark = small(big);
    auto pixels = [&](const int *b) { const int x = (int)std::floor(b[0] * s_), y = (int)std::floor(b[1] * s_); return juce::Rectangle<int>(x, y, juce::jmin(w, (int)std::ceil(b[2] * s_)) - x, juce::jmin(h, (int)std::ceil(b[3] * s_)) - y); };
    juce::Image out[20]; pics::each(20, [&](int j) {
        if (j >= 18) { const int i = j - 18; const int *b = places::CUT[i]; const auto m = pics::unpack(pics::load("cut" + juce::String(i ? 3 : 1) + "_png")); pics::Rgb c, a; c.w = a.w = m.w; c.h = a.h = m.h; c.p.resize(m.p.size()); a.p.resize(m.p.size()); for (int y = 0; y < m.h; y++) for (int x = 0; x < m.w * 3; x++) { const size_t f = (size_t)(((b[1] * K + y) * fc.w + b[0] * K) * 3 + x), q = (size_t)(y * m.w * 3 + x); c.p[q] = fc.p[f]; a.p[q] = juce::jmin(m.p[q], fa.p[f]); } out[j] = pics::finished(cut(c, a, juce::roundToInt(m.w / K * s_), juce::roundToInt(m.h / K * s_))); return; }
        if (j == 16) { out[j] = pics::finished(cut(fc, fa, w, h)); return; } if (j == 17) { const auto p = pics::unpack(pics::load("panel_jpg")), a = pics::unpack(pics::load("panel_alpha_png")); pics::Rgb c; c.w = a.w; c.h = a.h; c.p.assign(p.p.begin(), p.p.begin() + a.w * a.h * 3); out[j] = pics::finished(cut(c, a, w, juce::roundToInt(LIP * s_))); return; }
        const int i = j & 3, kind = j >> 2; auto paste = [&](pics::Rgb &a, const juce::String &n, const int *b) { const auto part = pics::unpack(pics::load(n)); for (int y = 0; y < part.h && y + b[1] * K < a.h; y++) std::memcpy(&a.p[(size_t)(((b[1] * K + y) * a.w + b[0] * K) * 3)], &part.p[(size_t)(y * part.w * 3)], (size_t)(juce::jmin(part.w, a.w - b[0] * K) * 3)); };
        if (kind == 0) { pics::Rgb a = big; paste(a, "glow" + juce::String(i) + "_jpg", places::GLOW[i]); out[j] = layer(dark, small(a), pixels(places::GLOW[i]), true); pics::Rgb e = big; paste(e, "ember" + juce::String(i) + "_jpg", places::GLOW[i]); ember[i] = layer(dark, small(e), pixels(places::GLOW[i]), true); }
        else if (kind == 1) for (int k = 0; k < 4; k++) { pics::Rgb a = big; paste(a, "str" + juce::String(i) + juce::String(k) + "_jpg", places::STRING[i][k]); strings[i][k] = layer(dark, small(a), pixels(places::STRING[i][k]), false); }
        else { const int *b = kind == 2 ? places::BOW[i] : places::REST[i]; out[j] = pics::finished(pics::clear((kind == 2 ? "bow" : "rest") + juce::String(i) + "_png", juce::jmax(1, juce::roundToInt((b[2] - b[0]) * s_)), juce::jmax(1, juce::roundToInt((b[3] - b[1]) * s_)))); } });
    for (int i = 0; i < 4; i++) { glow[i] = out[i]; bow[i] = out[8 + i]; rest[i] = out[12 + i]; } front = out[16]; lip = out[17]; ahead[0] = out[18]; ahead[1] = out[19]; repaint();
}
/* the velvet as it hangs now; what stands in front of it is left out */
void Stage::weave()
{
    juce::Image::BitmapData o(velvetNow, juce::Image::BitmapData::writeOnly); for (int y = 0; y < VH; y++) { auto *l = o.getLinePointer(y); const int ps = o.pixelStride; const uint8_t *h = &hidden[(size_t)(y * VW)]; sight.line(cloth, y, h, [&](int x, uint8_t r, uint8_t g, uint8_t b) { ((juce::PixelRGB *)(l + x * ps))->setARGB(255, r, g, b); }); }
}
/* who stands there: the ones in front first */
int Stage::who(juce::Point<int> q)
{
    for (int i : { 3, 1, 2, 0 }) { const float u = places::UNIT[i], x = ((float)q.x - places::BRIDGE[i][0]) / u, y = (places::BRIDGE[i][1] - (float)q.y) / u; if (std::abs(x) < 16 && y > 0) return i; const float half = y < -30 ? 103.0f - juce::jmax(0.0f, -y - 95) * 0.5f : y < 65 ? 72.0f : 82.0f; if (std::abs(x) < half && y > -172 && y < (i == 0 ? 225 : 182)) return i; }
    return ALL;
}
void Stage::mouseMove(const juce::MouseEvent &e) { const int h = who(e.getPosition()); setMouseCursor(juce::MouseCursor::PointingHandCursor); if (h != hover) { hover = h; panel.say(instName(h), 900); } }
void Stage::mouseExit(const juce::MouseEvent &) { hover = -1; }
void Stage::mouseDown(const juce::MouseEvent &e) { if (e.mods.isPopupMenu()) { swtd::MidiLearn::showMenuFor(*this, panel.proc.param(INST)); return; } panel.choose(who(e.getPosition())); }
juce::Rectangle<float> Stage::bowAt(int i, const State &q) const { return box(places::BOW[i]).toFloat().translated(q.p * 200, -(1 - q.b) * 22); }
juce::Rectangle<float> Stage::restAt(int i, const State &q) const { return box(places::REST[i]).toFloat().translated(0, -30 * q.b); }
juce::Rectangle<int> Stage::dustAt(int i) const { return juce::Rectangle<int>((int)places::BRIDGE[i][0] - 120, (int)places::BOWY[i] - 210, 270, 226).getIntersection(getLocalBounds()); }
void Stage::step(float dt)
{
    due += dt; if (due < 0.031f && !first) return; dt = juce::jmin(due, 0.06f); due = 0; const int inst = panel.proc.choice(INST), stroke = panel.proc.choice(STROKE); bool all = first;
    for (int i = 0; i < 4; i++) loudNow[i] = juce::jlimit(0.0f, 1.0f, std::pow(panel.proc.soundOf(i) * 0.55f, 0.6f));
    { static const float AT[4] = { .15f, .40f, .66f, .87f }, HEAVY[4] = { 1.35f, 1.0f, .62f, .48f }; cloth.step(dt, loudNow, AT, HEAVY); if (cloth.moves() || first) { weave(); all = true; } }
    for (int i = 0; i < 4; i++) {
        auto &q = s[i]; const float loud = loudNow[i]; const bool mine = inst == i || inst == ALL, sounds = loud > 0.02f; const float to = juce::jmax(loud, mine ? 0.11f : hover == i || hover == ALL ? 0.06f : 0.0f);
        q.l += (to - q.l) * juce::jmin(1.0f, dt * (to > q.l ? 16.0f : 5.0f)); if (std::abs(q.l - to) < 0.003f) q.l = to;
        for (int k = 0; k < 4; k++) { const float one = std::pow(juce::jmax(0.0f, panel.proc.stringOf(i, k)) * 0.55f, 0.6f), sw = one > 0.04f ? juce::jmin(1.0f, 0.25f + one) : 0; q.swing[k] += (sw - q.swing[k]) * juce::jmin(1.0f, dt * (sw > q.swing[k] ? 22.0f : 5.0f)); if (q.swing[k] < 0.02f) q.swing[k] = 0; }
        wait[i] = sounds && stroke != 3 ? 0.9f : juce::jmax(0.0f, wait[i] - dt); const float up = wait[i] > 0 ? 1.0f : 0.0f; q.b = juce::jlimit(0.0f, 1.0f, q.b + (up > 0 ? dt * 7.0f : -dt * 2.2f)); if (up > 0 && sounds) { float at = panel.proc.bowOf(i) * 0.8f; if (stroke == 2) at += 0.035f * std::sin((float)juce::Time::getMillisecondCounterHiRes() * 0.075f + (float)i); q.p += (at - q.p) * juce::jmin(1.0f, dt * 14); }
        /* rosin: rubbed off where hair and string meet, it rises in the warm light and drifts away */
        const bool rubs = sounds && stroke != 3 && q.b > 0.8f; more[i] += rubs ? dt * (8 + 46 * loud * loud) : 0;  bool alive = false;
        for (auto &d : dust[i]) { if (d.age >= d.life) { if (more[i] < 1) continue; more[i] -= 1; int k = dice.nextInt(4); for (int n = 0; n < 4 && q.swing[k] < 0.15f; n++) k = (k + 1) & 3; d.x = places::UNDER[i][k] + dice.nextFloat() * 9 - 4.5f; d.y = places::BOWY[i] - 2 - dice.nextFloat() * 5; d.u = (dice.nextFloat() - 0.42f) * 26; d.v = -14 - 46 * dice.nextFloat() * (0.5f + loud); d.age = 0; d.life = 1.1f + 2.2f * dice.nextFloat(); d.r = 0.50f + 0.75f * dice.nextFloat() * dice.nextFloat(); d.a = 0.40f + 0.60f * dice.nextFloat(); }
            alive = true; d.age += dt; d.u += ((dice.nextFloat() - 0.5f) * 70 + (7 - d.u) * 0.9f) * dt; d.v += (-9 - d.v) * 0.8f * dt; d.x += d.u * dt; d.y += d.v * dt; } if (more[i] > 1) more[i] = 1;
        const float haze = rubs ? loud : 0; cloud[i] += (haze - cloud[i]) * juce::jmin(1.0f, dt * (haze > cloud[i] ? 1.1f : 0.6f)); if (cloud[i] < 0.01f) cloud[i] = 0;
        auto &o = drawn[i]; if (!all) { if (std::abs(q.l - o.l) >= 0.008f || (q.l > 0) != (o.l > 0)) repaint(box(places::GLOW[i])); for (int k = 0; k < 4; k++) if (std::abs(q.swing[k] - o.swing[k]) >= 0.02f || (q.swing[k] > 0) != (o.swing[k] > 0)) repaint(box(places::STRING[i][k])); if ((q.b > 0 || o.b > 0) && (q.b != o.b || std::abs(q.p - o.p) > 0.0008f)) repaint(bowAt(i, q).getUnion(bowAt(i, o)).expanded(2).getSmallestIntegerContainer()); if (q.b != o.b) repaint(restAt(i, q).getUnion(restAt(i, o)).expanded(2).getSmallestIntegerContainer()); if (alive || cloud[i] != cloudShown[i]) repaint(dustAt(i)); }
        o = q; cloudShown[i] = cloud[i]; }
    if (all) repaint(); first = false;
}
void Stage::paint(juce::Graphics &g)
{
    if (!front.isValid()) { g.fillAll(Colour(0xff06090e)); return; }
    const float u = (float)W / (float)front.getWidth(); const auto clip = g.getClipBounds().toFloat(); g.setImageResamplingQuality(juce::Graphics::mediumResamplingQuality); g.setOpacity(1); g.drawImage(velvetNow, getLocalBounds().toFloat());
    for (int i = 0; i < 4; i++) if (drawn[i].b < 1) { const auto r = restAt(i, drawn[i]); if (clip.intersects(r)) { g.setOpacity(1 - drawn[i].b); g.drawImage(rest[i], r); } }      /* the bows hang behind the instruments */
    g.setOpacity(1); g.drawImageTransformed(front, juce::AffineTransform::scale(u));
    auto put = [&](const juce::Image &im, const int *b, float a) { const auto r = box(b).toFloat(); if (a <= 0 || !im.isValid() || !clip.intersects(r)) return; g.setOpacity(juce::jmin(1.0f, a)); g.drawImageTransformed(im, juce::AffineTransform::translation(std::floor((float)b[0] / u), std::floor((float)b[1] / u)).scaled(u)); };
    for (int i : { BASS, VIOLA, CELLO, VIOLIN }) {      /* from the back to the front: a bow passes behind who stands before it */
        const auto &q = drawn[i]; if ((i == CELLO || i == VIOLIN) && (drawn[BASS].b > 0 || drawn[VIOLA].b > 0)) { const int *b = places::CUT[i == VIOLIN]; const auto r = box(b).toFloat(); if (clip.intersects(r)) { g.setOpacity(1); g.drawImage(ahead[i == VIOLIN], r); } }
        for (int k = 0; k < 4; k++) put(strings[i][k], places::STRING[i][k], q.swing[k]); put(ember[i], places::GLOW[i], q.l * 3.2f); put(glow[i], places::GLOW[i], (q.l - 0.22f) / 0.78f);
        if (q.b > 0) { const auto r = bowAt(i, q); if (clip.intersects(r)) { g.setOpacity(q.b); g.drawImage(bow[i], r); } }
        if (!clip.intersects(dustAt(i).toFloat())) continue; const float x = places::UNDER[i][1] + 14, y = places::BOWY[i] - 62; if (cloudShown[i] > 0) { juce::Graphics::ScopedSaveState k(g); g.addTransform(juce::AffineTransform::scale(0.62f, 1.0f, x, y)); juce::ColourGradient c(Colour(0xffffcf96).withAlpha(0.17f * cloudShown[i]), x, y, Colour(0x00ffcf96), x + 105, y, true); c.addColour(0.45, Colour(0xffffcf96).withAlpha(0.075f * cloudShown[i])); g.setGradientFill(c); g.fillEllipse(x - 105, y - 105, 210, 210); }
        for (auto &d : dust[i]) if (d.age < d.life) { const float t = d.age / d.life, a = d.a * juce::jmin(1.0f, d.age * 7) * (1 - t) * (1 - t * 0.4f); g.setColour(Colour(0xffffe2b8).withAlpha(a)); g.fillEllipse(d.x - d.r, d.y - d.r, 2 * d.r, 2 * d.r); } }
    g.setOpacity(1); if (lip.isValid() && clip.getBottom() > BOARD) g.drawImageTransformed(lip, juce::AffineTransform::translation(0, std::round((float)BOARD / u)).scaled(u));
}

Panel::Panel(StringsProcessor &p) : proc(p), window(*this)
{
    setSize(W, H); setOpaque(true);
    { const auto m = pics::data("BarlowSemiBold_ttf"); face = juce::Typeface::createSystemTypefaceFor(m.getData(), m.getSize()); }
    window.setBounds(WINDOW); addAndMakeVisible(window);
    for (int i = 0; i < 4; i++) { auto *k = keys.add(new Key(*this, i)); k->setBounds(col(i) + 7 - KEY / 2, YK + 7 - KEY / 2, KEY, KEY); addAndMakeVisible(k); }
    for (int i = 0; i < 9; i++) { auto *k = controls.add(new Control(*this, rowK[i])); k->setBounds(col(i + 4) + 7 - KNOB / 2, YK + 7 - KNOB / 2, KNOB, KNOB); addAndMakeVisible(k); }
    { auto *a = lamps.add(new Lamp(*this, MODE)); a->setBounds(363, 667, 124, 50); addAndMakeVisible(a); auto *c = lamps.add(new Lamp(*this, SEATS)); c->setBounds(493, 667, 142, 50); addAndMakeVisible(c); auto *b = lamps.add(new Lamp(*this, MPE)); b->setBounds(929, 667, 98, 50); addAndMakeVisible(b); }
    help.withManual(kManual, "SAITENSPRUNG"); help.setBounds(281, 678, 28, 28); addAndMakeVisible(help); kofi.setBounds(315, 678, 28, 28); addAndMakeVisible(kofi);
    tag = pics::load("swtdr34mztag_png");
    entry.setBounds(NAME.reduced(2, 2)); entry.setFont(juce::Font(juce::FontOptions(face)).withHeight(20)); entry.setJustification(juce::Justification::centred); entry.setInputRestrictions(24); entry.setSelectAllWhenFocused(true); entry.setTextToShowWhenEmpty("NAME", AMBER.withAlpha(0.4f));
    entry.setColour(juce::TextEditor::backgroundColourId, Colour(0xff17130a)); entry.setColour(juce::TextEditor::outlineColourId, AMBER.withAlpha(0.5f)); entry.setColour(juce::TextEditor::focusedOutlineColourId, AMBER); entry.setColour(juce::TextEditor::textColourId, INK); entry.setColour(juce::TextEditor::highlightColourId, AMBER.withAlpha(0.35f)); entry.setColour(juce::TextEditor::highlightedTextColourId, juce::Colours::white);
    entry.onReturnKey = [this] { done(true); }; entry.onEscapeKey = [this] { done(false); }; addChildComponent(entry);
    startTimerHz(60);
}
/* a section: the knobs under its name, the name itself is the click */
std::vector<szoom::Section> Panel::sections()
{
    std::vector<szoom::Section> v; const float w = 1350.0f / 13;
    for (auto q : { std::pair<int, int> { 0, 3 }, { 4, 6 }, { 7, 8 }, { 9, 10 }, { 11, 12 } }) {
        const float x = 75 + w * (float)q.first, wide = w * (float)(q.second - q.first + 1);
        v.push_back({ { x + 2, 732, wide - 4, 196 }, juce::Rectangle<float>(x, 737, wide, 26).withSizeKeepingCentre(116, 26) }); }
    return v;
}
void Panel::fit(double s, double near)
{
    auto at = [s](int v) { return juce::jmax(1, juce::roundToInt(v * s)); }; bool changed = zoomed != (near > 0); zoomed = near > 0; near = juce::jmin(near, 2.0);
    if (std::abs(s - plain.px) > 1e-4) { window.fit(at(WINDOW.getWidth()), at(WINDOW.getHeight())); make(plain, s); changed = true; }
    if (zoomed && near <= s) near = s;
    if (zoomed && std::abs(near - closer.px) > 1e-4) { make(closer, near); changed = true; }
    if (changed) { for (auto *k : keys) k->fit(juce::roundToInt(KEY * look().px)); repaint(); }
}
void Panel::paintOverChildren(juce::Graphics &g) { for (auto *c : controls) c->amber(g); }
void Panel::make(Look &l, double s)
{
    auto at = [s](int v) { return juce::jmax(1, juce::roundToInt(v * s)); }; l.px = s; auto &knob = l.knob;
    const int bh = at(H) - juce::roundToInt(BOARD * s); const auto dark = pics::sized("panel_jpg", at(W), bh); l.back = pics::finished(pics::image(dark));
    {   /* the rings, lit: only what the light adds */
        const int y0 = juce::roundToInt((RING - BOARD) * s), rh = at(140); auto lit = dark; const auto r = pics::sized("ring_jpg", at(W), rh); for (int y = 0; y < rh && y0 + y < bh; y++) std::memcpy(&lit.p[(size_t)((y0 + y) * lit.w * 3)], &r.p[(size_t)(y * r.w * 3)], (size_t)(r.w * 3)); l.ring = layer(dark, lit, { 0, y0, at(W), juce::jmin(rh, bh - y0) }, true); }
    const int knobSize = l.knobSize = at(KNOB); knob.clear(); for (int i = 0; i < FRAMES; i++) knob.emplace_back(juce::Image::ARGB, knobSize, knobSize, true, juce::SoftwareImageType());
    const auto sheet = pics::unpack(pics::load("knobs_jpg")), mask = pics::unpack(pics::load("knobs_alpha_png")); const int q = mask.w;
    auto put = [&](const std::vector<uint8_t> &src, int from, juce::Image &to) {      /* RGBA, premultiplied, scaled */
        std::vector<uint8_t> r((size_t)(to.getWidth() * to.getHeight() * 4)); pics::scale(src.data(), from, from, from * 4, r.data(), to.getWidth(), to.getHeight(), 4);
        juce::Image::BitmapData b(to, juce::Image::BitmapData::writeOnly); const uint8_t *c = r.data();
        for (int y = 0; y < to.getHeight(); y++) for (int x = 0; x < to.getWidth(); x++, c += 4) ((juce::PixelARGB *)b.getPixelPointer(x, y))->setARGB(c[3], juce::jmin(c[0], c[3]), juce::jmin(c[1], c[3]), juce::jmin(c[2], c[3]));
    };
    pics::each(FRAMES, [&](int i) {
        std::vector<uint8_t> t((size_t)(q * q * 4)); const int ox = i % 12 * q, oy = i / 12 * q;
        for (int y = 0; y < q; y++) for (int x = 0; x < q; x++) { const uint8_t *c = &sheet.p[(size_t)(((oy + y) * sheet.w + ox + x) * 3)]; uint8_t *o = &t[(size_t)((y * q + x) * 4)]; const int a = mask.p[(size_t)((y * q + x) * 3)]; for (int k = 0; k < 3; k++) o[k] = (uint8_t)(c[k] * a / 255); o[3] = (uint8_t)a; }
        put(t, q, knob[(size_t)i]);
    });
}
void Panel::paint(juce::Graphics &g)
{
    g.fillAll(Colour(0xff050403)); if (const auto &back = look().back; back.isValid()) g.drawImage(back, juce::Rectangle<float>(0, BOARD, W, H - BOARD));
    if (tag.isValid()) { g.setOpacity(0.9f); g.drawImage(tag, juce::Rectangle<float>(86, 680, 158, 24), juce::RectanglePlacement::centred); g.setOpacity(1.0f); }
    const auto r = DISPLAY.toFloat();     const juce::String t = shown >= 0 ? juce::String(DEF[shown].name) + "   " + shownAs(shown, proc.value(shown)) : note.isNotEmpty() ? note : !proc.loaded() ? juce::String("LOADING") : soundName();
    { auto f = juce::Font(juce::FontOptions(face)).withHeight(21).withExtraKerningFactor(0.06f); const float w = juce::GlyphArrangement::getStringWidth(f, t), room = (float)NAME.getWidth() - 8; if (w > room) f = f.withHeight(juce::jmax(12.0f, 21 * room / w)); g.setFont(f); }
    for (int i = 0; i < 8; i++) { const float a = (float)i * juce::MathConstants<float>::pi / 4; g.setColour(AMBER.withAlpha(0.055f)); g.drawText(t, NAME.toFloat().translated(2.2f * std::cos(a), 2.2f * std::sin(a)), juce::Justification::centred, false); }
    g.setColour(INK); g.drawText(t, NAME, juce::Justification::centred, false);
    auto arrow = [&](juce::Rectangle<int> b, float d) { const auto c = b.getCentre().toFloat(); juce::Path p; p.addTriangle(c.x - d * 4, c.y - 7, c.x - d * 4, c.y + 7, c.x + d * 7, c.y); g.setColour(AMBER.withAlpha(0.9f)); g.fillPath(p); };
    arrow(PREV, -1); arrow(NEXT, 1);
    g.setColour(AMBER.withAlpha(0.8f)); g.setFont(juce::Font(juce::FontOptions(face)).withHeight(14).withExtraKerningFactor(0.06f)); g.drawText(entry.isVisible() ? "OK" : "SAVE", SAVE, juce::Justification::centred, false); g.drawRoundedRectangle(SAVE.toFloat().withSizeKeepingCentre(46, 20), 4, 1.0f);
    { juce::Graphics::ScopedSaveState s(g); juce::Path c; c.addRoundedRectangle(r, 4); g.reduceClipRegion(c); g.setGradientFill(juce::ColourGradient(juce::Colours::white.withAlpha(0.10f), r.getX() + 60, r.getY(), juce::Colours::transparentWhite, r.getX() + 90, r.getBottom() + 6, false)); g.fillRect(r); }
}
void Panel::repaintDisplay(int p) { if (p == shown) repaint(DISPLAY); }
void Panel::show(int p) { shown = p; repaint(DISPLAY.expanded(2)); }
void Panel::say(const juce::String &t, double ms) { note = t; noteEnd = juce::Time::getMillisecondCounterHiRes() + ms; repaint(DISPLAY.expanded(2)); }
void Panel::choose(int i)
{
    const int now = proc.choice(INST); if (i == now) i = i == ALL ? last4 : ALL;
    auto *p = proc.param(INST); swtd::gestureTouch(this, p); p->setValueNotifyingHost(p->convertTo0to1((float)i)); say(instName(i));
}
/* the row: the built-in sounds, then the player's own */
void Panel::step(int d)
{
    done(false); const auto own = userpresets::names(); const int f = proc.getNumPrograms(), n = f + own.size(); const auto u = proc.userName(); const int at = u.isNotEmpty() && own.contains(u) ? f + own.indexOf(u) : proc.program.load(), to = (at + d + n) % n;
    if (to < f) proc.setCurrentProgram(to); else userpresets::load(proc, own[to - f]);
}
void Panel::askName() { entry.setText(proc.userName(), false); entry.setVisible(true); entry.grabKeyboardFocus(); repaint(DISPLAY); }
void Panel::done(bool keep)
{
    if (!entry.isVisible()) return;
    const auto t = entry.getText(); if (keep && t.trim().isEmpty()) return;
    entry.setVisible(false); repaint(DISPLAY);
    if (keep) { note = userpresets::save(proc, t, proc.userName()).isNotEmpty() ? "SAVED" : "NOT SAVED"; noteEnd = juce::Time::getMillisecondCounterHiRes() + 1300; }
}
void Panel::menu()
{
    enum { ASK = 1, OVER, DEL, OPEN, FACTORY = 100, OWN = 1000 }; const auto u = proc.userName(); const auto own = userpresets::names(); juce::PopupMenu m;
    for (int i = 0; i < proc.getNumPrograms(); i++) m.addItem(FACTORY + i, proc.getProgramName(i), true, u.isEmpty() && i == proc.program);
    if (!own.isEmpty()) { m.addSectionHeader("YOUR SOUNDS"); for (int i = 0; i < own.size(); i++) m.addItem(OWN + i, own[i], true, own[i] == u); }
    m.addSeparator(); if (u.isNotEmpty()) m.addItem(OVER, "Save \"" + u + "\""); m.addItem(ASK, "Save as..."); if (u.isNotEmpty() && own.contains(u)) { juce::PopupMenu d; d.addItem(DEL, "Yes, delete it"); m.addSubMenu("Delete \"" + u + "\"", d); } m.addItem(OPEN, "Open the folder");
    juce::Component::SafePointer<Panel> me(this);
    m.showMenuAsync(juce::PopupMenu::Options().withTargetComponent(this).withTargetScreenArea(localAreaToGlobal(DISPLAY)), [me, own, u](int r) {
        if (me == nullptr || r == 0) return;
        auto &p = me->proc;
        if (r >= OWN) userpresets::load(p, own[r - OWN]);
        else if (r >= FACTORY) p.setCurrentProgram(r - FACTORY);
        else if (r == ASK) me->askName();
        else if (r == OVER) { me->note = userpresets::save(p, u, u).isNotEmpty() ? "SAVED" : "NOT SAVED"; me->noteEnd = juce::Time::getMillisecondCounterHiRes() + 1300; me->repaint(DISPLAY); }
        else if (r == DEL) { userpresets::file(u).moveToTrash(); p.setCurrentProgram(p.program); }
        else if (r == OPEN) { userpresets::folder().createDirectory(); userpresets::folder().startAsProcess(); }
    });
}
juce::String Panel::at(juce::Point<int> p) const { return SAVE.contains(p) ? "SAVE" : NAME.contains(p) ? "THE DISPLAY" : ""; }
void Panel::mouseDown(const juce::MouseEvent &e)
{
    const auto at = e.getPosition();
    if (SAVE.contains(at)) { if (entry.isVisible()) done(true); else askName(); }
    else if (PREV.contains(at)) step(-1);
    else if (NEXT.contains(at)) step(1);
    else if (DISPLAY.contains(at)) menu();
    else done(false);
}
void Help::paint(juce::Graphics &g)
{
    const auto c = getLocalBounds().toFloat().reduced(1); const bool over = isMouseOver();
    g.setColour(Colour(0xff0b1012).withAlpha(over ? 1.0f : 0.85f)); g.fillEllipse(c); g.setColour(Colour(0xffffbe5c).withAlpha(over ? 1.0f : 0.8f)); g.drawEllipse(c.reduced(0.6f), 1.2f);
    g.setFont(juce::Font(juce::FontOptions(c.getWidth() * 0.68f, juce::Font::bold))); g.drawText("?", c.translated(0, -0.3f), juce::Justification::centred);
}
void Panel::tick(float dt)
{
    if (const int i = proc.choice(INST); i < ALL) last4 = i;
    window.step(dt); for (auto *k : keys) k->tick(dt); for (auto *k : lamps) k->tick(dt);
    for (auto *c : controls) { auto *p = proc.param(c->param); if (std::abs(p->getValue() - c->drawn) > 1e-5f) { c->repaint(); if (c->param == shown) repaint(DISPLAY); } else if (proc.midiLearn.isLearning(p->getParameterIndex())) c->repaint(); }
    if (note.isNotEmpty() && juce::Time::getMillisecondCounterHiRes() > noteEnd) { note = {}; repaint(DISPLAY); }
    if (const auto now = proc.loaded() ? soundName() : juce::String("LOADING"); seen != now) { seen = now; repaint(DISPLAY); }
}
void Panel::timerCallback() { const double now = juce::Time::getMillisecondCounterHiRes(); const float dt = last > 0 ? (float)juce::jlimit(0.001, 0.05, (now - last) * 0.001) : 0.016f; last = now; tick(dt); }

StringsEditor::StringsEditor(StringsProcessor &p) : AudioProcessorEditor(p), panel(p), zoom(*this, panel, Panel::W, Panel::H, Colour(0xffffbe5c), Colour(0xffffbe5c)), proc(p)
{
    addAndMakeVisible(panel); zoom.setSections(Panel::sections());
    setResizable(true, true); setResizeLimits(Panel::W * 2 / 5, Panel::H * 2 / 5, Panel::W * 2, Panel::H * 2); getConstrainer()->setFixedAspectRatio((double)Panel::W / Panel::H);
    const bool kept = proc.uiScale > 0.1; double s = kept ? proc.uiScale : winsize::last(0);
    if (auto *d = juce::Desktop::getInstance().getDisplays().getPrimaryDisplay()) { const auto a = d->userArea; const double part = s > 0.1 ? 0.92 : 0.70, most = juce::jmin(a.getWidth() * part / Panel::W, a.getHeight() * part / Panel::H); s = s > 0.1 ? juce::jmin(s, most) : juce::jmin(1.0, most); }
    if (s <= 0.1) s = 0.8;
    s = juce::jlimit(0.4, 2.0, s); setSize(juce::roundToInt(Panel::W * s), juce::roundToInt(Panel::H * s)); ready = true; sharp();
    tips = std::make_unique<swtd::Tips>(this, "saitensprung", kTips);
    tips->setFinder([this](juce::Component &c, juce::Point<int> at) {
        swtd::Found f; if (auto *k = dynamic_cast<ss_ui::Control *>(&c)) { f.param = proc.param(k->param); f.label = DEF[k->param].name; }
        else if (auto *b = dynamic_cast<ss_ui::Key *>(&c)) f.label = shownAs(STROKE, (float)b->which);
        else if (auto *a = dynamic_cast<ss_ui::Lamp *>(&c)) f.label = DEF[a->param].name;
        else if (&c == &panel.window) f.label = "THE INSTRUMENTS";
        else if (&c == &panel) f.label = panel.at(at);
        return f; });
    values = std::make_unique<swtd::ValueEntry>(this, *tips);
    welcome::firstRun("SAITENSPRUNG", false);
    if (welcome::pending("SAITENSPRUNG")) {
        welcome::Card::Info i; i.plugin = "SAITENSPRUNG"; i.title = "Saitensprung"; i.signature = { "NIGHT SECTION", "STRING QUARTET", "LOW CELLO" }; i.glow = Colour(0xffffbe5c);
        card = std::make_unique<welcome::Card>(i); card->onClose = [me = juce::Component::SafePointer<StringsEditor>(this)] { if (me != nullptr) me->card.reset(); }; addAndMakeVisible(*card); card->setBounds(getLocalBounds());
    }
}
StringsEditor::~StringsEditor() { stopTimer(); if (proc.uiScale > 0.1) winsize::remember(proc.uiScale); }
double StringsEditor::wanted() const
{
    double screen = 1; if (auto *d = juce::Desktop::getInstance().getDisplays().getDisplayForRect(getScreenBounds())) screen = d->scale;
    return juce::jlimit(0.3, 2.5, (double)getWidth() / Panel::W * screen * (double)juce::jmax(0.1f, juce::Component::getApproximateScaleFactorForComponent(this)));
}
void StringsEditor::timerCallback()      /* also when the window moves to a screen with other pixels */
{
    const double s = wanted(), near = zoom.zoomedSection() < 0 ? 0.0 : s * panel.getTransform().mat00 * Panel::W / juce::jmax(1, getWidth());
    if (std::abs(near - nearBefore) < 1e-4) panel.fit(s, near);      /* (under way to a section: wait) */
    nearBefore = near; startTimer(150);
}
void StringsEditor::resized()
{
    const float s = (float)getWidth() / (float)Panel::W; panel.setTopLeftPosition(0, 0); zoom.resized(); if (card != nullptr) card->setBounds(getLocalBounds());
    if (ready) { proc.uiScale = s; startTimer(160); }       /* while it is drawn larger the pictures only stretch */
}
