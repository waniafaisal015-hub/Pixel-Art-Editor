import tkinter as tk
from tkinter import colorchooser, filedialog, messagebox
from collections import deque
import io
import json
import math
import os
import queue
import threading
import urllib.parse
import urllib.request
from PIL import Image, ImageDraw, ImageEnhance, ImageFont, ImageTk

# ============================================================ DARK THEME
C = {
    "app":           "#1e1f22",
    "ribbon":        "#2b2d31",
    "panel":         "#232428",
    "border":        "#3f4248",
    "text":          "#dbdee1",
    "muted":         "#949ba4",
    "hover":         "#3a3d44",
    "sel":           "#3c4270",
    "sel_border":    "#5865f2",
    "accent":        "#5865f2",
    "accent_dk":     "#4752c4",
    "canvas_bg":     "#16171b",
    "paper":         "#ffffff",
    "paper_shadow":  "#0a0a0c",
    "grid":          "#3c3f47",
    "cursor":        "#5865f2",
    "chat_bg":       "#2b2d31",
    "chat_log":      "#232428",
    "input":         "#1e1f22",
    "green":         "#23a55a",
}

FONT = ("Segoe UI", 9)
FONT_BOLD = ("Segoe UI", 9, "bold")
FONT_SMALL = ("Segoe UI", 8)
FONT_SYMBOL = ("Segoe UI Symbol", 12)

PALETTE_DEFAULT = [
    "#000000", "#7f7f7f", "#880015", "#ed1c24", "#ff7f27", "#fff200", "#22b14c", "#00a2e8",
    "#3f48cc", "#a349a4", "#ffffff", "#c3c3c3", "#b97a57", "#ffaec9", "#ffc90e", "#efe4b0",
    "#b5e61d", "#99d9ea", "#7092be", "#c8bfe7", "#ff00ff", "#40e0d0", "#8b4513", "#006400",
    "#00ff7f", "#00ffff", "#000080", "#f5deb3", "#ffe4c4", "#7f0000", "#ff69b4", "#3c3c3c",
]

TOOLS = [
    ("select",  "⬚", "Select (M)",      "M"),
    ("draw",    "✎", "Pencil (B)",      "B"),
    ("fill",    "🪣", "Fill Bucket (F)", "F"),
    ("text",    "A", "Text Tool (X)",   "X"),
    ("erase",   "⌫", "Eraser (E)",      "E"),
    ("picker",  "💧", "Color Picker (I)","I"),
    ("sticker", "★", "Stickers (K)",    "K"),
]

SHAPES = [
    ("line",     "╱", "Line (L)",      "L"),
    ("rect",     "▭", "Rectangle (R)", "R"),
    ("ellipse",  "◯", "Ellipse (O)",   "O"),
    ("triangle", "△", "Triangle (T)",  "T"),
    ("diamond",  "◇", "Diamond (D)",   "D"),
    ("hexagon",  "⬡", "Hexagon (H)",   "H"),
    ("star",     "☆", "Star (S)",      "S"),
    ("arrow",    "➜", "Arrow (A)",     "A"),
    ("heart",    "♡", "Heart (J)",     "J"),
]

ALL_TOOLS = [(t[0], t[2].split(" (")[0], t[3]) for t in TOOLS] + [(s[0], s[2].split(" (")[0], s[3]) for s in SHAPES]
SHAPE_TOOLS = {s[0] for s in SHAPES}

FONT_FAMILIES = [
    ("Segoe UI", "arial.ttf"),
    ("Consolas", "consola.ttf"),
    ("Times New Roman", "times.ttf"),
    ("Impact", "impact.ttf"),
]

class ToolTip:
    def __init__(self, widget, text):
        self.widget = widget
        self.text = text
        self.tip = None
        widget.bind("<Enter>", self.show, add="+")
        widget.bind("<Leave>", self.hide, add="+")

    def show(self, _=None):
        if self.tip:
            return
        x = self.widget.winfo_rootx() + 10
        y = self.widget.winfo_rooty() + self.widget.winfo_height() + 4
        self.tip = tk.Toplevel(self.widget)
        self.tip.wm_overrideredirect(True)
        self.tip.wm_geometry(f"+{x}+{y}")
        lbl = tk.Label(self.tip, text=self.text, bg="#18191c", fg="#dbdee1",
                       font=FONT_SMALL, padx=6, pady=2, relief="solid", bd=1)
        lbl.pack()

    def hide(self, _=None):
        if self.tip:
            self.tip.destroy()
            self.tip = None

# ============================================================ MATURE STICKERS LIBRARY
STICKER_COLORS = {
    "r": "#e53935", "y": "#ffd600", "k": "#222222", "g": "#43a047",
    "l": "#81c784", "b": "#1e88e5", "c": "#81d4fa", "p": "#f48fb1",
    "o": "#fb8c00", "w": "#ffffff", "n": "#8d6e63", "s": "#90a4ae",
    "d": "#37474f", "gold": "#ffb300",
}
STICKER_SIZE = 16

def _sp_grid():
    return [["."] * STICKER_SIZE for _ in range(STICKER_SIZE)]

def _paint_rect(g, r1, c1, r2, c2, ch):
    for r in range(r1, r2 + 1):
        for c in range(c1, c2 + 1):
            if 0 <= r < STICKER_SIZE and 0 <= c < STICKER_SIZE:
                g[r][c] = ch

def _sp_sword():
    g = _sp_grid()
    for i in range(12):
        g[12 - i][i + 2] = "s"
    g[13][1] = "gold"
    g[11][3] = "gold"
    _paint_rect(g, 13, 1, 14, 2, "n")
    g[14][0] = "gold"
    return g

def _sp_skull():
    g = _sp_grid()
    _paint_rect(g, 3, 4, 9, 11, "w")
    _paint_rect(g, 10, 5, 12, 10, "w")
    g[6][6] = "k"
    g[6][9] = "k"
    _paint_rect(g, 8, 7, 9, 8, "k")
    return g

def _sp_flame():
    g = _sp_grid()
    for r in range(2, 14):
        w = max(1, int(5 * math.sin(r * math.pi / 12)))
        for c in range(7 - w, 8 + w):
            g[r][c] = "o"
    for r in range(6, 13):
        w = max(1, int(2 * math.sin(r * math.pi / 7)))
        for c in range(7 - w, 8 + w):
            g[r][c] = "y"
    return g

def _sp_chest():
    g = _sp_grid()
    _paint_rect(g, 5, 2, 12, 13, "n")
    _paint_rect(g, 5, 2, 7, 13, "gold")
    _paint_rect(g, 8, 7, 10, 8, "k")
    return g

def _sp_crystal():
    g = _sp_grid()
    for r in range(3, 11):
        for c in range(4, 11):
            if abs(7 - c) <= (10 - r) * 0.6:
                g[r][c] = "c"
    _paint_rect(g, 3, 7, 10, 7, "b")
    return g

def _sp_crown():
    g = _sp_grid()
    _paint_rect(g, 9, 3, 12, 12, "gold")
    for c in (3, 7, 11):
        g[7][c] = "gold"
        g[8][c] = "gold"
    g[7][3] = "r"
    g[7][7] = "b"
    g[7][11] = "g"
    return g

def _sp_shield():
    g = _sp_grid()
    for r in range(3, 13):
        width = 5 if r < 10 else 10 - r // 2
        for c in range(7 - width, 8 + width):
            if 0 <= c < STICKER_SIZE:
                g[r][c] = "s"
    _paint_rect(g, 6, 6, 9, 9, "gold")
    return g

def _sp_potion():
    g = _sp_grid()
    _paint_rect(g, 2, 6, 4, 9, "s")
    _paint_rect(g, 5, 4, 13, 11, "p")
    for r in range(7, 12):
        g[r][5] = "w"
    return g

def _outline(g):
    n, m = len(g), len(g[0])
    out = [row[:] for row in g]
    for r in range(n):
        for c in range(m):
            if g[r][c] != ".":
                continue
            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                rr, cc = r + dr, c + dc
                if 0 <= rr < n and 0 <= cc < m and g[rr][cc] != ".":
                    out[r][c] = "k"
                    break
    return out

STICKERS = [
    (name, ["".join(row) for row in _outline(painter())])
    for name, painter in [
        ("Sword", _sp_sword), ("Skull", _sp_skull), ("Flame", _sp_flame),
        ("Chest", _sp_chest), ("Crystal", _sp_crystal), ("Crown", _sp_crown),
        ("Shield", _sp_shield), ("Potion", _sp_potion),
    ]
]
STICKER_MAP = dict(STICKERS)

def draw_sprite_to_canvas(canvas, rows, cell_sz, width, height):
    canvas.delete("all")
    w = max(len(line) for line in rows)
    h = len(rows)
    ox = (width - w * cell_sz) // 2
    oy = (height - h * cell_sz) // 2
    for i, line in enumerate(rows):
        for j, ch in enumerate(line):
            col = STICKER_COLORS.get(ch)
            if col:
                x0 = ox + j * cell_sz
                y0 = oy + i * cell_sz
                canvas.create_rectangle(x0, y0, x0 + cell_sz, y0 + cell_sz, fill=col, outline="")

def sticker_cells(name, r, c, scale):
    rows = STICKER_MAP[name]
    h = len(rows)
    w = max(len(line) for line in rows)
    top = r - (h * scale) // 2
    left = c - (w * scale) // 2
    out = []
    for i, line in enumerate(rows):
        for j, ch in enumerate(line):
            col = STICKER_COLORS.get(ch)
            if not col:
                continue
            for dy in range(scale):
                for dx in range(scale):
                    out.append((top + i * scale + dy, left + j * scale + dx, col))
    return out

# ============================================================ TEMPLATES & ILLUSTRATED COLORING BOOK
TEMPLATES = [
    ("HD Standard (640 x 400)", 400, 640, None),
    ("Medium HD (320 x 200)", 200, 320, None),
    ("Square Sprite (128 x 128)", 128, 128, None),
]

COLORING_PAGES = [
    "Enchanted Cottage",
    "Royal Storybook Castle",
    "Botanical Garden & Butterfly",
    "Friendly Forest Dragon",
    "Steampunk Sky Galleon",
    "Kawaii Moon & Clouds",
    "Underwater Coral Reef",
    "Mandala Blossom",
]

def _build_illustrated_coloring_grid(page, size=360):
    """Renders crisp, detailed coloring-book line art using 2x supersampled PIL vector paths."""
    S = size * 2
    img = Image.new("L", (S, S), 255)
    d = ImageDraw.Draw(img)
    ink = 0
    w_thick = max(4, S // 135)
    w_med = max(3, S // 185)
    w_fine = max(2, S // 260)

    def pt(x, y):
        return (int(round(x * S)), int(round(y * S)))

    def rect(x1, y1, x2, y2, w=w_med, fill=255):
        d.rectangle([pt(x1, y1), pt(x2, y2)], fill=fill, outline=ink, width=w)

    def rrect(x1, y1, x2, y2, rad=0.02, w=w_med, fill=255):
        d.rounded_rectangle([pt(x1, y1), pt(x2, y2)], radius=int(rad * S), fill=fill, outline=ink, width=w)

    def oval(x1, y1, x2, y2, w=w_med, fill=255):
        d.ellipse([pt(x1, y1), pt(x2, y2)], fill=fill, outline=ink, width=w)

    def poly(pts, w=w_med, fill=255):
        d.polygon([pt(x, y) for x, y in pts], fill=fill, outline=ink, width=w)

    def seg(x1, y1, x2, y2, w=w_med):
        d.line([pt(x1, y1), pt(x2, y2)], fill=ink, width=w)

    def curve(pts, w=w_med, closed=False):
        mapped = [pt(x, y) for x, y in pts]
        if closed:
            d.polygon(mapped, outline=ink, width=w)
        else:
            d.line(mapped, fill=ink, width=w, joint="curve")

    def draw_cloud(cx, cy, sc=1.0):
        bumps = [(-0.06, 0.01, 0.045), (-0.025, -0.015, 0.055), (0.025, -0.012, 0.05), (0.065, 0.012, 0.04)]
        for bx, by, r in bumps:
            oval(cx + (bx - r) * sc, cy + (by - r * 0.8) * sc,
                 cx + (bx + r) * sc, cy + (by + r * 0.8) * sc, w=w_med, fill=255)
        # Cover internal overlaps cleanly
        d.ellipse([pt(cx - 0.075 * sc, cy - 0.015 * sc), pt(cx + 0.08 * sc, cy + 0.042 * sc)], fill=255, outline=None)
        seg(cx - 0.078 * sc, cy + 0.042 * sc, cx + 0.082 * sc, cy + 0.042 * sc, w=w_med)

    def draw_star(cx, cy, r_out=0.025, r_in=0.010, pts_n=5):
        pts = []
        for i in range(pts_n * 2):
            ang = -math.pi / 2 + i * math.pi / pts_n
            rad = r_out if i % 2 == 0 else r_in
            pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
        poly(pts, w=w_fine, fill=255)

    def draw_flower(cx, cy, r=0.024):
        for i in range(6):
            ang = i * math.pi / 3
            px, py = cx + r * 0.72 * math.cos(ang), cy + r * 0.72 * math.sin(ang)
            oval(px - r * 0.45, py - r * 0.45, px + r * 0.45, py + r * 0.45, w=w_fine, fill=255)
        oval(cx - r * 0.35, cy - r * 0.35, cx + r * 0.35, cy + r * 0.35, w=w_fine, fill=255)

    # Outer coloring-page border frame
    rect(0.03, 0.03, 0.97, 0.97, w=w_thick, fill=255)
    rect(0.045, 0.045, 0.955, 0.955, w=w_fine, fill=255)

    if page == "Enchanted Cottage":
        # Rolling hills background
        oval(-0.15, 0.62, 0.65, 1.15, w=w_med)
        oval(0.35, 0.58, 1.15, 1.15, w=w_med)
        rect(0.045, 0.84, 0.955, 0.955, w=0, fill=255)
        # Crescent moon & clouds
        oval(0.12, 0.11, 0.24, 0.23, w=w_med)
        d.ellipse([pt(0.15, 0.10), pt(0.26, 0.21)], fill=255, outline=None)
        draw_cloud(0.74, 0.17, 1.15)
        draw_star(0.34, 0.14, 0.018, 0.007)
        draw_star(0.50, 0.12, 0.014, 0.006)
        # Winding stone path
        curve([(0.46, 0.78), (0.42, 0.85), (0.34, 0.91), (0.28, 0.955)], w=w_med)
        curve([(0.56, 0.78), (0.55, 0.85), (0.50, 0.91), (0.47, 0.955)], w=w_med)
        for sx, sy, rx, ry in [(0.48, 0.82, 0.03, 0.012), (0.44, 0.88, 0.038, 0.014), (0.39, 0.93, 0.042, 0.015)]:
            oval(sx - rx, sy - ry, sx + rx, sy + ry, w=w_fine)
        # Cottage chimney & smoke curls
        rect(0.60, 0.25, 0.67, 0.43, w=w_med)
        rect(0.585, 0.23, 0.685, 0.26, w=w_med)
        oval(0.62, 0.16, 0.67, 0.21, w=w_fine)
        oval(0.65, 0.11, 0.71, 0.16, w=w_fine)
        # Cottage main walls
        rect(0.30, 0.48, 0.72, 0.78, w=w_thick)
        # Curved storybook roof
        poly([(0.24, 0.50), (0.51, 0.26), (0.78, 0.50), (0.74, 0.53), (0.51, 0.32), (0.28, 0.53)], w=w_thick)
        # Attic circular window
        oval(0.47, 0.37, 0.55, 0.45, w=w_med)
        seg(0.51, 0.37, 0.51, 0.45, w=w_fine)
        seg(0.47, 0.41, 0.55, 0.41, w=w_fine)
        # Arched wooden door
        oval(0.45, 0.58, 0.57, 0.70, w=w_med)
        rect(0.45, 0.64, 0.57, 0.78, w=w_med)
        d.rectangle([pt(0.454, 0.635), pt(0.566, 0.66)], fill=255, outline=None)
        oval(0.54, 0.69, 0.555, 0.705, w=w_fine)
        # Paned windows with flower boxes
        for wx in (0.34, 0.61):
            rrect(wx, 0.55, wx + 0.08, 0.64, rad=0.01, w=w_med)
            seg(wx + 0.04, 0.55, wx + 0.04, 0.64, w=w_fine)
            seg(wx, 0.595, wx + 0.08, 0.595, w=w_fine)
            rect(wx - 0.008, 0.64, wx + 0.088, 0.665, w=w_fine)
            draw_flower(wx + 0.02, 0.63, 0.014)
            draw_flower(wx + 0.06, 0.63, 0.014)
        # Fluffy bushes & flowers
        for bx, by, br in [(0.22, 0.75, 0.05), (0.27, 0.77, 0.04), (0.75, 0.75, 0.05), (0.80, 0.77, 0.04)]:
            oval(bx - br, by - br * 0.85, bx + br, by + br * 0.85, w=w_med)
        draw_flower(0.21, 0.75, 0.016)
        draw_flower(0.77, 0.75, 0.016)

    elif page == "Royal Storybook Castle":
        draw_cloud(0.22, 0.16, 1.0)
        draw_cloud(0.78, 0.14, 1.1)
        # Ground hill
        oval(-0.1, 0.76, 1.1, 1.15, w=w_med)
        rect(0.045, 0.84, 0.955, 0.955, w=0, fill=255)
        # Central tall keep
        rect(0.41, 0.34, 0.59, 0.80, w=w_thick)
        poly([(0.39, 0.34), (0.50, 0.14), (0.61, 0.34)], w=w_thick)
        # Pennant flag
        seg(0.50, 0.08, 0.50, 0.14, w=w_med)
        poly([(0.50, 0.08), (0.58, 0.105), (0.50, 0.13)], w=w_fine)
        # Side towers
        for tx1, tx2 in [(0.20, 0.34), (0.66, 0.80)]:
            rect(tx1, 0.42, tx2, 0.80, w=w_thick)
            poly([(tx1 - 0.02, 0.42), ((tx1 + tx2) / 2, 0.24), (tx2 + 0.02, 0.42)], w=w_thick)
            rrect((tx1 + tx2) / 2 - 0.022, 0.50, (tx1 + tx2) / 2 + 0.022, 0.60, rad=0.015, w=w_fine)
        # Connecting curtain walls & battlements
        rect(0.34, 0.54, 0.41, 0.80, w=w_med)
        rect(0.59, 0.54, 0.66, 0.80, w=w_med)
        for bx in [0.34, 0.375, 0.59, 0.625]:
            rect(bx, 0.50, bx + 0.025, 0.54, w=w_fine)
        # Grand arched gatehouse
        oval(0.43, 0.60, 0.57, 0.74, w=w_thick)
        rect(0.43, 0.67, 0.57, 0.80, w=w_thick)
        d.rectangle([pt(0.435, 0.665), pt(0.565, 0.69)], fill=255, outline=None)
        for gx in [0.465, 0.50, 0.535]:
            seg(gx, 0.61, gx, 0.80, w=w_fine)
        for gy in [0.68, 0.74]:
            seg(0.43, gy, 0.57, gy, w=w_fine)
        # Keep rose window
        oval(0.46, 0.40, 0.54, 0.48, w=w_med)
        oval(0.48, 0.42, 0.52, 0.46, w=w_fine)

    elif page == "Botanical Garden & Butterfly":
        # Large detailed butterfly centerpiece
        # Upper wings
        oval(0.18, 0.18, 0.49, 0.48, w=w_thick)
        oval(0.51, 0.18, 0.82, 0.48, w=w_thick)
        # Lower wings
        oval(0.23, 0.45, 0.49, 0.70, w=w_thick)
        oval(0.51, 0.45, 0.77, 0.70, w=w_thick)
        # Decorative wing patterns
        oval(0.24, 0.24, 0.43, 0.41, w=w_med)
        oval(0.57, 0.24, 0.76, 0.41, w=w_med)
        oval(0.28, 0.50, 0.43, 0.64, w=w_med)
        oval(0.57, 0.50, 0.72, 0.64, w=w_med)
        for wx, wy in [(0.26, 0.26), (0.74, 0.26), (0.31, 0.58), (0.69, 0.58)]:
            oval(wx - 0.025, wy - 0.025, wx + 0.025, wy + 0.025, w=w_fine)
        # Butterfly body & antennae
        rrect(0.475, 0.24, 0.525, 0.66, rad=0.025, w=w_thick)
        oval(0.47, 0.19, 0.53, 0.25, w=w_med)
        curve([(0.49, 0.20), (0.45, 0.13), (0.41, 0.11)], w=w_med)
        curve([(0.51, 0.20), (0.55, 0.13), (0.59, 0.11)], w=w_med)
        oval(0.395, 0.095, 0.425, 0.125, w=w_fine)
        oval(0.575, 0.095, 0.605, 0.125, w=w_fine)
        # Garden flowers & leaves along bottom
        for fx, fy, fr in [(0.18, 0.82, 0.055), (0.38, 0.85, 0.048), (0.62, 0.85, 0.048), (0.82, 0.82, 0.055)]:
            seg(fx, fy, fx, 0.955, w=w_med)
            draw_flower(fx, fy, fr)
        oval(0.46, 0.78, 0.54, 0.92, w=w_med)

    elif page == "Friendly Forest Dragon":
        draw_cloud(0.20, 0.15, 0.9)
        draw_cloud(0.80, 0.16, 0.9)
        # Dragon wings
        poly([(0.42, 0.42), (0.14, 0.24), (0.20, 0.42), (0.27, 0.38), (0.32, 0.48), (0.40, 0.50)], w=w_thick)
        poly([(0.58, 0.42), (0.86, 0.24), (0.80, 0.42), (0.73, 0.38), (0.68, 0.48), (0.60, 0.50)], w=w_thick)
        # Curled tail
        curve([(0.58, 0.72), (0.74, 0.74), (0.84, 0.65), (0.82, 0.55), (0.74, 0.56)], w=w_thick)
        poly([(0.74, 0.53), (0.69, 0.56), (0.74, 0.59)], w=w_med)
        # Chubby dragon body & belly scales
        oval(0.36, 0.44, 0.64, 0.82, w=w_thick)
        oval(0.41, 0.50, 0.59, 0.79, w=w_med)
        for sy in [0.56, 0.63, 0.70]:
            seg(0.42, sy, 0.58, sy, w=w_fine)
        # Cute dragon head, snout, horns & eyes
        oval(0.38, 0.22, 0.62, 0.45, w=w_thick)
        oval(0.41, 0.33, 0.59, 0.46, w=w_med)
        poly([(0.42, 0.24), (0.37, 0.13), (0.46, 0.22)], w=w_med)
        poly([(0.58, 0.24), (0.63, 0.13), (0.54, 0.22)], w=w_med)
        oval(0.43, 0.27, 0.48, 0.33, w=w_med)
        oval(0.52, 0.27, 0.57, 0.33, w=w_med)
        oval(0.448, 0.29, 0.468, 0.315, w=w_fine, fill=0)
        oval(0.532, 0.29, 0.552, 0.315, w=w_fine, fill=0)
        # Feet
        oval(0.34, 0.75, 0.47, 0.85, w=w_thick)
        oval(0.53, 0.75, 0.66, 0.85, w=w_thick)

    elif page == "Steampunk Sky Galleon":
        draw_cloud(0.20, 0.78, 1.2)
        draw_cloud(0.76, 0.82, 1.3)
        draw_cloud(0.80, 0.18, 0.9)
        # Giant dirigible balloon envelope
        oval(0.18, 0.14, 0.82, 0.48, w=w_thick)
        # Ribbed balloon panels
        for rx in [0.30, 0.42, 0.58, 0.70]:
            oval(rx - 0.06, 0.14, rx + 0.06, 0.48, w=w_fine)
        seg(0.18, 0.31, 0.82, 0.31, w=w_med)
        # Tail fins
        poly([(0.18, 0.26), (0.09, 0.18), (0.14, 0.31), (0.09, 0.44), (0.18, 0.36)], w=w_med)
        # Rigging lines
        for lx1, lx2 in [(0.30, 0.35), (0.45, 0.46), (0.55, 0.54), (0.70, 0.65)]:
            seg(lx1, 0.47, lx2, 0.58, w=w_fine)
        # Ship gondola hull
        poly([(0.28, 0.58), (0.74, 0.58), (0.67, 0.72), (0.35, 0.72)], w=w_thick)
        # Portholes & gear wheel
        for px in [0.39, 0.46, 0.53, 0.60]:
            oval(px - 0.02, 0.62, px + 0.02, 0.66, w=w_fine)
        oval(0.24, 0.60, 0.32, 0.68, w=w_med)
        oval(0.265, 0.625, 0.295, 0.655, w=w_fine)

    elif page == "Kawaii Moon & Clouds":
        # Large smiling crescent moon
        oval(0.24, 0.16, 0.78, 0.72, w=w_thick)
        d.ellipse([pt(0.40, 0.13), pt(0.86, 0.62)], fill=255, outline=None)
        # Inner crescent arc
        d.arc([pt(0.40, 0.13), pt(0.86, 0.62)], start=115, end=255, fill=ink, width=w_thick)
        # Cute moon face
        d.arc([pt(0.32, 0.38), pt(0.38, 0.43)], start=180, end=360, fill=ink, width=w_med)
        d.arc([pt(0.35, 0.46), pt(0.42, 0.52)], start=10, end=170, fill=ink, width=w_med)
        oval(0.30, 0.44, 0.335, 0.465, w=w_fine)
        # Fluffy clouds & hanging stars
        draw_cloud(0.30, 0.72, 1.45)
        draw_cloud(0.70, 0.68, 1.35)
        for sx, sy, sr in [(0.62, 0.22, 0.035), (0.76, 0.34, 0.028), (0.18, 0.34, 0.030), (0.54, 0.46, 0.025)]:
            seg(sx, 0.045, sx, sy - sr, w=w_fine)
            draw_star(sx, sy, sr, sr * 0.42)

    elif page == "Underwater Coral Reef":
        # Water surface waves
        for wx in range(6, 90, 12):
            d.arc([pt(wx / 100, 0.09), pt((wx + 12) / 100, 0.14)], start=0, end=180, fill=ink, width=w_med)
        # Friendly sea turtle
        oval(0.34, 0.30, 0.68, 0.54, w=w_thick)
        # Shell hexagons
        oval(0.43, 0.35, 0.59, 0.49, w=w_med)
        for sx, sy in [(0.40, 0.42), (0.62, 0.42), (0.51, 0.33), (0.51, 0.51)]:
            seg(0.51, 0.42, sx, sy, w=w_fine)
        # Turtle head & flippers
        oval(0.66, 0.36, 0.78, 0.46, w=w_thick)
        oval(0.72, 0.385, 0.745, 0.41, w=w_fine)
        poly([(0.44, 0.52), (0.36, 0.64), (0.48, 0.55)], w=w_med)
        poly([(0.56, 0.52), (0.63, 0.63), (0.61, 0.51)], w=w_med)
        # Bubbles
        for bx, by, br in [(0.79, 0.28, 0.018), (0.82, 0.21, 0.024), (0.77, 0.15, 0.014)]:
            oval(bx - br, by - br, bx + br, by + br, w=w_fine)
        # Coral, seaweed & starfish on seabed
        oval(0.05, 0.80, 0.95, 1.02, w=w_med)
        rect(0.045, 0.88, 0.955, 0.955, w=0, fill=255)
        for swx in [0.16, 0.22, 0.80, 0.86]:
            curve([(swx, 0.86), (swx - 0.02, 0.76), (swx + 0.02, 0.66), (swx - 0.01, 0.56)], w=w_med)
        draw_star(0.52, 0.86, 0.045, 0.018)

    else:  # Mandala Blossom
        cx, cy = 0.50, 0.50
        for r in [0.40, 0.33, 0.24, 0.14, 0.06]:
            oval(cx - r, cy - r, cx + r, cy + r, w=w_med if r > 0.2 else w_thick)
        # Outer 12 petals
        for i in range(12):
            ang = i * (2 * math.pi / 12)
            px = cx + 0.30 * math.cos(ang)
            py = cy + 0.30 * math.sin(ang)
            oval(px - 0.065, py - 0.065, px + 0.065, py + 0.065, w=w_med)
        # Inner 8 petals
        for i in range(8):
            ang = i * (2 * math.pi / 8)
            px = cx + 0.18 * math.cos(ang)
            py = cy + 0.18 * math.sin(ang)
            oval(px - 0.05, py - 0.05, px + 0.05, py + 0.05, w=w_med)
            dx = cx + 0.36 * math.cos(ang + math.pi / 8)
            dy = cy + 0.36 * math.sin(ang + math.pi / 8)
            oval(dx - 0.018, dy - 0.018, dx + 0.018, dy + 0.018, w=w_fine)

    # Downsample cleanly to crisp 1-bit line art
    img = img.resize((size, size), Image.BOX)
    img = img.point(lambda p: 0 if p < 220 else 255)
    return [[img.getpixel((c, r)) < 128 for c in range(size)] for r in range(size)]

# ============================================================ GEOMETRY HELPERS
def line_cells(r1, c1, r2, c2):
    cells = []
    dc_abs = abs(c2 - c1)
    dr_abs = -abs(r2 - r1)
    sc = 1 if c1 < c2 else -1
    sr = 1 if r1 < r2 else -1
    err = dc_abs + dr_abs
    while True:
        cells.append((r1, c1))
        if r1 == r2 and c1 == c2:
            break
        e2 = 2 * err
        if e2 >= dr_abs:
            err += dr_abs
            c1 += sc
        if e2 <= dc_abs:
            err += dc_abs
            r1 += sr
    return cells

def _point_in_poly(x, y, pts):
    inside = False
    n = len(pts)
    j = n - 1
    for i in range(n):
        xi, yi = pts[i]
        xj, yj = pts[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            inside = not inside
        j = i
    return inside

def _poly(pts):
    return lambda u, v: _point_in_poly(u, v, pts)

def _star_points(points=5, outer=0.5, inner=0.21):
    pts = []
    for i in range(points * 2):
        ang = -math.pi / 2 + i * math.pi / points
        rad = outer if i % 2 == 0 else inner
        pts.append((0.5 + rad * math.cos(ang), 0.5 + rad * math.sin(ang)))
    return pts

def _heart(u, v):
    x = (u - 0.5) * 2.4
    y = (0.5 - v) * 2.4
    return (x * x + y * y - 1) ** 3 - x * x * y ** 3 <= 0

def _ellipse(u, v):
    return (2 * u - 1) ** 2 + (2 * v - 1) ** 2 <= 1.0

POLY_TESTS = {
    "ellipse":  _ellipse,
    "triangle": _poly([(0.5, 0.0), (1.0, 1.0), (0.0, 1.0)]),
    "diamond":  _poly([(0.5, 0.0), (1.0, 0.5), (0.5, 1.0), (0.0, 0.5)]),
    "hexagon":  _poly([(0.25, 0.0), (0.75, 0.0), (1.0, 0.5),
                       (0.75, 1.0), (0.25, 1.0), (0.0, 0.5)]),
    "star":     _poly(_star_points()),
    "arrow":    _poly([(0.0, 0.3), (0.6, 0.3), (0.6, 0.0), (1.0, 0.5),
                       (0.6, 1.0), (0.6, 0.7), (0.0, 0.7)]),
    "heart":    _heart,
}

def _region_cells(inside, min_r, max_r, min_c, max_c, filled):
    h = max_r - min_r + 1
    w = max_c - min_c + 1
    def f(r, c):
        return inside((c - min_c + 0.5) / w, (r - min_r + 0.5) / h)
    cells = []
    for r in range(min_r, max_r + 1):
        for c in range(min_c, max_c + 1):
            if not f(r, c):
                continue
            if filled or not (f(r - 1, c) and f(r + 1, c) and f(r, c - 1) and f(r, c + 1)):
                cells.append((r, c))
    return cells

def shape_cells(tool, start, end, filled):
    (r1, c1), (r2, c2) = start, end
    if tool == "line":
        return line_cells(r1, c1, r2, c2)
    min_r, max_r = sorted((r1, r2))
    min_c, max_c = sorted((c1, c2))
    if tool == "rect":
        cells = []
        for r in range(min_r, max_r + 1):
            for c in range(min_c, max_c + 1):
                if filled or r in (min_r, max_r) or c in (min_c, max_c):
                    cells.append((r, c))
        return cells
    if tool in POLY_TESTS:
        return _region_cells(POLY_TESTS[tool], min_r, max_r, min_c, max_c, filled)
    return []

def hex_to_rgb(hex_color):
    if not hex_color:
        return None
    h = hex_color.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))

# ============================================================ AI & CANVAS SETTINGS
OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434/api/chat")
OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "llama3.2")
SYSTEM_PROMPT = "You are an assistant in Pixel Studio Dark."
IMAGE_URL = "https://image.pollinations.ai/prompt/{prompt}?width=768&height=768&nologo=true"
ART_COLORS = 48
DRAW_WORDS = ("draw", "paint", "sketch", "pixel", "picture", "image of", "drawing")

DEFAULT_COLS = 640
DEFAULT_ROWS = 400
MARGIN = 28
SW = 16
BASE_ZOOM = 2
MIN_ZOOM, MAX_ZOOM = 1, 32
MIN_BRUSH, MAX_BRUSH = 1, 24
CHAT_W = 260
RIGHT_PANEL_W = 190
LINEART_COLOR = "#1a1a1a"

COLORING_STOP_WORDS = {"a", "an", "the", "of", "for", "me", "please", "make", "create", "draw",
                       "coloring", "colouring", "page", "book", "picture", "image"}

def coloring_subject(text):
    words = [w for w in text.split() if w.lower().strip(".,!?") not in COLORING_STOP_WORDS]
    return " ".join(words) or text.strip()

def is_art_request(text):
    low = text.lower()
    return any(word in low for word in DRAW_WORDS)

def art_prompt_text(text):
    low = text.lower().strip()
    for word in ("please", "can you", "could you", "draw me", "draw", "paint", "sketch",
                 "make a pixel art of", "pixel art of", "pixel art", "a picture of", "image of"):
        if low.startswith(word):
            low = low[len(word):].strip()
    return low or text.strip()

# ============================================================ DATA MODELS
class Layer:
    def __init__(self, name, rows, cols, fill_color=None, visible=True):
        self.name = name
        self.visible = visible
        self.locked = False
        self.grid = [[fill_color] * cols for _ in range(rows)]
    def clone(self):
        copy = Layer(self.name, len(self.grid), len(self.grid[0]), None, self.visible)
        copy.locked = self.locked
        copy.grid = [row[:] for row in self.grid]
        return copy

class Frame:
    def __init__(self, rows, cols):
        self.layers = [
            Layer("Background", rows, cols, "#ffffff", True),
            Layer("Layer 1", rows, cols, None, True),
        ]
        self.active_layer = 1
    def clone(self):
        f = Frame(1, 1)
        f.layers = [l.clone() for l in self.layers]
        f.active_layer = self.active_layer
        return f

# ============================================================ WIDGETS
class RibbonButton(tk.Label):
    def __init__(self, parent, text, command, font=FONT_SYMBOL, padx=7, pady=3, tooltip=None):
        super().__init__(parent, text=text, bg=C["ribbon"], fg=C["text"], font=font,
                         padx=padx, pady=pady, cursor="hand2")
        self.command = command
        self.active = False
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<Button-1>", lambda e: self.command())
        if tooltip:
            ToolTip(self, tooltip)

    def _on_enter(self, _):
        if not self.active:
            self.config(bg=C["hover"])

    def _on_leave(self, _):
        self.config(bg=C["sel"] if self.active else C["ribbon"])

    def set_active(self, on):
        self.active = on
        self.config(bg=C["sel"] if on else C["ribbon"],
                    highlightthickness=1 if on else 0,
                    highlightbackground=C["sel_border"])

def ribbon_action(parent, text, command, primary=False, bg_override=None, tooltip=None):
    bg = bg_override or (C["accent"] if primary else C["ribbon"])
    fg = "#ffffff" if (primary or bg_override) else C["text"]
    hover = C["accent_dk"] if primary else C["hover"]
    lbl = tk.Label(parent, text=text, bg=bg, fg=fg, font=FONT, padx=8, pady=3,
                   cursor="hand2", bd=1, relief="solid" if not primary else "flat")
    lbl.bind("<Enter>", lambda e: lbl.config(bg=hover))
    lbl.bind("<Leave>", lambda e: lbl.config(bg=bg))
    lbl.bind("<Button-1>", lambda e: command())
    if tooltip:
        ToolTip(lbl, tooltip)
    return lbl

# ============================================================ MAIN APP
class PixelStudio:
    MAX_UNDO = 40
    def __init__(self, root):
        self.root = root
        self.rows = DEFAULT_ROWS
        self.cols = DEFAULT_COLS
        self.frames = [Frame(self.rows, self.cols)]
        self.current_frame_idx = 0
        self.zoom = BASE_ZOOM
        self.palette = list(PALETTE_DEFAULT)
        self.primary = "#000000"
        self.secondary = "#ffffff"
        self.tool = "draw"
        self.brush = 2
        self.show_grid = False
        self.filled = tk.BooleanVar(value=False)

        self.text_font_var = tk.StringVar(value="Segoe UI")
        self.text_size_var = tk.IntVar(value=28)
        self.text_bold_var = tk.BooleanVar(value=False)

        self.sticker_name = "Sword"
        self.sticker_scale = tk.IntVar(value=2)

        self.mirror_x = tk.BooleanVar(value=False)
        self.mirror_y = tk.BooleanVar(value=False)
        self.selection_box = None

        self.playing = False
        self.play_fps = 6

        self.undo_stack, self.redo_stack = [], []
        self.pending = None
        self.stroking = False
        self.stroke_color = self.primary
        self.start = None
        self.last = None

        # Animated AI brush state
        self.anim_queue = deque()
        self.ai_animating = False
        self.ai_brush_id = None
        self.ai_brush_ring_id = None
        self._anim_target_grid = None
        self._anim_is_coloring = False
        self._anim_subject = ""

        self.cached_base_image = None
        self.tk_img = None
        self.canvas_img_id = None
        self.canvas_offset_x = MARGIN
        self.canvas_offset_y = MARGIN
        self.tool_buttons = {}
        self._msg_after = None
        self.chat_results = queue.Queue()
        self.chat_history = []
        self.chat_busy = False
        self.thinking_mark = None

        root.title("Pixel Studio Ultimate Dark — Fast Raster & Typography")
        root.geometry("1520x920")
        try:
            root.state("zoomed")
        except tk.TclError:
            pass
        root.minsize(1100, 700)
        root.configure(bg=C["app"])

        self.build_menu()
        self.build_ui()
        self.bind_keys()
        self.refresh_palette()
        self.refresh_colors()
        self.refresh_layers_ui()
        self.refresh_frames_ui()
        self.set_tool("draw")

        self.root.after(100, self._poll_chat_results)
        self.root.after(150, self.fit_zoom)

    @property
    def frame(self):
        return self.frames[self.current_frame_idx]
    @property
    def layer(self):
        idx = min(self.frame.active_layer, len(self.frame.layers) - 1)
        self.frame.active_layer = max(0, idx)
        return self.frame.layers[self.frame.active_layer]
    @property
    def pixels(self):
        return self.layer.grid

    def lineart_grid(self):
        for lyr in self.frame.layers:
            if lyr.name == "Lineart" and lyr.visible:
                return lyr.grid
        return None

    def snapshot(self):
        return [f.clone() for f in self.frames], self.current_frame_idx
    def restore_snapshot(self, snap):
        frames_copy, f_idx = snap
        self.frames = [f.clone() for f in frames_copy]
        self.current_frame_idx = min(f_idx, len(self.frames) - 1)
        self.rows = len(self.pixels)
        self.cols = len(self.pixels[0])

    def in_bounds(self, r, c):
        return 0 <= r < self.rows and 0 <= c < self.cols
    def clamp(self, r, c):
        return min(max(r, 0), self.rows - 1), min(max(c, 0), self.cols - 1)
    def cell_at(self, event):
        x = self.canvas.canvasx(event.x)
        y = self.canvas.canvasy(event.y)
        c = int((x - self.canvas_offset_x) // self.zoom)
        r = int((y - self.canvas_offset_y) // self.zoom)
        return r, c

    def expand_symmetry(self, cells):
        out = list(cells)
        if self.mirror_x.get():
            out.extend((r, self.cols - 1 - c) for r, c in list(out))
        if self.mirror_y.get():
            out.extend((self.rows - 1 - r, c) for r, c in list(out))
        return out

    def brush_cells(self, cells):
        n = self.brush
        lo = -((n - 1) // 2)
        hi = n // 2
        out = []
        for r, c in cells:
            for dr in range(lo, hi + 1):
                for dc in range(lo, hi + 1):
                    out.append((r + dr, c + dc))
        return self.expand_symmetry(out)

    def set_brush(self, n):
        self.brush = max(MIN_BRUSH, min(MAX_BRUSH, n))
        self.brush_lbl.config(text=f"{self.brush}px")
        self.update_status()

    def build_menu(self):
        menubar = tk.Menu(self.root, bg=C["ribbon"], fg=C["text"], bd=0,
                          activebackground=C["accent"], activeforeground="#ffffff")
        def add_menu(title, items):
            m = tk.Menu(menubar, tearoff=0, bg=C["ribbon"], fg=C["text"],
                        activebackground=C["accent"], activeforeground="#ffffff")
            for label, cmd, accel in items:
                if label is None:
                    m.add_separator()
                else:
                    m.add_command(label=label, command=cmd, accelerator=accel or "")
            menubar.add_cascade(label=title, menu=m)

        add_menu("File", [
            ("New Canvas", self.new_canvas, "Ctrl+N"),
            ("New from Template...", self.open_templates, None),
            (None, None, None),
            ("Save Image (PNG)...", self.export_png, "Ctrl+S"),
            ("Print Coloring Page (PNG)...", self.export_coloring_print, None),
            ("Export Animation (GIF)...", self.export_gif, None),
            ("Exit", self.root.destroy, None),
        ])
        add_menu("Edit", [
            ("Undo", self.undo, "Ctrl+Z"),
            ("Redo", self.redo, "Ctrl+Y"),
            ("Deselect", self.clear_selection, "Esc"),
            (None, None, None),
            ("Clear Active Layer", self.clear_canvas, None),
        ])
        add_menu("View", [
            ("Toggle Pixel Grid", self.toggle_grid, "G"),
            ("Zoom In", lambda: self.set_zoom(self.zoom + 1), "+"),
            ("Zoom Out", lambda: self.set_zoom(self.zoom - 1), "-"),
            ("Fit to Window", self.fit_zoom, "0"),
        ])
        self.root.config(menu=menubar)

    def build_ui(self):
        r = self.root
        self.rows_var = tk.StringVar(value=str(self.rows))
        self.cols_var = tk.StringVar(value=str(self.cols))
        r.grid_rowconfigure(1, weight=1)
        r.grid_columnconfigure(0, weight=1)

        self.ribbon = tk.Frame(r, bg=C["ribbon"], height=86)
        self.ribbon.grid(row=0, column=0, columnspan=3, sticky="ew")
        self.ribbon.grid_propagate(False)
        tk.Frame(r, bg=C["border"], height=1).grid(row=0, column=0, columnspan=3, sticky="sew")

        center_wrap = tk.Frame(r, bg=C["canvas_bg"])
        center_wrap.grid(row=1, column=0, sticky="nsew")
        center_wrap.grid_rowconfigure(0, weight=1)
        center_wrap.grid_columnconfigure(0, weight=1)

        self.main = tk.Frame(center_wrap, bg=C["canvas_bg"])
        self.main.grid(row=0, column=0, sticky="nsew")

        self.timeline_frame = tk.Frame(center_wrap, bg=C["ribbon"], height=40)
        self.timeline_frame.grid(row=1, column=0, sticky="ew")
        tk.Frame(self.timeline_frame, bg=C["border"], height=1).pack(side="top", fill="x")
        self.build_timeline(self.timeline_frame)

        self.right_panel = tk.Frame(r, bg=C["panel"], width=RIGHT_PANEL_W)
        self.right_panel.grid(row=1, column=1, sticky="ns")
        self.right_panel.grid_propagate(False)
        self.build_layers_panel(self.right_panel)

        self.chat_frame = tk.Frame(r, bg=C["chat_bg"], width=CHAT_W)
        self.chat_frame.grid_propagate(False)
        self.build_chat(self.chat_frame)

        status = tk.Frame(r, bg=C["ribbon"])
        status.grid(row=2, column=0, columnspan=3, sticky="ew")
        tk.Frame(status, bg=C["border"], height=1).pack(side="top", fill="x")

        self.build_ribbon(self.ribbon)
        self.build_center(self.main)
        self.build_status(status)

    def group(self, parent, title):
        outer = tk.Frame(parent, bg=C["ribbon"])
        outer.pack(side="left", fill="y", padx=4, pady=3)
        body = tk.Frame(outer, bg=C["ribbon"])
        body.pack(side="top", fill="both", expand=True, padx=2, pady=(2, 0))
        tk.Label(outer, text=title, bg=C["ribbon"], fg=C["muted"], font=FONT_SMALL).pack(side="bottom", pady=0)
        tk.Frame(parent, bg=C["border"], width=1).pack(side="left", fill="y", pady=8, padx=2)
        return body

    def build_ribbon(self, parent):
        body = self.group(parent, "Image")
        r1 = tk.Frame(body, bg=C["ribbon"])
        r1.pack(pady=1)
        RibbonButton(r1, "↶", self.undo, tooltip="Undo (Ctrl+Z)").pack(side="left", padx=1)
        RibbonButton(r1, "↷", self.redo, tooltip="Redo (Ctrl+Y)").pack(side="left", padx=1)
        RibbonButton(r1, "🗑", self.clear_canvas, tooltip="Clear Layer").pack(side="left", padx=1)
        r2 = tk.Frame(body, bg=C["ribbon"])
        r2.pack(pady=1)
        ribbon_action(r2, "Templates", self.open_templates, tooltip="Templates & Coloring Book").pack(side="left", padx=1)

        body = self.group(parent, "Tools")
        for i, (name, sym, tip, key) in enumerate(TOOLS):
            cmd = self.open_sticker_picker if name == "sticker" else (lambda t=name: self.set_tool(t))
            btn = RibbonButton(body, sym, cmd, font=FONT_SYMBOL, padx=6, pady=1, tooltip=tip)
            btn.grid(row=i // 4, column=i % 4, padx=1, pady=1)
            self.tool_buttons[name] = btn

        body = self.group(parent, "Size")
        sz_row = tk.Frame(body, bg=C["ribbon"])
        sz_row.pack(pady=2)
        RibbonButton(sz_row, "−", lambda: self.set_brush(self.brush - 1), font=FONT_BOLD, padx=4, pady=0, tooltip="Decrease Size").pack(side="left")
        self.brush_lbl = tk.Label(sz_row, text=f"{self.brush}px", bg=C["ribbon"], fg=C["text"], font=FONT_SMALL, width=4)
        self.brush_lbl.pack(side="left")
        RibbonButton(sz_row, "+", lambda: self.set_brush(self.brush + 1), font=FONT_BOLD, padx=4, pady=0, tooltip="Increase Size").pack(side="left")
        sym_row = tk.Frame(body, bg=C["ribbon"])
        sym_row.pack()
        tk.Checkbutton(sym_row, text="Sym X", variable=self.mirror_x, bg=C["ribbon"], fg=C["text"],
                       selectcolor=C["input"], activebackground=C["ribbon"], font=FONT_SMALL).pack(side="left")

        body = self.group(parent, "Shapes")
        s_grid = tk.Frame(body, bg=C["ribbon"])
        s_grid.pack()
        for i, (name, sym, tip, key) in enumerate(SHAPES):
            btn = RibbonButton(s_grid, sym, lambda t=name: self.set_tool(t), font=FONT_SYMBOL, padx=4, pady=0, tooltip=tip)
            btn.grid(row=i // 5, column=i % 5, padx=1, pady=1)
            self.tool_buttons[name] = btn
        tk.Checkbutton(body, text="Fill shape", variable=self.filled, bg=C["ribbon"], fg=C["text"],
                       selectcolor=C["input"], activebackground=C["ribbon"], font=FONT_SMALL).pack(anchor="w")

        body = self.group(parent, "Typography")
        font_menu = tk.OptionMenu(body, self.text_font_var, *[f[0] for f in FONT_FAMILIES])
        font_menu.config(bg=C["input"], fg=C["text"], font=FONT_SMALL, highlightthickness=1,
                         highlightbackground=C["border"], bd=0, width=12, anchor="w")
        font_menu.pack(fill="x", pady=(1, 2))
        t_row = tk.Frame(body, bg=C["ribbon"])
        t_row.pack(fill="x")
        tk.Spinbox(t_row, from_=10, to=96, textvariable=self.text_size_var, width=3, font=FONT_SMALL,
                   bg=C["input"], fg=C["text"], relief="solid", bd=1).pack(side="left")
        tk.Checkbutton(t_row, text="B", variable=self.text_bold_var, bg=C["ribbon"], fg=C["text"],
                       font=FONT_BOLD, selectcolor=C["input"], activebackground=C["ribbon"]).pack(side="left", padx=4)

        body = self.group(parent, "Colors")
        c_left = tk.Frame(body, bg=C["ribbon"])
        c_left.pack(side="left", padx=(0, 6))
        self.swatch = tk.Canvas(c_left, width=42, height=42, bg=C["ribbon"], highlightthickness=0, cursor="hand2")
        self.swatch.pack()
        self.swatch.bind("<Button-1>", lambda e: self.swap_colors())
        ToolTip(self.swatch, "Active Colors (Click to swap)")

        c_right = tk.Frame(body, bg=C["ribbon"])
        c_right.pack(side="left")
        self.pal_canvas = tk.Canvas(c_right, width=16 * SW + 4, height=2 * SW + 4,
                                    bg=C["input"], highlightthickness=1, highlightbackground=C["border"])
        self.pal_canvas.pack()
        self.pal_canvas.bind("<Button-1>", lambda e: self.palette_click(e, 1))
        self.pal_canvas.bind("<Button-3>", lambda e: self.palette_click(e, 3))
        ribbon_action(c_right, "Edit Colors", self.add_custom_color).pack(fill="x", pady=(2, 0))

        body = self.group(parent, "AI Creator")
        ribbon_action(body, "✨ AI Studio", self.toggle_chat, primary=True,
                      tooltip="Generate Pixel Art & Coloring Pages").pack(pady=8)

    # ============================================================ STICKER PICKER DIALOG
    def open_sticker_picker(self):
        self.set_tool("sticker")
        top = tk.Toplevel(self.root)
        top.title("Select Sticker")
        top.configure(bg=C["panel"])
        top.transient(self.root)

        tk.Label(top, text="Choose a Sticker to Stamp:", bg=C["panel"], fg=C["text"], font=FONT_BOLD).pack(padx=12, pady=(10, 6), anchor="w")

        grid_frame = tk.Frame(top, bg=C["panel"])
        grid_frame.pack(padx=12, pady=6)

        for i, (name, rows) in enumerate(STICKERS):
            f = tk.Frame(grid_frame, bg=C["ribbon"], bd=1, relief="solid", cursor="hand2")
            f.grid(row=i // 4, column=i % 4, padx=4, pady=4)
            cv = tk.Canvas(f, width=48, height=48, bg=C["input"], highlightthickness=0)
            cv.pack(padx=4, pady=4)
            draw_sprite_to_canvas(cv, rows, 2, 48, 48)
            tk.Label(f, text=name, bg=C["ribbon"], fg=C["text"], font=FONT_SMALL).pack(pady=(0, 4))

            def pick_stk(n=name):
                self.sticker_name = n
                top.destroy()
                self.flash(f"Selected sticker: {n}")

            f.bind("<Button-1>", lambda e, n=name: pick_stk(n))
            cv.bind("<Button-1>", lambda e, n=name: pick_stk(n))

        scale_row = tk.Frame(top, bg=C["panel"])
        scale_row.pack(padx=12, pady=10, fill="x")
        tk.Label(scale_row, text="Sticker Scale:", bg=C["panel"], fg=C["text"], font=FONT).pack(side="left")
        tk.Spinbox(scale_row, from_=1, to=6, textvariable=self.sticker_scale, width=4, font=FONT,
                   bg=C["input"], fg=C["text"], relief="solid", bd=1).pack(side="left", padx=6)

    def prompt_and_stamp_text(self, r, c):
        if self.layer.locked:
            return self.flash("Layer is locked. Switch to an unlocked layer.")

        dlg = tk.Toplevel(self.root)
        dlg.title("Insert Typography")
        dlg.configure(bg=C["panel"])
        dlg.transient(self.root)
        dlg.grab_set()

        tk.Label(dlg, text="Enter text to stamp on canvas:", bg=C["panel"], fg=C["text"], font=FONT_BOLD).pack(padx=12, pady=(10, 4), anchor="w")
        entry = tk.Entry(dlg, font=("Segoe UI", 11), width=32, bg=C["input"], fg=C["text"], relief="solid", bd=1)
        entry.pack(padx=12, pady=4)
        entry.focus_set()

        opts = tk.Frame(dlg, bg=C["panel"])
        opts.pack(padx=12, pady=6, fill="x")
        tk.Label(opts, text="Font:", bg=C["panel"], fg=C["text"], font=FONT).pack(side="left")
        om = tk.OptionMenu(opts, self.text_font_var, *[f[0] for f in FONT_FAMILIES])
        om.config(bg=C["input"], fg=C["text"], font=FONT, highlightthickness=1, highlightbackground=C["border"], bd=0)
        om.pack(side="left", padx=4)

        tk.Label(opts, text="Size:", bg=C["panel"], fg=C["text"], font=FONT).pack(side="left", padx=(6, 2))
        tk.Spinbox(opts, from_=10, to=96, textvariable=self.text_size_var, width=4, font=FONT,
                   bg=C["input"], fg=C["text"], relief="solid", bd=1).pack(side="left")

        tk.Checkbutton(opts, text="Bold", variable=self.text_bold_var, bg=C["panel"], fg=C["text"],
                       font=FONT_BOLD, selectcolor=C["input"]).pack(side="left", padx=6)

        def commit(_=None):
            txt = entry.get()
            dlg.destroy()
            if not txt.strip():
                return
            self._render_text_to_pixels(txt, r, c)

        entry.bind("<Return>", commit)
        ribbon_action(dlg, "Place Text", commit, primary=True).pack(pady=(4, 12))

    def _load_pil_font(self, family_name, size, bold):
        font_map = dict(FONT_FAMILIES)
        ttf_name = font_map.get(family_name, "arial.ttf")
        if bold and ttf_name == "arial.ttf":
            ttf_name = "arialbd.ttf"
        elif bold and ttf_name == "times.ttf":
            ttf_name = "timesbd.ttf"
        elif bold and ttf_name == "consola.ttf":
            ttf_name = "consolab.ttf"
        try:
            return ImageFont.truetype(ttf_name, size)
        except Exception:
            try:
                return ImageFont.truetype("DejaVuSans.ttf", size)
            except Exception:
                return ImageFont.load_default()

    def _render_text_to_pixels(self, text, start_r, start_c):
        self.pending = self.snapshot()
        size = max(10, min(96, self.text_size_var.get()))
        pil_font = self._load_pil_font(self.text_font_var.get(), size, self.text_bold_var.get())

        mask = Image.new("L", (self.cols, self.rows), 0)
        draw = ImageDraw.Draw(mask)
        draw.text((start_c, start_r), text, fill=255, font=pil_font)

        px = mask.load()
        changed = False
        for r in range(self.rows):
            for c in range(self.cols):
                if px[c, r] > 110:
                    self.pixels[r][c] = self.primary
                    changed = True

        if changed:
            self.render()
            self.end_edit()
            self.flash(f"Rendered text in {self.text_font_var.get()}")

    def stamp_sticker(self, r, c):
        cells = sticker_cells(self.sticker_name, r, c, max(1, self.sticker_scale.get()))
        for rr, cc, col in cells:
            for tr, tc in self.expand_symmetry([(rr, cc)]):
                if self.in_bounds(tr, tc):
                    self.pixels[tr][tc] = col
        self.render()

    def open_templates(self):
        top = tk.Toplevel(self.root)
        top.title("Templates & Coloring Book")
        top.configure(bg=C["panel"])
        top.transient(self.root)

        tk.Label(top, text="Canvas Sizes:", bg=C["panel"], fg=C["text"], font=FONT_BOLD).pack(padx=12, pady=(10, 4), anchor="w")
        lb = tk.Listbox(top, bg=C["input"], fg=C["text"], font=FONT, selectbackground=C["accent"], height=len(TEMPLATES), width=34, bd=1, relief="solid")
        for t in TEMPLATES:
            lb.insert("end", t[0])
        lb.selection_set(0)
        lb.pack(padx=12)

        def go_tpl(_=None):
            sel = lb.curselection()
            if not sel:
                return
            top.destroy()
            self.new_from_template(sel[0])

        ribbon_action(top, "Create Canvas", go_tpl, primary=True).pack(pady=8)

        tk.Frame(top, bg=C["border"], height=1).pack(fill="x", padx=12, pady=4)
        tk.Label(top, text="Illustrated Coloring Book Pages:", bg=C["panel"], fg=C["text"], font=FONT_BOLD).pack(padx=12, pady=(4, 4), anchor="w")

        cb_frame = tk.Frame(top, bg=C["panel"])
        cb_frame.pack(padx=12, pady=4, fill="both", expand=True)
        for page in COLORING_PAGES:
            ribbon_action(cb_frame, page, lambda p=page: (top.destroy(), self.load_coloring_page(p))).pack(fill="x", pady=2)
        tk.Label(top, text="", bg=C["panel"]).pack(pady=2)

    def new_from_template(self, idx):
        _, rows, cols, builder = TEMPLATES[idx]
        self.rows, self.cols = rows, cols
        self.frames = [Frame(rows, cols)]
        self.current_frame_idx = 0
        if builder:
            builder(self.frames[0].layers[1].grid, rows, cols)
        self.selection_box = None
        self.undo_stack.clear()
        self.redo_stack.clear()
        self.refresh_layers_ui()
        self.refresh_frames_ui()
        self.fit_zoom()

    def load_coloring_page(self, name):
        side = min(self.rows, self.cols)
        lines = _build_illustrated_coloring_grid(name, size=side)
        self.start_brush_animation(lines, is_coloring=True, subject=name)

    def build_layers_panel(self, parent):
        tk.Frame(parent, bg=C["border"], width=1).place(x=0, y=0, relheight=1.0)
        hdr = tk.Frame(parent, bg=C["ribbon"])
        hdr.pack(fill="x", padx=(1, 0))
        tk.Label(hdr, text="Layers", bg=C["ribbon"], fg=C["text"], font=FONT_BOLD, padx=10, pady=6).pack(side="left")

        btns = tk.Frame(parent, bg=C["panel"])
        btns.pack(fill="x", padx=6, pady=6)
        ribbon_action(btns, "+ Add", self.add_layer).pack(side="left", expand=True, fill="x", padx=1)
        ribbon_action(btns, "Merge", self.merge_layer_down).pack(side="left", expand=True, fill="x", padx=1)
        ribbon_action(btns, "Del", self.delete_layer).pack(side="left", expand=True, fill="x", padx=1)

        self.layers_list_frame = tk.Frame(parent, bg=C["panel"])
        self.layers_list_frame.pack(fill="both", expand=True, padx=6)

    def refresh_layers_ui(self):
        for w in self.layers_list_frame.winfo_children():
            w.destroy()
        for idx in reversed(range(len(self.frame.layers))):
            lyr = self.frame.layers[idx]
            is_active = (idx == self.frame.active_layer)
            bg = C["sel"] if is_active else C["ribbon"]
            row = tk.Frame(self.layers_list_frame, bg=bg, bd=1, relief="solid")
            row.pack(fill="x", pady=2)

            vis_lbl = tk.Label(row, text=("👁" if lyr.visible else "🚫"), bg=bg, fg=C["text"], font=FONT, padx=6, pady=4, cursor="hand2")
            vis_lbl.pack(side="left")
            vis_lbl.bind("<Button-1>", lambda e, i=idx: self.toggle_layer_vis(i))

            label = ("🔒 " if lyr.locked else "") + lyr.name
            name_lbl = tk.Label(row, text=label, bg=bg, fg=C["text"], font=FONT, anchor="w", padx=4, pady=4, cursor="hand2")
            name_lbl.pack(side="left", fill="x", expand=True)
            name_lbl.bind("<Button-1>", lambda e, i=idx: self.select_layer(i))

    def select_layer(self, idx):
        self.frame.active_layer = idx
        self.refresh_layers_ui()
        self.update_status()

    def toggle_layer_vis(self, idx):
        self.frame.layers[idx].visible = not self.frame.layers[idx].visible
        self.refresh_layers_ui()
        self.render()

    def add_layer(self):
        self.pending = self.snapshot()
        self.frame.layers.append(Layer(f"Layer {len(self.frame.layers)}", self.rows, self.cols, None, True))
        self.frame.active_layer = len(self.frame.layers) - 1
        self.end_edit()
        self.refresh_layers_ui()
        self.render()

    def delete_layer(self):
        if len(self.frame.layers) <= 1:
            return self.flash("Cannot delete last layer")
        if self.layer.locked:
            return self.flash("Layer is locked")
        self.pending = self.snapshot()
        self.frame.layers.pop(self.frame.active_layer)
        self.frame.active_layer = max(0, self.frame.active_layer - 1)
        self.end_edit()
        self.refresh_layers_ui()
        self.render()

    def merge_layer_down(self):
        idx = self.frame.active_layer
        if idx <= 0:
            return self.flash("No layer below")
        if self.layer.locked:
            return self.flash("Layer is locked")
        self.pending = self.snapshot()
        top = self.frame.layers[idx]
        bottom = self.frame.layers[idx - 1]
        for r in range(self.rows):
            for c in range(self.cols):
                if top.grid[r][c] is not None:
                    bottom.grid[r][c] = top.grid[r][c]
        self.frame.layers.pop(idx)
        self.frame.active_layer = idx - 1
        self.end_edit()
        self.refresh_layers_ui()
        self.render()

    def build_timeline(self, parent):
        ctrl = tk.Frame(parent, bg=C["ribbon"])
        ctrl.pack(side="left", padx=8, pady=3)
        tk.Label(ctrl, text="Frames:", bg=C["ribbon"], fg=C["muted"], font=FONT_SMALL).pack(side="left", padx=(0, 4))
        ribbon_action(ctrl, "+ Frame", self.add_frame).pack(side="left", padx=1)
        ribbon_action(ctrl, "Copy", self.duplicate_frame).pack(side="left", padx=1)
        ribbon_action(ctrl, "Del", self.delete_frame).pack(side="left", padx=1)
        self.play_btn = ribbon_action(ctrl, "▶ Play", self.toggle_play, bg_override=C["green"])
        self.play_btn.pack(side="left", padx=(6, 2))
        self.frames_bar = tk.Frame(parent, bg=C["ribbon"])
        self.frames_bar.pack(side="left", fill="x", expand=True, padx=4)

    def refresh_frames_ui(self):
        for w in self.frames_bar.winfo_children():
            w.destroy()
        for i in range(len(self.frames)):
            btn = RibbonButton(self.frames_bar, f"F{i + 1}", lambda idx=i: self.select_frame(idx), font=FONT_SMALL, padx=6, pady=1)
            btn.pack(side="left", padx=1)
            btn.set_active(i == self.current_frame_idx)

    def select_frame(self, idx):
        self.current_frame_idx = idx
        self.refresh_frames_ui()
        self.refresh_layers_ui()
        self.render()

    def add_frame(self):
        self.pending = self.snapshot()
        self.frames.append(Frame(self.rows, self.cols))
        self.current_frame_idx = len(self.frames) - 1
        self.end_edit()
        self.refresh_frames_ui()
        self.refresh_layers_ui()
        self.render()

    def duplicate_frame(self):
        self.pending = self.snapshot()
        self.frames.insert(self.current_frame_idx + 1, self.frame.clone())
        self.current_frame_idx += 1
        self.end_edit()
        self.refresh_frames_ui()
        self.refresh_layers_ui()
        self.render()

    def delete_frame(self):
        if len(self.frames) <= 1:
            return self.flash("Must keep 1 frame")
        self.pending = self.snapshot()
        self.frames.pop(self.current_frame_idx)
        self.current_frame_idx = max(0, self.current_frame_idx - 1)
        self.end_edit()
        self.refresh_frames_ui()
        self.refresh_layers_ui()
        self.render()

    def toggle_play(self):
        self.playing = not self.playing
        self.play_btn.config(text="⏹ Stop" if self.playing else "▶ Play")
        if self.playing:
            self._animate_step()

    def _animate_step(self):
        if not self.playing:
            return
        self.current_frame_idx = (self.current_frame_idx + 1) % len(self.frames)
        self.refresh_frames_ui()
        self.render()
        self.root.after(int(1000 / self.play_fps), self._animate_step)

    def composite_frame_image(self, frame_obj):
        img = Image.new("RGBA", (self.cols, self.rows), (255, 255, 255, 255))
        px = img.load()
        for lyr in frame_obj.layers:
            if not lyr.visible:
                continue
            for r in range(self.rows):
                for c in range(self.cols):
                    col_hex = lyr.grid[r][c]
                    if col_hex is not None:
                        rgb = hex_to_rgb(col_hex)
                        px[c, r] = (rgb[0], rgb[1], rgb[2], 255)
        return img

    def export_png(self):
        path = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[("PNG Image", "*.png")])
        if not path:
            return
        img = self.composite_frame_image(self.frame).resize((self.cols * 2, self.rows * 2), Image.NEAREST)
        img.save(path)
        self.flash("Saved crisp PNG!")

    def export_gif(self):
        path = filedialog.asksaveasfilename(defaultextension=".gif", filetypes=[("Animated GIF", "*.gif")])
        if not path:
            return
        imgs = [self.composite_frame_image(f).resize((self.cols * 2, self.rows * 2), Image.NEAREST).convert("P", palette=Image.ADAPTIVE) for f in self.frames]
        imgs[0].save(path, save_all=True, append_images=imgs[1:], duration=int(1000 / self.play_fps), loop=0)
        self.flash("Exported GIF!")

    def build_center(self, parent):
        parent.grid_rowconfigure(0, weight=1)
        parent.grid_columnconfigure(0, weight=1)
        self.canvas = tk.Canvas(parent, bg=C["canvas_bg"], highlightthickness=0, cursor="crosshair")
        self.canvas.grid(row=0, column=0, sticky="nsew")
        vsb = tk.Scrollbar(parent, orient="vertical", command=self.canvas.yview)
        hsb = tk.Scrollbar(parent, orient="horizontal", command=self.canvas.xview)
        self.canvas.configure(xscrollcommand=hsb.set, yscrollcommand=vsb.set)
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")

        c = self.canvas
        c.bind("<ButtonPress-1>", lambda e: self.press(e, 1))
        c.bind("<ButtonPress-3>", lambda e: self.press(e, 3))
        c.bind("<B1-Motion>", self.drag)
        c.bind("<B3-Motion>", self.drag)
        c.bind("<ButtonRelease-1>", self.release)
        c.bind("<ButtonRelease-3>", self.release)
        c.bind("<Motion>", self.hover)
        c.bind("<Leave>", self.hover_leave)
        c.bind("<Control-MouseWheel>", lambda e: self.set_zoom(self.zoom + (1 if e.delta > 0 else -1)))
        c.bind("<Configure>", lambda e: self.fit_zoom())

    def render(self):
        cv = self.canvas
        cv.delete("all")
        self.ai_brush_id = None
        self.ai_brush_ring_id = None
        base_img = self.composite_frame_image(self.frame).convert("RGB")
        self.cached_base_image = base_img

        z = self.zoom
        w, h = self.cols * z, self.rows * z
        scaled = base_img.resize((w, h), Image.NEAREST)

        if self.show_grid and z >= 6:
            draw = ImageDraw.Draw(scaled)
            for c in range(1, self.cols):
                draw.line([(c * z, 0), (c * z, h)], fill=(50, 53, 61), width=1)
            for r in range(1, self.rows):
                draw.line([(0, r * z), (w, r * z)], fill=(50, 53, 61), width=1)

        self.tk_img = ImageTk.PhotoImage(scaled)
        view_w = max(cv.winfo_width(), 200)
        view_h = max(cv.winfo_height(), 200)
        self.canvas_offset_x = max(MARGIN, (view_w - w) // 2)
        self.canvas_offset_y = max(MARGIN, (view_h - h) // 2)
        ox, oy = self.canvas_offset_x, self.canvas_offset_y

        cv.create_rectangle(ox + 3, oy + 3, ox + w + 3, oy + h + 3, fill=C["paper_shadow"], outline="")
        self.canvas_img_id = cv.create_image(ox, oy, anchor="nw", image=self.tk_img)
        cv.create_rectangle(ox - 1, oy - 1, ox + w + 1, oy + h + 1, outline=C["border"], width=1)

        if self.selection_box:
            r1, c1, r2, c2 = self.selection_box
            cv.create_rectangle(ox + min(c1, c2) * z, oy + min(r1, r2) * z,
                                ox + (max(c1, c2) + 1) * z, oy + (max(r1, r2) + 1) * z,
                                outline=C["accent"], width=2, dash=(4, 4))
        self.cursor_id = cv.create_rectangle(0, 0, 0, 0, outline="", width=1)
        cv.configure(scrollregion=(0, 0, max(view_w, w + ox * 2), max(view_h, h + oy * 2)))
        self.update_status()

    def update_region_fast(self, dirty_cells):
        if not self.cached_base_image or not self.tk_img:
            self.render()
            return

        img_draw = ImageDraw.Draw(self.cached_base_image)
        for r, c in dirty_cells:
            if self.in_bounds(r, c):
                col = self.pixels[r][c] or "#ffffff"
                img_draw.point((c, r), fill=col)

        z = self.zoom
        w, h = self.cols * z, self.rows * z
        scaled = self.cached_base_image.resize((w, h), Image.NEAREST)
        if self.show_grid and z >= 6:
            draw = ImageDraw.Draw(scaled)
            for c in range(1, self.cols):
                draw.line([(c * z, 0), (c * z, h)], fill=(50, 53, 61), width=1)
            for r in range(1, self.rows):
                draw.line([(0, r * z), (w, r * z)], fill=(50, 53, 61), width=1)

        self.tk_img = ImageTk.PhotoImage(scaled)
        self.canvas.itemconfig(self.canvas_img_id, image=self.tk_img)

    # ============================================================ ANIMATED AI BRUSH
    def _move_ai_brush(self, r, c, color="#ff7f27"):
        z = self.zoom
        ox, oy = self.canvas_offset_x, self.canvas_offset_y
        x1 = ox + c * z
        y1 = oy + r * z
        x2 = x1 + max(z, 3)
        y2 = y1 + max(z, 3)
        pad = max(5, z * 3)

        if self.ai_brush_id is None:
            self.ai_brush_id = self.canvas.create_rectangle(
                x1, y1, x2, y2, fill=color, outline="#ffffff", width=1
            )
        else:
            self.canvas.coords(self.ai_brush_id, x1, y1, x2, y2)
            self.canvas.itemconfig(self.ai_brush_id, fill=color)

        if self.ai_brush_ring_id is None:
            self.ai_brush_ring_id = self.canvas.create_oval(
                x1 - pad, y1 - pad, x2 + pad, y2 + pad,
                outline="#5865f2", width=2
            )
        else:
            self.canvas.coords(
                self.ai_brush_ring_id,
                x1 - pad, y1 - pad, x2 + pad, y2 + pad
            )

        self.canvas.tag_raise(self.ai_brush_ring_id)
        self.canvas.tag_raise(self.ai_brush_id)

    def _hide_ai_brush(self):
        if self.ai_brush_id is not None:
            self.canvas.delete(self.ai_brush_id)
            self.ai_brush_id = None
        if self.ai_brush_ring_id is not None:
            self.canvas.delete(self.ai_brush_ring_id)
            self.ai_brush_ring_id = None

    def start_brush_animation(self, grid, is_coloring=False, subject=""):
        if self.layer.locked and not is_coloring:
            return self.flash("Cannot edit locked Lineart layer")

        self.pending = self.snapshot()

        if is_coloring:
            frame = self.frame
            frame.layers = [
                Layer("Background", self.rows, self.cols, "#ffffff", True),
                Layer("Color", self.rows, self.cols, None, True),
                Layer("Lineart", self.rows, self.cols, None, True),
            ]
            frame.active_layer = 2
            self.refresh_layers_ui()
            self.render()
            target_grid = frame.layers[2].grid
            src_h, src_w = len(grid), len(grid[0])
            side = min(self.rows, self.cols)
            top = (self.rows - side) // 2
            left = (self.cols - side) // 2
            points = []
            for r in range(side):
                for c in range(side):
                    sr = min(src_h - 1, int(r * src_h / side))
                    sc = min(src_w - 1, int(c * src_w / side))
                    if grid[sr][sc] and self.in_bounds(top + r, left + c):
                        points.append((top + r, left + c, LINEART_COLOR))
        else:
            target_grid = self.pixels
            src_h, src_w = len(grid), len(grid[0])
            side = min(self.rows, self.cols)
            top = (self.rows - side) // 2
            left = (self.cols - side) // 2
            points = []
            for r in range(side):
                for c in range(side):
                    tr, tc = top + r, left + c
                    if self.in_bounds(tr, tc):
                        sr = min(src_h - 1, int(r * src_h / side))
                        sc = min(src_w - 1, int(c * src_w / side))
                        col = grid[sr][sc]
                        if col and col.lower() != "#ffffff":
                            points.append((tr, tc, col))

        self.anim_queue = deque(points)
        self._anim_target_grid = target_grid
        self._anim_is_coloring = is_coloring
        self._anim_subject = subject
        self.ai_animating = True
        self.flash(f"Brush drawing '{subject}'...")
        self._step_brush_animation()

    def _step_brush_animation(self):
        if not self.ai_animating:
            return
        if not self.anim_queue:
            self.ai_animating = False
            self._hide_ai_brush()
            if self._anim_is_coloring:
                self.frame.layers[2].locked = True
                self.frame.active_layer = 1
                self.refresh_layers_ui()
                self.flash(f"Coloring page '{self._anim_subject}' ready on Color layer!")
                if self.chat_shown:
                    self.chat_append("ai", f"Coloring page '{self._anim_subject}' ready on Color layer.")
            else:
                self.flash(f"Created '{self._anim_subject}' on canvas!")
                if self.chat_shown:
                    self.chat_append("ai", f"Created '{self._anim_subject}' on canvas.")
            self.end_edit()
            self.render()
            return

        batch_size = max(16, len(self.anim_queue) // 80)
        dirty = []
        last_rc_col = None
        for _ in range(min(batch_size, len(self.anim_queue))):
            r, c, col = self.anim_queue.popleft()
            self._anim_target_grid[r][c] = col
            dirty.append((r, c))
            last_rc_col = (r, c, col)

        orig_layer_idx = self.frame.active_layer
        if self._anim_is_coloring:
            self.frame.active_layer = 2
        self.update_region_fast(dirty)
        if self._anim_is_coloring:
            self.frame.active_layer = orig_layer_idx

        if last_rc_col:
            self._move_ai_brush(last_rc_col[0], last_rc_col[1], last_rc_col[2])

        self.root.after(16, self._step_brush_animation)

    def build_status(self, parent):
        def lbl(text=""):
            l = tk.Label(parent, text=text, bg=C["ribbon"], fg=C["muted"], font=FONT_SMALL, padx=8, pady=2)
            l.pack(side="left")
            return l
        self.pos_lbl = lbl("X: -  Y: -")
        self.size_lbl = lbl()
        self.tool_lbl = lbl()
        self.msg_lbl = tk.Label(parent, text="", bg=C["ribbon"], fg=C["accent"], font=FONT_SMALL, padx=8, pady=2)
        self.msg_lbl.pack(side="left")

        z_bar = tk.Frame(parent, bg=C["ribbon"])
        z_bar.pack(side="right", padx=8)
        RibbonButton(z_bar, "−", lambda: self.set_zoom(self.zoom - 1), font=FONT_SMALL, padx=4, pady=0).pack(side="left")
        self.zoom_lbl = tk.Label(z_bar, text="100%", bg=C["ribbon"], fg=C["muted"], font=FONT_SMALL, width=5)
        self.zoom_lbl.pack(side="left")
        RibbonButton(z_bar, "+", lambda: self.set_zoom(self.zoom + 1), font=FONT_SMALL, padx=4, pady=0).pack(side="left")

    def refresh_colors(self):
        s = self.swatch
        s.delete("all")
        s.create_rectangle(16, 16, 38, 38, fill=self.secondary, outline=C["border"], width=1)
        s.create_rectangle(2, 2, 26, 26, fill=self.primary, outline=C["border"], width=1)

    def refresh_palette(self):
        pc = self.pal_canvas
        pc.delete("all")
        for i, color in enumerate(self.palette[:32]):
            x1 = 2 + (i % 16) * SW
            y1 = 2 + (i // 16) * SW
            pc.create_rectangle(x1, y1, x1 + SW - 2, y1 + SW - 2, fill=color, outline=C["border"], width=1)

    def update_status(self):
        self.size_lbl.config(text=f"{self.cols} × {self.rows}px  |  Active: {self.layer.name}")
        self.tool_lbl.config(text=f"Tool: {self.tool_name()}")
        self.zoom_lbl.config(text=f"{self.zoom * 50}%")

    def tool_name(self):
        return next(label for n, label, _ in ALL_TOOLS if n == self.tool)

    def flash(self, msg):
        self.msg_lbl.config(text=msg)
        if self._msg_after:
            self.root.after_cancel(self._msg_after)
        self._msg_after = self.root.after(2500, lambda: self.msg_lbl.config(text=""))

    def fit_zoom(self):
        cw = self.canvas.winfo_width()
        ch = self.canvas.winfo_height()
        if cw < 50 or ch < 50:
            return
        z = min((cw - 2 * MARGIN) // self.cols, (ch - 2 * MARGIN) // self.rows)
        self.zoom = max(MIN_ZOOM, min(MAX_ZOOM, z))
        self.render()

    def build_chat(self, parent):
        self.chat_shown = False
        tk.Frame(parent, bg=C["border"], width=1).place(x=0, y=0, relheight=1.0)
        tk.Label(parent, text="AI Studio", bg=C["chat_bg"], fg=C["text"], font=("Segoe UI", 10, "bold"), anchor="w").pack(fill="x", padx=12, pady=(8, 4))
        log_wrap = tk.Frame(parent, bg=C["chat_bg"])
        log_wrap.pack(fill="both", expand=True, padx=10)
        self.chat_log = tk.Text(log_wrap, width=26, wrap="word", bg=C["chat_log"], fg=C["text"], font=FONT_SMALL, relief="solid", bd=1, padx=6, pady=6, highlightthickness=0, state="disabled")
        chat_sb = tk.Scrollbar(log_wrap, orient="vertical", command=self.chat_log.yview)
        self.chat_log.configure(yscrollcommand=chat_sb.set)
        chat_sb.pack(side="right", fill="y")
        self.chat_log.pack(side="left", fill="both", expand=True)
        self.chat_log.tag_configure("user", foreground=C["accent"])
        self.chat_log.tag_configure("ai", foreground=C["text"])
        self.chat_log.tag_configure("sys", foreground=C["muted"])

        row = tk.Frame(parent, bg=C["chat_bg"])
        row.pack(fill="x", padx=10, pady=(6, 8))
        self.chat_entry = tk.Entry(row, font=FONT, bg=C["input"], fg=C["text"], insertbackground=C["text"], relief="solid", bd=1)
        self.chat_entry.pack(side="left", fill="x", expand=True, ipady=3)
        self.chat_entry.bind("<Return>", lambda e: self.send_chat())
        send = tk.Label(row, text=" Create ", bg=C["accent"], fg="#ffffff", font=FONT_BOLD, cursor="hand2", pady=3)
        send.pack(side="right", padx=(4, 0))
        send.bind("<Button-1>", lambda e: self.send_chat())
        self.chat_send_button = send
        self.chat_append("sys", "Try 'draw a house' or 'enchanted dollhouse coloring page'.")

    def chat_append(self, tag, text):
        self.chat_log.configure(state="normal")
        self.chat_log.insert("end", text + "\n\n", tag)
        self.chat_log.configure(state="disabled")
        self.chat_log.see("end")

    def toggle_chat(self):
        self.chat_shown = not self.chat_shown
        if self.chat_shown:
            self.chat_frame.grid(row=1, column=2, sticky="ns")
            self.chat_entry.focus_set()
        else:
            self.chat_frame.grid_remove()

    def _set_chat_busy(self, busy, status=""):
        self.chat_busy = busy
        self.chat_send_button.configure(text="..." if busy else " Create ")
        self.chat_entry.configure(state="disabled" if busy else "normal")
        if busy:
            self.chat_log.configure(state="normal")
            self.thinking_mark = self.chat_log.index("end-1c")
            self.chat_log.insert("end", status + "\n\n", "sys")
            self.chat_log.configure(state="disabled")
            self.chat_log.see("end")

    def _clear_status_line(self):
        if self.thinking_mark is not None:
            self.chat_log.configure(state="normal")
            self.chat_log.delete(self.thinking_mark, "end")
            self.chat_log.configure(state="disabled")
            self.thinking_mark = None

    def send_chat(self):
        if self.chat_busy:
            return
        prompt = self.chat_entry.get().strip()
        if not prompt:
            return
        self.chat_entry.delete(0, "end")
        self.chat_append("user", f"You: {prompt}")
        low = prompt.lower()
        size = max(64, min(self.rows, self.cols, 380))
        if "coloring" in low or "colouring" in low:
            subject = coloring_subject(prompt)
            self._set_chat_busy(True, "Creating crisp lineart...")
            threading.Thread(target=self._worker, args=("coloring", subject, size), daemon=True).start()
        elif is_art_request(prompt):
            self._set_chat_busy(True, "Generating HD artwork...")
            threading.Thread(target=self._worker, args=("art", art_prompt_text(prompt), size), daemon=True).start()
        else:
            self.chat_history.append({"role": "user", "content": prompt})
            self._set_chat_busy(True, "Thinking...")
            threading.Thread(target=self._worker, args=("chat", prompt, list(self.chat_history)), daemon=True).start()

    def _worker(self, kind, text, extra):
        try:
            if kind == "art":
                grid = self._make_pixel_art(text, extra)
                self.chat_results.put(("art", (text, grid), None))
            elif kind == "coloring":
                lines = self._make_coloring_lines(text, extra)
                self.chat_results.put(("coloring", (text, lines), None))
            else:
                reply = self._ask_ollama(extra)
                self.chat_results.put(("chat", reply, None))
        except Exception as exc:
            self.chat_results.put((kind, None, str(exc)))

    def _make_pixel_art(self, subject, size):
        prompt = urllib.parse.quote(f"crisp digital illustration of {subject}, clean edges, vibrant colors, high detail")
        url = IMAGE_URL.format(prompt=prompt)
        request = urllib.request.Request(url, headers={"User-Agent": "PixelStudioDark/4.0"})
        with urllib.request.urlopen(request, timeout=120) as response:
            data = response.read()
        img = Image.open(io.BytesIO(data)).convert("RGB")
        w, h = img.size
        s = min(w, h)
        img = img.crop(((w - s) // 2, (h - s) // 2, (w - s) // 2 + s, (h - s) // 2 + s))
        img = img.resize((size, size), Image.LANCZOS)
        img = ImageEnhance.Sharpness(img).enhance(1.5)
        img = img.quantize(colors=ART_COLORS, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert("RGB")
        return [["#%02x%02x%02x" % img.getpixel((c, r)) for c in range(size)] for r in range(size)]

    def _make_coloring_lines(self, subject, size):
        prompt = urllib.parse.quote(f"black and white children coloring book page of {subject}, clean thick black ink outlines on pure white background, cute detailed line art, no shading, no grayscale, no fill")
        url = IMAGE_URL.format(prompt=prompt)
        request = urllib.request.Request(url, headers={"User-Agent": "PixelStudioDark/4.0"})
        with urllib.request.urlopen(request, timeout=120) as response:
            data = response.read()
        img = Image.open(io.BytesIO(data)).convert("L")
        w, h = img.size
        s = min(w, h)
        img = img.crop(((w - s) // 2, (h - s) // 2, (w - s) // 2 + s, (h - s) // 2 + s))
        img = img.resize((size * 2, size * 2), Image.LANCZOS)
        img = img.point(lambda p: 0 if p < 175 else 255)
        img = img.resize((size, size), Image.BOX)
        img = img.point(lambda p: 0 if p < 215 else 255)
        return [[img.getpixel((c, r)) < 128 for c in range(size)] for r in range(size)]

    def _ask_ollama(self, history):
        payload = {"model": OLLAMA_MODEL, "messages": [{"role": "system", "content": SYSTEM_PROMPT}] + history, "stream": False}
        request = urllib.request.Request(OLLAMA_URL, data=json.dumps(payload).encode("utf-8"), headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(request, timeout=180) as response:
            result = json.loads(response.read().decode("utf-8"))
        return result["message"]["content"].strip()

    def _poll_chat_results(self):
        try:
            while True:
                kind, payload, error = self.chat_results.get_nowait()
                self._clear_status_line()
                self._set_chat_busy(False)
                if error:
                    self.chat_append("ai", f"Error: {error}")
                elif kind == "art":
                    subject, grid = payload
                    self.start_brush_animation(grid, is_coloring=False, subject=subject)
                elif kind == "coloring":
                    subject, lines = payload
                    self.start_brush_animation(lines, is_coloring=True, subject=subject)
                else:
                    self.chat_history.append({"role": "assistant", "content": payload})
                    self.chat_append("ai", payload)
        except queue.Empty:
            pass
        self.root.after(100, self._poll_chat_results)

    def export_coloring_print(self):
        lineart = next((l for l in self.frame.layers if l.name == "Lineart"), None)
        if lineart is None:
            return self.flash("Create a coloring page first")
        path = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[("PNG Image", "*.png")])
        if not path:
            return
        scale = max(2, 2400 // max(self.rows, self.cols))
        img = Image.new("RGB", (self.cols, self.rows), (255, 255, 255))
        px = img.load()
        for r in range(self.rows):
            for c in range(self.cols):
                if lineart.grid[r][c] is not None:
                    px[c, r] = (0, 0, 0)
        img.resize((self.cols * scale, self.rows * scale), Image.NEAREST).save(path)
        self.flash("Saved print-ready coloring page!")

    def shortcut(self, fn):
        def handler(event):
            if isinstance(event.widget, (tk.Entry, tk.Spinbox)):
                return
            fn()
        return handler

    def bind_keys(self):
        r = self.root
        r.bind("<Control-n>", self.shortcut(self.new_canvas))
        r.bind("<Control-s>", self.shortcut(self.export_png))
        r.bind("<Control-z>", self.shortcut(self.undo))
        r.bind("<Control-y>", self.shortcut(self.redo))
        r.bind("<Escape>", self.shortcut(self.clear_selection))
        for name, _, key in ALL_TOOLS:
            r.bind(f"<{key.lower()}>", self.shortcut(lambda t=name: self.set_tool(t)))
            r.bind(f"<{key.upper()}>", self.shortcut(lambda t=name: self.set_tool(t)))

    def clear_selection(self):
        self.selection_box = None
        self.render()

    def set_tool(self, name):
        self.tool = name
        for n, btn in self.tool_buttons.items():
            btn.set_active(n == name)
        self.canvas.config(cursor="xterm" if name == "text" else "crosshair")
        self.update_status()

    def swap_colors(self):
        self.primary, self.secondary = self.secondary, self.primary
        self.refresh_colors()

    def palette_click(self, event, button):
        x = self.pal_canvas.canvasx(event.x)
        y = self.pal_canvas.canvasy(event.y)
        col = int((x - 2) // SW)
        row = int((y - 2) // SW)
        if 0 <= col < 16 and 0 <= row < 2:
            idx = row * 16 + col
            if 0 <= idx < len(self.palette):
                if button == 1:
                    self.primary = self.palette[idx]
                else:
                    self.secondary = self.palette[idx]
                self.refresh_colors()

    def add_custom_color(self):
        color = colorchooser.askcolor(title="Edit Colors", color=self.primary)[1]
        if color:
            color = color.lower()
            if color not in self.palette:
                self.palette.append(color)
                self.refresh_palette()
            self.primary = color
            self.refresh_colors()

    def end_edit(self):
        if self.pending is not None:
            self.undo_stack.append(self.pending)
            if len(self.undo_stack) > self.MAX_UNDO:
                self.undo_stack.pop(0)
            self.redo_stack.clear()
        self.pending = None
        self.update_status()

    def undo(self):
        if not self.undo_stack:
            return self.flash("Nothing to undo")
        self.redo_stack.append(self.snapshot())
        self.restore_snapshot(self.undo_stack.pop())
        self.refresh_layers_ui()
        self.refresh_frames_ui()
        self.render()

    def redo(self):
        if not self.redo_stack:
            return self.flash("Nothing to redo")
        self.undo_stack.append(self.snapshot())
        self.restore_snapshot(self.redo_stack.pop())
        self.refresh_layers_ui()
        self.refresh_frames_ui()
        self.render()

    def clear_canvas(self):
        if self.layer.locked:
            return self.flash("Layer is locked")
        self.pending = self.snapshot()
        fill_val = "#ffffff" if self.frame.active_layer == 0 else None
        for r in range(self.rows):
            for c in range(self.cols):
                self.pixels[r][c] = fill_val
        self.render()
        self.end_edit()

    def new_canvas(self):
        if messagebox.askyesno("New Canvas", "Discard current project?"):
            self.rows = DEFAULT_ROWS
            self.cols = DEFAULT_COLS
            self.frames = [Frame(self.rows, self.cols)]
            self.current_frame_idx = 0
            self.selection_box = None
            self.undo_stack.clear()
            self.redo_stack.clear()
            self.refresh_layers_ui()
            self.refresh_frames_ui()
            self.fit_zoom()

    def toggle_grid(self):
        self.show_grid = not self.show_grid
        self.render()

    def set_zoom(self, z):
        self.zoom = max(MIN_ZOOM, min(MAX_ZOOM, z))
        self.render()

    def hover(self, event):
        r, c = self.cell_at(event)
        if self.in_bounds(r, c):
            x1 = self.canvas_offset_x + c * self.zoom
            y1 = self.canvas_offset_y + r * self.zoom
            self.canvas.coords(self.cursor_id, x1, y1, x1 + self.zoom, y1 + self.zoom)
            self.canvas.itemconfig(self.cursor_id, outline=C["cursor"])
            self.canvas.tag_raise(self.cursor_id)
            self.pos_lbl.config(text=f"X: {c}  Y: {r}")
        else:
            self.hover_leave()

    def hover_leave(self, _=None):
        self.canvas.itemconfig(self.cursor_id, outline="")
        self.pos_lbl.config(text="X: -  Y: -")

    def press(self, event, button):
        if self.ai_animating:
            return
        r, c = self.cell_at(event)
        color = self.primary if button == 1 else self.secondary
        if self.tool == "select":
            r, c = self.clamp(r, c)
            self.stroking = True
            self.start = (r, c)
            self.selection_box = (r, c, r, c)
            self.render()
            return
        if self.tool == "picker":
            if self.in_bounds(r, c):
                img = self.composite_frame_image(self.frame)
                rgb = img.getpixel((c, r))
                picked = "#%02x%02x%02x" % (rgb[0], rgb[1], rgb[2])
                if button == 1:
                    self.primary = picked
                else:
                    self.secondary = picked
                self.refresh_colors()
            return
        if self.tool == "text":
            if self.in_bounds(r, c):
                self.prompt_and_stamp_text(r, c)
            return
        if self.layer.locked:
            return self.flash("Layer is locked. Switch to an active layer.")
        if self.tool == "sticker":
            if self.in_bounds(r, c):
                self.pending = self.snapshot()
                self.stamp_sticker(r, c)
                self.end_edit()
            return
        if self.tool == "fill":
            if not self.in_bounds(r, c):
                return
            self.pending = self.snapshot()
            cells = self.flood_region(r, c, color)
            self.paint(cells, color)
            self.end_edit()
            return

        self.pending = self.snapshot()
        self.stroking = True
        erase_val = "#ffffff" if self.frame.active_layer == 0 else None
        self.stroke_color = erase_val if self.tool == "erase" else color
        if self.tool in SHAPE_TOOLS:
            self.start = self.clamp(r, c)
        else:
            self.last = (r, c)
            cells = self.brush_cells([(r, c)])
            self.paint(cells, self.stroke_color)

    def drag(self, event):
        if not self.stroking:
            return
        r, c = self.cell_at(event)
        if self.tool == "select":
            r, c = self.clamp(r, c)
            self.selection_box = (self.start[0], self.start[1], r, c)
            self.render()
            return
        if self.tool in SHAPE_TOOLS:
            self.preview_shape(self.clamp(r, c))
            return
        prev = self.last if self.last is not None else (r, c)
        cells = self.brush_cells(line_cells(prev[0], prev[1], r, c))
        self.paint(cells, self.stroke_color)
        self.last = (r, c)

    def release(self, event):
        if not self.stroking:
            return
        if self.tool == "select":
            self.stroking = False
            self.update_status()
            return
        if self.tool in SHAPE_TOOLS:
            r, c = self.cell_at(event)
            self.preview_shape(self.clamp(r, c))
        self.stroking = False
        self.last = None
        self.start = None
        self.end_edit()

    def paint(self, cells, color):
        changed = False
        dirty = []
        for r, c in cells:
            if self.in_bounds(r, c) and self.pixels[r][c] != color:
                self.pixels[r][c] = color
                dirty.append((r, c))
                changed = True
        if changed:
            self.update_region_fast(dirty)

    def preview_shape(self, end):
        snap_frames, snap_idx = self.pending
        base_grid = snap_frames[snap_idx].layers[self.frame.active_layer].grid
        for r in range(self.rows):
            self.pixels[r] = base_grid[r][:]
        raw_cells = shape_cells(self.tool, self.start, end, self.filled.get())
        cells = self.expand_symmetry(raw_cells)
        for r, c in cells:
            if self.in_bounds(r, c):
                self.pixels[r][c] = self.stroke_color
        self.render()

    def flood_region(self, r, c, new_color):
        target = self.pixels[r][c]
        if target == new_color:
            return []
        barrier = self.lineart_grid()
        if barrier is not None and barrier[r][c] is not None:
            return []
        seen = {(r, c)}
        todo = deque([(r, c)])
        region = []
        while todo:
            cr, cc = todo.popleft()
            region.append((cr, cc))
            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nr, nc = cr + dr, cc + dc
                if not self.in_bounds(nr, nc) or (nr, nc) in seen:
                    continue
                if self.pixels[nr][nc] != target:
                    continue
                if barrier is not None and barrier[nr][nc] is not None:
                    continue
                seen.add((nr, nc))
                todo.append((nr, nc))
        return region

if __name__ == "__main__":
    root = tk.Tk()
    app = PixelStudio(root)
    root.mainloop()