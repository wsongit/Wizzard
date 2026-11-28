"""Paint the 128 regional swatches, four panoramas and field signs on the shared atlas."""

import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[4]
DEST = ROOT / "Assets/Resources/Bellwake/Pilgrimage/Art"
REGIONS = ("coast", "wood", "glass", "snow")
KINDS = (
    "floor",
    "wall",
    "pillar",
    "roof",
    "door",
    "metal",
    "light",
    "trim",
    "window",
    "mural",
    "register",
    "fabric",
    "carving",
    "slate",
    "earth",
    "inlay",
)
from outdoors import LAND, groundtile, skyline

TILES = [r + "_" + k for r in REGIONS for k in (*KINDS, *LAND)]


def coordinates(region, kind):
    if kind in KINDS:
        i = KINDS.index(kind)
        side = 0
    else:
        i = LAND.index(kind)
        side = 8
    return (side + i % 8, 2 * REGIONS.index(region) + i // 8)


def texel(region, kind, u, v):
    x, y = coordinates(region, kind)
    return ((64 * x + 2.5 + 59 * u) / 1024, 1 - (64 * y + 61.5 - 59 * v) / 1024)


# Stone, deep stone, structural, timber, brass, lamp, enamel and sky in each material family.
P = [
    [
        (127, 136, 120),
        (66, 83, 74),
        (99, 121, 110),
        (97, 67, 47),
        (145, 116, 72),
        (254, 203, 112),
        (51, 124, 124),
        (116, 175, 182),
    ],
    [
        (117, 113, 77),
        (64, 77, 52),
        (88, 90, 56),
        (94, 71, 45),
        (154, 117, 66),
        (250, 187, 87),
        (101, 135, 80),
        (139, 169, 120),
    ],
    [
        (99, 89, 94),
        (51, 48, 60),
        (79, 73, 80),
        (93, 63, 60),
        (163, 103, 73),
        (251, 155, 88),
        (66, 146, 132),
        (180, 113, 103),
    ],
    [
        (140, 155, 174),
        (66, 74, 102),
        (96, 109, 139),
        (87, 78, 90),
        (160, 135, 91),
        (223, 228, 179),
        (77, 120, 158),
        (94, 116, 163),
    ],
]


def tint(col, n):
    return tuple(max(0, min(255, int(c + n))) for c in col)


def cast(col, other, ratio):
    return tuple(int(a * (1 - ratio) + b * ratio) for a, b in zip(col, other))


def wash(base, seed):
    rng = np.random.default_rng(seed)
    n = np.zeros((60, 60), float)
    for size, weight in [(4, 10), (9, 5), (22, 2.2), (60, 1.7)]:
        coarse = np.uint8(np.clip(rng.normal(128, 34, (size, size)), 0, 255))
        eased = np.asarray(
            Image.fromarray(coarse).resize((60, 60), Image.Resampling.BICUBIC)
        ).astype(float)
        n += (eased - 128) * weight / 34
    return Image.fromarray(np.uint8(np.clip(np.array(base) + n[:, :, None], 0, 255)))


def roundel(d, r, p, cx, cy, sz):
    # Oar and wave, alder sprig, split prism, and pierced astrolabe.
    gold = p[4]
    glint = tint(gold, 48)
    d.ellipse((cx - sz, cy - sz, cx + sz, cy + sz), outline=gold, width=2)
    if r == 0:
        d.line([(cx - 7, cy + 8), (cx + 6, cy - 6)], fill=glint, width=2)
        d.polygon(
            [(cx, cy - 4), (cx + 7, cy - 10), (cx + 9, cy - 8), (cx + 6, cy - 3)],
            fill=glint,
        )
        for k in (-4, 0, 4):
            d.arc((cx - 10 + k, cy + 3, cx - 3 + k, cy + 9), 0, 170, fill=p[7])
    elif r == 1:
        d.line([(cx - 6, cy + 8), (cx + 5, cy - 8)], fill=glint, width=2)
        for x, y in ((-4, 3), (-1, -1), (2, -5)):
            d.polygon(
                [(cx + x, cy + y), (cx + x - 5, cy + y - 4), (cx + x - 1, cy + y - 3)],
                fill=glint,
            )
            d.polygon(
                [
                    (cx + x + 1, cy + y),
                    (cx + x + 6, cy + y - 1),
                    (cx + x + 3, cy + y + 2),
                ],
                fill=p[7],
            )
    elif r == 2:
        d.polygon([(cx, cy - 9), (cx - 7, cy + 6), (cx + 7, cy + 6)], outline=glint)
        d.line([(cx - 8, cy + 1), (cx, cy - 2), (cx + 7, cy + 1)], fill=p[7], width=2)
    else:
        d.ellipse((cx - 7, cy - 7, cx + 7, cy + 7), outline=p[7])
        d.line([(cx - 9, cy + 5), (cx + 9, cy - 5)], fill=glint)
        d.line([(cx - 3, cy - 8), (cx + 3, cy + 8)], fill=glint)


def swatch(r, kind):
    p = P[r]
    randomizer = random.Random(374 + r * 991 + KINDS.index(kind) * 67)
    s = randomizer
    stone, deep, struct, wood, metal, light, glaze, sky = p
    base = {
        "floor": stone,
        "wall": struct,
        "pillar": struct,
        "roof": deep,
        "door": wood,
        "metal": metal,
        "light": light,
        "trim": glaze,
        "window": sky,
        "mural": deep,
        "register": (195, 169, 119),
        "fabric": glaze,
        "carving": deep,
        "slate": deep,
        "earth": deep,
        "inlay": glaze,
    }[kind]
    im = wash(base, 1909 + TILES.index(REGIONS[r] + "_" + kind))
    d = ImageDraw.Draw(im)
    if kind in ("floor", "wall", "roof", "slate"):
        h = {"floor": 27, "wall": 16, "roof": 29, "slate": 32}[kind]
        for row, y in enumerate(range(-3, 65, h)):
            for x in range(-36 + row % 2 * 17, 70, 34):
                yy = y + s.randrange(-1, 2)
                k = s.randrange(-10, 11)
                d.line(
                    [(x + 1, yy), (x + 13, yy + 1), (x + 32, yy)],
                    fill=tint(base, -26 + k),
                )
                d.line([(x + 2, yy + 2), (x + 19, yy + 2)], fill=tint(base, 13 + k))
                d.line(
                    [(x, yy + 1), (x - 1, yy + h // 2), (x + 1, yy + h - 1)],
                    fill=tint(base, -24 + k),
                )
                if s.random() < 0.58:
                    d.line(
                        [
                            (x + 13, yy + 5),
                            (x + 15, yy + 7),
                            (x + 18, yy + 7),
                            (x + 21, yy + 11),
                        ],
                        fill=tint(base, -12 + k),
                    )
        if r == 0 and kind == "wall":
            for k in range(32):
                x, y = s.randrange(60), s.randrange(36, 60)
                d.line((x, y, x + 2, y), fill=tint(stone, 15))
        if r == 2 and kind == "roof":
            d.line(
                [(1, 37), (11, 35), (18, 38), (32, 24), (43, 25), (56, 17)],
                fill=tint(metal, -11),
            )
    elif kind in ("pillar", "door"):
        for i in range(3, 60, 8 if kind == "door" else 13):
            shadow = tint(base, -27)
            pts = [(i + s.randrange(-2, 3), y) for y in (-1, 6, 18, 28, 43, 60)]
            d.line(pts, fill=shadow, width=2)
            d.line([(x + 2, y) for x, y in pts], fill=tint(base, 20))
            for j in range(2):
                x = i + s.randrange(2, 6)
                y = s.randrange(6, 50)
                d.arc((x - 2, y - 5, x + 3, y + 5), 24, 250, fill=tint(base, -15))
        if kind == "door":
            for y in (8, 51):
                d.rectangle((0, y, 59, y + 3), fill=tint(metal, -18))
                d.line((0, y, 59, y), fill=metal)
                for x in range(5, 58, 12):
                    d.point((x, y + 2), fill=light)
    elif kind == "metal":
        for _ in range(70):
            x, y = s.randrange(60), s.randrange(60)
            d.line(
                (x, y, x + s.randrange(1, 6), y - 1),
                fill=tint(base, s.randint(-14, 15)),
            )
        for x, y in ((4, 4), (55, 4), (4, 55), (55, 55)):
            d.ellipse((x - 1, y - 1, x + 2, y + 2), fill=tint(metal, -41))
            d.point((x, y), fill=tint(metal, 47))
    elif kind == "light":
        for y in (0, 28, 57):
            d.rectangle((0, y, 60, y + 2), fill=metal)
        for x in (0, 28, 57):
            d.rectangle((x, 0, x + 2, 60), fill=metal)
        for y in (4, 33):
            for x in (5, 33):
                d.polygon([(x, y), (x + 9, y), (x, y + 18)], fill=tint(base, 23))
    elif kind == "trim" or kind == "inlay":
        for x in range(-7, 62, 14):
            for y in range(2, 65, 15):
                d.line(
                    [
                        (x, y + 7),
                        (x + 7, y + 1),
                        (x + 14, y + 7),
                        (x + 7, y + 13),
                        (x, y + 7),
                    ],
                    fill=metal,
                    width=2,
                )
        for y in (0, 57):
            d.line((0, y, 59, y), fill=tint(metal, 29), width=2)
    elif kind == "window" or kind == "mural":
        d.rectangle(
            (0, 0, 59, 59), fill=sky if kind == "window" else cast(sky, deep, 0.44)
        )
        if r == 3:
            for _ in range(32):
                x, y = s.randrange(60), s.randrange(34)
                d.point((x, y), fill=light)
            d.ellipse((38, 5, 49, 16), fill=light)
            d.ellipse((42, 4, 52, 14), fill=sky)
        else:
            d.ellipse((38, 7, 46, 15), fill=light)
            for x in (4, 22):
                d.line((x, 9 + x % 5, x + 11, 10 + x % 5), fill=tint(sky, 19), width=2)
        if r in (0, 2, 3):
            for k in range(2):
                y = 33 + 8 * k
                pts = (
                    [(-1, y)]
                    + [(x, y - s.randrange(3, 17)) for x in range(3, 66, 6)]
                    + [(62, 60), (-2, 60)]
                )
                d.polygon(pts, fill=cast(deep, sky, 0.55 - 0.23 * k))
        else:
            for k in range(9):
                x = k * 9 - 4
                y = s.randrange(12, 30)
                d.line((x, 58, x + 3, y + 3), fill=wood, width=3)
                d.ellipse((x - 6, y - 3, x + 10, y + 10), fill=cast(glaze, deep, 0.35))
        if r == 0:
            d.rectangle((0, 39, 59, 59), fill=glaze)
            for _ in range(34):
                x, y = s.randrange(60), s.randrange(40, 59)
                d.line(
                    (x, y, x + s.randrange(2, 9), y),
                    fill=cast(glaze, sky, s.random() * 0.64),
                )
            d.line((25, 37, 25, 19), fill=deep)
            d.polygon([(24, 20), (24, 35), (13, 35)], fill=tint(stone, 40))
            d.polygon([(12, 37), (34, 37), (30, 40), (16, 40)], fill=wood)
        elif r == 2:
            for x in (10, 25, 42):
                d.polygon(
                    [(x - 3, 53), (x - 1, 36), (x + 2, 32), (x + 5, 45), (x + 1, 54)],
                    fill=glaze,
                )
        if kind == "window":
            for x in (0, 58):
                d.line((x, 0, x, 59), fill=deep, width=3)
            d.line((0, 58, 59, 58), fill=metal, width=3)
        else:
            d.rectangle((0, 0, 59, 59), outline=metal, width=2)
    elif kind == "register":
        for y in range(8, 51, 5):
            for x in (6, 33):
                d.line((x, y, x + s.randrange(8, 18), y), fill=tint(wood, 20))
        d.line((29, 0, 29, 60), fill=wood)
    elif kind == "fabric":
        for y in range(0, 60, 3):
            d.line((0, y, 60, y), fill=tint(base, -6))
        for y in (5, 52):
            d.line((0, y, 59, y), fill=metal, width=2)
        roundel(d, r, p, 30, 29, 13)
    elif kind == "carving":
        roundel(d, r, p, 29, 30, 23)
        roundel(d, r, p, 29, 30, 14)
        for x in (2, 55):
            for y in (3, 54):
                d.rectangle((x, y, x + 2, y + 2), fill=metal)
    elif kind == "earth":
        for _ in range(180):
            x, y = s.randrange(60), s.randrange(60)
            d.line(
                (x, y, x + s.randrange(1, 5), y - 1),
                fill=cast(deep, stone, s.random() * 0.55),
            )
    return im


def make():
    DEST.mkdir(parents=True, exist_ok=True)
    out = Image.new("RGB", (1024, 1024))
    for r, region in enumerate(REGIONS):
        for k in (*KINDS, *LAND):
            tile = swatch(r, k) if k in KINDS else groundtile(r, LAND.index(k), wash)
            padded = Image.fromarray(
                np.pad(np.asarray(tile), ((2, 2), (2, 2), (0, 0)), mode="edge")
            )
            x, y = coordinates(region, k)
            out.paste(padded, (64 * x, 64 * y))
        out.paste(skyline(r), (0, 512 + r * 128))
    out.save(DEST / "PilgrimPaint.png", optimize=True)


if __name__ == "__main__":
    make()
