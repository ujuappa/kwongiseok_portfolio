#!/usr/bin/env python3
"""Draws the tile-town art: a 1280x720 PNG of the whole town, plus one sprite
per place with a transparent background. First-pass places are drawn on a
640x360 grid shown 2x; places redrawn in the finer style (the cinema first)
draw inside `with fine():` in screen pixels.

Everything is drawn in code from palette.py, on the same layout as
src/scenes/tile-town-mockup/art.ts. Coarse coordinates are art pixels (half of
the 1280x720 screen). Light comes from the top left; shadows fall bottom right.

    python draw_town.py [out_dir]
"""
import os
import random
import sys

import numpy as np
from PIL import Image

W, H = 640, 360
OUT_DIR = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- palette
# The locked palette lives in palette.py (written by make_palette.py).
from palette import *  # noqa: E402,F401,F403

# ---------------------------------------------------------------- canvas
_col = {}


def col(c):
    if c not in _col:
        h = c.lstrip('#')
        _col[c] = np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)] + [255], np.float32) / 255
    return _col[c]


RES = 2  # screen pixels per art pixel of the first-pass art
_scale = [RES]


class fine:
    """Draw in screen pixels (1280x720), the finer grid the town is moving to.
    Outside this block, coordinates are first-pass art pixels (640x360), drawn 2x2."""

    def __enter__(self):
        _scale.append(1)

    def __exit__(self, *exc):
        _scale.pop()


class Canvas:
    def __init__(self, w=W * RES, h=H * RES):
        self.w, self.h = w, h
        self.a = np.zeros((h, w, 4), np.float32)

    def image(self):
        return Image.fromarray((self.a * 255 + 0.5).clip(0, 255).astype(np.uint8), 'RGBA')


T = Canvas()  # the canvas being drawn on


def r(x, y, w, h, c, al=1.0):
    """A filled rectangle; al < 1 blends it over what is there."""
    s = _scale[-1]
    x, y, w, h = x * s, y * s, w * s, h * s
    x0, y0, x1, y1 = max(0, x), max(0, y), min(T.w, x + w), min(T.h, y + h)
    if x1 <= x0 or y1 <= y0:
        return
    reg = T.a[y0:y1, x0:x1]
    cc = col(c)
    if al >= 1:
        reg[:] = cc
        return
    da = reg[..., 3:4]
    oa = al + da * (1 - al)
    reg[..., :3] = (cc[:3] * al + reg[..., :3] * da * (1 - al)) / np.maximum(oa, 1e-6)
    reg[..., 3:4] = oa


def p(x, y, c, al=1.0):
    r(x, y, 1, 1, c, al)


def pts(x, y, c, coords):
    for dx, dy in coords:
        p(x + dx, y + dy, c)


def box(x, y, w, h, fill):
    """The tile set's main shape: a fill with a one-pixel dark outline."""
    r(x, y, w, h, OUT)
    r(x + 1, y + 1, w - 2, h - 2, fill)


def ellipse(x, y, w, h, c, al=1.0):
    cx, cy = w / 2, h / 2
    for yy in range(h):
        xs = [xx for xx in range(w) if ((xx + .5 - cx) / cx) ** 2 + ((yy + .5 - cy) / cy) ** 2 <= 1]
        if xs:
            r(x + xs[0], y + yy, xs[-1] - xs[0] + 1, 1, c, al)


def oval(x, y, w, h, fill):
    ellipse(x, y, w, h, OUT)
    ellipse(x + 1, y + 1, w - 2, h - 2, fill)


def octo(x, y, w, h, cut, c, al=1.0):
    for row in range(h):
        inset = max(0, cut - row, cut - (h - 1 - row))
        r(x + inset, y + row, w - 2 * inset, 1, c, al)


def shade(x, y, w, h):
    """Ground shadow below and to the right of a footprint."""
    r(x + 3, y + h, w - 1, 3, SH, .28)
    r(x + w, y + 3, 3, h - 3, SH, .28)


def glow(x, y, w, h, c=None, al=.22):
    c = c or LIT
    ellipse(x, y, w, h, c, al)


# ---------------------------------------------------------------- parts
def roof(x, y, w, h, L, M, D, row=4):
    """A tiled roof seen from the front: staggered shingles, a lit ridge."""
    box(x, y, w, h, M)
    r(x + 1, y + 1, w - 2, 1, L)
    k = 0
    for yy in range(y + row, y + h - 3, row):
        r(x + 1, yy, w - 2, 1, D)
        off = 3 if k % 2 else 0
        for xx in range(x + 2 + off, x + w - 2, 6):
            p(xx, yy - 1, D)
            p(xx, yy - 2, D)
            p(xx + 1, yy - row + 1, L)
        k += 1
    r(x + 1, y + h - 3, w - 2, 2, D)
    r(x + 1, y + 2, 1, h - 5, L)


def wall(x, y, w, h, L, M, D, base=True):
    r(x, y, w, h, OUT)
    r(x + 1, y, w - 2, h - 1, M)
    r(x + 1, y, w - 2, 2, D)  # shade under the eaves
    r(x + 1, y + 2, 1, h - 3, L)
    r(x + w - 2, y + 2, 1, h - 3, D)
    if base:
        r(x + 1, y + h - 4, w - 2, 1, STONE_D)
        r(x + 1, y + h - 3, w - 2, 2, STONE)
        for bx in range(x + 3, x + w - 2, 6):
            p(bx, y + h - 3, STONE_D)


def window(x, y, w=9, h=9, lit=False, trim=None, cross=True):
    trim = trim or WHITE
    gM, gL, gD = (LIT, LIT_L, LIT_D) if lit else (GLASS, GLASS_L, GLASS_D)
    r(x, y, w, h, OUT)
    r(x + 1, y + 1, w - 2, h - 2, gM)
    r(x + 1, y + h - 2, w - 2, 1, gD)
    r(x + 1, y + 1, 2, 1, gL)
    p(x + 1, y + 2, gL)
    if cross:
        r(x + w // 2, y + 1, 1, h - 2, trim)
        r(x + 1, y + h // 2, w - 2, 1, trim)
    r(x - 1, y + h - 1, w + 2, 1, trim)  # sill
    r(x - 1, y + h, w + 2, 1, OUT)


def door(x, y, w=8, h=12, c=None, cL=None, cD=None, step=True):
    c, cL, cD = c or DOOR, cL or DOOR_L, cD or DOOR_D
    r(x - 1, y - 1, w + 2, h + 1, OUT)
    r(x, y, w, h, c)
    r(x, y, 1, h, cL)
    r(x + 1, y + 2, w - 3, 1, cD)
    r(x + 1, y + h // 2 + 1, w - 3, 1, cD)
    p(x + w - 2, y + h // 2, GOLD)
    if step:
        r(x - 2, y + h, w + 4, 1, STONE_L)
        r(x - 2, y + h + 1, w + 4, 1, STONE_D)


def cobble(x, y, w, h, seed=1):
    """Cobbled paving: rows of 4px stones, staggered."""
    rnd = random.Random(seed)
    r(x, y, w, h, P_D)
    yy = y
    while yy < y + h:
        rh = min(4, y + h - yy)
        xx = x - rnd.randrange(0, 5)
        while xx < x + w:
            sw = rnd.choice((5, 6, 7, 8))
            x0, x1 = max(x, xx), min(x + w, xx + sw)
            if x1 > x0:
                r(x0, yy, x1 - x0, rh, P)
                r(x0, yy, x1 - x0, 1, P_L)
                if rh == 4:
                    r(x0, yy + 3, x1 - x0, 1, P_D)
            xx += sw + 1
        yy += 5


# ---------------------------------------------------------------- nature
def _tree_sprite(seed, pal=None, fruit=None):
    pal = pal or (LEAF_L, LEAF, LEAF_D, LEAF_DD)
    rnd = random.Random(seed)
    jit = lambda: rnd.uniform(-.6, .6)
    circles = [(5.5 + jit(), 8.5 + jit(), 5.2), (12.5 + jit(), 8.5 + jit(), 5.2),
               (9 + jit(), 5 + jit(), 5.3), (9, 10.5, 5.8)]
    inside = lambda x, y: any((x + .5 - cx) ** 2 + (y + .5 - cy) ** 2 <= rr * rr for cx, cy, rr in circles)
    spr = {}
    # trunk
    for yy in range(14, 21):
        for xx in range(6, 12):
            edge = xx in (6, 11) or yy == 20
            spr[(xx, yy)] = OUT if edge else (TRUNK_D if xx >= 9 else TRUNK)
    spr[(7, 17)] = TRUNK_D
    for yy in range(18):
        for xx in range(19):
            if not inside(xx, yy):
                continue
            edge = not all(inside(xx + dx, yy + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            if edge:
                spr[(xx, yy)] = OUT
                continue
            local = min(((xx + .5 - cx) * .6 + (yy + .5 - cy) * .8) / rr
                        for cx, cy, rr in circles if (xx + .5 - cx) ** 2 + (yy + .5 - cy) ** 2 <= rr * rr)
            glob = ((xx - 9) * .5 + (yy - 8) * .9) / 9
            v = .55 * local + .45 * glob + rnd.uniform(-.06, .06)
            spr[(xx, yy)] = pal[0] if v < -.42 else pal[1] if v < .12 else pal[2] if v < .5 else pal[3]
    if fruit:
        for fx, fy in ((5, 7), (12, 6), (9, 11), (14, 10), (4, 11)):
            if spr.get((fx, fy)) not in (OUT, None):
                spr[(fx, fy)] = fruit
    return spr


def _bush_sprite(seed, w=12, h=9):
    rnd = random.Random(seed)
    circles = [(w * .3, h * .58, h * .45), (w * .7, h * .58, h * .45), (w * .5, h * .42, h * .48)]
    inside = lambda x, y: any((x + .5 - cx) ** 2 + (y + .5 - cy) ** 2 <= rr * rr for cx, cy, rr in circles)
    spr = {}
    for yy in range(h):
        for xx in range(w):
            if not inside(xx, yy):
                continue
            edge = not all(inside(xx + dx, yy + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            v = ((xx - w / 2) * .5 + (yy - h / 2) * .9) / h + rnd.uniform(-.08, .08)
            spr[(xx, yy)] = OUT if edge else LEAF_L if v < -.25 else LEAF if v < .2 else LEAF_D
    return spr


def build_sprites():
    global TREES, TREES_DARK, APPLE_TREE, BUSH, BUSH_S
    TREES = [_tree_sprite(s) for s in range(6)]
    TREES_DARK = [_tree_sprite(s + 20, (LEAF, LEAF_D, LEAF_DD, LEAF_DDD)) for s in range(4)]
    APPLE_TREE = _tree_sprite(41, fruit=RED)
    BUSH = _bush_sprite(5)
    BUSH_S = _bush_sprite(9, 10, 8)


build_sprites()


def stamp(spr, x, y):
    for (sx, sy), c in spr.items():
        p(x + sx, y + sy, c)


def tree(x, y, spr=None):
    ellipse(x + 2, y + 17, 17, 5, SH, .28)
    stamp(spr or TREES[(x * 7 + y * 3) % len(TREES)], x, y)


def bush(x, y, small=False, flowers=None):
    spr = BUSH_S if small else BUSH
    w = 10 if small else 12
    ellipse(x + 1, y + (6 if small else 7), w, 3, SH, .28)
    stamp(spr, x, y)
    if flowers:
        for fx, fy in ((3, 3), (7, 2), (5, 5)):
            p(x + fx, y + fy, flowers)


def tuft(x, y, c=None, tip=None):
    c, tip = c or G_D, tip or G_L
    pts(x, y, c, ((0, 1), (0, 2), (1, 2), (2, 0), (2, 1), (3, 2), (4, 1)))
    p(x + 2, y - 1, tip)


def flower(x, y, c):
    pts(x, y, c, ((1, 0), (0, 1), (2, 1), (1, 2)))
    p(x + 1, y + 1, GOLD if c != GOLD else '#e08a2e')


def ground():
    rnd = random.Random(7)
    r(0, 0, W, H, G)
    for _ in range(45):  # faint lighter patches
        ellipse(rnd.randrange(-10, W), rnd.randrange(-4, H), rnd.randrange(14, 34), rnd.randrange(6, 12), G_PATCH)
    for _ in range(420):
        tuft(rnd.randrange(-2, W), rnd.randrange(-2, H))
    for _ in range(140):
        p(rnd.randrange(W), rnd.randrange(H), G_L)
    for _ in range(70):
        flower(rnd.randrange(W), rnd.randrange(H), rnd.choice((WHITE, PINK, GOLD, WHITE)))


# ---------------------------------------------------------------- streets
def streets():
    # main street, full width
    r(0, 171, W, 1, G_DD, .5)
    cobble(0, 172, W, 19, seed=4)
    r(0, 172, W, 1, P_DD)
    r(0, 191, W, 1, P_DD)
    r(0, 192, W, 2, SH, .18)
    # the lane along the outskirts
    rnd = random.Random(11)
    r(0, 340, W, 14, DIRT)
    r(0, 340, W, 1, DIRT_D)
    r(0, 341, W, 1, DIRT_L)
    r(0, 353, W, 1, DIRT_D)
    for x in range(0, W, 23):  # wheel ruts
        r(x + rnd.randrange(4), 345, rnd.randrange(8, 16), 1, DIRT_D)
        r(x + rnd.randrange(4), 349, rnd.randrange(8, 16), 1, DIRT_D)
    for _ in range(50):
        x, y = rnd.randrange(W), rnd.randrange(342, 352)
        p(x, y, DIRT_L)
        p(x, y + 1, DIRT_D)
    for _ in range(26):  # grass creeping over the edges
        tuft(rnd.randrange(W), rnd.choice((338, 352)))


# ---------------------------------------------------------------- places
def newsroom():
    shade(24, 58, 80, 46)
    # bundles of today's papers, stacked by the wall
    for bx, by in ((6, 97), (6, 92), (7, 87), (14, 98), (14, 93)):
        box(bx, by, 12, 6, PAPER)
        r(bx + 1, by + 1, 10, 1, WHITE)
        r(bx + 1, by + 3, 10, 1, PAPER_LINE)
        r(bx + 10, by + 1, 1, 4, CREAM_D)
        r(bx + 5, by, 1, 6, WOOD_D)  # twine
    wall(26, 78, 76, 26, CREAM_L, CREAM, CREAM_D)
    roof(24, 58, 80, 22, SLATE_L, SLATE, SLATE_D)
    # chimney, with the press's smoke drifting off
    box(84, 55, 9, 12, BRICK)
    r(85, 56, 1, 10, BRICK_L)
    r(85, 59, 7, 1, BRICK_D)
    r(85, 63, 7, 1, BRICK_D)
    p(88, 60, BRICK_D)
    p(88, 61, BRICK_D)
    r(83, 55, 11, 2, OUT)
    r(84, 55, 9, 1, STONE_L)
    for sx, sy, sw, sh in ((92, 52, 6, 5), (97, 54, 8, 6), (105, 56, 8, 6), (113, 57, 6, 5), (119, 58, 4, 3)):
        ellipse(sx, sy, sw, sh, SMOKE_D)
        ellipse(sx, sy, sw - 1, sh - 1, SMOKE)
    # front window: the printing press at work
    r(30, 84, 26, 15, OUT)
    r(31, 85, 24, 13, PRESS_ROOM)
    r(31, 85, 24, 2, PRESS_ROOM_L)
    r(31, 93, 24, 1, PAPER)  # paper web
    for rx in (34, 44):
        oval(rx, 87, 8, 8, STEEL)
        p(rx + 2, 89, STEEL_L)
        p(rx + 3, 89, STEEL_L)
        p(rx + 2, 90, STEEL_L)
        p(rx + 4, 91, INK)
    r(31, 91, 3, 1, PAPER)
    r(42, 91, 2, 1, PAPER)
    r(46, 95, 8, 2, PAPER)  # fresh stack
    r(47, 94, 6, 1, WHITE)
    r(29, 98, 28, 1, WHITE)
    r(29, 99, 28, 1, OUT)
    # door with a striped awning
    door(62, 91, 9, 13)
    r(59, 86, 15, 4, OUT)
    for i in range(13):
        r(60 + i, 87, 1, 2, RED if (i // 2) % 2 == 0 else WHITE)
    r(60, 89, 13, 1, RED_D)
    # the news board: today's pages pinned up
    r(76, 83, 22, 14, OUT)
    r(77, 84, 20, 12, WOOD)
    r(78, 85, 18, 10, CORK)
    for px, py, pw, ph in ((79, 86, 6, 8), (86, 85, 5, 5), (86, 91, 5, 4), (92, 86, 3, 7)):
        r(px, py, pw, ph, PAPER)
        for ly in range(py + 2, py + ph - 1, 2):
            r(px + 1, ly, pw - 2, 1, PAPER_LINE)
        p(px + pw // 2, py, RED)
    r(80, 88, 4, 2, STEEL_D)  # a photo on the front page


def school():
    shade(130, 62, 66, 86)
    wall(132, 94, 62, 54, CREAM_L, CREAM_WALL, CREAM_D)
    roof(130, 62, 66, 34, BRICK_L, BRICK, BRICK_D)
    # bell cupola
    box(154, 68, 18, 16, CREAM)
    r(155, 69, 1, 14, CREAM_L)
    r(170, 69, 1, 14, CREAM_D)
    r(158, 71, 10, 11, OUT)
    r(159, 72, 8, 10, INK_L)
    p(159, 72, OUT)
    p(166, 72, OUT)
    r(162, 73, 2, 1, GOLD_D)
    r(161, 74, 4, 1, GOLD)
    for yy in range(75, 78):
        r(160, yy, 6, 1, GOLD)
        p(160, yy, GOLD_L)
    r(159, 78, 8, 1, GOLD_D)
    r(162, 79, 2, 2, BRONZE)
    r(152, 83, 22, 2, OUT)
    r(153, 83, 20, 1, CREAM_D)
    for i in range(11):  # pyramid cap
        half = i + 2
        y = 57 + i
        r(163 - half, y, half * 2, 1, OUT)
        if half > 1:
            r(164 - half, y, half - 1, 1, BRICK_L)
            r(163, y, half - 1, 1, BRICK_D)
    r(151, 67, 24, 1, OUT)
    p(163, 56, GOLD)
    # many windows
    for wy in (100, 116):
        for wx in (137, 149, 168, 180):
            window(wx, wy, 9, 9)
    window(137, 132, 9, 9)
    # double door under a fanlight
    r(156, 128, 14, 5, OUT)
    r(157, 129, 12, 4, GLASS)
    for fx in (159, 163, 166):
        p(fx, 130, WHITE)
        p(fx, 131, WHITE)
    door(157, 134, 12, 14, step=False)
    r(162, 134, 1, 14, DOOR_D)
    p(161, 141, GOLD)
    p(164, 141, GOLD)
    # a chalkboard by the door, with shapes from today's lesson
    r(174, 130, 17, 13, OUT)
    r(175, 131, 15, 11, WOOD)
    r(176, 132, 13, 8, CHALK)
    pts(177, 133, CHALK_MARK, ((2, 0), (1, 1), (3, 1), (0, 2), (1, 2), (2, 2), (3, 2), (4, 2)))  # triangle
    pts(183, 133, CHALK_MARK, ((1, 0), (0, 1), (2, 1), (1, 2)))  # circle
    pts(177, 137, CHALK_MARK, ((0, 1), (1, 0), (2, 1), (3, 0), (4, 1), (5, 0), (6, 1), (7, 0), (8, 1), (9, 0)))
    r(175, 140, 15, 1, WOOD_L)  # chalk tray
    p(178, 140, WHITE)
    # an apple on the sill
    r(143, 138, 2, 2, RED)
    p(143, 138, RED_L)
    p(144, 137, LEAF)
    # steps and the path to the street
    r(154, 148, 18, 1, STONE_L)
    r(154, 149, 18, 1, STONE_D)
    cobble(157, 150, 12, 22, seed=9)
    r(156, 150, 1, 22, P_DD)
    r(169, 150, 1, 22, P_DD)


def station():
    # rails
    rnd = random.Random(5)
    r(384, 135, 256, 29, BALLAST)
    for _ in range(260):
        p(rnd.randrange(384, 640), rnd.randrange(136, 163), rnd.choice((BALLAST_D, STONE_L)))
    r(384, 163, 256, 1, BALLAST_D)
    for x in range(388, 640, 6):
        r(x, 139, 3, 22, WOOD_D)
        r(x, 139, 3, 1, WOOD)
    for ry in (142, 154):
        r(384, ry, 256, 1, STEEL_L)
        r(384, ry + 1, 256, 1, STEEL)
        r(384, ry + 2, 256, 1, STEEL_D)
    # buffer stop
    box(384, 137, 8, 26, RED)
    for yy in range(139, 161, 4):
        r(385, yy, 6, 2, WHITE)
    r(392, 142, 3, 4, INK)
    r(392, 154, 3, 4, INK)
    # platform: 16px slabs, safety line along the edge
    r(383, 115, 257, 20, OUT)
    r(384, 116, 256, 18, PLATFORM)
    r(384, 116, 256, 1, PLATFORM_L)
    for x in range(399, 640, 16):
        r(x, 117, 1, 12, PLATFORM_D)
    r(384, 129, 256, 1, PLATFORM_D)
    r(384, 130, 256, 1, GOLD)
    r(384, 131, 256, 2, PLATFORM_L)
    r(384, 133, 256, 1, PLATFORM_D)
    r(384, 135, 256, 2, SH, .3)
    # station house
    shade(392, 60, 76, 56)
    wall(394, 82, 72, 34, CREAM_L, CREAM, CREAM_D)
    roof(392, 60, 76, 24, GREEN_L, GREEN, GREEN_D)
    oval(422, 62, 17, 17, GOLD)  # clock
    oval(424, 64, 13, 13, WHITE)
    for dx, dy in ((6, 2), (6, 10), (2, 6), (10, 6)):
        p(424 + dx, 64 + dy, INK)
    r(430, 67, 1, 4, INK)
    r(430, 70, 3, 1, INK)
    p(430, 70, RED)
    for wx in (401, 451):  # tall windows
        window(wx, 88, 9, 14)
        p(wx, 88, CREAM)
        p(wx + 8, 88, CREAM)
    # entrance under a green awning
    door(424, 101, 13, 15, c=GREEN_D, cL=GREEN, cD='#2f5e3b', step=False)
    r(425, 103, 5, 5, GLASS)
    r(431, 103, 5, 5, GLASS)
    p(425, 103, GLASS_L)
    p(431, 103, GLASS_L)
    r(420, 96, 21, 4, OUT)
    for i in range(19):
        p(421 + i, 97, GREEN_L if i % 3 else WHITE)
        p(421 + i, 98, GREEN if i % 3 else CREAM)
    # departures board on two posts (dots only, no words)
    r(447, 127, 2, 5, INK)
    r(465, 127, 2, 5, INK)
    r(444, 117, 26, 11, OUT)
    r(445, 118, 24, 9, INK)
    for xx in range(447, 467, 2):
        p(xx, 120, GOLD)
        p(xx, 122, GOLD if xx % 4 else GOLD_D)
        p(xx, 124, SIGNAL_GREEN if xx < 455 else GOLD_D)
    # luggage: someone is about to leave
    box(400, 121, 13, 9, LUGGAGE)
    r(401, 122, 11, 1, LUGGAGE_L)
    r(401, 125, 11, 1, WOOD_D)
    r(404, 119, 5, 2, OUT)
    p(406, 120, LUGGAGE)
    p(410, 123, GOLD)
    box(413, 123, 8, 7, GREEN)
    r(414, 124, 6, 1, GREEN_L)
    r(416, 126, 2, 2, GREEN_D)
    # bench on the platform, past the label
    r(487, 123, 22, 3, OUT)
    r(488, 124, 20, 1, WOOD_L)
    r(487, 126, 22, 3, OUT)
    r(488, 127, 20, 1, WOOD)
    r(489, 129, 1, 2, INK)
    r(506, 129, 1, 2, INK)
    # the train, pulling out of town to the right
    for lx, ly, lw in ((524, 146, 12), (530, 150, 14), (522, 155, 9)):
        r(lx, ly, lw, 1, WHITE, .75)
    for cx, cw in ((546, 52), (602, 52)):
        r(cx, 136, cw, 26, OUT)
        r(cx + 1, 137, cw - 2, 4, BLUE_L)  # roof, seen from above
        r(cx + 1, 137, cw - 2, 1, TRAIN_ROOF)
        r(cx + 1, 141, cw - 2, 1, BLUE_D)
        r(cx + 1, 142, cw - 2, 16, BLUE)
        for wx in range(cx + 5, cx + cw - 8, 11):
            r(wx, 144, 8, 6, OUT)
            r(wx + 1, 145, 6, 4, GLASS)
            r(wx + 1, 145, 2, 1, GLASS_L)
        r(cx + 1, 152, cw - 2, 2, RED)
        r(cx + 1, 156, cw - 2, 2, BLUE_D)
        for wx in (cx + 4, cx + 10, cx + cw - 14, cx + cw - 8):
            r(wx, 158, 4, 4, INK)
            p(wx + 1, 159, STEEL)
    r(598, 148, 4, 3, INK)  # coupling
    r(547, 147, 1, 3, RED_L)  # tail lamp
    p(547, 148, '#ffb0a0')


def silhouette(rects, fill):
    """Several rectangles drawn as one shape: a fill inside a one-pixel outline."""
    x0 = min(x for x, y, w, h in rects)
    y0 = min(y for x, y, w, h in rects)
    x1 = max(x + w for x, y, w, h in rects)
    y1 = max(y + h for x, y, w, h in rects)
    m = np.zeros((y1 - y0 + 2, x1 - x0 + 2), bool)
    for x, y, w, h in rects:
        m[y - y0 + 1:y - y0 + 1 + h, x - x0 + 1:x - x0 + 1 + w] = True
    inner = m[1:-1, 1:-1] & m[:-2, 1:-1] & m[2:, 1:-1] & m[1:-1, :-2] & m[1:-1, 2:]
    for yy, xx in zip(*np.nonzero(m[1:-1, 1:-1])):
        p(x0 + xx, y0 + yy, fill if inner[yy, xx] else OUT)


def figure(x, y, rows, fill):
    """A small shape from a text pattern ('X' = filled), outlined on the outside."""
    on = {(xx, yy) for yy, row in enumerate(rows) for xx, ch in enumerate(row) if ch == 'X'}
    for xx, yy in on:
        for nx, ny in ((xx - 1, yy), (xx + 1, yy), (xx, yy - 1), (xx, yy + 1)):
            if (nx, ny) not in on:
                p(x + nx, y + ny, OUT)
    for xx, yy in on:
        p(x + xx, y + yy, fill)


def glint(x, y, n=2, al=.7):
    """A short diagonal shine on glass, from the top left."""
    for i in range(n):
        p(x + i, y + n - 1 - i, WHITE, al)


def line_pts(x0, y0, x1, y1):
    """The pixels of a straight line, end to end."""
    out, dx, dy = [], abs(x1 - x0), -abs(y1 - y0)
    sx, sy = (1 if x1 > x0 else -1), (1 if y1 > y0 else -1)
    err = dx + dy
    while True:
        out.append((x0, y0))
        if (x0, y0) == (x1, y1):
            return out
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def neon(path):
    """A glowing tube along a 1px path: a near-white core, a bright rim, a soft halo."""
    core = set(path)
    xs, ys = [x for x, _ in core], [y for _, y in core]
    for y in range(min(ys) - 3, max(ys) + 4):
        for x in range(min(xs) - 3, max(xs) + 4):
            d = min((x - cx) ** 2 + (y - cy) ** 2 for cx, cy in core) ** .5
            if d == 0:
                p(x, y, NEON_L)
            elif d <= 1.5:
                p(x, y, NEON, .9)
            elif d <= 2.5:
                p(x, y, NEON, .32)
            elif d <= 3.6:
                p(x, y, NEON, .1)


# A tiny pixel font for painted signs: 5 rows tall, 1px between letters.
FONT = {
    'A': ('.X.', 'X.X', 'XXX', 'X.X', 'X.X'), 'C': ('.XX', 'X..', 'X..', 'X..', '.XX'),
    'D': ('XX.', 'X.X', 'X.X', 'X.X', 'XX.'), 'E': ('XXX', 'X..', 'XX.', 'X..', 'XXX'),
    'I': ('XXX', '.X.', '.X.', '.X.', 'XXX'), 'K': ('X.X', 'X.X', 'XX.', 'X.X', 'X.X'),
    'M': ('X...X', 'XX.XX', 'X.X.X', 'X...X', 'X...X'), 'N': ('X..X', 'XX.X', 'X.XX', 'X..X', 'X..X'),
    'O': ('.X.', 'X.X', 'X.X', 'X.X', '.X.'), 'P': ('XX.', 'X.X', 'XX.', 'X..', 'X..'),
    'R': ('XX.', 'X.X', 'XX.', 'X.X', 'X.X'), 'S': ('.XX', 'X..', '.X.', '..X', 'XX.'),
    'T': ('XXX', '.X.', '.X.', '.X.', '.X.'), '4': ('X.X', 'X.X', 'XXX', '..X', '..X'),
    ' ': ('..', '..', '..', '..', '..'),
}


def text_w(word):
    return sum(len(FONT[ch][0]) for ch in word) + len(word) - 1


def text(x, y, word, c):
    for ch in word:
        for yy, row in enumerate(FONT[ch]):
            for xx, on in enumerate(row):
                if on == 'X':
                    p(x + xx, y + yy, c)
        x += len(FONT[ch][0]) + 1


# Neon letters: each is one or more tube paths on an 11-row grid.
NEON_FONT = {
    'C': (6, [[(5, 1), (4, 0), (1, 0), (0, 1), (0, 9), (1, 10), (4, 10), (5, 9)]]),
    'I': (5, [[(0, 0), (4, 0)], [(2, 0), (2, 10)], [(0, 10), (4, 10)]]),
    'N': (6, [[(0, 10), (0, 0), (5, 10), (5, 0)]]),
    'E': (6, [[(5, 0), (0, 0), (0, 10), (5, 10)], [(0, 5), (4, 5)]]),
    'M': (7, [[(0, 10), (0, 0), (3, 5), (6, 0), (6, 10)]]),
    'A': (6, [[(0, 10), (0, 2), (2, 0), (3, 0), (5, 2), (5, 10)], [(0, 6), (5, 6)]]),
}


def neon_word_w(word, gap=4):
    return sum(NEON_FONT[ch][0] for ch in word) + gap * (len(word) - 1)


def neon_word(x, y, word, gap=4):
    path = []
    for ch in word:
        w, lines = NEON_FONT[ch]
        for ln in lines:
            for (ax, ay), (bx, by) in zip(ln, ln[1:]):
                path += line_pts(x + ax, y + ay, x + bx, y + by)
        x += w + gap
    neon(path)


def cinema():
    """The style reference for the finer grid (screen pixels). Rules it shows:
    - every silhouette has the 1px OUT outline; lines inside a shape use its own darkest tone
    - top faces are the lightest tone, front faces the base, creases and undersides the dark
    - things nearer the viewer sit lower; whatever sticks out casts a 6px SH shadow down-right
    - glass gets one diagonal glint; lit glass is warm; light sources spill a soft glow
    - signs carry real words: neon letters on the main sign, the 5px FONT on painted boxes
    """
    with fine():
        _cinema_hall()
        _cinema_entrance()


def _poster_screen(x, y, w, h, paint):
    """A backlit poster on the hall: dark frame, the picture, a glint and a faint glow."""
    glow(x - 4, y - 4, w + 8, h + 8, PURPLE_L, .1)
    box(x, y, w, h, INK)
    paint(x + 3, y + 3, w - 6, h - 6)
    glint(x + 3, y + 4, 3, .4)
    r(x + w, y + 6, 6, h - 6, SH, .28)


def _bands(sx, sy, sw, bands):
    """Horizontal colour bands with a dithered seam between each; returns the row below."""
    y = sy
    for i, (c, h) in enumerate(bands):
        r(sx, y, sw, h, c)
        if i:
            for x in range(sx + (y % 2), sx + sw, 2):
                p(x, y, bands[i - 1][0])
        y += h
    return y


def _paint_sunset(sx, sy, sw, sh):
    y = _bands(sx, sy, sw, ((PURPLE_D, 14), (PURPLE, 9), (PINK, 8), (GOLD_L, 2)))
    for dx, dy in ((3, 3), (13, 2), (20, 6), (7, 8), (17, 11)):
        p(sx + dx, sy + dy, CREAM_L)
    cx = sx + sw // 2
    ellipse(cx - 6, y - 5, 12, 10, GOLD_L)  # the sun, half under the sea
    ellipse(cx - 4, y - 4, 8, 7, LIT_L)
    r(sx, y, sw, sy + sh - y, BLUE_D)
    r(sx, y, sw, 1, BLUE)
    for i, yy in enumerate(range(y + 2, sy + sh, 3)):  # sun on the water
        w = max(2, 8 - i // 2 * 2)
        r(cx - w // 2 + i % 2, yy, w, 1, GOLD)


def _paint_night_city(sx, sy, sw, sh):
    y = _bands(sx, sy, sw, ((INK, 18), (BLUE_D, 16), (BLUE, 8)))
    r(sx, y, sw, sy + sh - y, BLUE)
    for dx, dy in ((2, 4), (9, 2), (15, 8), (22, 3), (5, 13), (19, 15)):
        p(sx + dx, sy + dy, CREAM_L)
    ellipse(sx + sw - 11, sy + 4, 8, 8, CREAM_L)  # a crescent moon
    ellipse(sx + sw - 9, sy + 3, 8, 8, INK)
    rnd = random.Random(8)
    x = sx
    for bw, bh in ((5, 22), (4, 30), (6, 18), (5, 36), (4, 24), (5, 28)):  # the skyline
        bw = min(bw, sx + sw - x)
        if bw <= 0:
            break
        top = sy + sh - bh
        r(x, top, bw, bh, SLATE_D if bh % 4 else INK_L)
        r(x, top, bw, 1, SLATE)
        for wy in range(top + 3, sy + sh - 2, 3):
            for wx in range(x + 1, x + bw - 1, 2):
                if rnd.random() < .45:
                    p(wx, wy, LIT if rnd.random() < .7 else LIT_L)
        x += bw
    if x < sx + sw:
        r(x, sy + sh - 20, sx + sw - x, 20, SLATE_D)


def _cinema_hall():
    """The big building behind: the auditoriums, in concrete panels."""
    HX0, HX1, HY0, HY1 = 10, 279, 389, 477  # outline box; HY1 is the row below the wall
    # pavement in front, with a kerb
    r(HX0, HY1, 275, 490 - HY1, P)
    r(HX0, HY1, 275, 1, P_L)
    for x in range(HX0 + 10, HX0 + 275, 14):
        r(x, HY1 + 1, 1, 9, P_D)
    r(HX0, 483, 275, 1, P_D)
    r(HX0, 487, 275, 1, STONE_L)
    r(HX0, 488, 275, 2, STONE_D)
    # ground shadow
    r(HX1, HY0 + 6, 6, HY1 - HY0 - 6, SH, .28)
    r(HX0 + 6, HY1, HX1 - HX0, 6, SH, .28)
    # the block
    box(HX0, HY0, HX1 - HX0, HY1 - HY0, STONE)
    L, R = HX0 + 1, HX1 - 2
    r(L, HY0 + 1, R - L + 1, 7, STONE_L)  # flat roof, seen from above
    for x in range(L + 7, R, 9):
        p(x, HY0 + 4, STONE)
    r(L, HY0 + 8, R - L + 1, 1, STONE)  # parapet lip
    r(L, HY0 + 9, R - L + 1, 1, STONE_D)  # crease
    for ax in (24, 40, 56):  # rooftop air units
        box(ax, HY0 + 1, 12, 6, STEEL)
        r(ax + 1, HY0 + 2, 10, 1, STEEL_L)
        for gx in range(ax + 2, ax + 10, 2):
            r(gx, HY0 + 3, 1, 3, STEEL_D)
    for vx in (226, 244):
        oval(vx, HY0 + 1, 8, 6, STEEL)
        p(vx + 3, HY0 + 2, STEEL_L)
    # concrete panels: a dark joint, then a lit bevel
    joints = (416, 429, 442, 455)
    for y in joints:
        r(L, y, R - L + 1, 1, STONE_D)
        r(L, y + 1, R - L + 1, 1, STONE_L)
    rows = [(HY0 + 10, joints[0] - HY0 - 10)] + [(a + 1, b - a - 1) for a, b in zip(joints, joints[1:] + (469,))]
    for i, (y, h) in enumerate(rows):
        for x in range(L + (13 if i % 2 else 0), R, 26):
            r(x, y, 1, h, STONE_D)
    r(L, HY0 + 10, 1, 469 - HY0 - 10, STONE_L)
    r(R, HY0 + 10, 1, 469 - HY0 - 10, STONE_D)
    r(L, 469, R - L + 1, 1, STONE_D)
    r(L, 470, R - L + 1, HY1 - 471, STONE_DD)  # base
    # a ribbon of lobby glass, lights on inside
    box(16, 401, 158, 11, SLATE_D)
    r(17, 402, 156, 2, SLATE)
    r(17, 408, 156, 3, INK_L)  # the lobby floor beyond
    for x in range(22, 172, 12):  # hanging lamps
        r(x - 1, 402, 1, 2, OUT)
        r(x - 2, 404, 3, 1, LIT_D)
        p(x - 1, 405, LIT_L)
        r(x - 3, 408, 5, 1, LIT_D, .6)
    for x in range(36, 172, 20):
        r(x, 402, 1, 9, OUT)
    glint(18, 405, 3, .5)
    # side exit, with its green light
    box(22, 448, 13, 22, STEEL)
    r(23, 449, 1, 21, STEEL_L)
    r(33, 449, 1, 21, STEEL_D)
    r(31, 459, 2, 1, STEEL_D)
    r(25, 445, 6, 2, SIGNAL_GREEN)
    glow(23, 443, 10, 6, SIGNAL_GREEN, .25)
    # two tall posters, lit from behind
    _poster_screen(186, 403, 33, 63, _paint_sunset)
    _poster_screen(230, 403, 33, 63, _paint_night_city)


def _cinema_entrance():
    """The red entrance in front: a neon sign, a ticket window and a door."""
    X0, X1, TOP = 62, 158, 416  # outline columns and top row; the bottom row is 484
    W_ = X1 - X0
    cx = X0 + W_ // 2
    # neon light spilling on the hall wall and the pavement
    for i, al in enumerate((.04, .04, .05)):
        glow(X0 - 12 + i * 8, TOP - 10 + i * 4, W_ + 24 - i * 16, 52 - i * 8, NEON, al)
    glow(cx - 42, 484, 84, 6, NEON, .16)
    # its shadow on the hall and the pavement
    r(X1, TOP + 7, 6, 469 - TOP - 7, SH, .28)
    r(X0 + 6, 485, W_, 3, SH, .28)
    box(X0, TOP, W_, 485 - TOP, FRONT)
    # top: a dark sign box, seen a little from above
    r(X0 + 1, TOP + 1, W_ - 2, 1, STEEL_D)
    r(X0 + 1, TOP + 2, W_ - 2, 2, INK_L)
    r(X0 + 1, TOP + 4, W_ - 2, 22, INK)
    sx0, sy0, sw, sh = X0 + 5, TOP + 6, W_ - 10, 19
    r(sx0, sy0, sw, 1, CREAM_L)  # white frame around the sign
    r(sx0, sy0 + sh - 1, sw, 1, CREAM_L)
    r(sx0, sy0, 1, sh, CREAM_L)
    r(sx0 + sw - 1, sy0, 1, sh, CREAM_L)
    # neon: CINEMA, between two sparkles
    nw = neon_word_w('CINEMA')
    neon_word(cx - nw // 2, sy0 + 4, 'CINEMA')
    for sx in (cx - nw // 2 - 9, cx + nw // 2 + 8):  # small sparkles
        neon(line_pts(sx, sy0 + 7, sx, sy0 + 11) + line_pts(sx - 2, sy0 + 9, sx + 2, sy0 + 9))
    # a bar of bulbs
    by = TOP + 26
    r(X0 + 1, by, W_ - 2, 1, STEEL_D)
    r(X0 + 1, by + 1, W_ - 2, 1, INK)
    r(X0 + 1, by + 2, W_ - 2, 1, OUT)
    r(X0 + 1, by + 3, W_ - 2, 2, FRONT_D)  # shadow under the bar
    for x in range(X0 + 4, X1 - 3, 6):
        glow(x - 2, by + 4, 6, 6, LIT, .22)
        p(x, by + 3, LIT_L)
        p(x + 1, by + 3, LIT)
        p(x, by + 4, LIT)
        p(x + 1, by + 4, LIT_D)
    r(X0 + 1, by + 5, 1, 483 - by - 4, FRONT_L)  # lit left edge
    r(X1 - 2, by + 5, 1, 483 - by - 4, FRONT_D)
    r(X0 + 1, 483, W_ - 2, 1, FRONT_DD)

    # painted light boxes over the openings
    def sign(x, w, word):
        r(x, 449, w, 7, CREAM_L)
        r(x, 449, w, 1, WHITE)
        r(x, 456, w, 1, FRONT_D)
        text(x + (w - text_w(word) + 1) // 2, 450, word, FRONT)
    sign(72, 32, 'TICKETS')
    sign(110, 37, 'ENTRANCE')

    # ticket window, with the popcorn machine behind the counter
    box(72, 458, 32, 18, WOOD_L)
    r(73, 459, 30, 1, LIT_L)
    for y in (464, 469):
        r(73, y, 14, 1, WOOD_D)
        for x in range(74, 86, 3):
            p(x, y - 1, CREAM_L if x % 2 else FRONT)
    box(89, 461, 12, 13, GLASS_L)  # popcorn machine
    r(90, 462, 10, 2, FRONT)
    r(90, 472, 10, 1, FRONT_D)
    rnd = random.Random(3)
    for y in range(467, 472):
        for x in range(90, 100):
            p(x, y, rnd.choice((CREAM_L, GOLD_L, LIT_L, CREAM_L)))
    pts(90, 466, CREAM_L, ((0, 0), (4, 0), (7, 0)))
    glint(74, 460, 3, .55)
    r(71, 476, 34, 1, CREAM_L)  # counter ledge
    r(71, 477, 34, 1, STONE)
    r(76, 475, 7, 1, GOLD)  # the brass ticket tray
    r(72, 478, 32, 5, INK)
    pts(76, 478, INK_L, ((0, 4), (1, 3), (2, 2), (3, 1), (4, 0)))
    # wall lamp between window and door
    r(105, 459, 3, 3, INK)
    p(106, 462, LIT_L)
    glow(102, 462, 9, 9, LIT, .22)
    # door, its narrow window lit from the lobby
    r(116, 457, 25, 27, OUT)
    r(117, 458, 23, 26, FRONT)
    r(117, 458, 1, 26, FRONT_L)
    r(139, 458, 1, 26, FRONT_D)
    box(124, 461, 9, 16, LIT)
    r(125, 462, 7, 2, LIT_L)
    p(128, 468, NEON_L)
    p(129, 468, NEON, .8)
    r(135, 467, 1, 6, STEEL_L)
    r(136, 467, 1, 6, STEEL_D)
    r(118, 479, 21, 3, FRONT_D)


def office():
    shade(144, 194, 96, 48)
    # facade
    r(146, 200, 92, 42, OUT)
    r(147, 200, 90, 41, STONE)
    r(147, 202, 1, 38, STONE_L)
    r(236, 202, 1, 38, STONE_D)
    r(147, 237, 90, 1, STONE_D)
    r(147, 238, 90, 3, STONE_DD)
    # flat roof, seen from above
    box(144, 193, 96, 10, SLATE)
    r(145, 194, 94, 1, SLATE_L)
    r(146, 196, 92, 5, ROOF_TOP)
    r(145, 201, 94, 1, SLATE_D)
    box(151, 195, 13, 6, STONE_L)  # air unit
    for gx in range(153, 162, 2):
        r(gx, 196, 1, 4, STONE_D)
    box(223, 195, 6, 5, STONE)
    # briefcase sign on the roof
    box(183, 192, 18, 11, BLUE_D)
    r(184, 193, 16, 1, BLUE)
    r(189, 195, 6, 1, OUT)
    p(189, 196, OUT)
    p(194, 196, OUT)
    box(186, 196, 12, 6, GOLD)
    r(187, 197, 10, 1, GOLD_L)
    r(187, 199, 10, 1, GOLD_D)
    r(191, 198, 2, 2, INK)
    # a ribbon of lit windows
    lit = (True, False, True, True, False, True)
    r(149, 205, 86, 14, OUT)
    for i, wx in enumerate(range(150, 234, 14)):
        on = lit[i]
        r(wx, 206, 13, 12, LIT if on else GLASS)
        r(wx, 206, 13, 1, LIT_L if on else GLASS_L)
        r(wx, 217, 13, 1, LIT_D if on else GLASS_D)
        if not on:
            pts(wx + 2, 208, GLASS_L, ((0, 2), (1, 1), (2, 0)))
    for wx in (163, 177, 191, 205, 219):
        r(wx, 206, 1, 12, OUT)
    r(149, 219, 86, 1, WHITE)
    # ground floor
    for wx, on in ((149, (True, False)), (207, (False, True))):
        r(wx, 223, 28, 13, OUT)
        for j in range(2):
            x0 = wx + 1 + j * 13
            r(x0, 224, 13 if j == 0 else 13, 11, LIT if on[j] else GLASS)
            r(x0, 224, 13, 1, LIT_L if on[j] else GLASS_L)
        r(wx + 14, 224, 1, 11, OUT)
    r(181, 220, 22, 3, OUT)  # canopy
    r(182, 221, 20, 1, BLUE_L)
    r(183, 223, 18, 19, OUT)
    r(184, 224, 16, 18, GLASS_D)
    r(184, 224, 16, 2, GLASS)
    r(191, 224, 2, 18, OUT)
    pts(185, 228, GLASS_L, ((0, 2), (1, 1), (2, 0)))
    pts(194, 228, GLASS_L, ((0, 2), (1, 1), (2, 0)))
    r(181, 242, 22, 1, STONE_L)
    # potted plants by the door
    for px in (177, 202):
        ellipse(px - 1, 228, 8, 9, OUT)
        ellipse(px, 229, 6, 7, LEAF)
        p(px + 1, 230, LEAF_L)
        p(px + 4, 233, LEAF_D)
        box(px, 236, 6, 6, WOOD)


def clocktower():
    shade(420, 196, 52, 48)
    wall(420, 218, 52, 26, STONE_L, STONE, STONE_D)
    roof(418, 213, 56, 8, SLATE_L, SLATE, SLATE_D, row=10)
    # tower
    r(430, 197, 32, 22, OUT)
    r(431, 198, 30, 21, STONE)
    for y in range(199, 218, 4):
        r(431, y, 3, 2, STONE_L)
        r(458, y + 2, 3, 2, STONE_D)
    r(460, 198, 1, 21, STONE_D)
    for i in range(6):  # cap
        w = 26 + 2 * i
        r(446 - w // 2, 192 + i, w, 1, OUT)
        r(447 - w // 2, 192 + i, w // 2 - 1, 1, SLATE_L if i < 2 else SLATE)
        r(446, 192 + i, w // 2 - 1, 1, SLATE_D)
    r(429, 197, 34, 1, OUT)
    # clock face: hour marks as dots, no numbers
    oval(437, 199, 19, 19, GOLD)
    oval(439, 201, 15, 15, WHITE)
    for dx, dy in ((7, 2), (7, 12), (2, 7), (12, 7), (4, 4), (10, 4), (4, 10), (10, 10)):
        p(439 + dx, 201 + dy, INK if dx in (7,) or dy in (7,) else STONE_D)
    r(446, 204, 1, 5, INK)
    r(446, 208, 4, 1, INK)
    p(446, 208, RED)
    # a calendar window: the week, one slot booked
    box(424, 224, 15, 13, WHITE)
    r(425, 225, 13, 2, RED)
    p(427, 223, INK)
    p(435, 223, INK)
    for x in (429, 433):
        r(x, 227, 1, 9, STONE_D)
    for y in (230, 233):
        r(425, y, 13, 1, STONE_D)
    r(430, 231, 3, 2, GOLD)
    door(442, 231, 9, 13, step=True)
    # the third-place medal, hung on its ribbon
    for i in range(8):
        r(457 + i // 2, 221 + i, 2, 1, RED)
        r(466 - i // 2, 221 + i, 2, 1, BLUE)
    oval(456, 228, 12, 12, BRONZE)
    ellipse(458, 230, 8, 8, BRONZE_D)
    ellipse(459, 231, 6, 6, BRONZE)
    pts(461, 232, BRONZE_L, ((1, 0), (0, 1), (1, 1), (2, 1), (1, 2)))
    p(458, 230, BRONZE_L)
    p(457, 231, BRONZE_L)


def market():
    awnings = ((RED, RED_D), (BLUE, BLUE_D), (GREEN, GREEN_D))
    for i, sx in enumerate((524, 560, 596)):
        r(sx + 3, 242, 33, 3, SH, .28)
        r(sx + 2, 211, 2, 16, WOOD_D)
        r(sx + 30, 211, 2, 16, WOOD_D)
        # counter
        box(sx, 226, 34, 16, WOOD)
        r(sx + 1, 227, 32, 2, WOOD_L)
        r(sx + 1, 233, 32, 1, WOOD_D)
        r(sx + 1, 237, 32, 1, WOOD_D)
        for jx in (sx + 9, sx + 21):
            p(jx, 230, WOOD_D)
            p(jx + 4, 234, WOOD_D)
            p(jx - 2, 238, WOOD_D)
        # striped awning with a scalloped edge
        c, cD = awnings[i]
        r(sx - 1, 200, 36, 12, OUT)
        for s in range(9):
            x0 = sx + s * 4
            sc = c if s % 2 == 0 else WHITE
            sd = cD if s % 2 == 0 else CREAM_D
            w = min(4, sx + 34 - x0)
            r(x0, 201, w, 10, sc)
            r(x0, 201, w, 1, WHITE if s % 2 else RED_L if c == RED else BLUE_L if c == BLUE else GREEN_L)
            r(x0, 209, w, 2, sd)
            r(x0 + 1, 211, min(2, w - 1), 1, sd)
            r(x0 + 1, 212, min(2, w - 1), 1, OUT)
    # stall 1: messy spreadsheets, crumpled
    sx = 524
    for bx, by, bw in ((sx + 3, 220, 7), (sx + 9, 222, 6)):
        oval(bx, by, bw, bw, PAPER)
        p(bx + 2, by + 2, PAPER_LINE)
        p(bx + 3, by + 3, PAPER_LINE)
        p(bx + bw - 3, by + 2, PAPER_LINE)
    for k, (qx, qy) in enumerate(((sx + 16, 216), (sx + 21, 219))):
        r(qx, qy, 10, 10, OUT)
        r(qx + 1, qy + 1, 8, 8, PAPER)
        for gy in range(qy + 3, qy + 9, 2):
            r(qx + 1, gy, 8, 1, SHEET_GRID)
        r(qx + 4, qy + 1, 1, 8, SHEET_GRID)
        r(qx + 1, qy + 1, 8, 1, GREEN_L)
        p(qx + 9, qy, G)  # a dog-eared corner
        p(qx + 8, qy + 1, OUT)
    p(sx + 24, 222, RED)  # a stray error cell
    oval(sx + 27, 238, 5, 5, PAPER)
    p(sx + 29, 240, PAPER_LINE)
    # stall 2: the machine that sorts them
    sx = 560
    oval(sx + 3, 217, 7, 7, STEEL_D)
    for gx, gy in ((6, 0), (6, 6), (3, 3), (9, 3)):
        p(sx + gx, 216 + gy, STEEL_D if gy else OUT)
    p(sx + 6, 220, STEEL_L)
    box(sx + 9, 214, 18, 14, STEEL)
    r(sx + 10, 215, 16, 1, STEEL_L)
    r(sx + 10, 215, 1, 12, STEEL_L)
    for i in range(5):  # intake hopper
        r(sx + 11 + i // 2, 209 + i, 9 - i, 1, OUT if i in (0, 4) else STEEL_D)
    r(sx + 13, 209, 3, 1, PAPER)
    oval(sx + 18, 216, 7, 7, WHITE)
    p(sx + 21, 218, INK)
    p(sx + 22, 219, INK)
    p(sx + 12, 218, SIGNAL_GREEN)
    p(sx + 14, 218, GOLD)
    p(sx + 12, 221, RED_L)
    r(sx + 11, 224, 12, 2, INK)
    r(sx + 14, 225, 6, 2, GOLD)
    # stall 3: neat insight cards
    sx = 596
    for k, cx in enumerate((sx + 3, sx + 13, sx + 23)):
        r(cx, 216, 9, 11, OUT)
        r(cx + 1, 217, 7, 9, WHITE)
        r(cx + 1, 217, 7, 1, (BLUE_L, GREEN_L, GOLD_L)[k])
        r(cx + 2, 226, 5, 1, WOOD_D)
    for bx, bh in ((sx + 5, 2), (sx + 7, 4), (sx + 9, 6)):
        r(bx, 225 - bh, 1, bh, BLUE)
    pts(sx + 15, 219, GREEN, ((0, 5), (1, 4), (2, 4), (3, 2), (4, 1)))
    pts(sx + 15, 219, GREEN_D, ((0, 6),))
    ellipse(sx + 25, 219, 6, 6, GOLD)
    r(sx + 28, 219, 3, 3, RED)
    p(sx + 28, 219, GOLD)
    p(sx + 3, 214, WHITE)  # a little sparkle
    pts(sx + 32, 213, WHITE, ((1, 0), (0, 1), (1, 1), (2, 1), (1, 2)))


def square():
    cobble(300, 190, 40, 5, seed=3)
    r(299, 190, 1, 5, P_DD)
    r(340, 190, 1, 5, P_DD)
    # paving: 8px slabs in a soft checker
    r(260, 194, 120, 124, OUT)
    r(261, 195, 118, 122, PLAZA_D)
    for ty in range(196, 316, 8):
        for tx in range(262, 378, 8):
            alt = ((tx - 262) // 8 + (ty - 196) // 8) % 2
            r(tx, ty, 7, 7, PLAZA_L if alt else PLAZA)
            p(tx, ty, GLOW_TILE if alt else PLAZA_L)
    r(261, 195, 118, 1, PLAZA_EDGE)
    for cx, cy in ((260, 194), (379, 194), (260, 317), (379, 317)):
        p(cx, cy, G)
    # fountain
    octo(305, 232, 40, 34, 6, SH, .28)
    octo(302, 228, 40, 34, 6, OUT)
    octo(303, 229, 38, 32, 5, STONE)
    r(308, 229, 28, 1, STONE_L)
    r(304, 234, 1, 22, STONE_L)
    octo(306, 232, 32, 26, 4, OUT)
    octo(307, 233, 30, 24, 3, WATER)
    r(310, 233, 24, 2, WATER_D)
    for wx, wy, ww in ((310, 239, 5), (329, 241, 4), (312, 252, 6), (328, 253, 5), (309, 246, 3)):
        r(wx, wy, ww, 1, WATER_L)
    oval(314, 240, 16, 12, STONE)
    ellipse(316, 242, 12, 7, WATER)
    r(317, 242, 10, 1, WATER_D)
    r(320, 236, 4, 9, OUT)
    r(321, 237, 2, 7, STONE_L)
    pts(318, 233, WATER_L, ((0, 3), (1, 1), (2, 0), (3, -1), (4, -1), (5, 0), (6, 1), (7, 3)))
    pts(316, 238, WATER_L, ((0, 0), (0, 2), (12, 0), (12, 2)))
    p(321, 231, WHITE)
    p(322, 232, WHITE)
    # benches, lamps and planters
    for bx, by in ((272, 264), (350, 264)):
        r(bx, by, 22, 8, OUT)
        r(bx + 1, by + 1, 20, 2, WOOD_D)
        r(bx + 1, by + 3, 20, 1, OUT)
        r(bx + 1, by + 4, 20, 3, WOOD)
        r(bx + 1, by + 4, 20, 1, WOOD_L)
        r(bx + 2, by + 8, 1, 2, INK)
        r(bx + 19, by + 8, 1, 2, INK)
        r(bx + 3, by + 10, 18, 1, SH, .25)
    for lx, ly in ((369, 197), (264, 274), (369, 274)):
        glow(lx - 6, ly - 4, 18, 14)
        r(lx + 2, ly + 7, 2, 14, INK)
        r(lx + 1, ly + 20, 4, 2, INK)
        box(lx, ly, 6, 8, GOLD_L)
        r(lx + 1, ly + 5, 4, 2, GOLD)
        r(lx, ly - 1, 6, 1, INK)
        p(lx + 2, ly - 2, INK)
        p(lx + 3, ly - 2, INK)
    for px, py in ((344, 200), (340, 280)):
        box(px, py + 4, 18, 6, WOOD)
        r(px + 1, py + 5, 16, 1, WOOD_L)
        ellipse(px + 1, py, 16, 6, LEAF)
        for fx in range(px + 3, px + 16, 3):
            p(fx, py + 1 + (fx % 2), PINK if fx % 2 else GOLD)
    # path down to the lane
    cobble(312, 318, 16, 22, seed=12)
    r(311, 318, 1, 22, P_DD)
    r(328, 318, 1, 22, P_DD)


def library(x=6):
    shade(x, 320, 26, 23)
    wall(x + 1, 329, 24, 14, CREAM_L, CREAM, CREAM_D, base=False)
    for cx in (x + 3, x + 21):
        r(cx, 331, 2, 11, WHITE)
        p(cx + 1, 331, STONE_L)
        r(cx + 1, 332, 1, 10, STONE)
    door(x + 9, 334, 8, 9, step=False)
    roof(x - 1, 320, 28, 10, PURPLE_L, PURPLE, PURPLE_D)
    # an open book over the door
    r(x + 6, 321, 15, 7, OUT)
    r(x + 7, 322, 6, 5, PAPER)
    r(x + 14, 322, 6, 5, PAPER)
    r(x + 13, 322, 1, 6, RED)
    for ly in (323, 325):
        r(x + 8, ly, 4, 1, PAPER_LINE)
        r(x + 15, ly, 4, 1, PAPER_LINE)


def garden(x=108):
    box(x, 330, 26, 12, DIRT)
    for ly in (333, 337):
        r(x + 1, ly + 2, 24, 1, DIRT_D)
    for sx in range(x + 3, x + 24, 5):
        for sy in (331, 335):
            p(sx + 1, sy + 2, LEAF_D)
            p(sx, sy + 1, LEAF_L)
            p(sx + 2, sy + 1, LEAF)
            p(sx + 1, sy + 1, LEAF)
    for fx in range(x, x + 27, 4):  # fence
        r(fx, 322, 2, 9, OUT)
        p(fx, 323, WOOD_L)
        r(fx, 324, 1, 6, WOOD)
    r(x, 325, 26, 1, WOOD_D)
    r(x, 328, 26, 1, WOOD_D)
    box(x + 20, 336, 6, 5, BLUE)  # watering can
    p(x + 26, 336, BLUE_D)
    p(x + 27, 335, BLUE_D)


def pixel_house(x=210):
    shade(x, 321, 26, 22)
    glow(x - 2, 330, 16, 14, LIT, .25)
    wall(x + 2, 331, 22, 12, CREAM_L, CREAM, CREAM_D, base=False)
    box(x + 18, 316, 5, 8, BRICK)
    roof(x, 321, 26, 12, RED_L, RED, RED_D)
    window(x + 4, 334, 7, 6, lit=True, trim=LIT_D)
    r(x + 4, 340, 7, 2, WOOD)
    p(x + 5, 339, PINK)
    p(x + 8, 339, GOLD)
    door(x + 15, 333, 6, 10, step=False)


def forge(x=332):
    shade(x, 321, 26, 22)
    glow(x - 2, 334, 30, 12, FIRE, .25)
    box(x + 18, 313, 7, 11, FORGE_D)  # chimney
    r(x + 19, 314, 1, 9, FORGE)
    p(x + 21, 311, FIRE)
    p(x + 23, 309, FIRE_L)
    box(x, 324, 26, 19, FORGE)
    for by in (327, 331, 335, 339):
        r(x + 1, by, 24, 1, FORGE_D)
        off = 0 if by % 8 == 7 else 3
        for bx in range(x + 2 + off, x + 25, 6):
            p(bx, by + 1, FORGE_D)
            p(bx, by + 2, FORGE_D)
            p(bx + 1, by + 1, FORGE_L)
    box(x - 1, 321, 28, 5, FORGE_D)
    r(x, 322, 26, 1, FORGE_L)
    # the hearth, glowing
    r(x + 6, 330, 14, 13, OUT)
    r(x + 7, 331, 12, 12, INK)
    p(x + 7, 331, OUT)
    p(x + 18, 331, OUT)
    r(x + 7, 337, 12, 6, FIRE_D)
    r(x + 8, 335, 10, 5, FIRE)
    pts(x + 9, 333, FIRE, ((0, 1), (3, 0), (6, 1)))
    r(x + 10, 337, 6, 3, FIRE_L)
    r(x + 12, 338, 2, 2, LIT_L)
    r(x + 7, 342, 12, 1, FIRE_D)


def mailbox(x=434):
    r(x + 10, 338, 9, 2, SH, .28)
    r(x + 10, 330, 3, 13, OUT)
    r(x + 11, 330, 1, 12, WOOD)
    ellipse(x + 3, 319, 17, 8, OUT)
    r(x + 3, 323, 17, 9, OUT)
    ellipse(x + 4, 320, 15, 6, RED)
    r(x + 4, 323, 15, 8, RED)
    r(x + 6, 320, 9, 1, RED_L)
    r(x + 4, 329, 15, 2, RED_D)
    r(x + 4, 321, 1, 9, MAILBOX_SIDE)
    r(x + 5, 322, 1, 8, OUT)  # the door seam
    r(x + 1, 324, 4, 3, PAPER)  # a letter peeking out
    p(x + 1, 324, OUT)
    r(x + 20, 318, 1, 9, OUT)  # flag up
    box(x + 21, 317, 5, 4, GOLD)
    r(x + 22, 318, 3, 1, GOLD_L)
    flower(x + 4, 336, PINK)
    flower(x + 16, 337, WHITE)


def empty_lot(x=536):
    box(x, 328, 26, 14, DIRT)
    rnd = random.Random(2)
    for _ in range(14):
        p(rnd.randrange(x + 2, x + 24), rnd.randrange(330, 340), rnd.choice((DIRT_D, DIRT_L)))
    for xx in range(x + 2, x + 24, 3):  # string line
        p(xx, 329, WHITE)
        p(xx, 340, WHITE)
    for yy in range(331, 339, 3):
        p(x + 1, yy, WHITE)
        p(x + 24, yy, WHITE)
    for sx, sy in ((x, 326), (x + 24, 326), (x, 338), (x + 24, 338)):
        r(sx, sy, 2, 4, WOOD_D)
        p(sx, sy, WOOD_L)
    # a blank sign, waiting
    r(x + 12, 326, 2, 9, WOOD_D)
    box(x + 6, 320, 14, 8, WHITE)
    r(x + 7, 326, 12, 1, CREAM_D)


# ---------------------------------------------------------------- scenery
def nature_top():
    rnd = random.Random(21)
    for row, y in enumerate((-9, 4, 18, 32)):
        x = -8 + (row % 2) * 7
        while x < W:
            spr = rnd.choice(TREES_DARK if row < 2 else TREES)
            tree(x, y + rnd.randrange(-1, 2), spr)
            x += 13 + rnd.randrange(0, 3)


def nature_mid():
    tree(-7, 62)
    tree(108, 79, TREES[2])
    bush(140, 152, flowers=WHITE)
    bush(174, 152, small=True)
    tree(241, 200, TREES[3])
    tree(383, 197, TREES[1])
    bush(397, 230, small=True, flowers=PINK)
    tree(475, 197, TREES[4])
    tree(497, 213, TREES[0])
    tree(631, 199, TREES[5])


def pond(x=152, y=283, w=76, h=26):
    ellipse(x + 3, y + 3, w, h, SH, .2)
    ellipse(x, y, w, h, OUT)
    ellipse(x + 1, y + 1, w - 2, h - 2, STONE_L)
    ellipse(x + 3, y + 2, w - 6, h - 4, WATER_D)
    ellipse(x + 3, y + 4, w - 6, h - 6, WATER)
    for wx, wy, ww in ((x + 14, y + 11, 6), (x + 40, y + 9, 8), (x + 26, y + 17, 5), (x + 55, y + 15, 4)):
        r(wx, wy, ww, 1, WATER_L)
    for lx, ly in ((x + 18, y + 14), (x + 48, y + 13), (x + 34, y + 7)):
        ellipse(lx, ly, 7, 5, GREEN_D)
        ellipse(lx, ly, 6, 4, GREEN)
        p(lx + 3, ly + 1, GREEN_D)
    p(x + 51, y + 13, PINK)
    p(x + 52, y + 14, WHITE)
    for rx in (x + 4, x + 7, x + 66, x + 69, x + 72):
        r(rx, y + 2, 1, 7, LEAF_D)
        r(rx, y + 1, 1, 2, WOOD)


def nature_low():
    bush(129, 297)
    bush(382, 252, small=True)
    bush(381, 289, small=True, flowers=WHITE)
    for bx in (396, 440, 486):
        bush(bx, 300, flowers=PINK if bx == 440 else None)
    for fx, fy, c in ((296, 324, WHITE), (304, 330, PINK), (334, 314, GOLD), (288, 332, GOLD)):
        flower(fx, fy, c)


# ---------------------------------------------------------------- output
PLACES = [
    ('newsroom', newsroom), ('school', school), ('station', station), ('cinema', cinema),
    ('office', office), ('clocktower', clocktower), ('market', market), ('square', square),
    ('library', library), ('garden', garden), ('pixel-house', pixel_house), ('forge', forge),
    ('mailbox', mailbox), ('empty-lot', empty_lot),
]


def draw_town():
    ground()
    streets()
    pond()
    nature_top()
    newsroom()
    school()
    station()
    nature_mid()
    square()
    cinema()
    office()
    clocktower()
    market()
    nature_low()
    library()
    garden()
    pixel_house()
    forge()
    mailbox()
    empty_lot()


def main():
    global T
    os.makedirs(os.path.join(OUT_DIR, 'sprites'), exist_ok=True)
    T = Canvas()
    draw_town()
    T.image().convert('RGB').save(os.path.join(OUT_DIR, 'tile-town-1280x720.png'))
    for name, fn in PLACES:
        T = Canvas()
        fn()
        img = T.image()
        img.crop(img.getbbox()).save(os.path.join(OUT_DIR, 'sprites', f'{name}.png'))
    print('done')


if __name__ == '__main__':
    main()
