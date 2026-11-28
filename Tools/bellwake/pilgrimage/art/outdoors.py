"""Pixel-painted field materials and loopable 360-degree matte paintings."""

import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFont

LAND = (
    "turf",
    "track",
    "verge",
    "crag",
    "bark",
    "canopy",
    "scree",
    "marsh",
    "water",
    "crest",
    "bloom",
    "reed",
    "clay",
    "stonework",
    "signal",
    "flag",
)
SKY = [
    [(78, 132, 154), (178, 207, 191), (96, 136, 138), (64, 101, 103)],
    [(84, 136, 154), (198, 215, 168), (99, 137, 111), (57, 91, 79)],
    [(82, 76, 111), (225, 158, 115), (154, 111, 121), (84, 72, 83)],
    [(36, 49, 90), (158, 174, 210), (111, 128, 166), (71, 87, 123)],
]
LANDP = [
    [
        (113, 132, 68),
        (154, 131, 93),
        (134, 140, 78),
        (110, 126, 109),
        (102, 74, 48),
        (92, 123, 73),
        (154, 155, 126),
        (88, 119, 94),
        (66, 131, 141),
        (203, 203, 173),
        (231, 204, 116),
        (124, 140, 72),
        (155, 89, 67),
        (133, 148, 131),
        (62, 130, 128),
        (155, 64, 47),
    ],
    [
        (96, 129, 63),
        (138, 113, 76),
        (120, 129, 64),
        (102, 110, 82),
        (98, 76, 48),
        (69, 112, 52),
        (125, 128, 94),
        (72, 104, 71),
        (67, 115, 113),
        (169, 165, 110),
        (214, 171, 81),
        (107, 150, 69),
        (127, 84, 54),
        (113, 124, 89),
        (84, 145, 99),
        (198, 151, 59),
    ],
    [
        (113, 106, 73),
        (157, 121, 96),
        (128, 116, 79),
        (80, 75, 88),
        (96, 74, 68),
        (95, 117, 77),
        (125, 107, 106),
        (109, 98, 86),
        (204, 100, 63),
        (185, 167, 143),
        (105, 171, 149),
        (112, 132, 91),
        (153, 88, 67),
        (111, 95, 96),
        (75, 160, 138),
        (177, 111, 69),
    ],
    [
        (192, 205, 210),
        (155, 164, 177),
        (177, 190, 198),
        (111, 125, 148),
        (91, 85, 89),
        (79, 105, 103),
        (153, 163, 174),
        (133, 158, 167),
        (112, 162, 177),
        (230, 233, 224),
        (163, 167, 177),
        (100, 133, 129),
        (139, 99, 92),
        (151, 159, 174),
        (94, 143, 175),
        (181, 86, 80),
    ],
]


def shade(c, n):
    return tuple(int(np.clip(v + n, 0, 255)) for v in c)


def palette(a, b, t):
    return tuple(int(x * (1 - t) + y * t) for x, y in zip(a, b))


def groundtile(r, k, wash):
    rng = random.Random(5526 + 91 * r + 113 * k)
    name = LAND[k]
    base = LANDP[r][k]
    img = wash(base, 6614 + 133 * r + 113 * k)
    # Keep the freestanding plant palette lively while the turf's repeating detail stays small.
    if name in ("turf", "track", "scree", "crest", "crag"):
        arr = np.asarray(img).astype(float)
        arr = np.clip(np.asarray(base) + (arr - np.asarray(base)) * 0.40, 0, 255)
        img = Image.fromarray(arr.astype("uint8"))
    g = ImageDraw.Draw(img)

    def dab(lo, hi):
        off = rng.randint(lo, hi)
        return shade(base, off)

    if name in ("turf", "verge", "marsh", "canopy", "reed", "bloom", "crest"):
        for i in range(135 if name == "canopy" else 105):
            x, y = rng.randrange(-4, 59), rng.randrange(-2, 62)
            l = rng.randrange(2, 7)
            h = rng.randrange(1, 4)
            if r == 3 and name not in ("reed", "canopy"):
                g.line((x, y, x + l * 2, y - 1), fill=dab(-15, 14))
            else:
                g.polygon(
                    [(x, y), (x + 1, y - h), (x + l, y - h - 1), (x + l - 2, y + 1)],
                    fill=dab(-26, 23),
                )
                if i % 4 == 0:
                    g.line((x, y, x + l - 1, y - h - 1), fill=dab(7, 28))
        if name == "bloom":
            for i in range(8):
                x, y = rng.randrange(4, 56), rng.randrange(4, 56)
                g.ellipse((x - 2, y - 3, x + 2, y + 1), fill=shade(base, 37))
                g.point((x, y), fill=shade(base, -54))
    elif name in ("track", "scree", "crag", "clay", "stonework"):
        for i in range(67):
            x, y = rng.randrange(-3, 61), rng.randrange(-1, 60)
            w = rng.randrange(2, 7)
            h = rng.randrange(1, 4)
            g.polygon(
                [(x, y), (x + w // 2, y - h), (x + w, y), (x + w - 1, y + 1)],
                fill=dab(-16, 16),
            )
            if i % 4 == 0:
                g.line((x, y, x + w // 2, y - h), fill=dab(12, 28))
        if name in ("crag", "stonework"):
            for j in range(4):
                x, y = rng.randrange(3, 50), rng.randrange(6, 50)
                g.line(
                    [(x - 5, y + 5), (x, y + 1), (x + 7, y), (x + 11, y - 4)],
                    fill=dab(-26, -10),
                    width=2,
                )
    elif name == "bark":
        for j in range(-2, 65, 4):
            pts = [(j + rng.randrange(-2, 3), y) for y in range(-1, 70, 7)]
            g.line(pts, fill=dab(-31, -10), width=2)
            g.line([(x + 2, y) for x, y in pts], fill=dab(12, 24))
        g.arc((30, 22, 40, 34), 0, 359, fill=dab(-29, -20))
    elif name == "water":
        for i in range(75):
            x, y = rng.randint(-4, 55), rng.randint(0, 58)
            w = rng.randint(2, 12)
            g.line(
                [(x, y), (x + 3, y - 1), (x + w, y - 1)],
                fill=dab(-16, 30),
                width=1 if i % 4 else 2,
            )
    elif name == "signal":
        g.rectangle((1, 1, 58, 58), outline=shade(base, 35), width=2)
        g.line([(12, 33), (28, 13), (45, 32)], fill=(228, 202, 127), width=4)
        g.line((28, 16, 28, 46), fill=(228, 202, 127), width=5)
    elif name == "flag":
        for y in range(0, 59, 4):
            g.line((0, y, 59, y), fill=dab(-12, 6))
        g.line((2, 0, 2, 60), fill=shade(base, 40), width=2)
        g.line((8, 0, 8, 60), fill=shade(base, 31))
        g.line((0, 52, 59, 52), fill=(205, 167, 94), width=3)
    return img


def skyline(region):
    rng = random.Random(291 + region * 107)
    top, horizon, far, near = SKY[region]
    W, H = 1024, 124
    arr = np.zeros((H, W, 3), dtype=np.uint8)
    for y in range(H):
        t = min(1, (y / 94) ** 0.84)
        for x in range(W):
            glow = (1 + math.cos(math.tau * x / W - 0.7)) / 2
            v = palette(top, horizon, t)
            arr[y, x] = [min(255, max(0, int(c + 4 * glow - 2))) for c in v]
    img = Image.fromarray(arr)
    g = ImageDraw.Draw(img)
    # Layer pencil clouds in little cells, continuing the sky across the wrap seam.
    for _ in range(54):
        x = rng.randrange(W)
        y = rng.randrange(10, 77)
        length = rng.randrange(12, 82)
        col = palette(
            palette(top, horizon, min(1, y / 85)),
            (213, 211, 198),
            0.30 if region != 3 else 0.12,
        )
        for shift in (-W, 0, W):
            g.polygon(
                [
                    (x + shift, y + 2),
                    (x + shift + length * 0.15, y - 2),
                    (x + shift + length * 0.35, y - 2),
                    (x + shift + length * 0.53, y - 5),
                    (x + shift + length * 0.75, y - 4),
                    (x + shift + length * 0.84, y - 1),
                    (x + shift + length, y),
                    (x + shift + length * 0.84, y + 2),
                ],
                fill=col,
            )
    if region == 3:
        for i in range(180):
            x, y = rng.randrange(W), rng.randrange(1, 73)
            g.point((x, y), fill=palette(horizon, (237, 236, 216), rng.random()))
            if i % 19 == 0:
                g.line((x - 1, y, x + 1, y), fill=(202, 210, 221))
                g.line((x, y - 1, x, y + 1), fill=(202, 210, 221))
        g.ellipse((321, 16, 341, 36), fill=(236, 230, 205))
        g.ellipse((330, 12, 347, 31), fill=palette(top, horizon, 0.25))
    else:
        g.ellipse(
            (233, 25, 253, 45), fill=(247, 223, 172) if region != 2 else (240, 200, 145)
        )
    for layer, base in enumerate((far, near)):
        step = 16 if layer == 0 else 8
        n = W // step
        heights = []
        for j in range(n):
            a = j * math.tau / n
            height = (
                86
                + layer * 13
                + 8 * math.cos(3 * a + region)
                + 5 * math.cos(7 * a + 1)
                - rng.uniform(0, 8)
            )
            if region == 2:
                height -= 14 * (max(0, math.cos(4 * a))) ** 9
            if region == 3:
                height -= 17 * abs(math.sin(a * 6 + 0.2)) ** 5
            heights.append(height)
        heights.append(heights[0])
        g.polygon(
            [(0, H)] + [(j * step, yy) for j, yy in enumerate(heights)] + [(W, H)],
            fill=base,
        )
        for j in range(n):
            yy = heights[j]
            xx = j * step
            ny = heights[j + 1]
            if region == 3 and j % 3 != 1:
                g.polygon(
                    [
                        (xx, yy),
                        (xx + step, ny),
                        (xx + step * 0.7, max(yy, ny) + 3),
                        (xx + step * 0.4, max(yy, ny) + 1),
                        (xx, max(yy, ny) + 3),
                    ],
                    fill=palette(base, horizon, 0.6),
                )
            elif region == 1 and layer:
                for q in range(3):
                    x = xx + q * 3
                    y = yy + rng.randrange(-1, 2)
                    g.polygon(
                        [(x - 3, y + 1), (x + 1, y - 6), (x + 4, y + 2)], fill=base
                    )
            elif j % 3 == 0:
                g.line(
                    [(xx, yy + 1), (xx + 3, yy + 4), (xx + 8, yy + 6)],
                    fill=shade(base, 9),
                )
    # The upper 96 pixels carry the panorama. Signwriters share the unused atlas
    # strip below it, one cursive site sign in each 128 by 32 cell.
    from site_names import NAMES

    panel = Image.new("RGB", (1024, 128), (62, 52, 43))
    panel.paste(img.resize((1024, 94), Image.Resampling.LANCZOS), (0, 1))
    panel.paste(panel.crop((0, 1, 1024, 2)), (0, 0))
    panel.paste(panel.crop((0, 94, 1024, 95)), (0, 95))
    g = ImageDraw.Draw(panel)
    for j, name in enumerate((*NAMES[region], "South Road", "North Road")):
        x = 128 * j
        bg = palette(SKY[region][3], (62, 53, 41), 0.5)
        g.rectangle((x, 97, x + 127, 127), fill=bg)
        g.rectangle((x + 3, 99, x + 124, 125), outline=(190, 155, 97))
        for size in range(19, 10, -1):
            f = ImageFont.truetype(
                "/usr/share/fonts/opentype/urw-base35/Z003-MediumItalic.otf", size
            )
            if f.getlength(name) <= 114:
                break
        g.text((x + 64, 112), name, anchor="mm", font=f, fill=(246, 221, 166))
    return panel
