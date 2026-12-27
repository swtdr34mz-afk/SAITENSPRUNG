/* written by tools/design/assets.py: where each layer lies in the window (1400 x 576) */
#pragma once
namespace places {
static const int GLOW[4][4] = { { 0, 0, 618, 576 }, { 275, 4, 979, 576 }, { 652, 87, 1275, 576 }, { 967, 117, 1400, 576 } };
static const int SWING[4][4] = { { 187, 141, 319, 288 }, { 585, 206, 682, 305 }, { 957, 253, 1037, 333 }, { 1219, 278, 1294, 349 } };
static const int BOW[4][4] = { { 0, 182, 568, 246 }, { 326, 222, 943, 278 }, { 698, 266, 1304, 318 }, { 960, 294, 1400, 342 } };
static const int REST[4][4] = { { 452, 0, 481, 552 }, { 815, 0, 848, 524 }, { 1115, 0, 1140, 504 }, { 1367, 0, 1390, 491 } };
static const float BRIDGE[4][2] = { { 247.9f, 289.0f }, { 634.1f, 306.0f }, { 997.6f, 334.7f }, { 1259.6f, 350.1f } };
}
