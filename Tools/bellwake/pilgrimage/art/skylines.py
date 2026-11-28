"""The working towns beyond the survey ridges, modeled for the distant silhouette."""

from math import cos, pi, sin, tau

from sites import Site, foliage


def shelf(site, width, depth, top="turf"):
    # A flared lower course meets the curtain of hills even at a grazing angle.
    outline = [
        (-0.52, -0.33),
        (-0.35, -0.55),
        (0.30, -0.55),
        (0.51, -0.28),
        (0.49, 0.29),
        (0.27, 0.48),
        (-0.24, 0.51),
        (-0.50, 0.36),
    ]
    rim = [(x * width, 0, z * depth) for x, z in outline]
    for i, a in enumerate(rim):
        b = rim[(i + 1) % len(rim)]
        site.face(
            [a, b, (b[0] * 1.17, -25, b[2] * 1.24), (a[0] * 1.17, -25, a[2] * 1.24)],
            "crag",
            (a[0], 0.1, a[2]),
        )
    site.face(rim, top, (0, 1, 0))


def gable(s, x, z, width, depth, eave, rise, roof, wall):
    s.block("Lower storey", (x, eave / 2, z), (width, eave, depth), wall, False)
    for side in (-1, 1):
        edge = x + side * (width / 2 + 0.46)
        s.face(
            [
                (x, eave + rise, z - depth / 2 - 0.54),
                (x, eave + rise, z + depth / 2 + 0.54),
                (edge, eave - 0.12, z + depth / 2 + 0.54),
                (edge, eave - 0.12, z - depth / 2 - 0.54),
            ],
            roof,
            (side, 1, 0),
        )
        front = z + side * depth / 2
        s.face(
            [
                (x - width / 2, eave, front),
                (x + width / 2, eave, front),
                (x, eave + rise, front),
            ],
            wall,
            (0, 0, side),
        )
    for dx in (-width * 0.32, 0, width * 0.32):
        s.block(
            "Gable framing",
            (x + dx, eave * 0.53, z + depth / 2 + 0.045),
            (0.27, eave * 0.94, 0.16),
            "bark",
            False,
        )
    s.block(
        "Bressummer",
        (x, eave - 0.2, z + depth / 2 + 0.06),
        (width, 0.34, 0.2),
        "door",
        False,
    )


def mast(s, x, z, y, height, width):
    s.pole((x, y, z), (x + 0.25, y + height, z), 0.24, 0.13, "bark", 7)
    yard_y = y + height * 0.80
    s.rod(
        (x - width * 0.58, yard_y - 0.48, z),
        (x + width * 0.57, yard_y + 0.5, z),
        0.13,
        "door",
    )
    # A full-bellied sail and its triangular headsail stay readable against the sky.
    c = (x + 0.35, yard_y - height * 0.19, z + 0.78)
    corners = [
        (x - width * 0.51, yard_y - 0.48, z),
        (x + width * 0.50, yard_y + 0.5, z),
        (x + width * 0.40, yard_y - height * 0.41, z + 0.22),
        (x - width * 0.35, yard_y - height * 0.43, z + 0.15),
    ]
    for j in range(4):
        s.cloth([corners[j], corners[(j + 1) % 4], c], "crest")
    s.cloth(
        [
            (x + 0.25, y + height * 0.88, z),
            (x + width * 0.77, y + height * 0.29, z),
            (x + 0.34, y + height * 0.42, z + 0.34),
        ],
        "flag",
    )


def harbour(w):
    w.group = "Salt quays and sail loft"
    s = Site(w, -27, 27.5, -88)
    shelf(s, 72, 24, "stonework")
    for x, z, width, depth, eave, rise in [
        (-22, -1, 8, 9, 4, 4),
        (-11, -4, 10, 12, 4.8, 4.5),
        (0, 1, 9, 9, 5.6, 5),
        (11, -3, 8, 10, 4.4, 3.6),
    ]:
        gable(s, x, z, width, depth, eave, rise, "clay", "crest")
    s.hoops(
        [
            (3.3, 0, "stonework"),
            (2.65, 13, "stonework"),
            (3.25, 14, "trim"),
            (3.25, 14.6, "trim"),
            (2.3, 15.1, "light"),
            (2.3, 17.6, "light"),
            (2.95, 17.7, "metal"),
            (0.32, 21, "clay"),
        ],
        21,
        0,
        10,
        False,
    )
    for x in (19.3, 22.7):
        s.rod((x, 14.3, 1.5), (x, 17.7, 1.5), 0.15, "metal")
    s.block("Sea wall cap", (-5, 0.75, 7), (54, 1.55, 1.8), "scree", False)
    for x, z, h, breadth in ((-26, 7, 15, 7), (-19, 8, 12, 6), (9, 6, 17, 8)):
        mast(s, x, z, 0.5, h, breadth)


def mill(w):
    w.group = "Alder mill headrace"
    s = Site(w, 26, 28, -92)
    shelf(s, 68, 29)
    gable(s, -4, -2, 12, 12, 9, 6, "clay", "wall")
    gable(s, -16, 0, 9, 9, 5.8, 3.7, "bark", "stonework")
    s.block("Mill forebay", (-4, 2.1, 5), (13, 4.2, 2.5), "stonework", False)
    cx, cy, cz, radius = 5.8, 5.5, 5, 5.15
    for dz in (0, 1.5):
        s.ring((cx, cy, cz + dz), radius, radius, 0.29, "door", 14)
        for j in range(7):
            a = j * pi / 7
            x, y = radius * cos(a), radius * sin(a)
            s.rod((cx - x, cy - y, cz + dz), (cx + x, cy + y, cz + dz), 0.19, "bark")
    for j in range(14):
        a, b = j * tau / 14, (j + 0.52) * tau / 14
        s.face(
            [
                (cx + radius * cos(t), cy + radius * sin(t), cz + d)
                for t, d in ((a, -0.28), (b, -0.28), (b, 1.78), (a, 1.78))
            ],
            "door",
            (cos(a), sin(a), 0),
        )
    s.block("Head race", (18, 10.5, 1), (21, 1.25, 2.3), "bark", False)
    for x in (10, 18, 26):
        s.rod((x - 2, 0, 1), (x, 10.2, 1), 0.48, "door")
        s.rod((x + 2.5, 0, 1), (x, 10.2, 1), 0.48, "door")
    for x, z, h in (
        (-24, -5, 13),
        (-18, -8, 16),
        (13, -7, 14),
        (23, -7, 16),
        (30, -5, 11),
    ):
        s.pole((x, 0, z), (x + 0.55, h - 2, z), 0.65, 0.29, "bark", 7)
        foliage(s, x, h - 1, z, 4.6)
        foliage(s, x - 2.5, h - 3.7, z + 1, 3.25)


def forge(w):
    w.group = "Furnace flues and annealing bridge"
    s = Site(w, -26, 30, -91)
    shelf(s, 76, 31, "scree")
    for x, z, h, r in ((-23, 0, 15, 3.4), (-15, -4, 23, 4.3), (-6, -2, 18, 3.7)):
        s.hoops(
            [
                (r * 1.4, 0, "slate"),
                (r * 1.3, 4, "clay"),
                (r, 7, "slate"),
                (0.49 * r, h - 1.6, "clay"),
                (0.6 * r, h - 1.35, "metal"),
                (0.6 * r, h, "clay"),
            ],
            x,
            z,
            9,
            False,
        )
        s.drum((x, h + 0.005, z), r * 0.42, 0.025, "slate", 9)
        s.block(
            "Furnace mouth",
            (x, 2, z + r * 1.22),
            (r * 1.22, 2.6, 0.22),
            "signal",
            False,
        )
    # Five true open spans carry a sloping trough out to the receiving bank.
    for i in range(5):
        x, y = 2.8 + i * 6.4, 4.65 + i * 0.30
        for dx in (-3.13, 3.13):
            s.block(
                "Aqueduct pier", (x + dx, y / 2, 3), (1.14, y, 2.3), "stonework", False
            )
        w.arch(s.o.x + x, s.o.z + 3, 2.58, s.o.y + y, 0.67, 2.35, "stonework", 8)
        s.block("Glass runnel", (x, y + 2.99, 3), (6.5, 0.81, 2.52), "clay", False)


def observing_house(w):
    w.group = "Pass observatory and meridian towers"
    s = Site(w, 21, 29, -91)
    shelf(s, 65, 30, "crest")
    gable(s, -13, 1, 15, 9, 5.2, 4.0, "crest", "stonework")
    s.hoops(
        [
            (7, 0, "slate"),
            (7, 6, "stonework"),
            (7.55, 6.2, "trim"),
            (7.55, 6.8, "trim"),
            (6.62, 7.15, "window"),
            (6.62, 10, "window"),
            (7.12, 10.3, "trim"),
            (6.9, 11.2, "metal"),
            (6, 13.4, "metal"),
            (4.5, 15.3, "metal"),
            (2.5, 16.45, "signal"),
            (0.26, 17.1, "light"),
        ],
        2,
        -2,
        14,
        False,
    )
    for j in range(10):
        ang = j * tau / 10
        x, z = 2 + 6.67 * cos(ang), -2 + 6.67 * sin(ang)
        s.rod((x, 6.8, z), (x, 10.2, z), 0.19, "metal")
    for x, z, h in ((-22, -3, 12), (16, -1, 16), (23, -5, 10)):
        s.hoops(
            [
                (2.2, 0, "slate"),
                (1.65, h - 4, "stonework"),
                (2.05, h - 3.75, "trim"),
                (1.55, h - 3.45, "light"),
                (1.55, h - 1.9, "light"),
                (2.25, h - 1.7, "metal"),
                (0.17, h + 0.6, "crest"),
            ],
            x,
            z,
            8,
            False,
        )
        s.pole((x, h + 0.55, z), (x, h + 2.4, z), 0.13, 0.07, "metal", 6)
        s.cloth(
            [(x, h + 2.34, z), (x + 2.4, h + 1.87, z + 0.12), (x + 0.01, h + 1.22, z)],
            "flag",
        )
    s.ring((2, 21, -2), 4.35, 4.35, 0.22, "metal", 16)
    s.rod((-1.6, 17.4, -2), (5.6, 24.6, -2), 0.18, "light")


SKYLINES = (harbour, mill, forge, observing_house)
