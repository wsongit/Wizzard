"""Sixteen monumental fittings; hung work clears every walking route and sightline."""

import itertools
from math import cos, sin, tau


def pin(w, a, b, r, ink):
    w.stem("Pinned fitting", a, b, r, r, ink, 7)


def suspend(w, x, z, y, roof):
    pin(w, (x, y, z), (x, roof - 0.08, z), 0.043, "metal")


def sail(w, a, b, c, d, ink):
    w.face([a, b, c, d], ink)
    w.face([d, c, b, a], ink)


def keel(w, roof):
    # The retired courier boat hangs upright from four chain dogs.
    y = 3.77
    stations = [
        (-3.5, 0.04, 0.52),
        (-2.6, 0.65, 0.11),
        (-1.1, 0.98, 0),
        (1.15, 0.94, 0.01),
        (2.55, 0.61, 0.14),
        (3.25, 0.13, 0.42),
    ]
    for i in range(len(stations) - 1):
        x0, a, h0 = stations[i]
        x1, b, h1 = stations[i + 1]
        for s in (-1, 1):
            for j in range(3):
                lo = j / 3
                hi = (j + 1) / 3
                w.face(
                    [
                        (x0, y + h0 + 0.63 * lo, s * a * (0.1 + 0.9 * lo)),
                        (x1, y + h1 + 0.63 * lo, s * b * (0.1 + 0.9 * lo)),
                        (x1, y + h1 + 0.63 * hi, s * b * (0.1 + 0.9 * hi)),
                        (x0, y + h0 + 0.63 * hi, s * a * (0.1 + 0.9 * hi)),
                    ],
                    "door",
                    (0, -0.4, s),
                )
            pin(
                w,
                (x0, y + h0 + 0.63, s * a),
                (x1, y + h1 + 0.63, s * b),
                0.075,
                "metal",
            )
    for x, a, h in stations[1:-1]:
        w.box(
            "Ferry thwart",
            (x, y + h + 0.51, 0),
            (0.21, 0.12, a * 1.84),
            "pillar",
            False,
        )
    for x in (-2.58, 2.52):
        for s in (-1, 1):
            suspend(w, x, s * 0.59, y + 0.76, roof)
    w.stem(
        "Rudder", (2.59, y + 0.55, 0), (3.32, y + 0.03, -0.05), 0.18, 0.25, "door", 5
    )


def cistern(w):
    for s in (-1, 1):
        x = s * 5.8
        z = s * 3.15
        w.box("Gauge bed", (x, 0.22, z), (2.54, 0.44, 2.10), "slate")
        for dx in (-0.88, 0.88):
            w.box("Guide rail", (x + dx, 1.89, z), (0.22, 3.37, 0.37), "door")
        for j in range(5):
            w.box("Sluice board", (x, 1.21 + 0.27 * j, z), (1.57, 0.25, 0.22), "pillar")
        w.box("Rack crosshead", (x, 3.37, z), (2.21, 0.30, 0.60), "metal")
        pin(w, (x, 2.06, z), (x, 3.62, z), 0.095, "metal")
        for k in range(2):
            w.stem(
                "Discharge pipe",
                (x - 0.64 + k * 1.28, 0.53, z + 0.47),
                (x - 0.64 + k * 1.28, 0.53, z + 1.09),
                0.28,
                0.25,
                "metal",
                8,
                True,
            )


def shipbell(w, roof):
    # Bronze skirt is hollow and the clapper hangs visibly inside the lip.
    y = 3.57
    profile = [
        (1.37, 0.07),
        (1.4, 0.24),
        (1.20, 0.37),
        (0.89, 1.01),
        (0.72, 1.48),
        (0.55, 1.63),
        (0.31, 1.7),
    ]
    for (r, a), (rr, b) in itertools.pairwise(profile):
        for j in range(16):
            p, q = j * tau / 16, (j + 1) * tau / 16
            w.face(
                [
                    (r * cos(p), y + a, r * sin(p)),
                    (r * cos(q), y + a, r * sin(q)),
                    (rr * cos(q), y + b, rr * sin(q)),
                    (rr * cos(p), y + b, rr * sin(p)),
                ],
                "metal",
                (cos(p), 0.12, sin(p)),
            )
    for j in range(16):
        p, q = j * tau / 16, (j + 1) * tau / 16
        w.face(
            [
                (1.37 * cos(p), y + 0.07, 1.37 * sin(p)),
                (1.37 * cos(q), y + 0.07, 1.37 * sin(q)),
                (0.39 * cos(q), y + 1.55, 0.39 * sin(q)),
                (0.39 * cos(p), y + 1.55, 0.39 * sin(p)),
            ],
            "pillar",
            (-cos(p), -0.2, -sin(p)),
        )
    pin(w, (0, y + 0.18, 0), (0, y + 1.78, 0), 0.12, "pillar")
    w.disk("Clapper", 0, y + 0.07, 0, 0.27, 0.35, "metal")
    pin(w, (-2.1, y + 1.83, 0), (2.1, y + 1.83, 0), 0.22, "door")
    for x in (-1.82, 1.82):
        suspend(w, x, 0, y + 1.9, roof)


def relief(w):
    for x, z in ((-5.5, -2.8), (5.5, 2.8)):
        w.stem("Map base", (x, 0.04, z), (x, 0.82, z), 1.29, 0.88, "pillar", 8, True)
        w.disk("Map table", x, 0.95, z, 1.52, 0.33, "metal", 10, True)
        w.disk("Sea chart", x, 1.13, z, 1.40, 0.03, "trim", 10)
        for j in range(5):
            xx = x + 0.86 * cos(j * 2.3)
            zz = z + 0.69 * sin(j * 2.3)
            w.stem(
                "Headland",
                (xx, 1.15, zz),
                (xx + 0.07, 1.45 + 0.12 * (j % 2), zz),
                0.30,
                0.05,
                "floor",
                6,
            )


def canopy(w, roof, v):
    for s in (-1, 1):
        x = s * 5.4
        z = (2.8, -2.3)[s == 1]
        a = (x, 0, z)
        b = (x - s * 0.46, 2.07, z + 0.2)
        c = (x + s * 0.08, 3.83, z)
        d = (s * 2.8, roof - 0.94, z + 0.18)
        w.stem("Coppiced alder", a, b, 0.65, 0.43, "pillar", 9, True)
        w.stem("Limber bole", b, c, 0.45, 0.32, "pillar", 8, True)
        w.stem("Crooked leader", c, d, 0.31, 0.12, "pillar", 7)
        for j in range(3):
            dx = cos(j * 2.2 + s)
            dz = sin(j * 2.2 + s)
            top = (c[0] + dx * 1.72, c[1] + 1.34 + 0.21 * j, c[2] + dz * 1.81)
            w.stem("Living branch", c, top, 0.22, 0.09, "pillar", 7)
            crown(w, *top, 1.08 + 0.17 * j)
            w.stem(
                "Buttress root",
                (x, 0.07, z),
                (x + dx * 1.21, 0.11, z + dz * 1.21),
                0.30,
                0.065,
                "pillar",
                6,
                True,
            )
        crown(w, *d, 1.35)


def crown(w, x, y, z, sz):
    # Broad faceted leaves with a pale fold and a painted, shaded underside.
    for j in range(8):
        a = j * tau / 8
        rr = sz * (0.74 + (j % 3) * 0.13)
        b = (x + cos(a) * rr, y + 0.11 * (j % 3), z + sin(a) * rr)
        c = (x + cos(a) * rr * 1.73, y - 0.14, z + sin(a) * rr * 1.73)
        u = (x + cos(a + 0.56) * rr, y - 0.11, z + sin(a + 0.56) * rr)
        v = (x + cos(a - 0.56) * rr, y - 0.17, z + sin(a - 0.56) * rr)
        for pts in [
            [(x, y + 0.24, z), b, u],
            [b, c, u],
            [(x, y + 0.24, z), v, b],
            [v, c, b],
        ]:
            w.face(pts, "earth", (0, 1, 0))
            w.face(list(reversed(pts)), "earth", (0, -1, 0))


def herbarium(w, roof):
    for x in (-2.55, 2.55):
        for z in (-2.2, 2.4):
            suspend(w, x, z, roof - 1.16, roof)
        pin(w, (x, roof - 1.12, -2.45), (x, roof - 1.12, 2.65), 0.13, "door")
        for j in range(5):
            z = -2 + j * 1.01
            ht = roof - 1.13 - 0.2 * (j % 3)
            pin(w, (x, roof - 1.15, z), (x, ht - 0.87, z), 0.040, "pillar")
            for k in range(4):
                a = k * tau / 4
                w.stem(
                    "Drying leaf",
                    (x, ht - 0.26, z),
                    (x + 0.4 * cos(a), ht - 1.12, z + 0.4 * sin(a)),
                    0.19,
                    0.015,
                    "earth",
                    5,
                )


def warp(w, roof):
    for z in (-2.3, 2.3):
        pin(w, (-2.6, roof - 0.75, z), (2.6, roof - 0.75, z), 0.14, "pillar")
        for x in (-2.38, 2.38):
            suspend(w, x, z, roof - 0.75, roof)
    for j in range(5):
        x = -1.95 + j * 0.98
        for a in range(5):
            z0 = -2.3 + a * 0.92
            z1 = z0 + 0.92
            yo = roof - 0.76
            y0 = yo - 1.19 * sin(a * 3.14159 / 5)
            y1 = yo - 1.19 * sin((a + 1) * 3.14159 / 5)
            sail(
                w,
                (x - 0.39, y0, z0),
                (x + 0.39, y0, z0),
                (x + 0.39, y1, z1),
                (x - 0.39, y1, z1),
                "fabric" if j % 2 == 0 else "trim",
            )


def shrine(w):
    for x, z in ((-5.7, 2.8), (5.7, -2.8)):
        w.disk("Root bed", x, 0.17, z, 1.05, 0.34, "slate", 9, True)
        for j in range(5):
            a = j * tau / 5
            low = (x + cos(a) * 0.66, 0.32, z + sin(a) * 0.66)
            mid = (x + cos(a + 0.65) * 0.53, 1.73, z + sin(a + 0.65) * 0.53)
            top = (x, 2.61, z)
            w.stem("Braided trunk", low, mid, 0.18, 0.13, "pillar", 6, True)
            w.stem("Seed cage", mid, top, 0.13, 0.08, "pillar", 6)
        w.stem("Seed lantern", (x, 1.13, z), (x, 1.62, z), 0.11, 0.37, "light", 7)
        w.stem("Seed lantern", (x, 1.62, z), (x, 2.05, z), 0.37, 0.10, "trim", 7)


def furnace(w):
    for x, z in ((-5.7, 2.9), (5.7, -2.9)):
        for y0, y1, r0, r1 in (
            (0, 0.45, 1.35, 1.30),
            (0.45, 2.2, 1.30, 1.04),
            (2.2, 2.95, 1.04, 0.57),
            (2.95, 4.63, 0.57, 0.42),
        ):
            w.stem("Kiln jacket", (x, y0, z), (x, y1, z), r0, r1, "wall", 9, True)
        w.box("Hot kiln mouth", (x, 1.13, z + 1.1), (1.15, 0.85, 0.12), "light", False)
        for yy in (1.57, 2.24):
            w.disk("Furnace band", x, yy, z, 1.23 if yy < 2 else 1.09, 0.12, "metal", 9)


def lens(w, roof):
    y = 4.20
    w.ring(0, y + 0.65, 0.05, 1.67, 1.67, 0.115, "metal", 16)
    for j in range(8):
        p, q = j * tau / 8, (j + 1) * tau / 8
        a = (1.43 * cos(p), y + 0.65 + 1.43 * sin(p), 0)
        b = (1.43 * cos(q), y + 0.65 + 1.43 * sin(q), 0)
        w.face([a, b, (0, y + 0.65, 0.61)], "trim" if j % 2 else "window", (0, 0, 1))
        w.face([b, a, (0, y + 0.65, -0.61)], "trim", (0, 0, -1))
    for x in (-1.21, 1.21):
        suspend(w, x, 0, y + 1.72, roof)


def pipes(w, roof):
    for j in range(4):
        x = -2.4 + j * 1.6
        h = roof - 0.7 - 0.22 * (j % 2)
        reach = 1.42 + 0.28 * j
        pin(w, (x, h, -3), (x, h, reach), 0.15, "metal")
        pin(w, (x, h, reach), (x, h - 1.15, reach), 0.16, "metal")
        w.stem(
            "Flared bellmouth",
            (x, h - 1.08, reach),
            (x, h - 1.57, reach),
            0.18,
            0.40,
            "trim",
            8,
        )
        for z in (-2.71, 0.85):
            suspend(w, x, z, h, roof)


def hourglass(w, roof):
    y = 3.48
    w.disk("Lower turning", 0, y, 0, 1.13, 0.25, "metal", 10)
    w.stem("Lower retort", (0, y + 0.14, 0), (0, y + 1.28, 0), 0.9, 0.14, "trim", 9)
    w.stem("Upper retort", (0, y + 1.28, 0), (0, y + 2.48, 0), 0.14, 0.93, "light", 9)
    w.disk("Upper turning", 0, y + 2.57, 0, 1.15, 0.23, "metal", 10)
    for j in range(4):
        a = j * tau / 4
        px, pz = cos(a), sin(a)
        pin(w, (px, y + 0.1, pz), (px, y + 2.47, pz), 0.074, "metal")
        suspend(w, px, pz, y + 2.68, roof)


def orrery(w, roof, variant):
    y = roof - 2.06

    def orbit(t, radius, tilt):
        return (
            radius * cos(t),
            y + 0.35 * tilt * sin(t) + 0.2 * cos(t),
            radius * sin(t),
        )

    for j in range(3):
        rad = 1.24 + j * 0.69
        for k in range(18):
            a = k * tau / 18
            b = (k + 1) * tau / 18

            pin(
                w,
                orbit(a, rad, j - 1),
                orbit(b, rad, j - 1),
                0.065,
                "metal" if j != 1 else "trim",
            )
        x, yy, z = orbit(j * 2.19 + 0.51, rad, j - 1)
        w.stem("Orbiting globe", (x, yy - 0.32, z), (x, yy, z), 0.14, 0.35, "trim", 8)
        w.stem("Orbiting globe", (x, yy, z), (x, yy + 0.32, z), 0.35, 0.13, "light", 8)
    for x, z in ((-1.6, -2.04), (1.6, -2.04), (0, 2.56)):
        suspend(w, x, z, y + 0.1, roof)
    w.stem("Central lantern", (0, y - 0.43, 0), (0, y, 0), 0.22, 0.47, "light", 10)
    w.stem("Central lantern", (0, y, 0), (0, y + 0.43, 0), 0.47, 0.22, "metal", 10)


def transit(w):
    for x, z in ((-5.4, 2.45), (5.4, -3.22)):
        for j in range(3):
            a = j * tau / 3
            pin(
                w,
                (x + 1.03 * cos(a), 0.04, z + 1.03 * sin(a)),
                (x, 2.2, z),
                0.13,
                "pillar",
            )
        w.block((x, 0.99, z), (1.64, 1.98, 1.64))
        a = (x - 0.52, 1.96, z - 0.24)
        b = (x + 1.06, 3.11, z + 0.71)
        w.stem("Sighting tube", a, b, 0.23, 0.48, "metal", 12)
        w.stem(
            "Optical lens",
            b,
            (b[0] + 0.12, b[1] + 0.075, b[2] + 0.074),
            0.44,
            0.44,
            "trim",
            12,
        )


def ice(w, roof):
    for k in range(2):
        z = -2.1 + 4.2 * k
        pin(w, (-3.65, roof - 0.75, z), (3.65, roof - 0.75, z), 0.15, "metal")
        for x in (-3.35, 3.35):
            suspend(w, x, z, roof - 0.74, roof)
        for j in range(11):
            x = -3.25 + j * 0.65
            h = 0.74 + 0.33 * ((j * 5 + 3 * k) % 5 if k else (j * 7) % 5)
            w.stem(
                "Ice instrument",
                (x, roof - 0.87, z),
                (x + 0.11, roof - 0.87 - h, z + 0.07),
                0.26,
                0.016,
                "window" if j % 3 == 0 else "trim",
                6,
            )


def almanac(w, roof):
    for k in (-1, 1):
        x = k * 5.65
        z = k * 2.6
        w.box("Cabinet carcase", (x, 1.47, z), (2.18, 2.94, 1.24), "door")
        for i in range(3):
            for j in range(3):
                w.box(
                    "Map drawer",
                    (x + (i - 1) * 0.65, 0.53 + j * 0.79, z + 0.65),
                    (0.58, 0.63, 0.08),
                    "carving" if i == 1 and j == 1 else "slate",
                    False,
                )
                w.box(
                    "Index tab",
                    (x + (i - 1) * 0.65, 0.53 + j * 0.79, z + 0.72),
                    (0.17, 0.08, 0.055),
                    "metal",
                    False,
                )


def furnish(w, r, v, roof):
    if r == 0:
        [
            lambda: keel(w, roof),
            lambda: cistern(w),
            lambda: shipbell(w, roof),
            lambda: relief(w),
        ][v]()
    if r == 1:
        [
            lambda: canopy(w, roof, v),
            lambda: herbarium(w, roof),
            lambda: warp(w, roof),
            lambda: shrine(w),
        ][v]()
    if r == 2:
        [
            lambda: furnace(w),
            lambda: lens(w, roof),
            lambda: pipes(w, roof),
            lambda: hourglass(w, roof),
        ][v]()
    if r == 3:
        [
            lambda: orrery(w, roof, v),
            lambda: transit(w),
            lambda: ice(w, roof),
            lambda: almanac(w, roof),
        ][v]()
