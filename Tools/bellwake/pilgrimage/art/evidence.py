"""Paint 192 original study plates of the objects used to gather evidence."""

import math
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[3] / "Assets/Resources/Bellwake/Pilgrimage/Art"
PIGMENTS = {
    "brass": (183, 134, 65),
    "clay": (165, 89, 60),
    "wood": (141, 93, 57),
    "slate": (105, 113, 122),
    "linen": (195, 177, 141),
    "teal": (69, 143, 137),
    "red": (167, 65, 60),
    "blue": (76, 114, 155),
    "green": (103, 137, 76),
    "ivory": (213, 193, 148),
    "violet": (139, 104, 147),
}


@lru_cache(None)
def sprite(name, tone):
    """An inventory-scale object painted on its own transparent 32-pixel sheet."""
    base = np.array(PIGMENTS[tone])
    dark = tuple((base * 0.51 + np.array([12, 7, 8])).astype(int))
    mid = tuple(base)
    light = tuple(np.minimum(249, base * 0.79 + [69, 57, 42]).astype(int))
    shade = tuple((base * 0.72).astype(int))
    ink = (48, 36, 35)
    gold = (225, 183, 92)
    cream = (231, 209, 166)
    blue = (88, 157, 166)
    im = Image.new("RGBA", (32, 32))
    d = ImageDraw.Draw(im)

    def poly(pts, c=mid, edge=ink):
        d.polygon(pts, fill=c, outline=edge)

    def ellipse(b, c=mid, edge=ink):
        d.ellipse(b, fill=c, outline=edge)

    def rect(b, c=mid, edge=ink):
        d.rectangle(b, fill=c, outline=edge)

    def line(pts, c=dark, w=1):
        d.line(pts, fill=c, width=w)

    if name in ("book", "map", "scroll", "slate", "letter", "tile", "ruler"):
        if name == "book":
            poly(
                [
                    (1, 9),
                    (11, 6),
                    (16, 8),
                    (24, 5),
                    (30, 6),
                    (30, 24),
                    (18, 27),
                    (15, 25),
                    (4, 27),
                ],
                dark,
            )
            poly([(1, 7), (11, 5), (16, 7), (16, 24), (10, 22), (3, 24)], light)
            poly([(16, 7), (24, 4), (30, 5), (28, 22), (21, 23), (16, 25)], mid)
            for j in (10, 13, 16, 19):
                line([(4, j), (10, j - 1), (13, j)], shade)
                line([(19, j), (25, j - 2)], dark)
        elif name == "ruler":
            poly([(1, 21), (27, 5), (30, 9), (4, 26)], mid)
            for j in range(7):
                line([(5 + j * 3, 20 - j * 2), (7 + j * 3, 22 - j * 2)], ink)
        else:
            poly([(3, 8), (24, 4), (30, 22), (8, 28)], shade)
            poly([(3, 7), (24, 3), (29, 21), (8, 26)], mid)
            line([(4, 8), (23, 4)], light)
            if name == "slate":
                poly([(6, 9), (22, 6), (26, 19), (9, 22)], (56, 75, 75))
                for j in range(4):
                    line([(10 + j * 3, 12), (10 + j * 3, 17 - j // 2)], cream)
                line([(9, 17), (21, 11)], cream)
            elif name == "map":
                line([(6, 14), (12, 12), (16, 17), (21, 11), (25, 12)], blue, 2)
                line([(10, 22), (12, 16), (17, 14), (20, 9)], ink)
                for x, y in [(12, 12), (17, 14), (21, 11)]:
                    rect((x - 1, y - 1, x + 1, y + 1), gold, None)
            elif name == "scroll":
                for j in range(3):
                    line([(9, 12 + j * 3), (22 - j, 9 + j * 3)], dark)
                ellipse((1, 5, 9, 11), light)
                line([(5, 6), (23, 3)], light, 2)
                ellipse((7, 22, 14, 28), light)
                line([(13, 23), (27, 20)], shade, 2)
            elif name == "letter":
                line([(4, 8), (16, 17), (24, 5)], dark)
                ellipse((15, 14, 20, 19), (150, 57, 45))
            elif name == "tile":
                line([(6, 10), (21, 7), (25, 18), (10, 22), (6, 10)], light)
                poly([(11, 16), (14, 10), (20, 12), (18, 17)], gold, dark)
    elif name in ("bowl", "cup", "jar", "bottle", "scoop", "basket", "bag", "drum"):
        if name == "bottle":
            poly(
                [
                    (12, 3),
                    (21, 3),
                    (20, 12),
                    (26, 17),
                    (25, 28),
                    (8, 29),
                    (7, 18),
                    (13, 12),
                ],
                mid,
            )
            poly([(9, 19), (24, 17), (24, 26), (10, 27)], shade, None)
            rect((12, 1, 21, 5), dark)
            line([(11, 17), (15, 12), (15, 7)], light, 2)
        elif name == "bag":
            poly(
                [
                    (9, 5),
                    (22, 3),
                    (20, 10),
                    (27, 18),
                    (28, 25),
                    (25, 28),
                    (8, 29),
                    (4, 25),
                    (6, 18),
                    (13, 10),
                ],
                mid,
            )
            line([(12, 10), (20, 9), (24, 13)], gold, 2)
            line([(11, 14), (8, 23), (10, 25)], light, 2)
            line([(19, 14), (23, 24)], dark)
        elif name == "scoop":
            poly([(13, 16), (27, 3), (30, 5), (18, 19)], mid)
            ellipse((2, 13, 21, 29), shade)
            ellipse((3, 12, 20, 25), light)
            ellipse((6, 14, 18, 22), dark)
        elif name == "cup":
            ellipse((18, 10, 30, 23), mid)
            ellipse((21, 13, 27, 19), (0, 0, 0, 0))
            poly([(4, 10), (23, 8), (21, 23), (16, 26), (8, 25)], mid)
            ellipse((4, 6, 23, 13), light)
            ellipse((7, 8, 20, 11), dark)
            line([(8, 14), (10, 22)], light, 2)
        elif name == "jar":
            poly(
                [
                    (12, 6),
                    (21, 6),
                    (21, 10),
                    (25, 13),
                    (27, 19),
                    (24, 26),
                    (18, 29),
                    (10, 28),
                    (6, 23),
                    (6, 15),
                    (12, 10),
                ],
                mid,
            )
            ellipse((10, 4, 22, 9), light)
            ellipse((13, 5, 20, 7), dark)
            line([(8, 16), (9, 22)], light, 2)
            d.arc((6, 11, 27, 22), 0, 180, fill=dark, width=2)
        elif name == "basket":
            d.arc((6, 2, 25, 23), 170, 360, fill=ink, width=4)
            d.arc((7, 3, 24, 22), 165, 359, fill=light, width=2)
            poly([(3, 14), (27, 11), (24, 25), (10, 29)], mid)
            line([(3, 14), (27, 11)], light, 2)
            for j in range(4):
                line([(7 + j * 4, 15), (12 + j * 3, 25)], dark)
            line([(7, 21), (25, 17)], light, 2)
        elif name == "drum":
            poly([(4, 9), (26, 8), (26, 23), (23, 26), (9, 27), (5, 24)], mid)
            for j in range(3):
                line([(6 + j * 6, 12), (10 + j * 6, 24), (13 + j * 6, 11)], light)
            ellipse((3, 4, 27, 13), light)
            line([(8, 22), (25, 5)], ink, 2)
        else:
            poly([(2, 12), (29, 11), (25, 21), (20, 25), (13, 27), (6, 22)], mid)
            ellipse((2, 7, 29, 16), light)
            ellipse((5, 9, 26, 14), dark)
            line([(7, 17), (10, 22), (13, 23)], light, 2)
    elif name in ("bell", "gong", "lamp", "flame", "clock", "lens"):
        if name == "bell":
            ellipse((13, 2, 19, 10), mid)
            poly(
                [
                    (4, 23),
                    (8, 19),
                    (10, 11),
                    (13, 7),
                    (19, 7),
                    (22, 12),
                    (23, 17),
                    (28, 22),
                    (26, 25),
                    (8, 27),
                ],
                mid,
            )
            ellipse((4, 21, 28, 27), dark)
            ellipse((13, 23, 19, 29), light)
            line([(12, 11), (10, 20)], light, 2)
        elif name == "gong":
            line([(3, 28), (3, 5), (27, 4), (28, 26)], ink, 3)
            line([(5, 6), (11, 11), (21, 10), (25, 5)], cream)
            ellipse((6, 8, 26, 26), mid)
            ellipse((11, 12, 22, 22), shade)
            ellipse((14, 14, 19, 20), light)
            line([(1, 26), (12, 20)], shade, 2)
            ellipse((10, 17, 15, 22), light)
        elif name == "lamp":
            d.arc((10, 1, 21, 12), 160, 365, fill=ink, width=2)
            poly(
                [
                    (6, 10),
                    (12, 6),
                    (21, 6),
                    (26, 10),
                    (23, 12),
                    (22, 25),
                    (25, 27),
                    (7, 29),
                    (9, 25),
                    (8, 13),
                ],
                mid,
            )
            poly([(10, 12), (21, 11), (20, 24), (11, 25)], (235, 165, 70))
            poly([(12, 22), (15, 14), (19, 21), (16, 24)], (255, 230, 142), None)
            line([(15, 12), (16, 23)], dark)
            line([(6, 10), (25, 9)], light, 2)
        elif name == "flame":
            poly(
                [
                    (8, 29),
                    (5, 21),
                    (12, 16),
                    (11, 8),
                    (17, 13),
                    (23, 2),
                    (22, 13),
                    (27, 17),
                    (25, 24),
                    (18, 28),
                ],
                (198, 85, 49),
            )
            poly(
                [(11, 26), (13, 19), (16, 20), (20, 12), (20, 22), (17, 26)], gold, None
            )
        else:
            ellipse((4, 4, 28, 28), shade)
            ellipse((5, 3, 26, 25), light)
            ellipse((8, 6, 24, 23), mid)
            if name == "clock":
                for x, y in [(16, 8), (22, 14), (16, 21), (10, 15)]:
                    d.point((x, y), fill=ink)
                line([(15, 9), (16, 15), (21, 17)], ink, 2)
            else:
                ellipse((9, 7, 23, 21), (83, 145, 158))
                line([(11, 13), (16, 8), (19, 8)], cream, 2)
                line([(23, 23), (29, 30)], dark, 3)
    elif name in (
        "stamp",
        "coin",
        "weight",
        "pin",
        "mallet",
        "key",
        "hook",
        "chain",
        "spool",
    ):
        if name == "stamp":
            poly([(6, 23), (20, 17), (27, 21), (13, 28), (6, 27)], dark)
            poly([(6, 22), (21, 16), (28, 20), (13, 26)], mid)
            poly([(13, 20), (13, 9), (16, 6), (21, 9), (18, 19)], shade)
            ellipse((10, 3, 23, 12), mid)
            line([(13, 6), (18, 5)], light)
        elif name == "coin":
            ellipse((4, 7, 28, 25), shade)
            ellipse((3, 5, 27, 23), mid)
            d.arc((6, 7, 24, 21), 140, 335, fill=light, width=2)
            poly([(11, 16), (15, 9), (20, 13), (16, 19)], light, dark)
        elif name == "weight":
            ellipse((12, 4, 21, 14), mid)
            ellipse((14, 6, 19, 11), (0, 0, 0, 0))
            poly([(10, 12), (20, 10), (26, 23), (20, 28), (5, 25)], mid)
            poly([(20, 11), (26, 23), (20, 27), (17, 23)], dark)
            line([(10, 14), (7, 22), (15, 24)], light)
        elif name == "pin":
            poly([(5, 26), (21, 5), (24, 8), (9, 28)], mid)
            ellipse((19, 3, 28, 11), light)
            line([(7, 24), (20, 8)], light)
        elif name == "mallet":
            poly([(7, 27), (18, 10), (21, 12), (11, 30)], mid)
            poly([(8, 7), (13, 2), (28, 10), (23, 17), (9, 11)], shade)
            poly([(9, 6), (13, 3), (26, 10), (23, 13)], light)
        elif name == "key":
            ellipse((3, 2, 15, 15), mid)
            ellipse((6, 5, 12, 11), (0, 0, 0, 0))
            line([(12, 12), (26, 27)], mid, 4)
            poly(
                [(19, 22), (22, 18), (25, 21), (23, 25), (26, 25), (28, 28), (25, 30)],
                mid,
            )
        elif name == "hook":
            line([(22, 4), (14, 16), (10, 22), (13, 26), (19, 24), (20, 19)], ink, 4)
            line([(23, 3), (15, 16), (11, 22), (14, 25), (19, 23)], light, 2)
            ellipse((20, 1, 27, 8), mid)
        elif name == "chain":
            for x, y in [(6, 22), (11, 17), (16, 12), (21, 7)]:
                d.ellipse((x - 3, y - 4, x + 5, y + 3), outline=ink, width=3)
                d.arc((x - 3, y - 4, x + 5, y + 3), 165, 320, fill=light, width=2)
        else:
            ellipse((5, 21, 26, 29), dark)
            poly([(7, 8), (23, 6), (23, 24), (9, 26)], mid)
            for j in range(5):
                line([(8, 13 + j * 2), (24, 10 + j * 2)], light)
            ellipse((4, 4, 26, 12), light)
            ellipse((12, 6, 18, 9), dark)
    elif name in (
        "boat",
        "sled",
        "gate",
        "pipe",
        "water",
        "wheel",
        "wall",
        "frame",
        "shutter",
        "scales",
    ):
        if name == "boat":
            poly(
                [
                    (1, 21),
                    (5, 14),
                    (20, 12),
                    (30, 6),
                    (27, 17),
                    (21, 22),
                    (9, 26),
                    (4, 25),
                ],
                mid,
            )
            poly([(4, 20), (8, 16), (22, 14), (26, 11), (22, 17), (9, 22)], dark)
            line([(8, 16), (10, 21), (13, 20), (11, 16)], light)
            line([(13, 13), (25, 25)], cream, 2)
        elif name == "sled":
            for k in (0, 6):
                line([(3, 21 + k), (6, 24 + k), (24, 18 + k), (28, 12 + k)], dark, 2)
            poly([(3, 17), (22, 10), (28, 16), (8, 23)], mid)
            for k in range(4):
                line([(7 + k * 4, 17 - k), (10 + k * 4, 20 - k)], light)
        elif name == "gate":
            poly([(3, 7), (7, 6), (8, 28), (4, 29)], dark)
            poly([(24, 4), (28, 4), (28, 23), (24, 25)], mid)
            for k in range(4):
                poly(
                    [
                        (8, 10 + k * 4),
                        (24, 7 + k * 4),
                        (24, 10 + k * 4),
                        (8, 13 + k * 4),
                    ],
                    shade,
                )
            line([(8, 23), (23, 9)], light, 2)
            rect((13, 3, 19, 6), light)
        elif name == "pipe":
            line([(2, 8), (18, 8), (23, 12), (23, 20)], ink, 7)
            line([(2, 7), (18, 7), (23, 12), (23, 19)], mid, 5)
            line([(3, 6), (17, 6)], light)
            ellipse((19, 16, 27, 22), light)
            ellipse((21, 18, 25, 21), dark)
            poly([(23, 23), (25, 27), (23, 29), (21, 27)], blue, None)
        elif name == "water":
            poly([(1, 20), (16, 10), (31, 13), (17, 26), (4, 25)], (65, 109, 121), None)
            for k in range(3):
                line(
                    [
                        (4 + k * 5, 21 - k * 2),
                        (9 + k * 5, 20 - k * 2),
                        (13 + k * 5, 17 - k * 2),
                    ],
                    (151, 193, 186),
                )
        elif name == "wheel":
            ellipse((2, 3, 28, 29), dark)
            ellipse((6, 6, 24, 25), (0, 0, 0, 0))
            for j in range(6):
                a = j * math.tau / 6
                line([(15, 16), (15 + 10 * math.cos(a), 16 + 10 * math.sin(a))], mid, 2)
            d.arc((3, 3, 27, 27), 145, 330, fill=light, width=2)
            ellipse((12, 13, 18, 19), mid)
        elif name == "wall":
            for row in range(3):
                for i in range(3):
                    x = 2 + i * 8 + (row % 2) * 2
                    y = 8 + row * 5
                    poly(
                        [(x, y), (x + 8, y - 2), (x + 8, y + 3), (x, y + 5)],
                        mid if (row + i) % 2 else shade,
                    )
                    line([(x + 1, y), (x + 7, y - 1)], light)
            for x in (9, 22):
                line([(x, 4), (x - 1, 11), (x + 2, 16)], (80, 99, 60), 2)
        elif name in ("frame", "shutter"):
            poly([(3, 6), (25, 3), (29, 25), (7, 29)], mid)
            poly([(7, 9), (22, 7), (25, 22), (10, 25)], (58, 85, 90))
            if name == "shutter":
                for j in range(5):
                    line([(8, 10 + 3 * j), (23, 7 + 3 * j)], light, 2)
            else:
                line([(10, 19), (17, 9)], (158, 192, 179))
                line([(15, 22), (22, 12)], blue)
        else:
            poly([(7, 28), (14, 24), (16, 5), (19, 6), (17, 23), (25, 27)], mid)
            line([(3, 13), (26, 8)], ink, 3)
            line([(3, 12), (26, 7)], light)
            for x, y in [(5, 12), (25, 8)]:
                line([(x, y), (x - 4, y + 9), (x + 4, y + 8), (x, y)], dark)
                d.pieslice(
                    (x - 5, y + 5, x + 5, y + 12), 0, 180, fill=light, outline=ink
                )
            ellipse((14, 6, 18, 10), gold)
    elif name in ("cloth", "flag", "coat", "mitten", "boot", "rope", "actor"):
        if name in ("cloth", "flag"):
            if name == "flag":
                line([(7, 29), (6, 3)], dark, 3)
                line([(6, 29), (5, 3)], light)
            pts = [
                (6, 6),
                (14, 4),
                (21, 7),
                (30, 5),
                (27, 20),
                (21, 22),
                (15, 19),
                (6, 22),
            ]
            poly(pts, mid)
            poly([(15, 5), (20, 7), (19, 21), (14, 18)], shade, None)
            line([(7, 9), (14, 7), (20, 10), (27, 8)], light, 2)
            line([(8, 19), (13, 16)], light)
            if name == "cloth":
                for x in (7, 9, 12, 16, 19, 22, 24):
                    line([(x, 20), (x - 1, 24)], dark)
        elif name == "coat":
            poly(
                [
                    (11, 4),
                    (15, 7),
                    (19, 4),
                    (23, 6),
                    (29, 17),
                    (25, 20),
                    (20, 14),
                    (22, 27),
                    (8, 29),
                    (10, 15),
                    (5, 21),
                    (2, 18),
                    (6, 8),
                ],
                mid,
            )
            line([(13, 7), (15, 12), (18, 6)], light, 2)
            line([(15, 12), (15, 26)], dark)
            for y in (16, 19, 23):
                d.point((17, y), fill=gold)
        elif name == "mitten":
            poly(
                [
                    (8, 27),
                    (6, 18),
                    (2, 13),
                    (3, 9),
                    (6, 9),
                    (9, 12),
                    (10, 5),
                    (13, 2),
                    (18, 2),
                    (22, 6),
                    (24, 12),
                    (23, 21),
                    (21, 25),
                ],
                mid,
            )
            poly([(8, 24), (22, 20), (23, 26), (10, 30)], light)
            line([(12, 10), (15, 9), (18, 12), (16, 15), (13, 13)], cream)
        elif name == "boot":
            poly(
                [
                    (9, 4),
                    (20, 3),
                    (20, 16),
                    (23, 19),
                    (29, 20),
                    (29, 24),
                    (19, 26),
                    (8, 27),
                    (6, 23),
                    (9, 16),
                ],
                mid,
            )
            line([(8, 25), (19, 24), (28, 22)], dark, 3)
            line([(11, 8), (17, 7)], light, 2)
            for y in (13, 16, 19):
                line([(14, y), (19, y - 2)], cream)
        elif name == "rope":
            for k in range(3):
                d.arc(
                    (3 + k * 3, 7 + k * 2, 23 + k, 21 + k * 2),
                    0,
                    365,
                    fill=ink,
                    width=3,
                )
                d.arc(
                    (3 + k * 3, 7 + k * 2, 23 + k, 21 + k * 2),
                    155,
                    345,
                    fill=light,
                    width=2,
                )
            line([(15, 21), (18, 26), (24, 25), (28, 20)], mid, 3)
            line([(18, 25), (23, 24)], light)
        else:
            for pts in [
                [(13, 20), (10, 27), (6, 28)],
                [(17, 20), (20, 26), (24, 25)],
                [(12, 13), (7, 17), (3, 15)],
                [(18, 12), (22, 8), (27, 9)],
            ]:
                line(pts, ink, 4)
                line(pts, mid, 2)
            poly([(11, 11), (18, 10), (19, 21), (10, 22)], mid)
            ellipse((11, 3, 19, 11), light)
            d.point((17, 6), fill=ink)
            line([(6, 1), (14, 3)], cream)
            line([(23, 0), (22, 8)], cream)
    elif name in (
        "leaf",
        "tree",
        "fruit",
        "seed",
        "egg",
        "fish",
        "moth",
        "feather",
        "star",
    ):
        if name == "leaf":
            poly(
                [(3, 26), (6, 14), (13, 6), (25, 3), (26, 12), (20, 22), (10, 25)], mid
            )
            line([(3, 28), (11, 20), (24, 6)], dark, 2)
            for j in range(3):
                line([(11 + j * 4, 20 - j * 4), (10 + j * 4, 15 - j * 4)], light)
        elif name == "tree":
            poly(
                [(11, 30), (15, 19), (13, 10), (17, 9), (19, 19), (18, 26), (23, 28)],
                (115, 79, 54),
            )
            for x, y in [(3, 9), (8, 3), (17, 4), (17, 11), (7, 12)]:
                poly(
                    [
                        (x, y + 6),
                        (x + 3, y),
                        (x + 9, y - 1),
                        (x + 13, y + 3),
                        (x + 11, y + 9),
                        (x + 4, y + 10),
                    ],
                    mid,
                )
                line([(x + 2, y + 6), (x + 5, y + 1), (x + 8, y + 1)], light)
        elif name == "fruit":
            poly(
                [
                    (11, 8),
                    (18, 9),
                    (22, 7),
                    (26, 11),
                    (27, 18),
                    (23, 25),
                    (18, 28),
                    (13, 26),
                    (9, 27),
                    (5, 21),
                    (4, 14),
                    (7, 10),
                ],
                mid,
            )
            line([(16, 10), (18, 4), (21, 3)], dark, 2)
            poly([(17, 7), (10, 6), (8, 3), (14, 2)], (86, 121, 69))
            line([(8, 15), (10, 12)], light, 2)
        elif name in ("seed", "egg"):
            poly(
                [
                    (9, 24),
                    (7, 20),
                    (8, 15),
                    (12, 7),
                    (16, 4),
                    (21, 5),
                    (25, 11),
                    (26, 18),
                    (23, 24),
                    (18, 27),
                    (12, 27),
                ],
                mid,
            )
            if name == "seed":
                line([(11, 23), (17, 15), (20, 7)], dark)
                line([(13, 23), (18, 17)], light)
            else:
                for x, y in [(11, 17), (14, 9), (22, 20), (19, 23), (21, 11), (12, 22)]:
                    d.point((x, y), fill=shade)
                line([(10, 15), (13, 9), (15, 8)], light)
        elif name == "fish":
            poly(
                [
                    (2, 12),
                    (8, 15),
                    (15, 9),
                    (23, 9),
                    (29, 14),
                    (23, 19),
                    (14, 22),
                    (8, 18),
                    (3, 23),
                ],
                mid,
            )
            poly([(12, 11), (17, 6), (21, 9)], shade)
            line([(11, 15), (19, 11), (22, 11)], light)
            ellipse((23, 12, 25, 14), ink)
        elif name == "moth":
            poly(
                [
                    (16, 15),
                    (5, 5),
                    (2, 7),
                    (3, 16),
                    (11, 21),
                    (6, 24),
                    (9, 27),
                    (16, 22),
                    (22, 26),
                    (26, 24),
                    (22, 20),
                    (28, 14),
                    (29, 5),
                    (26, 4),
                ],
                mid,
            )
            for x, y in [(7, 11), (23, 10), (11, 23), (22, 22)]:
                ellipse((x - 1, y - 1, x + 2, y + 2), light, shade)
            line([(15, 12), (17, 23)], ink, 2)
            line([(15, 14), (11, 8)], dark)
            line([(16, 13), (20, 7)], dark)
        elif name == "feather":
            poly(
                [
                    (5, 26),
                    (5, 18),
                    (11, 9),
                    (19, 4),
                    (27, 2),
                    (25, 11),
                    (20, 16),
                    (20, 13),
                    (15, 21),
                    (9, 22),
                ],
                mid,
            )
            line([(3, 29), (11, 20), (24, 6)], light, 2)
            for j in range(3):
                line([(10 + j * 4, 20 - j * 4), (10 + j * 4, 15 - j * 4)], shade)
        else:
            pts = [
                (
                    16 + (13 if i % 2 == 0 else 5) * math.sin(i * math.pi / 5),
                    16 - (13 if i % 2 == 0 else 5) * math.cos(i * math.pi / 5),
                )
                for i in range(10)
            ]
            poly(pts, mid)
            poly([(16, 3), (16, 16), (12, 12)], light, None)
            line([(16, 16), (26, 24)], shade)
    else:
        raise ValueError("Unknown evidence sprite " + name)
    # Vary the value across large pigment blocks. Bands of glaze on bowls and
    # woven highlights on cloth remain readable after reduction to four dozen pixels.
    yy, xx = np.indices((32, 32))
    painted = np.asarray(im).copy()
    glaze = (
        0.88
        + 0.22 * np.exp(-((xx - 10) ** 2 / 100 + (yy - 11) ** 2 / 170))
        + 0.035 * np.cos((xx + yy) * 0.65)
    )
    colour = painted[:, :, :3].astype(float)
    paint_mask = np.max(colour, axis=2) > 58
    painted[:, :, :3] = np.uint8(
        np.clip(
            np.where(paint_mask[:, :, None], colour * glaze[:, :, None], colour), 0, 255
        )
    )
    return Image.fromarray(painted)


def board(region, dungeon, wing, items):
    region_id = ["coast", "wood", "glass", "snow"].index(region)
    rng = np.random.default_rng(9001 + region_id * 1024 + dungeon * 16 + wing)
    y, x = np.indices((64, 64))
    wood = np.array(
        [(95, 77, 57), (95, 82, 54), (107, 76, 62), (74, 81, 94)][region_id]
    )
    light = 1.08 - 0.005 * y - 0.002 * x
    grain = (
        3 * np.sin(y * 0.78 + np.sin(x * 0.14))
        + 2 * np.sin(y * 2.3 + x * 0.11)
        + rng.normal(0, 1.9, (64, 64))
    )
    rgb = wood * light[..., None] + grain[..., None]
    out = Image.fromarray(np.clip(rgb, 0, 255).astype("uint8")).convert("RGBA")
    d = ImageDraw.Draw(out)
    for line_y in (7, 28, 49):
        d.line((0, line_y + 3, 63, line_y - 3), fill=(70, 58, 49))
        d.line((0, line_y + 4, 63, line_y - 2), fill=tuple(wood + 5))
    # A naturally dyed viewing cloth sets the study apart from the tabletop.
    d.polygon(
        [(3, 13), (51, 5), (62, 48), (13, 58)],
        fill=[(78, 107, 108), (94, 102, 72), (110, 78, 79), (91, 98, 122)][region_id],
    )
    d.line(
        [(5, 15), (50, 8), (59, 47), (15, 55), (5, 15)],
        fill=[(106, 133, 127), (128, 131, 89), (142, 105, 98), (118, 126, 144)][
            region_id
        ],
    )
    for item in items:
        name, cx, cy, scale, tone = item
        layer = sprite(name, tone)
        size = round(32 * scale)
        layer = layer.resize((size, size), Image.Resampling.NEAREST)
        at = (round(cx - size / 2), round(cy - size / 2))
        shadow = Image.new("RGBA", layer.size, (42, 37, 33, 0))
        shadow.putalpha(layer.getchannel("A").point(lambda v: int(v * 0.53)))
        out.alpha_composite(shadow, (at[0] + 2, at[1] + 3))
        out.alpha_composite(layer, at)
    # Feather the directional lighting into the pigment; leave high-contrast contours legible.
    pixels = np.asarray(out.convert("RGB"), dtype=float)
    noise = rng.normal(0, 2.6, (64, 64, 1))
    vignette = np.maximum(0, ((x - 30) ** 2 + (y - 29) ** 2 - 550) / 2200)
    pixels = pixels * (1 - 0.22 * vignette[:, :, None]) + noise
    return Image.fromarray(np.uint8(np.clip(pixels, 0, 255)))


def render_region(region, layouts):
    if len(layouts) != 8 or any(len(row) != 6 for row in layouts):
        raise ValueError(f"{region} requires eight volumes of six illustrations")
    atlas = Image.new("RGB", (512, 384))
    for col, row in enumerate(layouts):
        for wing, items in enumerate(row):
            atlas.paste(board(region, col, wing, items), (64 * col, 64 * wing))
    OUT.mkdir(exist_ok=True, parents=True)
    # Indexed pigments keep the four offset-print sheets small on disk.
    atlas.quantize(
        colors=192, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE
    ).save(OUT / ("Evidence-" + region + ".png"), optimize=True)


if __name__ == "__main__":
    from evidence_east import EAST
    from evidence_west import WEST

    for region, layouts in {**WEST, **EAST}.items():
        render_region(region, layouts)
