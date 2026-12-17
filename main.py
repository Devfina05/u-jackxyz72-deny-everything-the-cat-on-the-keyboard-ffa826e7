#!/usr/bin/env python3
"""Deny Everything: The Cat on the Keyboard.

A one-frame cartoon drawn entirely with the Python standard library:
a huge orange tabby sits squarely on a keyboard, one paw still planted
on the keys and the other raised in protest, side-eyeing the viewer
while the monitor behind it glows with the gibberish it just typed --
and, worse, an e-mail to the boss marked SENT.

Rendered at 2x and box-downsampled to 1024x1024 for clean edges.
Writes /output/entry.png (falls back to ./entry.png locally).
"""

import math
import os
import struct
import zlib

SS = 2                 # supersampling factor
W = H = 1024           # final size
CW, CH = W * SS, H * SS

# ---------------------------------------------------------------- palette
INK = (38, 28, 46)
WALL_TOP = (44, 58, 110)
WALL_BOT = (24, 30, 64)
GLOW = (86, 104, 168)
DESK = (96, 58, 40)
DESK_TOP = (128, 80, 52)
MON_FRAME = (26, 28, 44)
SCREEN = (16, 54, 44)
SCREEN_TXT = (126, 255, 190)
SCREEN_DIM = (52, 170, 120)
RED = (232, 64, 72)
WHITE = (255, 252, 244)
CREAM = (255, 238, 205)
ORANGE = (245, 150, 52)
ORANGE_D = (214, 108, 30)
ORANGE_L = (255, 186, 96)
PINK = (255, 138, 158)
BLUSH = (255, 166, 140)
KEYBOARD = (52, 56, 84)
KEYBOARD_EDGE = (34, 36, 60)
KEY = (222, 226, 240)
KEY_D = (178, 186, 212)
KEY_HOT = (255, 204, 72)
BLUE = (110, 200, 255)
GOLD = (255, 210, 84)


def blend(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.px = bytearray(w * h * 3)

    def _span(self, y, x0, x1, col):
        if y < 0 or y >= self.h:
            return
        x0 = max(0, x0)
        x1 = min(self.w - 1, x1)
        if x1 < x0:
            return
        i = (y * self.w + x0) * 3
        n = x1 - x0 + 1
        self.px[i:i + n * 3] = bytes(col) * n

    def rect(self, x, y, w, h, col):
        x, y, w, h = (int(v * SS) for v in (x, y, w, h))
        for yy in range(y, y + h):
            self._span(yy, x, x + w - 1, col)

    def ellipse(self, cx, cy, rx, ry, col):
        cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
        for yy in range(int(cy - ry), int(cy + ry) + 1):
            t = (yy - cy) / ry
            if abs(t) > 1:
                continue
            dx = rx * math.sqrt(1 - t * t)
            self._span(yy, int(cx - dx), int(cx + dx), col)

    def circle(self, cx, cy, r, col):
        self.ellipse(cx, cy, r, r, col)

    def rrect(self, x, y, w, h, r, col):
        self.rect(x + r, y, w - 2 * r, h, col)
        self.rect(x, y + r, w, h - 2 * r, col)
        for cx, cy in ((x + r, y + r), (x + w - r, y + r),
                       (x + r, y + h - r), (x + w - r, y + h - r)):
            self.circle(cx, cy, r, col)

    def polygon(self, pts, col):
        pts = [(x * SS, y * SS) for x, y in pts]
        ys = [p[1] for p in pts]
        for yy in range(int(min(ys)), int(max(ys)) + 1):
            nodes = []
            for i in range(len(pts)):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % len(pts)]
                if (y1 <= yy < y2) or (y2 <= yy < y1):
                    nodes.append(x1 + (yy - y1) / (y2 - y1) * (x2 - x1))
            nodes.sort()
            for i in range(0, len(nodes) - 1, 2):
                self._span(yy, int(nodes[i]), int(nodes[i + 1]), col)

    def line(self, x1, y1, x2, y2, width, col):
        dist = math.hypot(x2 - x1, y2 - y1)
        steps = max(1, int(dist / max(1.0, width * 0.35)))
        for i in range(steps + 1):
            t = i / steps
            self.circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t,
                        width / 2, col)

    def polyline(self, pts, width, col):
        for a, b in zip(pts, pts[1:]):
            self.line(a[0], a[1], b[0], b[1], width, col)

    def arc(self, cx, cy, rx, ry, a0, a1, width, col):
        steps = max(8, int(abs(a1 - a0) * max(rx, ry) / max(1.0, width * 0.35)))
        prev = None
        for i in range(steps + 1):
            a = a0 + (a1 - a0) * i / steps
            p = (cx + rx * math.cos(a), cy + ry * math.sin(a))
            if prev:
                self.line(prev[0], prev[1], p[0], p[1], width, col)
            prev = p

    def outline_ellipse(self, cx, cy, rx, ry, width, col):
        self.arc(cx, cy, rx, ry, 0, math.tau, width, col)

    def outline_rrect(self, x, y, w, h, r, width, col):
        self.rrect(x - width / 2, y - width / 2, w + width, h + width,
                   r + width / 2, col)

    def outline_polygon(self, pts, width, col):
        for a, b in zip(pts, pts[1:] + pts[:1]):
            self.line(a[0], a[1], b[0], b[1], width, col)


# ---------------------------------------------------------------- 5x7 font
FONT = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "C": [".####", "#....", "#....", "#....", "#....", "#....", ".####"],
    "D": ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "G": [".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": [".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "J": ["..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."],
    "K": ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "M": ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "Q": [".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "V": ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "W": ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"],
    "X": ["#...#", ".#.#.", "..#..", "..#..", "..#..", ".#.#.", "#...#"],
    "Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    "Z": ["#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"],
    "0": [".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."],
    "1": ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "2": [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"],
    "3": ["#####", "...#.", "..#..", "...#.", "....#", "#...#", ".###."],
    "4": ["...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."],
    "5": ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."],
    "6": [".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."],
    "7": ["#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."],
    "8": [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."],
    "9": [".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."],
    "!": ["..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."],
    "?": [".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."],
    "'": ["..#..", "..#..", ".#...", ".....", ".....", ".....", "....."],
    ":": [".....", "..#..", "..#..", ".....", "..#..", "..#..", "....."],
    ";": [".....", "..#..", "..#..", ".....", "..#..", "..#..", ".#..."],
    ",": [".....", ".....", ".....", ".....", "..#..", "..#..", ".#..."],
    ".": [".....", ".....", ".....", ".....", ".....", ".....", "..#.."],
    "-": [".....", ".....", ".....", "#####", ".....", ".....", "....."],
    "/": ["....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."],
    " ": ["....."] * 7,
}


def text_width(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(cv, s, x, y, scale, col, bold=0):
    """Draw bitmap text; (x, y) is the top-left, scale = px per cell."""
    cx = x
    for ch in s.upper():
        glyph = FONT.get(ch, FONT["?"])
        for row, line in enumerate(glyph):
            for col_i, bit in enumerate(line):
                if bit == "#":
                    cv.rect(cx + col_i * scale - bold, y + row * scale - bold,
                            scale + 2 * bold, scale + 2 * bold, col)
        cx += 6 * scale
    return cx


def draw_text_centered(cv, s, cx, y, scale, col, bold=0):
    draw_text(cv, s, cx - text_width(s, scale) / 2, y, scale, col, bold)


# ---------------------------------------------------------------- scene
def draw_background(cv):
    for y in range(0, 1024, 4):
        cv.rect(0, y, 1024, 4, blend(WALL_TOP, WALL_BOT, y / 1024))
    # soft spotlight glow behind the cat
    for i in range(9, 0, -1):
        t = i / 9
        cv.ellipse(452, 500, 150 + 330 * t, 140 + 320 * t,
                   blend(GLOW, WALL_BOT, 0.25 + 0.7 * t))
    # a few sleepy stars / dust dots on the wall
    for x, y, r in ((70, 300, 5), (120, 210, 4), (950, 500, 5),
                    (60, 560, 4), (985, 180, 4), (905, 610, 4)):
        cv.circle(x, y, r, blend(GLOW, WHITE, 0.45))
    # desk
    cv.rect(0, 800, 1024, 224, DESK)
    cv.rect(0, 800, 1024, 16, DESK_TOP)


def draw_monitor(cv):
    # stand
    cv.polygon([(735, 470), (795, 470), (825, 545), (705, 545)], MON_FRAME)
    cv.rrect(680, 538, 170, 22, 10, MON_FRAME)
    # frame + screen, behind the cat on the right
    cv.outline_rrect(548, 58, 452, 392, 26, 10, INK)
    cv.rrect(548, 58, 452, 392, 26, MON_FRAME)
    cv.rrect(572, 82, 404, 344, 14, SCREEN)
    # mail header bar
    cv.rrect(572, 82, 404, 62, 14, blend(SCREEN, WHITE, 0.16))
    cv.rect(572, 118, 404, 26, blend(SCREEN, WHITE, 0.16))
    draw_text(cv, "TO:BOSS", 590, 100, 4, WHITE, bold=1)
    # the fatal SENT stamp, tilted by drawing it on a red badge
    cv.rrect(824, 90, 134, 46, 10, RED)
    draw_text_centered(cv, "SENT!", 891, 99, 4, WHITE, bold=1)
    # gibberish the cat typed, big and glowing
    lines = ["ASDFGHJKL;;;", "QWERTYUIOP", "ZXCVBNM,,,,"]
    for i, s in enumerate(lines):
        y = 176 + i * 68
        draw_text(cv, s, 714, y, 3.6, SCREEN_DIM, bold=2)
        draw_text(cv, s, 712, y - 2, 3.6, SCREEN_TXT, bold=1)
    # blinking cursor block after the last line
    cv.rect(712, 384, 20, 26, SCREEN_TXT)
    # little power light
    cv.circle(774, 437, 6, SCREEN_TXT)


def draw_keyboard(cv):
    # shadow, then the board as a wide trapezoid in the foreground
    cv.ellipse(512, 1006, 470, 40, blend(DESK, INK, 0.45))
    board = [(118, 792), (906, 792), (992, 1024), (32, 1024)]
    cv.polygon(board, KEYBOARD_EDGE)
    top = [(132, 806), (892, 806), (966, 1012), (58, 1012)]
    cv.polygon(top, KEYBOARD)
    # rows of chunky keys, wider as they come toward the viewer
    rows = [
        (824, 40, 13, 56),
        (878, 46, 12, 62),
        (940, 54, 11, 70),
    ]
    hot = {(0, 9), (0, 10), (1, 8), (2, 9)}   # keys taking the damage
    for ri, (y, kh, count, kw) in enumerate(rows):
        total = count * kw + (count - 1) * 10
        x = 512 - total / 2 + (14 if ri == 1 else 0)
        for ki in range(count):
            col = KEY_HOT if (ri, ki) in hot else (KEY if (ki + ri) % 2 else KEY_D)
            cv.rrect(x, y, kw, kh, 9, blend(col, INK, 0.35))
            cv.rrect(x, y - 5, kw, kh, 9, col)
            x += kw + 10
    # space bar, half sat on
    cv.rrect(322, 1000, 380, 34, 10, blend(KEY, INK, 0.35))
    cv.rrect(322, 995, 380, 34, 10, KEY)
    # ENTER key under the tail tip, glowing with guilt
    cv.rrect(838, 878, 104, 46, 10, blend(RED, INK, 0.3))
    cv.rrect(838, 872, 104, 46, 10, RED)
    draw_text_centered(cv, "ENTER", 890, 886, 3, WHITE, bold=0)


def draw_tail(cv):
    # tail curls out to the right and its tip rests, damningly, on ENTER
    pts = [(648, 768), (790, 756), (872, 796), (898, 848)]
    cv.polyline(pts, 62, INK)
    cv.polyline(pts, 48, ORANGE)
    for x, y in ((762, 758), (840, 778)):
        cv.line(x, y - 22, x + 10, y + 22, 13, ORANGE_D)
    cv.circle(898, 848, 30, ORANGE_L)
    cv.line(884, 826, 896, 852, 9, ORANGE_D)


def draw_cat_body(cv):
    # haunches spread over the keyboard
    cv.ellipse(452, 772, 272, 196, INK)
    cv.ellipse(452, 762, 262, 188, ORANGE)
    # cream belly
    cv.ellipse(452, 800, 150, 138, CREAM)
    # side stripes
    for sx, sy, ex, ey in ((228, 700, 292, 724), (220, 762, 288, 776),
                           (676, 700, 612, 724), (684, 762, 616, 776)):
        cv.line(sx, sy, ex, ey, 17, ORANGE_D)
    # little hind feet poking out at the front corners
    for fx in (238, 666):
        cv.ellipse(fx, 918, 74, 42, INK)
        cv.ellipse(fx, 912, 68, 38, ORANGE_L)
        for tx in (-34, 0, 34):
            cv.line(fx + tx, 890, fx + tx, 914, 7, ORANGE_D)


def draw_raised_paw(cv):
    """Left paw held up: the universal sign for 'wasn't me'."""
    cv.line(268, 700, 158, 548, 96, INK)
    cv.line(268, 700, 158, 548, 78, ORANGE)
    cv.line(210, 622, 176, 576, 15, ORANGE_D)
    # paw pad facing the viewer
    cv.ellipse(146, 508, 66, 76, INK)
    cv.ellipse(146, 508, 58, 68, ORANGE_L)
    cv.ellipse(146, 532, 30, 24, PINK)
    for tx, ty in ((104, 478), (132, 462), (162, 462), (188, 480)):
        cv.ellipse(tx, ty, 14, 18, PINK)
    # denial wave motion arcs
    for r in (92, 122):
        cv.arc(146, 508, r, r, math.radians(150), math.radians(235), 10,
               blend(GLOW, WHITE, 0.55))


def draw_planted_paw(cv):
    """Right paw still flat on the keys. Caught. Red-handed. Orange-pawed."""
    cv.line(618, 712, 716, 838, 100, INK)
    cv.line(618, 712, 716, 838, 82, ORANGE)
    cv.line(668, 772, 700, 806, 15, ORANGE_D)
    cv.ellipse(736, 862, 84, 52, INK)
    cv.ellipse(736, 856, 78, 47, ORANGE_L)
    for tx in (-48, -16, 16, 48):
        cv.line(736 + tx, 824, 736 + tx, 856, 8, ORANGE_D)
    # impact starbursts where the paw mashes the keys
    for cx, cy in ((640, 820), (838, 828)):
        for a in range(0, 360, 45):
            rad = math.radians(a)
            cv.line(cx + 16 * math.cos(rad), cy + 16 * math.sin(rad),
                    cx + 34 * math.cos(rad), cy + 34 * math.sin(rad),
                    8, GOLD)


def draw_head(cv):
    cx, cy = 452, 452
    # ears, flattened a little in alarm
    for sign in (-1, 1):
        ear = [(cx + sign * 96, cy - 168), (cx + sign * 238, cy - 268),
               (cx + sign * 252, cy - 84)]
        cv.outline_polygon(ear, 16, INK)
        cv.polygon(ear, ORANGE)
        inner = [(cx + sign * 140, cy - 150), (cx + sign * 222, cy - 226),
                 (cx + sign * 228, cy - 112)]
        cv.polygon(inner, PINK)
    # skull
    cv.ellipse(cx, cy, 238, 218, INK)
    cv.ellipse(cx, cy, 230, 210, ORANGE)
    # forehead tabby stripes
    for dx, ln in ((-72, 52), (0, 66), (72, 52)):
        cv.line(cx + dx, cy - 196, cx + dx, cy - 196 + ln, 20, ORANGE_D)
    # cheek stripes
    for sign in (-1, 1):
        cv.line(cx + sign * 226, cy + 18, cx + sign * 168, cy + 34, 16, ORANGE_D)
        cv.line(cx + sign * 218, cy + 74, cx + sign * 166, cy + 82, 16, ORANGE_D)
    # cream muzzle
    cv.ellipse(cx, cy + 112, 138, 92, CREAM)
    # blush
    cv.ellipse(cx - 168, cy + 78, 42, 24, BLUSH)
    cv.ellipse(cx + 168, cy + 78, 42, 24, BLUSH)

    # --- the innocent denying face ---
    # raised brows, high and hopeful
    cv.arc(cx - 92, cy - 74, 62, 40, math.radians(195), math.radians(340),
           15, INK)
    cv.arc(cx + 92, cy - 74, 62, 40, math.radians(200), math.radians(345),
           15, INK)
    # huge pleading eyes, pupils slid sideways: looking at nobody, honest
    for sign in (-1, 1):
        ex = cx + sign * 92
        cv.ellipse(ex, cy - 6, 62, 76, INK)
        cv.ellipse(ex, cy - 6, 55, 69, WHITE)
        px, py = ex - 24, cy - 30          # side-eye, up and away
        cv.circle(px, py, 27, INK)
        cv.circle(px - 9, py - 10, 10, WHITE)
        cv.circle(px + 10, py + 8, 5, WHITE)
        # upper lash line
        cv.arc(ex, cy - 6, 55, 69, math.radians(190), math.radians(350),
               11, INK)
    # tiny nose
    cv.polygon([(cx - 20, cy + 66), (cx + 20, cy + 66), (cx, cy + 92)], PINK)
    cv.outline_polygon([(cx - 20, cy + 66), (cx + 20, cy + 66),
                        (cx, cy + 92)], 6, INK)
    # small round 'o' mouth, mid-denial, shifted guiltily to one side
    cv.ellipse(cx + 34, cy + 128, 24, 30, INK)
    cv.ellipse(cx + 34, cy + 132, 15, 20, blend(RED, INK, 0.25))
    cv.ellipse(cx + 34, cy + 142, 11, 9, PINK)
    # whiskers, stiff with innocence
    for sign in (-1, 1):
        for dy, tilt in ((-6, -26), (16, 0), (38, 26)):
            cv.line(cx + sign * 96, cy + 84 + dy,
                    cx + sign * 252, cy + 84 + dy + tilt, 7, WHITE)
    # one guilty sweat drop flying off
    sx, sy = cx + 238, cy - 150
    cv.polygon([(sx, sy - 44), (sx - 24, sy + 16), (sx + 24, sy + 16)], BLUE)
    cv.circle(sx, sy + 14, 25, BLUE)
    cv.circle(sx - 8, sy + 6, 7, WHITE)


def draw_speech_bubble(cv):
    # tail first, pointing at the cat's head
    cv.polygon([(300, 196), (392, 196), (352, 300)], INK)
    cv.polygon([(308, 192), (384, 192), (354, 282)], WHITE)
    cv.outline_rrect(36, 36, 428, 172, 52, 12, INK)
    cv.rrect(36, 36, 428, 172, 52, WHITE)
    draw_text_centered(cv, "WASN'T", 250, 56, 9, INK, bold=2)
    draw_text_centered(cv, "ME!", 250, 128, 9, RED, bold=2)


def draw_flying_keys(cv):
    # two keycaps popped clean off the board
    for x, y, label, col in ((872, 636, "Q", KEY), (940, 724, "!", KEY_HOT)):
        cv.rrect(x, y, 62, 62, 14, INK)
        cv.rrect(x + 5, y + 5, 52, 52, 11, col)
        draw_text_centered(cv, label, x + 31, y + 14, 5, INK, bold=1)
    for x, y in ((848, 724), (952, 640)):
        cv.line(x, y, x - 26, y + 34, 8, blend(GLOW, WHITE, 0.6))


def render():
    cv = Canvas(CW, CH)
    draw_background(cv)
    draw_monitor(cv)
    draw_keyboard(cv)
    draw_cat_body(cv)
    draw_tail(cv)
    draw_raised_paw(cv)
    draw_head(cv)
    draw_planted_paw(cv)
    draw_flying_keys(cv)
    draw_speech_bubble(cv)
    return cv


# ---------------------------------------------------------------- png out
def downsample(cv):
    """Box-average the 2x canvas down to 1024x1024 RGB rows."""
    rows = []
    src, sw = cv.px, cv.w
    for y in range(H):
        row = bytearray(W * 3)
        base0 = (2 * y) * sw * 3
        base1 = (2 * y + 1) * sw * 3
        for x in range(W):
            i0 = base0 + 6 * x
            i1 = base1 + 6 * x
            o = 3 * x
            row[o] = (src[i0] + src[i0 + 3] + src[i1] + src[i1 + 3]) >> 2
            row[o + 1] = (src[i0 + 1] + src[i0 + 4] +
                          src[i1 + 1] + src[i1 + 4]) >> 2
            row[o + 2] = (src[i0 + 2] + src[i0 + 5] +
                          src[i1 + 2] + src[i1 + 5]) >> 2
        rows.append(bytes(row))
    return rows


def write_png(path, rows):
    raw = b"".join(b"\x00" + r for r in rows)

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n" +
           chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)) +
           chunk(b"IDAT", zlib.compress(raw, 9)) +
           chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)


def main():
    rows = downsample(render())
    try:
        os.makedirs("/output", exist_ok=True)
        out = "/output/entry.png"
        size = write_png(out, rows)
    except OSError:
        out = os.path.join(os.getcwd(), "entry.png")
        size = write_png(out, rows)
    print(f"wrote {out}: {W}x{H}, {size} bytes")


if __name__ == "__main__":
    main()
