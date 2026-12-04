#!/usr/bin/env python3
"""Renders the town in each candidate palette, for choosing one.

    python palette_options.py   -> palettes/<id>-town.png, palettes/<id>-cinema.png, palettes/palettes.json
"""
import json
import os

import draw_town as dt

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'palettes')

# Each option overrides option A (palette_a.py). D, the locked mix, is read from palette.py.
PALETTES = {
    'A': {
        'name': 'First pass, tidied',
        'idea': 'The first colours, each in three tones. Shadows are the same hue, only darker.',
        'set': {},
    },
    'B': {
        'name': 'Warm light, cool shade',
        'idea': 'Highlights lean yellow, shadows lean blue-purple. A classic pixel-art trick that makes flat shapes feel lit.',
        'set': {
            'OUT': '#352540', 'SH': '#2a1f5c',
            'G': '#84c65c', 'G_L': '#b6de6c', 'G_D': '#4f9c63', 'G_DD': '#357a60', 'G_PATCH': '#92cf60',
            'LEAF_L': '#a8da5c', 'LEAF': '#5aa954', 'LEAF_D': '#337860', 'LEAF_DD': '#284f5a', 'LEAF_DDD': '#203a50',
            'P': '#e8d6a8', 'P_L': '#fbf0c4', 'P_D': '#c4aa8c', 'P_DD': '#9c8580',
            'PLAZA': '#dccfb5', 'PLAZA_L': '#ece3cc', 'PLAZA_D': '#b8a99a', 'GLOW_TILE': '#f6efda', 'PLAZA_EDGE': '#cbbda6',
            'DIRT': '#d39e64', 'DIRT_L': '#ecc47c', 'DIRT_D': '#a3735e',
            'TRUNK': '#7f4a32', 'TRUNK_D': '#5a3140',
            'CREAM': '#f4e2c0', 'CREAM_L': '#fff8d8', 'CREAM_D': '#cdb0a6', 'CREAM_WALL': '#f0dfbf',
            'STONE': '#b3b8cc', 'STONE_L': '#e0e3e8', 'STONE_D': '#8786ad', 'STONE_DD': '#6a6592',
            'RED': '#da5646', 'RED_L': '#f6925c', 'RED_D': '#9a3550',
            'CINEMA_RED': '#bb4249', 'CINEMA_RED_L': '#e06e58', 'CINEMA_RED_D': '#7a2a52',
            'CINEMA_DOOR': '#74304a', 'CINEMA_DOOR_L': '#94464f', 'CINEMA_DOOR_D': '#55234a',
            'BLUE': '#5a7ec2', 'BLUE_L': '#8cb8e2', 'BLUE_D': '#484c98', 'TRAIN_ROOF': '#b0cdea',
            'GREEN': '#52a46e', 'GREEN_L': '#93d07c', 'GREEN_D': '#356b68',
            'SLATE': '#6a7699', 'SLATE_L': '#9cabc0', 'SLATE_D': '#4b4c7c', 'ROOF_TOP': '#7d88a8',
            'BRICK': '#b9523e', 'BRICK_L': '#d87c50', 'BRICK_D': '#7e3352',
            'WATER': '#62c0e8', 'WATER_L': '#b8f0f5', 'WATER_D': '#4a8ed0',
            'WOOD': '#ad6a3c', 'WOOD_L': '#d59a56', 'WOOD_D': '#71404a',
            'GOLD': '#f4c24c', 'GOLD_L': '#fff0a0', 'GOLD_D': '#d08a3e',
            'LIT': '#ffd877', 'LIT_L': '#fff5c8', 'LIT_D': '#f0a850',
            'GLASS': '#9ad6f0', 'GLASS_L': '#e0f8fb', 'GLASS_D': '#6c9fd8',
            'BRONZE': '#c47a3a', 'BRONZE_L': '#e8a666', 'BRONZE_D': '#8e4f3a',
            'PURPLE': '#8a68b8', 'PURPLE_L': '#b496dc', 'PURPLE_D': '#5f4894',
            'STEEL': '#8a92a8', 'STEEL_L': '#bcc4d2', 'STEEL_D': '#5a5f7a',
            'INK': '#2a2b40', 'INK_L': '#44476a',
            'DOOR': '#8a5430', 'DOOR_L': '#ad7346', 'DOOR_D': '#663a35',
            'FORGE': '#7a7f94', 'FORGE_L': '#9ca2b6', 'FORGE_D': '#585b72',
            'BALLAST': '#b1a59a', 'BALLAST_D': '#8f8590', 'PLATFORM': '#d8ccb8', 'PLATFORM_D': '#b0a49a',
        },
    },
    'C': {
        'name': 'Soft storybook',
        'idea': 'Lower saturation, earthy greens and a brown outline. Calmer, like a picture book; labels stand out more.',
        'set': {
            'OUT': '#43322c', 'SH': '#3a3a28',
            'G': '#9cc06a', 'G_L': '#b4d07e', 'G_D': '#83a957', 'G_DD': '#6b8f4a', 'G_PATCH': '#a3c571',
            'LEAF_L': '#a2c46a', 'LEAF': '#76a352', 'LEAF_D': '#557f42', 'LEAF_DD': '#405f36', 'LEAF_DDD': '#33492e',
            'P': '#e6d8b8', 'P_L': '#f2e9d2', 'P_D': '#cdbb98', 'P_DD': '#b1a07f',
            'PLAZA': '#d9d0bd', 'PLAZA_L': '#e8e1d0', 'PLAZA_D': '#c0b6a0', 'GLOW_TILE': '#f0eadc', 'PLAZA_EDGE': '#cbc1aa',
            'DIRT': '#cfa877', 'DIRT_L': '#dfbf91', 'DIRT_D': '#b08a5c',
            'TRUNK': '#7a5238', 'TRUNK_D': '#5a3b29',
            'CREAM': '#efe3cb', 'CREAM_L': '#f8f1e2', 'CREAM_D': '#d6c6a6', 'CREAM_WALL': '#ecdfc6',
            'STONE': '#b8bcc2', 'STONE_L': '#d2d5d9', 'STONE_D': '#9599a3', 'STONE_DD': '#7b7f8a',
            'RED': '#c8634f', 'RED_L': '#dc836a', 'RED_D': '#9a4a40',
            'CINEMA_RED': '#a8504f', 'CINEMA_RED_L': '#c06c66', 'CINEMA_RED_D': '#7e3a3d',
            'CINEMA_DOOR': '#74393a', 'CINEMA_DOOR_L': '#8c4d4b', 'CINEMA_DOOR_D': '#5a2c2e',
            'BLUE': '#6b86ad', 'BLUE_L': '#8ca5c8', 'BLUE_D': '#516a90', 'TRAIN_ROOF': '#a9bdd6',
            'GREEN': '#6f9e72', 'GREEN_L': '#8db88c', 'GREEN_D': '#557d5a',
            'SLATE': '#78839a', 'SLATE_L': '#949eb2', 'SLATE_D': '#5f687d', 'ROOF_TOP': '#8790a3',
            'BRICK': '#b0614c', 'BRICK_L': '#c67c63', 'BRICK_D': '#874838',
            'WATER': '#7cb9cf', 'WATER_L': '#b5dde8', 'WATER_D': '#5e9bb5',
            'WOOD': '#a87346', 'WOOD_L': '#c08e60', 'WOOD_D': '#7f5434',
            'GOLD': '#e3b65a', 'GOLD_L': '#f2d48c', 'GOLD_D': '#bd8d40',
            'LIT': '#f5d68a', 'LIT_L': '#fbeac0', 'LIT_D': '#e2b062',
            'GLASS': '#a9cfe0', 'GLASS_L': '#d9eef5', 'GLASS_D': '#7fadc6',
            'BRONZE': '#b9824a', 'BRONZE_L': '#d4a170', 'BRONZE_D': '#8c5d36',
            'PURPLE': '#8f78ad', 'PURPLE_L': '#aa96c6', 'PURPLE_D': '#6f5a8d',
            'STEEL': '#8f95a0', 'STEEL_L': '#b6bbc4', 'STEEL_D': '#676c78',
            'INK': '#33333d', 'INK_L': '#4d4e5c',
            'DOOR': '#8a5a3a', 'DOOR_L': '#a47250', 'DOOR_D': '#6a4530',
            'FORGE': '#80838a', 'FORGE_L': '#9ea1a7', 'FORGE_D': '#62656c',
            'BALLAST': '#b2aa98', 'BALLAST_D': '#968e7e', 'PLATFORM': '#d8d0bd', 'PLATFORM_D': '#b8ae98',
        },
    },
}

# Ramps shown on the swatch boards: label, constants light -> dark.
RAMPS = [
    ('Outline', ['OUT']), ('Grass', ['G_L', 'G', 'G_D', 'G_DD']), ('Leaves', ['LEAF_L', 'LEAF', 'LEAF_D', 'LEAF_DD']),
    ('Path', ['P_L', 'P', 'P_D', 'P_DD']), ('Dirt', ['DIRT_L', 'DIRT', 'DIRT_D']), ('Cream wall', ['CREAM_L', 'CREAM', 'CREAM_D']),
    ('Stone', ['STONE_L', 'STONE', 'STONE_D', 'STONE_DD']), ('Wood', ['WOOD_L', 'WOOD', 'WOOD_D']),
    ('Red', ['RED_L', 'RED', 'RED_D']), ('Cinema red', ['CINEMA_RED_L', 'CINEMA_RED', 'CINEMA_RED_D']),
    ('Brick', ['BRICK_L', 'BRICK', 'BRICK_D']), ('Slate', ['SLATE_L', 'SLATE', 'SLATE_D']),
    ('Blue', ['BLUE_L', 'BLUE', 'BLUE_D']), ('Green', ['GREEN_L', 'GREEN', 'GREEN_D']),
    ('Gold', ['GOLD_L', 'GOLD', 'GOLD_D']), ('Window light', ['LIT_L', 'LIT', 'LIT_D']),
    ('Glass', ['GLASS_L', 'GLASS', 'GLASS_D']), ('Water', ['WATER_L', 'WATER', 'WATER_D']),
    ('Purple', ['PURPLE_L', 'PURPLE', 'PURPLE_D']), ('Bronze', ['BRONZE_L', 'BRONZE', 'BRONZE_D']),
]

import palette_a  # noqa: E402

# Every option is drawn as overrides on option A.
DEFAULTS = {k: getattr(palette_a, k) for k in dir(palette_a) if k.isupper()}


def _locked():
    import importlib
    import palette
    importlib.reload(palette)
    return {k: getattr(palette, k) for k in dir(palette) if k.isupper()}


def apply(pal):
    for k, v in DEFAULTS.items():
        setattr(dt, k, v)
    for k, v in pal['set'].items():
        setattr(dt, k, v)
    dt.build_sprites()


def main():
    os.makedirs(OUT, exist_ok=True)
    info = {}
    PALETTES['D'] = {
        'name': 'B + C (locked)',
        'idea': "C's calm colours, nudged toward B, with B's warm-light, cool-shade rule applied to every ramp.",
        'set': _locked(),
    }
    for pid, pal in PALETTES.items():
        apply(pal)
        dt.T = dt.Canvas()
        dt.draw_town()
        dt.T.image().convert('RGB').save(os.path.join(OUT, f'{pid}-town.png'))
        dt.T = dt.Canvas()
        dt.cinema()
        img = dt.T.image()
        img.crop(img.getbbox()).save(os.path.join(OUT, f'{pid}-cinema.png'))
        info[pid] = {
            'name': pal['name'], 'idea': pal['idea'],
            'ramps': [[label, [getattr(dt, k) for k in keys]] for label, keys in RAMPS],
        }
    with open(os.path.join(OUT, 'palettes.json'), 'w', encoding='utf-8') as f:
        json.dump(info, f, indent=1)
    print('done')


if __name__ == '__main__':
    main()
