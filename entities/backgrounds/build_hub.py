#!/usr/bin/env python3
"""
Compose the Hub level art from the GandalfHardcore pack in
`entities/backgrounds/All Background Images/`.

    python3 entities/backgrounds/build_hub.py

Outputs (1x pixel art, nearest-neighbour friendly):

    src/assets/backgrounds/hub.png              2880x540 (48:9). Three 960x540 screens:
                                                  0-960     campsite (player spawn)
                                                  960-1920  three rundown shops
                                                  1920-2880 four portals (1 open, 3 broken)
    src/assets/backgrounds/hub-shops-open.png   960x540 copy of the middle screen with
                                                the shops open (no shopkeepers yet)

The floor top is at y = 480 (tile row 15 of 32 px tiles). Everything that matters
for gameplay (spawn, shop doors, portals) is listed in LAYOUT below and mirrored
in src/levels/hub/hub.json. Needs Pillow, numpy and scipy.
"""
from __future__ import annotations

import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
PACK = os.path.join(HERE, 'All Background Images')
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
OUT_DIR = os.path.join(ROOT, 'src', 'assets', 'backgrounds')

W, H = 2880, 540
SEC = 960
GROUND = 480  # top of the walkable floor

# Gameplay anchors (pixel x centres). Keep in sync with src/levels/hub/hub.json.
LAYOUT = {
    'spawn': 420,
    'shops': {'speed': 1140, 'damage': 1440, 'health': 1740},
    'portals': [2060, 2290, 2520, 2750],
}

# --------------------------------------------------------------- helpers


def load(path: str) -> Image.Image:
    return Image.open(os.path.join(PACK, path)).convert('RGBA')


def rgba(hex_or_tuple, a: int = 255):
    if isinstance(hex_or_tuple, tuple):
        return hex_or_tuple if len(hex_or_tuple) == 4 else (*hex_or_tuple, a)
    h = hex_or_tuple.lstrip('#')
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def comp(canvas: Image.Image, sprite: Image.Image, x: int, y: int) -> None:
    """alpha_composite that tolerates sprites hanging off any edge."""
    x, y = int(x), int(y)
    sx0, sy0 = max(0, -x), max(0, -y)
    sx1 = min(sprite.width, canvas.width - x)
    sy1 = min(sprite.height, canvas.height - y)
    if sx1 <= sx0 or sy1 <= sy0:
        return
    canvas.alpha_composite(sprite.crop((sx0, sy0, sx1, sy1)), (x + sx0, y + sy0))


def stand(canvas, sprite, cx, bottom=GROUND + 4, flip=False):
    """Place a sprite by its bottom-centre (sinks a few px into the grass)."""
    if flip:
        sprite = sprite.transpose(Image.FLIP_LEFT_RIGHT)
    comp(canvas, sprite, cx - sprite.width // 2, bottom - sprite.height)


def extract(sheet: Image.Image, box, seed=None) -> Image.Image:
    """Crop `box` and keep only the opaque blob touching `seed` (box-relative),
    so neighbouring sprites on the sheet do not leak in."""
    img = sheet.crop(box)
    if seed is None:
        return img.crop(img.getbbox())
    a = np.array(img)
    lab, _ = ndimage.label(a[:, :, 3] > 0, structure=np.ones((3, 3)))
    keep = lab == lab[seed[1], seed[0]]
    a[~keep] = 0
    img = Image.fromarray(a)
    return img.crop(img.getbbox())


def frame(sheet, fw, fh, col, row):
    return sheet.crop((col * fw, row * fh, (col + 1) * fw, (row + 1) * fh)).crop(
        sheet.crop((col * fw, row * fh, (col + 1) * fw, (row + 1) * fh)).getbbox()
    )


def recolor(img: Image.Image, sat=1.0, bright=1.0, tint=None, tint_amt=0.0) -> Image.Image:
    a = np.array(img).astype(np.float32)
    rgb = a[:, :, :3]
    grey = rgb.mean(axis=2, keepdims=True)
    rgb = grey + (rgb - grey) * sat
    rgb *= bright
    if tint is not None:
        rgb = rgb * (1 - tint_amt) + np.array(tint[:3], np.float32) * tint_amt
    a[:, :, :3] = np.clip(rgb, 0, 255)
    return Image.fromarray(a.astype(np.uint8))


def outline(img: Image.Image, color=(28, 20, 18, 255)) -> Image.Image:
    a = np.array(img)
    solid = a[:, :, 3] > 0
    ring = ndimage.binary_dilation(solid, structure=[[0, 1, 0], [1, 1, 1], [0, 1, 0]]) & ~solid
    a[ring] = color
    return Image.fromarray(a)


def pad(img: Image.Image, n: int) -> Image.Image:
    out = Image.new('RGBA', (img.width + 2 * n, img.height + 2 * n), (0, 0, 0, 0))
    out.alpha_composite(img, (n, n))
    return out


def ascii_sprite(rows: list[str], palette: dict[str, tuple]) -> Image.Image:
    img = Image.new('RGBA', (len(rows[0]), len(rows)), (0, 0, 0, 0))
    px = img.load()
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch in palette:
                px[x, y] = rgba(palette[ch])
    return img


def glow(canvas, cx, cy, rx, ry, color, alpha=90, steps=6):
    """Soft stepped light pool (pixel-art friendly: hard-edged rings)."""
    layer = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for i in range(steps, 0, -1):
        f = i / steps
        a = int(alpha * (1 - f) ** 1.2 + alpha * 0.08)
        d.ellipse((cx - rx * f, cy - ry * f, cx + rx * f, cy + ry * f), fill=rgba(color, a))
    canvas.alpha_composite(layer)


# ------------------------------------------------------------- source art

BG_DIR = 'GandalfHardcore Background layers/Normal BG/'
SKY = load(BG_DIR + 'GandalfHardcore Background layers_layer 5.png')
MOUNTAINS = load(BG_DIR + 'GandalfHardcore Background layers_layer 4.png')
FAR_TREES = load(BG_DIR + 'GandalfHardcore Background layers_layer 3.png')
MID_TREES = load(BG_DIR + 'GandalfHardcore Background layers_layer 2.png')

FLOOR = load('Floor Tiles1.png')
GRASS_TILE = FLOOR.crop((32, 0, 64, 32))
DIRT_TILE = FLOOR.crop((32, 32, 64, 64))

HOUSE = load('House Tiles.png').crop((20, 0, 204, 224))  # 184x224, apex at x=92
HOUSE_FLOOR = 198  # row of the porch plank bottom inside HOUSE

DECOR = load('Decor.png')
PINES = load('Pine Trees.png')
PINE_GREEN = extract(PINES, (0, 0, 96, 192), seed=(47, 189))
PINE_OLIVE = extract(PINES, (96, 0, 192, 192), seed=(47, 189))
FOREST = load('Pine forest sheet.png')
LOG = extract(FOREST, (196, 144, 308, 176), seed=(40, 20))
TREE_OAK = load('Tree1.png')
TREE_APPLE = load('Tree2.png')
BIRCH1 = load('Birch1.png')
BIRCH2 = load('Birch1.png').transpose(Image.FLIP_LEFT_RIGHT)
FLOWER_TREE = load('Flowering Tree.png')
WILLOW = load('Weeping Willow1.png')
TENT_L = load('Large Tent.png')
TENT_S = load('Small Tent.png')
WORKBENCH = load('Workbench.png')
TALL_GRASS = load('Tall Grass.png')
STATUE = load('Angel Statue.png')

CAMPFIRE = frame(load('Animated Sprites/Campfire with food sheet.png'), 32, 32, 0, 0)
TORCH_SHEET = load('Torch.png')
TORCH_LIT = frame(TORCH_SHEET, 32, 32, 0, 1)
TORCH_OFF = frame(TORCH_SHEET, 32, 32, 0, 0)
FURNACE = frame(load('Furnace and Sawmill.png'), 64, 64, 0, 0)
WATER = load('Animated Sprites/GandalfHardcore Animated Water Tiles.png')
VOID = frame(load('Animated Sprites/GandalfHardcore Portal sheet.png'), 64, 64, 0, 0)
BOAT = load('Boat.png').crop((0, 0, 80, 32))
BOAT = BOAT.crop(BOAT.getbbox())

GARDEN = load('Garden Decorations.png')
POT_PURPLE = extract(GARDEN, (2, 7, 31, 32))
POT_GREEN = extract(GARDEN, (36, 7, 59, 32))
URN_FERN = extract(GARDEN, (99, 66, 126, 126))
CYPRESS = extract(GARDEN, (130, 26, 158, 126))
ALCHEMY = load('Alchemy Decor.png')
HERB_GARLAND = extract(ALCHEMY, (2, 2, 62, 26))
POTION_TABLE = extract(ALCHEMY, (35, 42, 61, 62))
SUNFLOWERS = extract(ALCHEMY, (163, 21, 190, 62))

d = lambda box, seed=None: extract(DECOR, box, seed)  # noqa: E731
CRATE_STACK = d((34, 2, 61, 32))
CRATE = d((2, 16, 29, 32))
BARREL = d((73, 14, 88, 32))
BARRELS = d((98, 14, 127, 32))
STUMP_AXE = d((231, 11, 252, 32))
STUMP_CLEAVER = d((199, 3, 217, 32))
APPLES = d((354, 14, 382, 32))
LOG_PILE = d((201, 75, 248, 96))
TENT_A = d((2, 57, 96, 97), seed=(46, 30))
CAULDRON = d((33, 92, 64, 128), seed=(15, 20))
CLOTHESLINE = d((27, 354, 133, 416))
ROCKS_BIG = d((4, 280, 92, 320))
ROCKS_MED = d((36, 237, 88, 256))
ROCKS_SMALL = d((2, 241, 31, 256))
BUSH_BIG = d((3, 424, 62, 448), seed=(25, 20))
BUSH_SMALL = d((62, 424, 96, 448), seed=(15, 20))
FERN = d((96, 424, 126, 448))
REEDS = d((258, 139, 352, 192))
TUFTS = [d(b) for b in [(9, 155, 28, 160), (36, 155, 59, 160), (105, 155, 124, 160), (2, 216, 29, 224)]]
BASKET = d((360, 81, 377, 96))
BOTTLES = d((387, 20, 412, 32))
HAY = d((163, 369, 219, 384))
CLOUDS = [load(f'cloud{i}.png') for i in range(1, 7)]
BIRDS = [load(f'birds{i}.png') for i in range(1, 5)]
SUN = load('sun.png')


# ------------------------------------------------------------- scenery


def tile_x(canvas, layer, y, x0=0, x1=W):
    x = x0
    while x < x1:
        comp(canvas, layer, x, y)
        x += layer.width


def scenery() -> Image.Image:
    """Sky, sun, clouds, mountains and the distant tree lines (shared by both variants)."""
    c = Image.new('RGBA', (W, H), (0, 0, 0, 255))
    c.alpha_composite(SKY.resize((W, H), Image.NEAREST))

    sun = SUN.resize((SUN.width * 2, SUN.height * 2), Image.NEAREST)
    glow(c, 742, 76, 70, 70, (255, 250, 220), alpha=70)
    comp(c, sun, 710, 44)

    rnd = random.Random(7)
    for cx, cy, i in [(90, 40, 5), (420, 92, 3), (980, 30, 4), (1320, 70, 2), (1650, 24, 5),
                      (2080, 64, 3), (2400, 28, 4), (2680, 86, 1), (2240, 110, 0), (600, 150, 1)]:
        comp(c, CLOUDS[i], cx, cy)
    for _ in range(9):
        b = BIRDS[rnd.randrange(4)]
        comp(c, b, rnd.randrange(150, W - 150), rnd.randrange(40, 170))

    tile_x(c, MOUNTAINS, 112)
    tile_x(c, FAR_TREES, 196)
    tile_x(c, MID_TREES, 268, x0=-300)
    return c


def ground(c: Image.Image) -> None:
    for x in range(0, W, 32):
        comp(c, GRASS_TILE, x, GROUND)
        comp(c, DIRT_TILE, x, GROUND + 32)


def sprinkle_grass(c, x0, x1, seed, density=1.0, skip=()):
    rnd = random.Random(seed)
    x = x0
    while x < x1:
        x += int(rnd.randrange(22, 60) / density)
        if any(a <= x <= b for a, b in skip):
            continue
        t = rnd.choice(TUFTS + [TALL_GRASS.crop((0, 0, 32, 32)).crop((0, 8, 32, 32))])
        stand(c, t, x, GROUND + 3)


# ------------------------------------------------------------- campsite (0-960)


def campsite(c: Image.Image) -> None:
    # World edge: a wall of pines so the level visibly starts here.
    for cx, img, flip in [(-6, PINE_OLIVE, True), (48, PINE_GREEN, False), (12, PINE_GREEN, True)]:
        stand(c, img, cx, flip=flip)
    stand(c, REEDS, 70, GROUND + 6)

    # Light forest behind the camp.
    stand(c, TREE_OAK, 190)
    stand(c, BIRCH1, 340, flip=True)
    stand(c, WILLOW, 620)
    stand(c, BIRCH2, 760)
    stand(c, FLOWER_TREE, 840)
    stand(c, TREE_APPLE, 930, flip=True)

    # Camp.
    stand(c, TENT_L, 170)
    stand(c, TORCH_LIT, 232)
    stand(c, CRATE, 256)
    stand(c, BARREL, 278)
    stand(c, TENT_S, 316)
    stand(c, CLOTHESLINE, 380)

    glow(c, 500, GROUND - 14, 120, 54, (255, 170, 80), alpha=70)
    stand(c, LOG, 418, GROUND + 6)
    stand(c, LOG.transpose(Image.FLIP_LEFT_RIGHT), 588, GROUND + 6)
    stand(c, CAMPFIRE, 500)
    stand(c, LOG_PILE, 668)
    stand(c, WORKBENCH, 712)
    stand(c, STUMP_CLEAVER, 752)
    stand(c, BASKET, 772)
    stand(c, BUSH_BIG, 812)
    stand(c, FERN, 880)
    sprinkle_grass(c, 80, 960, seed=11, skip=[(420, 600)])


# ------------------------------------------------------------- shops (960-1920)


def house_masks():
    """Opaque mask and 'interior' mask (holes inside the building outline)."""
    a = np.array(HOUSE)
    solid = a[:, :, 3] > 0
    hull = np.zeros_like(solid)
    # Fill row spans between the outer walls (x 12..172 in crop space) and
    # under the roof line; stop at the porch floor.
    for y in range(solid.shape[0]):
        xs = np.where(solid[y])[0]
        if len(xs) == 0 or y > HOUSE_FLOOR - 4:
            continue
        lo, hi = max(xs.min(), 12), min(xs.max(), 172)
        hull[y, lo:hi + 1] = True
    interior = hull & ~solid
    return solid, interior


SOLID, INTERIOR = house_masks()
# The shop bay (big opening to the right of the window) vs. attic gaps above.
BAY = INTERIOR.copy()
BAY[:120] = False


def brick_fill(mask: np.ndarray, base, mortar, light=None, seed=0) -> Image.Image:
    """Small-brick pattern restricted to mask (for the dark interior)."""
    rnd = random.Random(seed)
    h, w = mask.shape
    img = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    px = img.load()
    for y in range(h):
        for x in range(w):
            if not mask[y, x]:
                continue
            row = y // 6
            off = 6 if row % 2 else 0
            if y % 6 == 5 or (x + off) % 12 == 11:
                col = mortar
            else:
                v = ((x + off) // 12 * 7 + row * 13) % 5 - 2
                col = tuple(max(0, min(255, ch + v * 3)) for ch in base[:3])
            if light is not None:
                # warm light falling from the top of the bay
                f = max(0.0, 1 - (y - 118) / 90)
                col = tuple(int(ch + (lc - ch) * 0.35 * f) for ch, lc in zip(col, light))
            px[x, y] = (*col[:3], 255)
    return img


def plank(dr: ImageDraw.ImageDraw, x0, y0, x1, y1, base=(118, 80, 48)):
    dark = tuple(int(c * 0.62) for c in base)
    light = tuple(min(255, int(c * 1.25)) for c in base)
    dr.rectangle((x0, y0, x1, y1), fill=rgba(base))
    dr.line((x0, y0, x1, y0), fill=rgba(light))
    dr.line((x0, y1, x1, y1), fill=rgba(dark))
    dr.rectangle((x0, y0, x0, y1), fill=rgba(dark))
    dr.rectangle((x1, y0, x1, y1), fill=rgba(dark))
    # nails
    for nx in (x0 + 2, x1 - 2):
        dr.point((nx, (y0 + y1) // 2), fill=rgba((60, 60, 64)))


def slanted_plank(img: Image.Image, cx, cy, length, thick, angle, base=(112, 76, 46)):
    p = Image.new('RGBA', (length, thick), (0, 0, 0, 0))
    plank(ImageDraw.Draw(p), 0, 0, length - 1, thick - 1, base)
    p = p.rotate(angle, resample=Image.NEAREST, expand=True)
    comp(img, p, cx - p.width // 2, cy - p.height // 2)


# Icon art: 16x16, outlined automatically.
ICON_SPEED = [
    '................',
    '................',
    '.L.....ccccc....',
    '.WL....BBBBB....',
    '.WWL...BBBBB....',
    '..WWL..BBBBB....',
    '..WWWLLBBBBB....',
    '...WWWWBBBBB....',
    '....WWLBBBBBb...',
    '......LBBBBBBbb.',
    '.......BBBBBBBBb',
    '.......BBBBBBBBb',
    '.......SSSSSSSSS',
    '................',
    '................',
    '................',
]
ICON_DAMAGE = [
    'w.............w.',
    'ww...........ww.',
    '.ww.........ww..',
    '..ww.......ww...',
    '...ww.....ww....',
    '....ww...ww.....',
    '.....ww.ww......',
    '......www.......',
    '.....ww.ww......',
    '..g.ww...ww.g...',
    '...gw.....wg....',
    '...hg.....gh....',
    '..h..g...g..h...',
    '.h...........h..',
    'o.............o.',
    '................',
]
ICON_HEALTH = [
    '................',
    '..XXX....XXX....',
    '.XRRRX..XRRRX...',
    'XRWWRRXXRRRRRX..',
    'XRWRRRRRRRRRRX..',
    'XRRRRRRRRRRRRX..',
    'XRRRRRRRRRRRDX..',
    '.XRRRRRRRRRDX...',
    '..XRRRRRRRDX....',
    '...XRRRRRDX.....',
    '....XRRRDX......',
    '.....XRDX.......',
    '......XX........',
    '................',
    '................',
    '................',
]
ICONS = {
    'speed': ascii_sprite(ICON_SPEED, {
        'W': (240, 246, 255), 'L': (150, 196, 236), 'B': (64, 150, 214), 'b': (38, 98, 160),
        'c': (150, 220, 255), 'S': (36, 60, 96)}),
    'damage': ascii_sprite(ICON_DAMAGE, {
        'w': (226, 232, 242), 'g': (236, 180, 60), 'h': (120, 72, 40), 'o': (236, 180, 60)}),
    'health': ascii_sprite(ICON_HEALTH, {
        'X': (120, 20, 34), 'R': (226, 58, 72), 'D': (158, 30, 46), 'W': (255, 196, 200)}),
}
SHOP_COLOR = {'speed': (70, 150, 220), 'damage': (200, 64, 52), 'health': (80, 170, 90)}


def sign(kind: str, open_: bool) -> Image.Image:
    """Round wooden plaque with the shop icon, on a short post."""
    size = 34
    img = Image.new('RGBA', (size, size + 12), (0, 0, 0, 0))
    dr = ImageDraw.Draw(img)
    rim = (196, 150, 70) if open_ else (96, 72, 50)
    wood = (132, 92, 54) if open_ else (92, 68, 50)
    dr.rectangle((15, size - 4, 18, size + 11), fill=rgba((70, 48, 32)))  # post
    dr.ellipse((0, 0, size - 1, size - 1), fill=rgba((40, 26, 20)))
    dr.ellipse((1, 1, size - 2, size - 2), fill=rgba(rim))
    dr.ellipse((4, 4, size - 5, size - 5), fill=rgba(wood))
    for y in range(7, size - 6, 5):  # wood grain
        dr.line((7, y, size - 8, y), fill=rgba(tuple(int(c * 0.86) for c in wood)))
    icon = ICONS[kind]
    if not open_:
        icon = recolor(icon, sat=0.6, bright=0.82)
    icon = outline(pad(icon, 1), (24, 16, 14, 255))
    comp(img, icon, (size - icon.width) // 2 + 1, (size - icon.height) // 2 + 1)
    if not open_:
        # a crack through the board
        for (x, y) in [(24, 5), (23, 6), (23, 7), (22, 8), (22, 9), (21, 10), (22, 11), (21, 12)]:
            img.putpixel((x, y), rgba((30, 20, 16)))
        img = img.rotate(-14, resample=Image.NEAREST, expand=True, center=(17, size + 10))
    return img


def vines(img: Image.Image, rnd: random.Random, spots):
    px = img.load()
    greens = [(74, 104, 46), (96, 128, 54), (58, 84, 40), (118, 146, 64)]
    for x, y, length, direction in spots:
        cx, cy = x, y
        for _ in range(length):
            for dx, dy in [(0, 0), (1, 0), (0, 1)] if rnd.random() < 0.6 else [(0, 0)]:
                if 0 <= cx + dx < img.width and 0 <= cy + dy < img.height and px[cx + dx, cy + dy][3]:
                    px[cx + dx, cy + dy] = rgba(rnd.choice(greens))
            cy += direction
            cx += rnd.choice([-1, 0, 0, 1])


def cracks(img: Image.Image, rnd: random.Random, spots, color=(52, 44, 40)):
    px = img.load()
    for x, y, n in spots:
        for _ in range(n):
            if 0 <= x < img.width and 0 <= y < img.height and px[x, y][3]:
                px[x, y] = rgba(color)
            x += rnd.choice([-1, 0, 1])
            y += 1


def cobweb(dr: ImageDraw.ImageDraw, x, y, size, flip=False):
    col = (210, 210, 220, 150)
    s = -1 if flip else 1
    for i in range(0, size + 1, 3):
        dr.line((x, y + i, x + s * (size - i), y), fill=col)
    dr.line((x, y, x + s * size, y + size), fill=col)


def shop(kind: str, open_: bool, seed: int) -> Image.Image:
    rnd = random.Random(seed)
    house = HOUSE.copy()
    if not open_:
        house = recolor(house, sat=0.55, bright=0.78)
        # Missing roof tiles and attic damage.
        dr = ImageDraw.Draw(house)
        for hx, hy in [(40 + rnd.randrange(8), 60 + rnd.randrange(6)), (128 + rnd.randrange(6), 52)]:
            dr.polygon([(hx, hy), (hx + 7, hy - 3), (hx + 9, hy + 4), (hx + 2, hy + 6)],
                       fill=rgba((26, 22, 22)))
        cracks(house, rnd, [(20, 100, 14), (165, 128, 18), (60, 176, 10), (150, 168, 12)])
        vines(house, rnd, [(14, 196, 40, -1), (170, 196, 34, -1), (60, 92, 16, 1), (118, 92, 12, 1),
                           (24, 196, 18, -1)])
        # Darken the purple glass.
        a = np.array(house)
        glass = (a[:, :, 2] > a[:, :, 1] + 40) & (a[:, :, 0] > a[:, :, 1]) & (a[:, :, 3] > 0)
        a[glass, :3] = (a[glass, :3] * 0.35).astype(np.uint8)
        house = Image.fromarray(a)
    else:
        # Lit windows: purple glass becomes warm lamplight.
        a = np.array(house).astype(np.int16)
        glass = (a[:, :, 2] > a[:, :, 1] + 40) & (a[:, :, 0] > a[:, :, 1]) & (a[:, :, 3] > 0)
        lum = a[glass, :3].mean(axis=1)
        a[glass, 0] = np.clip(lum * 1.25 + 40, 0, 255)
        a[glass, 1] = np.clip(lum * 1.0 + 20, 0, 255)
        a[glass, 2] = np.clip(lum * 0.45, 0, 255)
        house = Image.fromarray(a.astype(np.uint8))

    img = Image.new('RGBA', (HOUSE.width + 40, HOUSE.height + 50), (0, 0, 0, 0))
    ox, oy = 20, 50  # house offset inside the sprite (room for the sign)

    # Interior behind the openings.
    if open_:
        comp(img, brick_fill(INTERIOR & ~BAY, (58, 44, 38), (38, 28, 24), seed=seed), ox, oy)
        comp(img, brick_fill(BAY, (78, 56, 44), (50, 36, 30), light=(255, 196, 120), seed=seed), ox, oy)
    else:
        comp(img, brick_fill(INTERIOR, (40, 36, 36), (24, 22, 22), seed=seed), ox, oy)
    comp(img, house, ox, oy)
    dr = ImageDraw.Draw(img)

    ys, xs = np.where(BAY)
    bx0, bx1, by0, by1 = xs.min() + ox, xs.max() + ox, ys.min() + oy, ys.max() + oy

    if open_:
        shop_open_dressing(img, kind, (bx0, by0, bx1, by1), ox, oy, rnd)
    else:
        # Board the shop bay up: vertical planks behind, two crooked cross planks.
        bay = Image.new('RGBA', img.size, (0, 0, 0, 0))
        bdr = ImageDraw.Draw(bay)
        for x in range(bx0 - 1, bx1 + 1, 9):
            if rnd.random() < 0.18:
                continue  # a missing board shows the dark inside
            plank(bdr, x, by0 + rnd.randrange(0, 5), x + 8, by1 + 1, base=(96, 68, 46))
        mask = Image.fromarray((ndimage.binary_dilation(BAY, iterations=1) * 255).astype(np.uint8))
        clip = Image.new('L', img.size, 0)
        clip.paste(mask, (ox, oy))
        bay.putalpha(Image.fromarray(np.minimum(np.array(bay)[:, :, 3], np.array(clip))))
        img.alpha_composite(bay)
        slanted_plank(img, (bx0 + bx1) // 2, (by0 + by1) // 2 - 6, bx1 - bx0 + 14, 7, 18)
        slanted_plank(img, (bx0 + bx1) // 2 + 2, (by0 + by1) // 2 + 14, bx1 - bx0 + 10, 7, -12)
        # Planks over the window and door.
        slanted_plank(img, ox + 60, oy + 144, 34, 5, 38)
        slanted_plank(img, ox + 60, oy + 144, 34, 5, -38)
        slanted_plank(img, ox + 34, oy + 170, 28, 5, -60)
        cobweb(dr, ox + 13, oy + 98, 8)
        cobweb(dr, ox + 171, oy + 98, 8, flip=True)
        cobweb(dr, bx0, by0, 6)

    s = sign(kind, open_)
    comp(img, s, ox + 92 - s.width // 2 + (2 if not open_ else 0), oy - s.height + 10)
    return img


def shop_open_dressing(img, kind, bay, ox, oy, rnd):
    bx0, by0, bx1, by1 = bay
    dr = ImageDraw.Draw(img)
    color = SHOP_COLOR[kind]
    dark = tuple(int(c * 0.6) for c in color)

    # Shelves on the back wall with goods.
    for sy in (by0 + 14, by0 + 34):
        dr.rectangle((bx0 + 2, sy, bx1 - 2, sy + 2), fill=rgba((96, 64, 40)))
        dr.line((bx0 + 2, sy + 2, bx1 - 2, sy + 2), fill=rgba((60, 40, 26)))
        x = bx0 + 4
        while x < bx1 - 6:
            goods(dr, kind, x, sy, rnd)
            x += 7

    # Counter across the bay (shopkeeper will stand behind it).
    cy = by1 - 16
    dr.rectangle((bx0 - 2, cy, bx1 + 2, by1 + 1), fill=rgba((110, 74, 44)))
    dr.rectangle((bx0 - 3, cy - 3, bx1 + 3, cy), fill=rgba((150, 104, 62)))
    dr.line((bx0 - 3, cy - 3, bx1 + 3, cy - 3), fill=rgba((186, 136, 84)))
    dr.line((bx0 - 3, cy + 1, bx1 + 3, cy + 1), fill=rgba((70, 46, 28)))
    for x in range(bx0 + 4, bx1, 10):
        dr.line((x, cy + 3, x, by1), fill=rgba((84, 56, 34)))
    # Cloth banner on the counter front in the shop colour.
    mid = (bx0 + bx1) // 2
    dr.rectangle((mid - 9, cy + 2, mid + 9, by1 - 2), fill=rgba(color))
    dr.rectangle((mid - 9, cy + 2, mid + 9, cy + 3), fill=rgba(dark))
    mini = ICONS[kind].resize((8, 8), Image.NEAREST)
    comp(img, mini, mid - 4, cy + 4)

    # Striped awning over the bay.
    ay = by0 - 8
    for i, x in enumerate(range(bx0 - 8, bx1 + 8, 6)):
        dr.rectangle((x, ay, x + 5, ay + 8), fill=rgba(color if i % 2 == 0 else (236, 228, 210)))
        dr.polygon([(x, ay + 9), (x + 5, ay + 9), (x + 2, ay + 12)],
                   fill=rgba(dark if i % 2 == 0 else (190, 180, 164)))
    dr.line((bx0 - 8, ay, bx1 + 8, ay), fill=rgba((60, 40, 30)))

    # Hanging lantern by the door.
    lx, ly = ox + 22, oy + 124
    glow(img, lx, ly + 6, 20, 20, (255, 200, 110), alpha=80)
    dr.line((lx, ly - 4, lx, ly), fill=rgba((40, 30, 26)))
    dr.rectangle((lx - 3, ly, lx + 3, ly + 8), fill=rgba((40, 30, 26)))
    dr.rectangle((lx - 2, ly + 1, lx + 2, ly + 7), fill=rgba((255, 214, 120)))


def goods(dr, kind, x, sy, rnd):
    if kind == 'health':  # potion bottles
        col = rnd.choice([(220, 56, 70), (232, 90, 100), (190, 40, 60)])
        dr.rectangle((x + 1, sy - 6, x + 4, sy - 1), fill=rgba(col))
        dr.point((x + 2, sy - 5), fill=rgba((255, 200, 200)))
        dr.rectangle((x + 2, sy - 8, x + 3, sy - 7), fill=rgba((150, 120, 90)))
    elif kind == 'speed':  # feathers and little boots
        if rnd.random() < 0.5:
            dr.line((x + 1, sy - 1, x + 4, sy - 9), fill=rgba((236, 242, 255)))
            dr.line((x + 2, sy - 1, x + 5, sy - 8), fill=rgba((150, 196, 236)))
        else:
            dr.rectangle((x + 1, sy - 7, x + 3, sy - 1), fill=rgba((64, 150, 214)))
            dr.rectangle((x + 3, sy - 3, x + 5, sy - 1), fill=rgba((64, 150, 214)))
            dr.line((x + 1, sy - 1, x + 5, sy - 1), fill=rgba((36, 60, 96)))
    else:  # damage: blades standing up
        dr.line((x + 2, sy - 10, x + 2, sy - 3), fill=rgba((214, 222, 234)))
        dr.line((x + 3, sy - 9, x + 3, sy - 3), fill=rgba((150, 160, 178)))
        dr.line((x, sy - 3, x + 5, sy - 3), fill=rgba((236, 180, 60)))
        dr.line((x + 2, sy - 2, x + 3, sy - 1), fill=rgba((120, 72, 40)))


def shops(c: Image.Image, open_: bool) -> None:
    rnd = random.Random(31)
    # Things between the shops.
    if open_:
        stand(c, CYPRESS, 1010)
        stand(c, POT_PURPLE, 1272)
        stand(c, TORCH_LIT, 1252)
        stand(c, BARRELS, 1296)
        stand(c, URN_FERN, 1600)
        stand(c, FURNACE, 1568)
        stand(c, STUMP_AXE, 1606)
        stand(c, TORCH_LIT, 1628)
        stand(c, SUNFLOWERS, 1870)
        stand(c, POT_GREEN, 1896)
        stand(c, HAY, 1318)
        for cx in (1140, 1440, 1740):
            glow(c, cx, GROUND - 4, 110, 26, (255, 190, 110), alpha=45)
    else:
        stand(c, BUSH_BIG, 1004)
        stand(c, CRATE_STACK, 1270)
        stand(c, recolor(BARREL, 0.6, 0.8).rotate(90, expand=True), 1304, GROUND + 2)
        stand(c, TORCH_OFF, 1342)
        stand(c, ROCKS_MED, 1594)
        stand(c, BUSH_SMALL, 1622)
        stand(c, FERN, 1886)
        stand(c, recolor(CRATE, 0.6, 0.75), 1898)

    for i, (kind, cx) in enumerate(LAYOUT['shops'].items()):
        sp = shop(kind, open_, seed=100 + i)
        # place so the porch plank bottom sits on the floor
        comp(c, sp, cx - sp.width // 2, GROUND + 2 - (HOUSE_FLOOR + 50))

    if not open_:
        # Weeds creeping over the porches.
        for cx in LAYOUT['shops'].values():
            for dx in (-70, -20, 40, 78):
                stand(c, rnd.choice(TUFTS), cx + dx + rnd.randrange(-6, 6), GROUND + 3)
    sprinkle_grass(c, 960, 1920, seed=23, density=0.6,
                   skip=[(cx - 95, cx + 95) for cx in LAYOUT['shops'].values()])


# ------------------------------------------------------------- portals (1920-2880)

PW, PH = 112, 188
ARCH_C = (56, 58)  # centre of the arch circle
R_OUT, R_IN = 50, 34
BASE_Y = 168  # bottom of the opening / top of the plinth

STONE = [(170, 162, 148), (150, 142, 128), (132, 124, 112)]
MORTAR = (78, 72, 64)
OUTLINE = (34, 30, 28)


def arch_masks():
    yy, xx = np.mgrid[0:PH, 0:PW]
    cx, cy = ARCH_C

    def shape(r):
        top = ((xx - cx) ** 2 + (yy - cy) ** 2 <= r * r) & (yy <= cy)
        body = (np.abs(xx - cx + 0.5) <= r) & (yy > cy) & (yy < BASE_Y)
        return top | body

    outer, inner = shape(R_OUT), shape(R_IN)
    return outer, inner, outer & ~inner


OUTER, INNER, RING = arch_masks()


def stone_arch(seed: int, keystone_glow=None, numeral=1, mossy=False) -> Image.Image:
    rnd = random.Random(seed)
    img = Image.new('RGBA', (PW, PH), (0, 0, 0, 0))
    px = img.load()
    cx, cy = ARCH_C
    block_col = {}
    for y in range(PH):
        for x in range(PW):
            if not RING[y, x]:
                continue
            if y <= cy:
                ang = math.degrees(math.atan2(cy - y, x - cx + 0.5))  # 0..180
                bid = ('a', int(ang // 20))
                edge = abs((ang % 20)) < 20 * 0.06 * (60 / max(1, math.hypot(x - cx, y - cy)))
            else:
                row = (y - cy) // 14
                side = 'l' if x < cx else 'r'
                bid = (side, row)
                edge = (y - cy) % 14 == 0
            if bid not in block_col:
                block_col[bid] = rnd.choice(STONE)
            col = block_col[bid]
            # light from the upper left
            shade = 1.0 + 0.12 * ((cx - x) / R_OUT) + 0.08 * ((cy - y) / R_OUT) + rnd.uniform(-0.03, 0.03)
            col = tuple(int(max(0, min(255, ch * shade))) for ch in col)
            px[x, y] = rgba(MORTAR if edge else col)
    a = np.array(img)
    ring = a[:, :, 3] > 0
    edge_out = ndimage.binary_dilation(OUTER) & ~OUTER
    edge_in = ndimage.binary_dilation(INNER, structure=np.ones((3, 3))) & ~INNER & RING
    a[edge_out & (np.arange(PH)[:, None] < BASE_Y)] = (*OUTLINE, 255)
    a[edge_in] = (*OUTLINE, 255)
    img = Image.fromarray(a)
    dr = ImageDraw.Draw(img)

    # Keystone.
    kx, ky = cx, cy - R_OUT
    dr.polygon([(kx - 9, ky - 3), (kx + 9, ky - 3), (kx + 7, ky + 17), (kx - 7, ky + 17)], fill=rgba(OUTLINE))
    dr.polygon([(kx - 8, ky - 2), (kx + 8, ky - 2), (kx + 6, ky + 16), (kx - 6, ky + 16)], fill=rgba((178, 170, 156)))
    rune = keystone_glow or (70, 64, 60)
    numeral_px(dr, kx, ky + 3, numeral, rune)

    # Plinth: two steps.
    for (x0, x1, y0, y1) in [(8, PW - 9, BASE_Y, BASE_Y + 9), (0, PW - 1, BASE_Y + 9, PH - 1)]:
        dr.rectangle((x0, y0, x1, y1), fill=rgba(OUTLINE))
        dr.rectangle((x0 + 1, y0 + 1, x1 - 1, y1 - 1), fill=rgba((146, 138, 124)))
        dr.line((x0 + 1, y0 + 1, x1 - 1, y0 + 1), fill=rgba((184, 176, 160)))
        for x in range(x0 + 12 + (y0 % 2) * 6, x1 - 4, 18):
            dr.line((x, y0 + 2, x, y1 - 1), fill=rgba(MORTAR))

    if mossy:
        vines(img, rnd, [(cx - R_OUT + 4, BASE_Y - 2, 30, -1), (cx + R_OUT - 4, BASE_Y - 2, 22, -1),
                         (cx - 20, cy - R_OUT + 6, 8, 1)])
        cracks(img, rnd, [(cx + 30, cy - 30, 10), (cx - 44, cy + 40, 12), (cx + 46, cy + 70, 9)],
               color=(60, 54, 50))
    return img


def numeral_px(dr, cx, top, n, col):
    """Roman numeral I..IV, 5 px tall."""
    glyphs = {
        'I': ['X', 'X', 'X', 'X', 'X'],
        'V': ['X...X', 'X...X', '.X.X.', '.X.X.', '..X..'],
    }
    text = {1: 'I', 2: 'II', 3: 'III', 4: 'IV'}[n]
    widths = [len(glyphs[ch][0]) for ch in text]
    total = sum(widths) + len(text) - 1
    x = cx - total // 2
    for ch, w in zip(text, widths):
        for gy, row in enumerate(glyphs[ch]):
            for gx, p in enumerate(row):
                if p == 'X':
                    dr.point((x + gx, top + gy), fill=rgba(col))
        x += w + 1


def inner_bbox():
    ys, xs = np.where(INNER)
    return xs.min(), ys.min(), xs.max() + 1, ys.max() + 1


IX0, IY0, IX1, IY1 = inner_bbox()
IW, IH = IX1 - IX0, IY1 - IY0


def ghat_preview() -> Image.Image:
    """Sneak peek of Level 1, The Drowned Ghat: misty river, temple, ghat steps, boat."""
    img = Image.new('RGBA', (IW, IH), (0, 0, 0, 255))
    dr = ImageDraw.Draw(img)
    top, bot = (54, 86, 120), (150, 190, 200)
    horizon = 78
    for y in range(horizon):
        f = y / horizon
        dr.line((0, y, IW, y), fill=rgba(tuple(int(t + (b - t) * f) for t, b in zip(top, bot))))
    # moon
    dr.ellipse((44, 14, 54, 24), fill=rgba((236, 240, 226)))
    dr.ellipse((47, 13, 56, 22), fill=rgba(tuple(int(t + (b - t) * 0.22) for t, b in zip(top, bot))))
    # far mountains, tinted to the river haze
    m = recolor(MOUNTAINS.crop((380, 70, 380 + IW, 140)), sat=0.4, bright=0.85,
                tint=(90, 130, 160), tint_amt=0.45)
    comp(img, m, 0, horizon - 40)
    # temple on the far bank
    far = (52, 74, 96)
    dr.rectangle((4, horizon - 14, 22, horizon), fill=rgba(far))
    dr.polygon([(7, horizon - 14), (13, horizon - 30), (19, horizon - 14)], fill=rgba(far))
    dr.line((13, horizon - 34, 13, horizon - 30), fill=rgba(far))
    dr.rectangle((26, horizon - 8, 36, horizon), fill=rgba(far))
    dr.polygon([(27, horizon - 8), (31, horizon - 17), (35, horizon - 8)], fill=rgba(far))
    # river
    deep = (16, 52, 60)
    dr.rectangle((0, horizon, IW, IH), fill=rgba(deep))
    band = WATER.crop((0, 66, IW, 98))
    comp(img, band, 0, horizon - 6)
    band2 = recolor(band, bright=0.7)
    comp(img, band2, -20, horizon + 22)
    comp(img, band2, 10, horizon + 48)
    # ghat steps descending into the water from the left
    for i in range(7):
        y = horizon + 18 + i * 7
        w = 36 - i * 4
        dr.rectangle((0, y, w, y + 6), fill=rgba((96, 92, 88)))
        dr.line((0, y, w, y), fill=rgba((150, 144, 132)))
        dr.line((w, y, w, y + 6), fill=rgba((52, 50, 50)))
    # water lapping over the lower steps
    lap = Image.new('RGBA', (IW, IH), (0, 0, 0, 0))
    ImageDraw.Draw(lap).rectangle((0, horizon + 44, IW, IH), fill=rgba((24, 92, 104), 150))
    img.alpha_composite(lap)
    # mooring post and the boat
    dr.rectangle((50, horizon + 6, 52, horizon + 40), fill=rgba((70, 48, 34)))
    dr.line((50, horizon + 6, 52, horizon + 6), fill=rgba((120, 90, 60)))
    comp(img, BOAT, 30, horizon + 14)
    # floating diyas (lamps) on the water
    for x, y in [(20, horizon + 34), (40, horizon + 60), (58, horizon + 82), (12, horizon + 92)]:
        dr.rectangle((x - 1, y, x + 1, y + 1), fill=rgba((120, 70, 40)))
        dr.point((x, y - 1), fill=rgba((255, 210, 110)))
    return img


def broken_mirror(tint, seed) -> Image.Image:
    rnd = random.Random(seed)
    img = Image.new('RGBA', (IW, IH), (0, 0, 0, 255))
    dr = ImageDraw.Draw(img)
    base = (38, 42, 56)
    for y in range(IH):
        f = y / IH
        col = tuple(int(b * (1 - 0.3) + t * 0.3 * (0.6 + 0.6 * f)) for b, t in zip(base, tint))
        dr.line((0, y, IW, y), fill=rgba(col))
    # faint reflection streaks
    refl = Image.new('RGBA', (IW, IH), (0, 0, 0, 0))
    rd = ImageDraw.Draw(refl)
    for off, wdt in [(-10, 10), (14, 4)]:
        rd.polygon([(off + 10, 0), (off + 10 + wdt, 0), (off - 40 + wdt, IH), (off - 40, IH)],
                   fill=(220, 230, 255, 26))
    img.alpha_composite(refl)

    ix, iy = IW // 2 + rnd.randrange(-10, 10), IH // 2 + rnd.randrange(-20, 10)
    n = 9
    angles = sorted(rnd.uniform(0, 2 * math.pi) for _ in range(n))
    rays = []
    for ang in angles:
        pts, x, y = [(ix, iy)], ix, iy
        for _ in range(30):
            step = rnd.randrange(6, 12)
            ang2 = ang + rnd.uniform(-0.25, 0.25)
            x += math.cos(ang2) * step
            y += math.sin(ang2) * step
            pts.append((x, y))
            if not (-5 < x < IW + 5 and -5 < y < IH + 5):
                break
        rays.append(pts)

    # missing shards: show the void behind
    void = VOID.resize((IW, IH), Image.NEAREST)
    void = recolor(void, tint=tint, tint_amt=0.15)
    holes = Image.new('L', (IW, IH), 0)
    hd = ImageDraw.Draw(holes)
    for i in rnd.sample(range(n), 3):
        a, b = rays[i], rays[(i + 1) % n]
        k = rnd.randrange(2, 4)
        hd.polygon([a[min(1, len(a) - 1)], a[min(k, len(a) - 1)], b[min(k, len(b) - 1)], b[min(1, len(b) - 1)]], fill=255)
    hd.ellipse((ix - 4, iy - 4, ix + 4, iy + 4), fill=255)
    img.paste(void, (0, 0), holes)

    light, shadow = (214, 222, 236), (14, 14, 20)
    for pts in rays:
        dr.line([(x + 1, y + 1) for x, y in pts], fill=rgba(shadow))
        dr.line(pts, fill=rgba(light))
    # spider-web rings
    for r_idx in (1, 2, 4):
        ring = [pts[min(r_idx, len(pts) - 1)] for pts in rays]
        for i in range(n):
            if rnd.random() < 0.8:
                dr.line([ring[i], ring[(i + 1) % n]], fill=rgba(light))
    # hole edges
    hm = np.array(holes) > 0
    edge = ndimage.binary_dilation(hm) & ~hm
    a = np.array(img)
    a[edge] = (*light, 255)
    return Image.fromarray(a)


def inner_glow(img: Image.Image, color, widths=(150, 90, 45)) -> None:
    a = np.array(img).astype(np.float32)
    inner = INNER.copy()
    for alpha in widths:
        edge = inner & ~ndimage.binary_erosion(inner)
        a[edge, :3] = a[edge, :3] * (1 - alpha / 255) + np.array(color) * (alpha / 255)
        inner = inner & ~edge
    img.paste(Image.fromarray(a.astype(np.uint8)))


def portal(index: int) -> Image.Image:
    img = Image.new('RGBA', (PW, PH), (0, 0, 0, 0))
    if index == 0:
        content = ghat_preview()
    else:
        tint = [(150, 210, 150), (50, 110, 64), (170, 40, 54)][index - 1]
        content = broken_mirror(tint, seed=300 + index)
    full = Image.new('RGBA', (PW, PH), (0, 0, 0, 0))
    full.alpha_composite(content, (IX0, IY0))
    m = Image.fromarray((INNER * 255).astype(np.uint8))
    img.paste(full, (0, 0), m)
    if index == 0:
        inner_glow(img, (120, 230, 255))
        arch = stone_arch(200 + index, keystone_glow=(120, 236, 255), numeral=1)
    else:
        arch = stone_arch(200 + index, numeral=index + 1, mossy=True)
    img.alpha_composite(arch)
    return img


def portals(c: Image.Image) -> None:
    rnd = random.Random(41)
    stand(c, ROCKS_BIG, 1958)
    stand(c, BUSH_SMALL, 1990)
    stand(c, STATUE, 2400 + 0, GROUND + 2)  # between portals II and III

    # Light from the open portal.
    p0 = LAYOUT['portals'][0]
    glow(c, p0, GROUND - 70, 120, 110, (110, 220, 255), alpha=60)

    for i, cx in enumerate(LAYOUT['portals']):
        sp = portal(i)
        comp(c, sp, cx - PW // 2, GROUND + 3 - PH)
        if i == 0:
            # sparkles drifting out of the open portal
            for _ in range(16):
                x = cx + rnd.randrange(-50, 50)
                y = GROUND - rnd.randrange(20, 170)
                c.putpixel((x, y), rgba(rnd.choice([(190, 245, 255), (255, 255, 255), (120, 230, 255)])))
        else:
            # glass shards on the steps and grass
            dr = ImageDraw.Draw(c)
            for _ in range(7):
                x = cx + rnd.randrange(-46, 46)
                y = GROUND + rnd.randrange(-14, 2)
                s = rnd.randrange(2, 4)
                dr.polygon([(x, y), (x + s, y - s), (x + s + 1, y)], fill=rgba((206, 216, 232)))
                dr.point((x + 1, y), fill=rgba((120, 130, 150)))

    # Torches between the portals: only the open portal's are lit.
    for x, lit in [(1958 + 40, True), (2175, True), (2405 - 40, False), (2635, False), (2850, False)]:
        stand(c, TORCH_LIT if lit else TORCH_OFF, x)

    # World edge on the right.
    stand(c, PINE_GREEN, 2884, flip=True)
    stand(c, PINE_OLIVE, 2846)
    stand(c, REEDS, 2820, GROUND + 6)
    sprinkle_grass(c, 1920, 2880, seed=53, density=0.8,
                   skip=[(cx - 60, cx + 60) for cx in LAYOUT['portals']])


# ------------------------------------------------------------- build


def build(open_shops: bool) -> Image.Image:
    c = scenery()
    campsite(c)
    shops(c, open_shops)
    portals(c)
    ground(c)
    return c


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    closed = build(open_shops=False)
    opened = build(open_shops=True)
    closed.convert('RGB').save(os.path.join(OUT_DIR, 'hub.png'), optimize=True)
    opened.crop((SEC, 0, 2 * SEC, H)).convert('RGB').save(
        os.path.join(OUT_DIR, 'hub-shops-open.png'), optimize=True)
    print('wrote', os.path.relpath(OUT_DIR, ROOT), 'hub.png, hub-shops-open.png')


if __name__ == '__main__':
    main()
