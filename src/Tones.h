/* SPDX-License-Identifier: GPL-3.0-or-later
 * Copyright (C) 2026 swtdr34mz (SAITENSPRUNG) */
/* The recorded tones, unpacked in the background, once for all windows of the plugin (juce::SharedResourcePointer), and only those that are played. */
#pragma once
#include <juce_audio_formats/juce_audio_formats.h>
#include "BinaryData.h"
#include "band.h"
class Tones : private juce::Thread
{
public:
    Tones() : juce::Thread("string tones") {}
    ~Tones() override { signalThreadShouldExit(); notify(); stopThread(6000); }
    void need(int mask) { const int before = wanted.fetch_or(mask); if ((before | mask) != before || !begun.exchange(true)) { const juce::ScopedLock l(lock); if (!isThreadRunning()) startThread(juce::Thread::Priority::normal); notify(); } }
    void ask(int mask) { wanted.fetch_or(mask); }      /* from the audio thread: no lock, the running thread looks for itself */
    bool there() const { return built.load(std::memory_order_acquire); }
    bool ready(int mask) const { if (!there()) return false; for (int i = 0; i < ss::NI; i++) if ((mask >> i & 1) && !tank.in[i].ready.load(std::memory_order_acquire)) return false; return true; }
    bool wait(int mask, int ms) { need(mask); const auto end = juce::Time::getMillisecondCounter() + (juce::uint32)ms; while (!ready(mask) && juce::Time::getMillisecondCounter() < end) juce::Thread::sleep(5); return ready(mask); }
    ss::Tank tank; ss::Rooms rooms;
private:
    void run() override
    {
        if (!there()) { int n = 0; const char *d = BinaryData::getNamedResource("bank_bin", n); if (d == nullptr || !tank.parse(d, (size_t)n)) return; ss::sinc(); rooms.make(); built.store(true, std::memory_order_release); }
        while (!threadShouldExit()) { int todo = -1; const int w = wanted.load(); for (int i = 0; i < ss::NI; i++) if ((w >> i & 1) && !tank.in[i].ready.load()) { todo = i; break; } if (todo < 0) { wait_(); continue; } if (!unpack(todo)) return; }
    }
    void wait_() { juce::Thread::wait(50); }
    bool unpack(int i)
    {
        int size = 0; const char *d = BinaryData::getNamedResource((juce::String(ss::FILE_[i]) + "_ogg").toRawUTF8(), size); if (d == nullptr) return false;
        juce::OggVorbisAudioFormat ogg; std::unique_ptr<juce::AudioFormatReader> r(ogg.createReaderFor(new juce::MemoryInputStream(d, (size_t)size, false), true)); if (r == nullptr) return false;
        const int n = (int)r->lengthInSamples; auto &pcm = tank.in[i].pcm; int need_ = 0; for (auto &t : tank.in[i].t) need_ = juce::jmax(need_, t.at + t.len);
        pcm.assign((size_t)(juce::jmax(n, need_) + 2 * ss::GUARD + 1024), 0); juce::AudioBuffer<float> b((int)r->numChannels, 32768);
        for (int at = 0; at < n; at += 32768) { if (threadShouldExit()) return false; const int c = juce::jmin(32768, n - at); r->read(&b, 0, c, at, true, true); const float *s = b.getReadPointer(0); for (int k = 0; k < c; k++) pcm[(size_t)(ss::GUARD + at + k)] = (int16_t)juce::roundToInt(juce::jlimit(-1.f, 1.f, s[k]) * 32767.f); }
        tank.in[i].ready.store(pcm.data(), std::memory_order_release); return true;
    }
    juce::CriticalSection lock; std::atomic<int> wanted { 0 }; std::atomic<bool> begun { false }, built { false };
};
