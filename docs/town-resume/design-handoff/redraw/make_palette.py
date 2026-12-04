#!/usr/bin/env python3
"""Builds the town's palette (option D, "B + C") and writes palette.py.

The rule, so the palette can grow without drifting:
  1. Each material has one base colour: option C's calm colour, moved 35% of
     the way toward option B's livelier one (mixed in OKLab).
  2. Every other tone of that material is generated from the base:
     lighter steps get lighter and turn toward warm yellow-orange,
     darker steps get darker and turn toward cool blue-violet.
     So sunlit faces feel warm and shade feels cool, on every material.
  3. One outline colour and one ground-shadow colour for everything.

To add a tone later (say, a fifth step for leaves), add a key to its ramp in
RAMPS and run this again.

    python make_palette.py
"""
import math
import os

import palette_a as A
from palette_options import PALETTES

HERE = os.path.dirname(os.path.abspath(__file__))
MIX_TOWARD_B = 0.35

# Light-to-dark keys of each ramp, and which one is the base.
RAMPS = {
    'grass': (['G_L', 'G', 'G_D', 'G_DD'], 1),
    'leaves': (['LEAF_L', 'LEAF', 'LEAF_D', 'LEAF_DD', 'LEAF_DDD'], 1),
    'path': (['P_L', 'P', 'P_D', 'P_DD'], 1),
    'plaza': (['PLAZA_L', 'PLAZA', 'PLAZA_D'], 1),
    'dirt': (['DIRT_L', 'DIRT', 'DIRT_D'], 1),
    'trunk': (['TRUNK', 'TRUNK_D'], 0),
    'glass': (['GLASS_L', 'GLASS', 'GLASS_D'], 1),
    'lit': (['LIT_L', 'LIT', 'LIT_D'], 1),
    'door': (['DOOR_L', 'DOOR', 'DOOR_D'], 1),
    'cream': (['CREAM_L', 'CREAM', 'CREAM_D'], 1),
    'stone': (['STONE_L', 'STONE', 'STONE_D', 'STONE_DD'], 1),
    'red': (['RED_L', 'RED', 'RED_D'], 1),
    'blue': (['BLUE_L', 'BLUE', 'BLUE_D'], 1),
    'green': (['GREEN_L', 'GREEN', 'GREEN_D'], 1),
    'slate': (['SLATE_L', 'SLATE', 'SLATE_D'], 1),
    'brick': (['BRICK_L', 'BRICK', 'BRICK_D'], 1),
    'water': (['WATER_L', 'WATER', 'WATER_D'], 1),
    'wood': (['WOOD_L', 'WOOD', 'WOOD_D'], 1),
    'ink': (['INK_L', 'INK'], 1),
    'gold': (['GOLD_L', 'GOLD', 'GOLD_D'], 1),
    'bronze': (['BRONZE_L', 'BRONZE', 'BRONZE_D'], 1),
    'purple': (['PURPLE_L', 'PURPLE', 'PURPLE_D'], 1),
    'steel': (['STEEL_L', 'STEEL', 'STEEL_D'], 1),
    'smoke': (['SMOKE', 'SMOKE_D'], 0),
    'fire': (['FIRE_L', 'FIRE', 'FIRE_D'], 1),
    'cinema_red': (['CINEMA_RED_L', 'CINEMA_RED', 'CINEMA_RED_D'], 1),
    'cinema_door': (['CINEMA_DOOR_L', 'CINEMA_DOOR', 'CINEMA_DOOR_D'], 1),
    'forge': (['FORGE_L', 'FORGE', 'FORGE_D'], 1),
    'ballast': (['BALLAST', 'BALLAST_D'], 0),
    'platform': (['PLATFORM_L', 'PLATFORM', 'PLATFORM_D'], 1),
    'luggage': (['LUGGAGE_L', 'LUGGAGE'], 1),
    'press_room': (['PRESS_ROOM_L', 'PRESS_ROOM'], 1),
}
SINGLES = ['WHITE', 'PAPER', 'PAPER_LINE', 'CHALK', 'CHALK_MARK', 'PINK', 'CORK', 'CREAM_WALL', 'ROOF_TOP',
           'TRAIN_ROOF', 'SHEET_GRID', 'SIGNAL_GREEN', 'GLOW_TILE', 'PLAZA_EDGE', 'MAILBOX_SIDE', 'G_PATCH']
# Ramps added after the mix, from a chosen base: (keys light to dark, base index, base colour).
EXTRA = {
    'front': (['FRONT_L', 'FRONT', 'FRONT_D', 'FRONT_DD'], 1, '#e2513f'),  # the cinema entrance's bright paint
    'neon': (['NEON_L', 'NEON', 'NEON_D'], 1, '#ff4e5f'),  # neon tubes; NEON_L is the near-white core
}
FIXED = {'OUT': '#3b2a36', 'SH': '#2c2850'}  # plum-brown outline; blue-violet ground shadow

# How far each step moves. Lightness is OKLab L (0..1); hue in degrees.
STEP_L_UP, STEP_L_DOWN = 0.08, 0.09
WARM_HUE, COOL_HUE = 80.0, 290.0  # golden yellow, blue-violet
HUE_STEP = 9.0
# Emissive things (fire, window light) glow: their shadows turn red-orange, not violet.
EMISSIVE = {'fire', 'lit', 'gold', 'neon'}
EMISSIVE_COOL = 35.0


# ---------------------------------------------------------------- OKLab
def _lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _gam(c):
    return 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055


def hex_to_oklab(h):
    r, g, b = (_lin(int(h[i:i + 2], 16) / 255) for i in (1, 3, 5))
    l = (0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b) ** (1 / 3)
    m = (0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b) ** (1 / 3)
    s = (0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b) ** (1 / 3)
    return (0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s,
            1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s,
            0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s)


def oklab_to_rgb(L, a, b):
    l = (L + 0.3963377774 * a + 0.2158037573 * b) ** 3
    m = (L - 0.1055613458 * a - 0.0638541728 * b) ** 3
    s = (L - 0.0894841775 * a - 1.2914855480 * b) ** 3
    return (4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s,
            -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
            -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s)


def lch_to_hex(L, C, h):
    L = min(max(L, 0), 1)
    while True:  # pull chroma in until the colour fits sRGB
        rgb = oklab_to_rgb(L, C * math.cos(math.radians(h)), C * math.sin(math.radians(h)))
        if all(-1e-4 <= v <= 1 + 1e-4 for v in rgb) or C < 1e-3:
            break
        C *= 0.97
    return '#' + ''.join(f'{round(min(max(_gam(min(max(v, 0), 1)), 0), 1) * 255):02x}' for v in rgb)


def to_lch(h):
    L, a, b = hex_to_oklab(h)
    return L, math.hypot(a, b), math.degrees(math.atan2(b, a)) % 360


def mix(h1, h2, t):
    p, q = hex_to_oklab(h1), hex_to_oklab(h2)
    L, a, b = (x + (y - x) * t for x, y in zip(p, q))
    C, hue = math.hypot(a, b), math.degrees(math.atan2(b, a)) % 360
    return lch_to_hex(L, C, hue)


def turn(h, target, amount):
    """Turn hue h toward target by up to amount degrees."""
    d = (target - h + 540) % 360 - 180
    return (h + max(-amount, min(amount, d))) % 360


def step(base, n, cool_target):
    """n > 0: n steps lighter; n < 0: n steps darker."""
    L, C, h = to_lch(base)
    if n > 0:
        return lch_to_hex(L + STEP_L_UP * n, C * (0.9 ** n), turn(h, WARM_HUE, HUE_STEP * n) if C > 0.02 else h)
    k = -n
    hue = turn(h, cool_target, HUE_STEP * k)
    C2 = max(C, 0.025) * (0.98 if k == 1 else 0.98 * 0.85 ** (k - 1))  # neutrals pick up a touch of colour in shade
    return lch_to_hex(L - STEP_L_DOWN * k, C2, hue)


# ---------------------------------------------------------------- build
def value(src, key):
    return src.get(key, getattr(A, key))


def build():
    B, C = PALETTES['B']['set'], PALETTES['C']['set']
    out = dict(FIXED)
    for name, (keys, mid) in RAMPS.items():
        base_key = keys[mid]
        base = mix(value(C, base_key), value(B, base_key), MIX_TOWARD_B)
        cool = EMISSIVE_COOL if name in EMISSIVE else COOL_HUE
        for i, k in enumerate(keys):
            out[k] = base if i == mid else step(base, mid - i, cool)
    for name, (keys, mid, base) in EXTRA.items():
        cool = EMISSIVE_COOL if name in EMISSIVE else COOL_HUE
        for i, k in enumerate(keys):
            out[k] = base if i == mid else step(base, mid - i, cool)
    out['NEON_L'] = mix(out['NEON'], '#fff6f2', .62)  # a glowing tube is almost white in the middle
    for k in SINGLES:
        out[k] = mix(value(C, k), value(B, k), MIX_TOWARD_B)
    out['WHITE'] = '#fffdf7'  # the label cards' white stays exact
    return out


def main():
    pal = build()
    missing = [k for k in dir(A) if k.isupper() and k not in pal]
    assert not missing, missing
    lines = ['"""The town\'s palette: option D, B + C. Written by make_palette.py; edit that, not this."""', '']
    for name, (keys, _) in RAMPS.items():
        lines.append(f"{', '.join(keys)} = {', '.join(repr(pal[k]) for k in keys)}  # {name}")
    for name, (keys, _, _) in EXTRA.items():
        lines.append(f"{', '.join(keys)} = {', '.join(repr(pal[k]) for k in keys)}  # {name}")
    for k in ['OUT', 'SH'] + SINGLES:
        lines.append(f'{k} = {pal[k]!r}')
    with open(os.path.join(HERE, 'palette.py'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines) + '\n')
    print('done')


if __name__ == '__main__':
    main()
