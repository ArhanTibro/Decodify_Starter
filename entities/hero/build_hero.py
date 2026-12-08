#!/usr/bin/env python3
"""
Pack the fire knight frames into the hero sheet the game loads.

    python3 entities/hero/build_hero.py

Source: entities/hero/Elementals_fire_knight_FREE_v1.1/png/fire_knight/
Output: src/assets/hero/hero.png  (a grid of FRAME_W x FRAME_H frames, COLUMNS wide,
        numbered left to right, top to bottom, as Phaser spritesheets are)

The source frames are 288x128 with lots of empty space. Each frame is cropped
to the same window, centred on the knight's body (not on the sword), so that
flipping the sprite to face left keeps the body in place. Every animation uses
the same window (big enough for the widest attack), so the collision box never
moves when the animation changes. Art stays at 1x: the knight is ~44 px tall,
the same pixel scale as the Hub art (a shop door is 46 px).

The pack's combo attacks build on each other (2_atk starts with 1_atk's swing,
3_atk starts with 2_atk), so only the new frames of each are packed.

The frame order printed at the end must match PLAYER_SPEC.anims in
src/content/player.ts.
"""
from __future__ import annotations

import os
import re

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'Elementals_fire_knight_FREE_v1.1', 'png', 'fire_knight')
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
OUT = os.path.join(ROOT, 'src', 'assets', 'hero', 'hero.png')

BODY_X = 144  # x of the knight's body centre in the 288x128 source frames
FRAME_W, FRAME_H = 216, 108  # sp_atk reaches 106 px ahead of the body and above the feet
CROP = (BODY_X - FRAME_W // 2, 128 - FRAME_H, BODY_X + FRAME_W // 2, 128)
COLUMNS = 16  # keeps the sheet under 4096 px wide

# (name, source folder, first source frame, last source frame) in sheet order.
# Source frames are numbered from 1, as in the file names.
ANIMS = [
    ('idle', '01_idle', 1, 8),
    ('run', '02_run', 1, 8),
    ('jump', '03_jump_up', 1, 3),
    ('fall', '03_jump_down', 1, 3),
    ('hurt', '10_take_hit', 1, 6),
    ('atk1 swing', '05_1_atk', 1, 7),
    ('atk1 recover', '05_1_atk', 8, 11),
    ('atk2 swing', '06_2_atk', 8, 18),
    ('atk2 recover', '06_2_atk', 19, 19),
    ('atk3 swing', '07_3_atk', 19, 27),
    ('atk3 recover', '07_3_atk', 28, 28),
    ('sp swing', '08_sp_atk', 1, 17),
    ('sp recover', '08_sp_atk', 18, 18),
    ('death', '11_death', 1, 13),
]


def frames(folder: str, first: int, last: int) -> list[Image.Image]:
    path = os.path.join(SRC, folder)
    by_num = {int(re.findall(r'(\d+)\.png$', n)[0]): n for n in os.listdir(path)}
    return [Image.open(os.path.join(path, by_num[i])).convert('RGBA').crop(CROP)
            for i in range(first, last + 1)]


def main() -> None:
    sheet_frames: list[Image.Image] = []
    order: dict[str, list[int]] = {}
    for name, folder, first, last in ANIMS:
        fs = frames(folder, first, last)
        order[name] = list(range(len(sheet_frames), len(sheet_frames) + len(fs)))
        sheet_frames += fs

    rows = -(-len(sheet_frames) // COLUMNS)
    sheet = Image.new('RGBA', (FRAME_W * COLUMNS, FRAME_H * rows), (0, 0, 0, 0))
    for i, f in enumerate(sheet_frames):
        sheet.alpha_composite(f, ((i % COLUMNS) * FRAME_W, (i // COLUMNS) * FRAME_H))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    sheet.save(OUT, optimize=True)

    print(f'wrote {os.path.relpath(OUT, ROOT)}  {sheet.width}x{sheet.height}, '
          f'{len(sheet_frames)} frames of {FRAME_W}x{FRAME_H}')
    for name, idx in order.items():
        print(f'  {name}: {idx[0]}..{idx[-1]}')


if __name__ == '__main__':
    main()
