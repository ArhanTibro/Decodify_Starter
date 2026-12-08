#!/usr/bin/env python3
"""
Pack the fire knight frames into the hero sheet the game loads.

    python3 entities/hero/build_hero.py

Source: entities/hero/Elementals_fire_knight_FREE_v1.1/png/fire_knight/
Output: src/assets/hero/hero.png  (one horizontal strip of FRAME_W x FRAME_H frames)

The source frames are 288x128 with lots of empty space. Each frame is cropped
to the same window, centred on the knight's body (not on the sword), so that
flipping the sprite to face left keeps the body in place. Art stays at 1x: the
knight is ~44 px tall, the same pixel scale as the Hub art (a shop door is 46 px).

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
FRAME_W, FRAME_H = 100, 68
CROP = (BODY_X - FRAME_W // 2, 128 - FRAME_H, BODY_X + FRAME_W // 2, 128)

# animation name -> source folder (in sheet order)
ANIMS = [
    ('idle', '01_idle'),
    ('run', '02_run'),
    ('jump', '03_jump_up'),
    ('fall', '03_jump_down'),
    ('hurt', '10_take_hit'),
]


def frames(folder: str) -> list[Image.Image]:
    path = os.path.join(SRC, folder)
    names = sorted(os.listdir(path), key=lambda n: int(re.findall(r'(\d+)\.png$', n)[0]))
    return [Image.open(os.path.join(path, n)).convert('RGBA').crop(CROP) for n in names]


def main() -> None:
    sheet_frames: list[Image.Image] = []
    order: dict[str, list[int]] = {}
    for name, folder in ANIMS:
        fs = frames(folder)
        order[name] = list(range(len(sheet_frames), len(sheet_frames) + len(fs)))
        sheet_frames += fs

    sheet = Image.new('RGBA', (FRAME_W * len(sheet_frames), FRAME_H), (0, 0, 0, 0))
    for i, f in enumerate(sheet_frames):
        sheet.alpha_composite(f, (i * FRAME_W, 0))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    sheet.save(OUT, optimize=True)

    print(f'wrote {os.path.relpath(OUT, ROOT)}  {sheet.width}x{sheet.height}, '
          f'{len(sheet_frames)} frames of {FRAME_W}x{FRAME_H}')
    for name, idx in order.items():
        print(f'  {name}: {idx[0]}..{idx[-1]}')


if __name__ == '__main__':
    main()
