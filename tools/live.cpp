/* The live engine without a plugin: ./live TONES_DIR BANK EVENTS OUT.f32   events: "t on key vel" "t off key" "t set name value"; prints the load */
#include "../dsp/band.h"
#include <chrono>
#include <cstdio>
#include <fstream>
#include <sstream>
#include <string>
using namespace ss;
static std::vector<char> file(const std::string &p) { std::ifstream f(p, std::ios::binary); return std::vector<char>((std::istreambuf_iterator<char>(f)), std::istreambuf_iterator<char>()); }
int main(int c, char **a) {
    static Tank tank; static Rooms rooms; static Band b; const auto k = file(a[2]); if (!tank.parse(k.data(), k.size())) { std::puts("bank?"); return 1; }
    for (int i = 0; i < NI; ++i) { const auto d = file(std::string(a[1]) + "/" + FILE_[i] + ".s16"); tank.in[i].pcm.resize(d.size() / 2); std::memcpy(tank.in[i].pcm.data(), d.data(), d.size()); tank.in[i].ready = tank.in[i].pcm.data(); }
    rooms.make(); b.prepare(&tank, &rooms); struct E { double t; std::string w; double x = 0, y = 0; std::string n; }; std::vector<E> ev; double end = 0; { std::ifstream f(a[3]); std::string l; while (std::getline(f, l)) { std::istringstream s(l); E e; s >> e.t >> e.w; if (e.w == "set") s >> e.n >> e.x; else s >> e.x >> e.y; ev.push_back(e); end = std::max(end, e.t); } } std::stable_sort(ev.begin(), ev.end(), [](auto &p, auto &q) { return p.t < q.t; });
    std::vector<float> o; float L[Q], R[Q]; size_t at = 0; double worst = 0, sum = 0; const int N = (int)((end + (c > 5 ? std::atof(a[5]) : 3.)) / DT);
    for (int i = 0; i < N; ++i) { const double t = i * (double)DT; while (at < ev.size() && ev[at].t <= t) { const E &e = ev[at++]; if (e.w == "on") b.on((int)e.x, (float)e.y); else if (e.w == "off") b.off((int)e.x); else { const float x = (float)e.x; const std::string &n = e.n; if (n == "inst") b.inst = (int)x; else if (n == "players") b.players = (int)x; else if (n == "legato") b.legato = x > .5f; else if (n == "concert") b.concert = x > .5f; else if (n == "room") b.room = x; else if (n == "bite") b.s.bite = x; else if (n == "hair") b.s.hair = x; else if (n == "place") b.s.place = x; else if (n == "vib") b.s.vib = x; else if (n == "slide") b.s.slide = x; else if (n == "sloppy") b.s.sloppy = x; else if (n == "stroke") b.s.stroke = (int)x; else if (n == "expr") b.expr = x; else if (n == "push") b.push = x; else if (n == "pedal") b.foot(x > .5f); else if (n == "bend") b.bendAll = x; else std::printf("? %s\n", n.c_str()); } }
        const auto t0 = std::chrono::steady_clock::now(); b.render(L, R); const double d = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count(); sum += d; worst = std::max(worst, d); for (int j = 0; j < Q; ++j) { o.push_back(L[j]); o.push_back(R[j]); } }
    std::ofstream f(a[4], std::ios::binary); f.write((const char *)o.data(), (std::streamsize)(o.size() * 4)); double e = 0, pk = 0; for (float x : o) e += x * x, pk = std::max(pk, (double)std::fabs(x)); std::printf("%.1f s, rms %.2f peak %.2f, load %.1f %%, worst block %.2f of its time\n", N * DT, std::sqrt(e / (double)o.size()), pk, 100 * sum / (N * DT), worst / DT); return 0; }
