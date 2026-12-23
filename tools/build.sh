#!/bin/sh
cd "$(dirname "$0")/.." && g++ -O3 -march=native -ffast-math -fno-finite-math-only -shared -fPIC tools/lib.cpp -o /tmp/ss.so && g++ -O3 -march=native -ffast-math -shared -fPIC tools/raw_c.cpp -o /tmp/raw.so
