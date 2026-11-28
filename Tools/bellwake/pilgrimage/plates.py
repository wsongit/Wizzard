"""Paint north-oriented, 64-pixel inlaid icons for the walkable puzzle floors."""

from pathlib import Path
import random
from PIL import Image, ImageDraw

OUT = (
    Path(__file__).resolve().parents[3]
    / "Assets/Resources/Bellwake/Pilgrimage/Art/BoardPrints.png"
)


def plate(i):
    rng = random.Random(192 + i)
    base = (47, 61, 70) if i not in (5, 6, 7, 8, 9, 10) else (55, 67, 49)
    img = Image.new("RGB", (64, 64))
    draw = ImageDraw.Draw(img)
    for y in range(64):
        for x in range(64):
            a = rng.choice((-4, -2, -1, 0, 0, 1, 3)) + (
                2 if (x // 8 + y // 6) % 7 == 0 else 0
            )
            draw.point((x, y), fill=tuple(v + a for v in base))
    draw.rectangle((1, 1, 62, 62), outline="#192427", width=2)
    draw.line((3, 60, 3, 3, 60, 3), fill="#8f8f72", width=2)
    draw.line((61, 3, 61, 61, 3, 61), fill="#30332a", width=2)
    for x, y in [(7, 7), (56, 7), (7, 56), (56, 56)]:
        draw.rectangle((x - 1, y - 1, x + 1, y + 1), fill="#b89a61")
        draw.point((x - 1, y - 1), fill="#ffe1a1")
    dark = "#282b2b"
    gold = "#edbc67"
    pale = "#ffe7a1"
    green = "#97bb6a"
    glint = "#d6edc3"
    if i == 0:
        for x, y in [(12, 24), (26, 41), (35, 19), (41, 52)]:
            draw.line((x, y, x + 6, y + 1, x + 10, y - 1), fill="#708b92")
    elif i == 1:
        poly = [
            (9, 43),
            (14, 30),
            (28, 18),
            (39, 20),
            (51, 31),
            (54, 43),
            (43, 49),
            (19, 49),
        ]
        draw.polygon(poly, fill="#27303b", outline="#101b27")
        draw.polygon([(14, 33), (28, 18), (39, 20), (33, 30), (20, 37)], fill="#8795a1")
        draw.polygon(
            [(20, 37), (33, 30), (39, 20), (51, 31), (38, 42), (19, 46)], fill="#5c6976"
        )
    elif i == 2:
        draw.polygon(
            [(7, 41), (27, 46), (53, 38), (46, 49), (23, 52), (13, 48)],
            fill="#bf7c42",
            outline=dark,
        )
        draw.line((30, 43, 28, 10), fill=pale, width=3)
        draw.polygon([(26, 14), (11, 35), (27, 38)], fill="#eae2ae", outline="#b69f6b")
        draw.polygon([(32, 13), (47, 34), (33, 36)], fill="#bd6751", outline="#f5ac75")
    elif i == 3:
        draw.ellipse((26, 9, 38, 22), outline=gold, width=3)
        draw.line((32, 20, 32, 50), fill=pale, width=4)
        draw.line((21, 27, 43, 27), fill=gold, width=4)
        draw.line((12, 36, 18, 44, 32, 50, 47, 42, 51, 33), fill=gold, width=4)
        for tri in [[(10, 35), (20, 37), (13, 43)], [(51, 32), (43, 36), (51, 40)]]:
            draw.polygon(tri, fill=pale)
    elif i == 4:
        draw.ellipse((13, 42, 50, 49), outline="#7298a1", width=2)
        draw.polygon(
            [(24, 38), (27, 20), (37, 20), (42, 38), (35, 44), (29, 44)],
            fill="#d08940",
            outline=dark,
        )
        draw.rectangle((29, 14, 35, 24), fill=pale)
        draw.line((22, 11, 18, 8), fill=gold)
        draw.line((41, 11, 46, 8), fill=gold)
    elif i <= 10:
        coords = [(32, 0), (63, 32), (32, 63), (0, 32)]
        directions = [(0, 1), (1, 2), (2, 3), (3, 0), (0, 2), (3, 1)][i - 5]
        for dr in directions:
            pt = coords[dr]
            draw.line(((32, 32), pt), fill="#303b22", width=13)
            draw.line(((32, 32), pt), fill="#a9aa60", width=8)
            draw.line(((31, 31), pt), fill=green, width=3)
        draw.ellipse((25, 25, 39, 39), fill="#6c8654", outline=glint, width=2)
        draw.polygon([(30, 30), (17, 27), (17, 22), (24, 22)], fill="#b9c86c")
    elif i in (11, 14):
        color = pale if i == 14 else "#819aa5"
        draw.ellipse((14, 14, 50, 50), fill="#334554", outline=color, width=3)
        draw.ellipse(
            (19, 19, 45, 45), outline="#b6a668" if i == 14 else "#637783", width=2
        )
        if i == 14:
            draw.polygon(
                [
                    (32, 16),
                    (35, 27),
                    (46, 31),
                    (36, 35),
                    (32, 47),
                    (28, 36),
                    (18, 32),
                    (28, 28),
                ],
                fill=pale,
                outline=gold,
            )
    elif i in (12, 13):
        draw.polygon(
            [(10, 48), (15, 54), (54, 15), (48, 9)], fill="#98d4dc", outline=dark
        )
        draw.line((12, 47, 48, 11), fill="#fff0bb", width=3)
        draw.line((16, 52, 52, 16), fill="#a9885c", width=3)
        if i == 13:
            img = img.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    else:
        draw.polygon([(32, 11), (50, 46), (14, 46)], fill="#7ccbd4", outline=pale)
        draw.polygon([(32, 14), (31, 38), (16, 44)], fill="#b2e4e0")
        draw.line((32, 15, 40, 41, 30, 38), fill="#6288a2", width=2)
        for points in [(6, 48, 21, 39), (43, 35, 58, 35), (35, 18, 43, 5)]:
            draw.line(points, fill=gold, width=2)
    return img


if __name__ == "__main__":
    atlas = Image.new("RGB", (256, 256))
    for i in range(16):
        atlas.paste(plate(i), (64 * (i % 4), 64 * (i // 4)))
    atlas.save(OUT, optimize=True)
