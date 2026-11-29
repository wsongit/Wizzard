"""Hand-cut facial planes and embroidered panels in the resident atlas's native pixel grid."""

from PIL import ImageDraw

# Each dyer's guild uses a contrasting double-thread symbol. These silhouettes are
# large enough to read through mip maps: a wheel, sprout, split bell, lock, loom,
# three coals, standing stones and a shuttered candle.
BADGES = (
    [(0, -7), (5, -4), (7, 1), (3, 6), (-3, 6), (-7, 1), (-5, -4)],
    [
        (-7, -5),
        (-2, -4),
        (0, 0),
        (3, -6),
        (7, -7),
        (5, -2),
        (1, 2),
        (0, 7),
        (-2, 7),
        (-2, 1),
        (-6, -1),
    ],
    [
        (0, -7),
        (3, -4),
        (3, 0),
        (7, 3),
        (7, 5),
        (1, 3),
        (1, 7),
        (-2, 7),
        (-2, 3),
        (-7, 5),
        (-7, 3),
        (-4, 0),
        (-4, -4),
    ],
    [
        (-5, -6),
        (5, -6),
        (5, 0),
        (2, 2),
        (2, 7),
        (-1, 7),
        (-1, 4),
        (-4, 4),
        (-4, 1),
        (-5, 0),
    ],
    [(0, -7), (7, 0), (2, 5), (2, 7), (-2, 7), (-2, 5), (-7, 0)],
    [(-6, 4), (-7, 0), (-4, -6), (-1, -2), (1, -8), (6, -1), (7, 3), (3, 6), (-2, 7)],
    [
        (-7, 6),
        (-5, -5),
        (-3, -7),
        (-2, 3),
        (0, 1),
        (1, -5),
        (3, -6),
        (4, 2),
        (6, -2),
        (7, 6),
    ],
    [
        (-6, 5),
        (-4, 2),
        (-4, -4),
        (-1, -7),
        (1, -7),
        (4, -4),
        (4, 2),
        (6, 5),
        (3, 5),
        (2, 7),
        (-3, 7),
        (-3, 5),
    ],
)
INKS = ("amber", "moss", "clay", "tide", "violet", "umber", "sage", "gold")
EYES = {
    "amber": (157, 95, 44),
    "moss": (93, 120, 62),
    "clay": (142, 81, 57),
    "tide": (55, 128, 133),
    "violet": (117, 93, 143),
    "umber": (135, 89, 58),
    "sage": (92, 125, 110),
    "gold": (163, 118, 57),
}


def mix(a, b, amount):
    return tuple(round(x * (1 - amount) + y * amount) for x, y in zip(a, b))


def paint_features(im, name, visage, colors):
    d = ImageDraw.Draw(im)
    skin, hair = colors[:2]
    salt = sum((i + 1) * ord(c) for i, c in enumerate(name))
    eye = EYES["tide" if name == "Ina" else INKS[salt % len(INKS)]]
    ink = mix(hair, (42, 25, 43), 0.64)
    shadow = mix(skin, (112, 49, 49), 0.25)
    cool = mix(skin, (103, 66, 86), 0.21)
    cheek = mix(skin, (204, 104, 89), 0.36)
    light = mix(skin, (255, 224, 179), 0.37)
    for side in (-1, 1):

        def path(coords, side=side):
            return [(32 + side * x, y) for x, y in coords]

        def plane(coords, color):
            d.polygon(path(coords), fill=color)

        def stroke(coords, color, size=1):
            d.line(path(coords), fill=color, width=size)

        plane(
            [
                (4, 14),
                (12, 13),
                (23, 15),
                (27, 18),
                (24, 25),
                (20, 26),
                (9, 24),
                (5, 28),
            ],
            cool,
        )
        plane([(11, 34), (24, 31), (27, 34), (21, 38), (11, 39), (8, 37)], cheek)
        plane(
            [(23, 17), (30, 15), (31, 42), (26, 50), (19, 54), (23, 44), (25, 36)],
            shadow,
        )
        plane([(14, 34), (20, 32), (24, 32), (21, 34), (15, 36)], light)
        if visage.mark in ("age", "jawbeard", "smile"):
            stroke([(18, 36), (22, 36), (25, 34)], shadow)
            stroke([(17, 39), (21, 39), (24, 37)], shadow)
        if visage.mark == "freckles":
            for x, y in ((11, 36), (15, 36), (19, 35), (22, 37), (13, 38), (17, 39)):
                d.point(path([(x, y)])[0], fill=mix(skin, ink, 0.43))
        # Eye sockets, whites, two-value iris and the full upper lash all fit the
        # animated eye strip at x=36..56 and y=23..35. Preserve that UV contract.
        tilt = visage.brow
        top = max(23, 24 + visage.lid // 2)
        tip = max(25, min(30, 27 + tilt // 2))
        corner = 21 + salt % 3
        plane(
            [
                (4, 30),
                (7, top + 2),
                (12, top),
                (17, top),
                (corner, tip),
                (18, 32),
                (12, 34),
                (7, 33),
            ],
            ink,
        )
        plane(
            [
                (6, 30),
                (10, top + 2),
                (16, top + 1),
                (20, tip + 1),
                (16, 31),
                (11, 33),
                (7, 32),
            ],
            (251, 234, 201),
        )
        off = salt % 2
        plane(
            [
                (9 + off, top + 2),
                (13 + off, top + 1),
                (16 + off, top + 1),
                (16 + off, 30),
                (13 + off, 33),
                (10 + off, 32),
            ],
            mix(eye, ink, 0.34),
        )
        plane(
            [
                (11 + off, 29),
                (16 + off, 28),
                (15 + off, 31),
                (12 + off, 32),
                (11 + off, 31),
            ],
            mix(eye, (239, 196, 113), 0.47),
        )
        stroke([(12 + off, top + 2), (12 + off, 30)], ink, 2)
        stroke([(10 + off, top + 2), (11 + off, top + 2)], (255, 246, 215))
        stroke(
            [
                (5, 30),
                (8, top + 2),
                (12, top),
                (17, top),
                (corner, tip),
                (corner + 1, tip - 1),
            ],
            ink,
            2,
        )
        rise = 1 if side == -1 and salt % 3 == 0 else 0
        plane(
            [
                (5, 22 - rise),
                (7, 18 - rise),
                (13, 16 + tilt - rise),
                (21, 17 + tilt),
                (23, 19 + tilt),
                (16, 19 + tilt),
                (10, 20 - rise),
                (6, 23 - rise),
            ],
            mix(hair, ink, 0.28),
        )
        stroke(
            [(8, 18 - rise), (16, 16 + tilt - rise), (20, 17 + tilt)],
            mix(hair, light, 0.18),
        )
    # Faceted bridge, cast shadow of the nose and a small asymmetrical painted mouth.
    d.polygon([(30, 29), (32, 29), (32, 38), (35, 40), (31, 40), (29, 39)], fill=light)
    d.line(
        [(28, 40), (31, 42), (35, 41), (37, 39)], fill=mix(shadow, ink, 0.29), width=1
    )
    lip = mix(skin, (143, 65, 63), 0.64)
    corner = 47 + (salt % 3)
    d.polygon(
        [
            (24, corner),
            (29, 47),
            (32, 48),
            (35, 47),
            (40, corner - 1),
            (36, 50),
            (31, 51),
            (27, 50),
        ],
        fill=lip,
    )
    d.line(
        [(24, corner), (29, 48), (33, 49), (38, 48), (40, corner - 1)],
        fill=mix(ink, lip, 0.35),
    )
    d.line([(29, 51), (33, 52), (36, 50)], fill=light)
    if visage.mark in ("jawbeard", "stubble", "forkbeard"):
        for y in range(49, 61, 3):
            for x in range(16 + y % 4, 49, 4):
                if abs(x - 32) > 8 or y > 53:
                    d.point((x, y), fill=mix(skin, hair, 0.38))
    if visage.mark == "scar":
        d.line([(41, 14), (41, 19), (42, 23), (45, 36)], fill=light, width=2)
        d.line([(44, 29), (46, 35)], fill=shadow)
    if visage.mark == "age":
        d.line([(20, 12), (28, 11), (34, 12), (40, 11)], fill=shadow)
        d.line([(20, 43), (17, 47), (17, 51)], fill=shadow)
    if visage.mark == "soot":
        d.polygon(
            [(13, 35), (18, 34), (23, 36), (19, 37), (15, 37)],
            fill=mix(skin, ink, 0.48),
        )
        d.line([(38, 17), (45, 16), (48, 17)], fill=mix(skin, ink, 0.32))
    if visage.mark == "mole":
        d.ellipse((44, 38, 46, 40), fill=ink)


def paint_jerkin(cloth, kit, palette):
    d = ImageDraw.Draw(cloth)
    coat, piping, sash = palette[2:5]
    dark = mix(coat, (34, 32, 50), 0.55)
    lit = mix(piping, (242, 218, 160), 0.46)
    # A deep overlapping collar frames the face. Wide diagonal side panels
    # survive both the apron and mantle layouts' triangular unwrap.
    for side in (-1, 1):

        def flank(points, side=side):
            return [(28 + side * x, y) for x, y in points]

        d.polygon(flank([(6, 0), (24, 0), (17, 10), (5, 21), (0, 19)]), fill=dark)
        d.line(flank([(26, 0), (17, 10), (5, 21)]), fill=piping, width=3)
        d.line(flank([(21, 1), (15, 9), (6, 16)]), fill=lit, width=1)
        d.polygon(flank([(28, 22), (27, 89), (20, 89), (24, 61), (23, 40)]), fill=dark)
    xy = [(int(x + 34), int(y + 34)) for x, y in BADGES[kit]]
    d.polygon([(x + 1, y + 1) for x, y in xy], fill=dark)
    d.polygon(xy, fill=lit)
    if kit in (0, 3, 4, 7):
        d.polygon([(34, 30), (37, 34), (34, 37), (31, 34)], fill=sash)
    d.rectangle((0, 73, 57, 75), fill=dark)
    d.rectangle((0, 76, 57, 77), fill=piping)
    for x in range(-3, 58, 11):
        d.line([(x, 81), (x + 5, 84), (x + 10, 81)], fill=lit, width=2)
    return cloth
