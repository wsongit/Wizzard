"""Six original 60-pixel paintings for the bakehouse and the lamp keepers."""

import math

import numpy as np
from PIL import Image, ImageDraw


def hearth_tile(name, index):
    rng = np.random.default_rng(1440 + index)
    if name == "ovenclay":
        tile = Image.new("RGB", (60, 60), "#5b3a34")
        pen = ImageDraw.Draw(tile)
        for j in range(4):
            for i in range(-1, 4):
                x, y = i * 25 + (j % 2) * 13, j * 15
                k = int(rng.integers(-10, 10))
                pen.rectangle((x + 1, y + 1, x + 24, y + 14), fill=(160 + k, 92 + k, 61 + k))
                pen.line((x + 1, y + 1, x + 22, y + 1), fill=(203 + k, 134 + k, 81 + k), width=2)
                pen.line((x + 24, y + 3, x + 24, y + 14), fill=(112 + k, 63 + k, 49 + k))
                for _ in range(12):
                    a, b = x + int(rng.integers(2, 23)), y + int(rng.integers(4, 14))
                    pen.line((a, b, a + int(rng.integers(1, 5)), b), fill=(146 + k, 83 + k, 56 + k))
    elif name == "bankedcoals":
        tile = Image.new("RGB", (60, 60))
        pen = ImageDraw.Draw(tile)
        for y in range(60):
            blend = max(0, (y - 17) / 42) ** 1.35
            pen.line((0, y, 59, y), fill=(int(36 + 153 * blend), int(25 + 34 * blend), int(27 - 5 * blend)))
        for row, y in enumerate((38, 46, 54, 61)):
            for x in range(-12, 70, 11):
                a = x + int(rng.integers(-3, 3)) + row % 2 * 5
                b = y + int(rng.integers(-3, 3))
                points = [
                    (a - 6, b),
                    (a - 3, b - 5),
                    (a + 1, b - 6),
                    (a + 6, b - 3),
                    (a + 7, b + 1),
                    (a + 2, b + 4),
                    (a - 4, b + 3),
                ]
                pen.polygon(points, fill=rng.choice(["#4c3033", "#5f3434", "#743a33", "#382b30"]))
                pen.line(points[0:3], fill="#ef8145", width=2)
                if row != 0:
                    pen.line((a - 3, b - 5, a, b - 6), fill="#ffc57a")
                pen.line((a + 2, b - 3, a + 3, b - 1, a + 1, b + 1), fill="#bc5236")
        for a, b in ((18, 31), (41, 27), (44, 30), (30, 38), (48, 22)):
            pen.line((a, b, a + 1, b - 2), fill="#f4ae75")
    elif name == "nightcrust":
        tile = Image.new("RGB", (60, 60))
        pen = ImageDraw.Draw(tile)
        for y in range(60):
            for x in range(60):
                r = min(1, math.hypot((x - 27) / 42, (y - 22) / 47))
                k = rng.normal(0, 4) + 5 * math.sin((x + y) * 0.28)
                pen.point((x, y), fill=(int(221 - 72 * r + k), int(155 - 80 * r + k), int(79 - 38 * r + k)))
        for i, (x, y) in enumerate(((24, 19), (30, 32), (35, 46))):
            w = (14, 18, 13)[i]
            pen.polygon(
                [
                    (x - w, y + 4),
                    (x - w // 2, y - 1),
                    (x + 1, y - 4),
                    (x + w, y - 5),
                    (x + 5, y),
                    (x - 3, y + 4),
                ],
                fill="#633829",
            )
            pen.polygon(
                [(x - w + 1, y + 3), (x - 3, y - 2), (x + w - 1, y - 4), (x + 1, y), (x - 5, y + 3)],
                fill="#ffd092",
            )
        for _ in range(64):
            x, y = map(int, rng.integers(9, 52, 2))
            pen.point((x, y), fill="#e1ad70")
    elif name == "watchglass":
        tile = Image.new("RGB", (60, 60))
        pen = ImageDraw.Draw(tile)
        for y in range(60):
            for x in range(60):
                glow = max(0, 1 - math.hypot((x - 30) / 38, (y - 34) / 35))
                pen.point((x, y), fill=(int(112 + 123 * glow), int(59 + 119 * glow), int(43 + 59 * glow)))
        pen.polygon(
            [(29, 47), (23, 39), (23, 34), (28, 23), (30, 15), (33, 29), (37, 33), (35, 40)], fill="#ffcd80"
        )
        pen.polygon([(29, 44), (27, 39), (28, 35), (31, 30), (33, 38)], fill="#fff0b0")
        pen.line((29, 49, 30, 41), fill="#4c332d", width=2)
        pen.line((4, 8, 4, 24), fill="#db9b60", width=2)
        pen.line((53, 33, 53, 47), fill="#c3865c")
        # The lamp pane and the convex signal mirror share a cell. The mirror
        # reflects a cool leaded window and a sliver of the warm oil flame.
        mirror = Image.new("RGB", (60, 60))
        glint = ImageDraw.Draw(mirror)
        for y in range(60):
            for x in range(60):
                radius = min(1, math.hypot((x - 27) / 37, (y - 27) / 39))
                v = 8 * math.sin((x + y * 0.55) / 6) - radius * 22
                glint.point((x, y), fill=(int(125 + v), int(142 + v), int(139 + v)))
        glint.polygon([(12, 14), (33, 8), (30, 23), (13, 26)], fill="#b3c8c8")
        glint.polygon([(35, 8), (47, 9), (43, 19), (32, 23)], fill="#a7bdc2")
        glint.polygon([(12, 29), (30, 25), (28, 37), (14, 39)], fill="#a5b9b9")
        glint.polygon([(32, 25), (43, 22), (41, 31), (30, 36)], fill="#a6bab9")
        glint.line((11, 13, 32, 7, 46, 8), fill="#e4e4d1", width=2)
        glint.line((35, 48, 41, 43), fill="#ddc996", width=2)
        glint.arc((2, 2, 57, 57), 18, 123, fill="#9d8a72", width=2)
        for _ in range(30):
            x, y = map(int, rng.integers(3, 57, 2))
            if math.hypot(x - 30, y - 30) > 21:
                glint.point((x, y), fill="#788884")
        tile.paste(tile.resize((30, 60), Image.Resampling.BOX), (0, 0))
        tile.paste(mirror.resize((30, 60), Image.Resampling.BOX), (30, 0))
    elif name == "crockglaze":
        tile = Image.new("RGB", (60, 60))
        pen = ImageDraw.Draw(tile)
        for y in range(60):
            v = 9 * math.sin(y * 0.10) + 3 * math.sin(y * 0.63)
            pen.line((0, y, 59, y), fill=(int(60 + v), int(120 + v), int(110 + v)))
        for y in (4, 7, 11, 51, 54):
            pen.line((0, y, 59, y), fill="#d5ad73" if y in (7, 54) else "#375c58")
        for x in range(-4, 63, 12):
            pen.line((x, 17, x + 5, 22, x + 10, 17), fill="#bdab79", width=2)
            pen.point((x + 5, 26), fill="#c3ae78")
    else:  # Wool thumb-mitt; plain enough to scale across a patched cuff.
        tile = Image.new("RGB", (60, 60), "#874f4e")
        pen = ImageDraw.Draw(tile)
        for y in range(0, 60, 3):
            pen.line((0, y, 59, y), fill="#925856")
            for x in range(y % 5, 60, 6):
                pen.line((x, y, x + 1, y - 1), fill="#a66b62")
        for y in (8, 45):
            pen.rectangle((0, y, 59, y + 4), fill="#674445")
            pen.line((0, y, 59, y), fill="#c4a078")
        for x in range(-8, 60, 12):
            pen.line((x, 50, x + 4, 54, x + 8, 50), fill="#d2b78a", width=2)
    return tile
