#ifndef COLOUR_H
#define COLOUR_H

namespace UIColours {
    constexpr const char* APP          = "#1e1f22";
    constexpr const char* PANEL        = "#2b2d31";
    constexpr const char* PANEL_DARK   = "#232428";
    constexpr const char* HOVER        = "#3a3d44";
    constexpr const char* HOVER_HI     = "#4a4e57";
    constexpr const char* TEXT         = "#4d545b";
    constexpr const char* MUTED        = "#8e9297";
    constexpr const char* ACCENT       = "#5865f2";
    constexpr const char* ACCENT_DK    = "#4752c4";
    constexpr const char* CANVAS_BG    = "#16171b";
    constexpr const char* PAPER_SHADOW = "#0a0a0c";
    constexpr const char* GRID         = "#3c3f47";
    constexpr const char* CURSOR       = "#ffffff";
}

namespace UIFonts {
    constexpr const char* FAMILY = "Segoe UI";
    constexpr int SIZE = 9;
    constexpr int SMALL_SIZE = 8;
    constexpr int HEAD_SIZE = 8;
    constexpr bool HEAD_BOLD = true;
}

// RGB representation for individual palette entries.
struct Colour {
    int id;
    int red;
    int green;
    int blue;
};

constexpr Colour PALETTE_DEFAULT[] = {
    { 0,   0,   0,   0}, { 1,  63,  63,  63},
    { 2, 127, 127, 127}, { 3, 191, 191, 191},
    { 4, 255, 255, 255}, { 5, 255, 228, 196},
    { 6, 245, 222, 179}, { 7, 139,  69,  19},
    { 8, 127,   0,   0}, { 9, 255,   0,   0},
    {10, 255,  99,  71}, {11, 255, 127,  39},
    {12, 255, 165,   0}, {13, 255, 215,   0},
    {14, 255, 255,   0}, {15, 181, 230,  29},
    {16,  34, 177,  76}, {17,   0, 100,   0},
    {18,   0, 255, 127}, {19,   0, 255, 255},
    {20,   0, 162, 232}, {21,   0,   0, 255},
    {22,   0,   0, 128}, {23,  63,  72, 204},
    {24, 112, 146, 190}, {25, 163,  73, 164},
    {26, 255,   0, 255}, {27, 255, 105, 180},
    {28, 136,   0,  21}, {29, 195, 195, 195},
    {30, 230, 230, 250}, {31,  64, 224, 208}
};

constexpr int PALETTE_DEFAULT_SIZE =
    sizeof(PALETTE_DEFAULT) / sizeof(PALETTE_DEFAULT[0]);

#endif // COLOUR_H