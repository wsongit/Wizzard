"""Open-air survey landmarks. Coordinates are relative to the bench under each site."""

import itertools
from math import cos, pi, sin, tau

from mathutils import Vector


class Site:
    def __init__(self, w, x, y, z):
        self.w = w
        self.o = Vector((x, y, z))

    def v(self, p):
        return tuple(self.o + Vector(p))

    def block(self, label, p, s, ink, hard=True):
        self.w.box(label, self.v(p), s, ink, hard)

    def pole(self, a, b, r0, r1, ink, n=7, hard=False):
        self.w.stem("Joinery", self.v(a), self.v(b), r0, r1, ink, n, hard)

    def rod(self, a, b, rad, ink, hard=False):
        self.pole(a, b, rad, rad, ink, 7, hard)

    def drum(self, p, rad, h, ink, n=10, hard=False):
        self.w.disk("Turning", *self.v(p), rad, h, ink, n, hard)

    def ring(self, p, rx, ry, width, ink, n=13):
        self.w.ring(*self.v(p), rx, ry, width, ink, n)

    def face(self, points, ink, normal=None):
        self.w.face([self.v(p) for p in points], ink, normal)

    def cloth(self, pts, ink):
        self.face(pts, ink)
        self.face(list(reversed(pts)), ink)

    def hoops(self, parts, x, z, k=12, hard=True):
        for (a, h, ink), (b, hh, _) in itertools.pairwise(parts):
            self.pole((x, h, z), (x, hh, z), a, b, ink, k, hard)

    def board(self, r, j, x, y, z):
        self.block("Signboard", (x, y, z), (2.21, 0.63, 0.13), "door", False)
        pts = [
            self.v(q)
            for q in [
                (x - 1.03, y - 0.25, z + 0.07),
                (x + 1.03, y - 0.25, z + 0.07),
                (x + 1.03, y + 0.25, z + 0.07),
                (x - 1.03, y + 0.25, z + 0.07),
            ]
        ]
        uv = [
            (
                (128 * j + 3.5 + 121 * u) / 1024,
                1 - (512 + r * 128 + 99 + 26 * (1 - v)) / 1024,
            )
            for u, v in ((0, 0), (1, 0), (1, 1), (0, 1))
        ]
        self.w.groups[self.w.group].append((pts, uv, Vector((0, 0, 1)), "window"))


def lantern(s, x, y, z):
    s.pole((x, y - 0.45, z), (x, y - 0.19, z), 0.17, 0.41, "metal", 6)
    s.pole((x, y - 0.18, z), (x, y + 0.24, z), 0.33, 0.34, "light", 6)
    s.pole((x, y + 0.24, z), (x, y + 0.51, z), 0.42, 0.09, "metal", 6)


def wheel(s, x, y, z, r):
    s.ring((x, y, z), r, r, 0.125, "door", 14)
    for i in range(8):
        a = i * pi / 8
        dx, dz = r * cos(a), r * sin(a)
        s.rod((x - dx, y - dz, z), (x + dx, y + dz, z), 0.079, "metal")
    s.pole((x, y, z - 0.65), (x, y, z + 0.45), 0.19, 0.19, "metal", 8)


def hull(s):
    rows = [
        (-3.4, 0.03, 0.84),
        (-2.2, 0.91, 0.13),
        (-0.4, 1.13, 0.01),
        (1.7, 1.04, 0.06),
        (3.16, 0.21, 0.49),
    ]
    for (x, a, h), (xx, b, hh) in itertools.pairwise(rows):
        for t in (-1, 1):
            s.face(
                [
                    (x, h, t * a * 0.10),
                    (xx, hh, t * b * 0.10),
                    (xx, hh + 0.90, t * b),
                    (x, h + 0.9, t * a),
                ],
                "door",
                (0, -0.3, t),
            )
            s.rod((x, h + 0.89, t * a), (xx, hh + 0.89, t * b), 0.072, "metal")
    for x, a, h in rows[1:-1]:
        s.block("Thwart", (x, h + 0.71, 0), (0.29, 0.19, a * 1.72), "bark")
    s.w.block(s.v((0, 0.38, 0)), (5.3, 0.76, 1.6))


def coast(s, j):
    if j == 0:
        for x in (-2.35, 2.35):
            for z in (-1.13, 1.13):
                s.pole((x, -0.12, z), (x, 2.78, 0), 0.14, 0.11, "bark", 7, True)
        s.rod((-2.65, 2.71, 0), (2.65, 2.71, 0), 0.14, "door")
        for i in range(9):
            x = -1.93 + i * 0.47
            ht = 1.65 + (i % 3) * 0.19
            s.rod((x, 2.73, 0), (x, ht, 0), 0.024, "reed")
            s.cloth(
                [
                    (x, ht, 0),
                    (x - 0.17, ht - 0.26, 0),
                    (x - 0.07, ht - 0.65, 0),
                    (x - 0.16, ht - 0.83, 0),
                    (x + 0.16, ht - 0.81, 0),
                    (x + 0.06, ht - 0.64, 0),
                    (x + 0.13, ht - 0.25, 0),
                ],
                "crest",
            )
    elif j == 1:
        hull(s)
        s.rod((-0.51, 0.20, 0), (-0.58, 5.25, 0), 0.105, "bark")
        s.cloth([(-0.56, 4.92, 0), (-2.35, 2.08, 0.18), (-0.55, 1.73, 0)], "flag")
        s.cloth([(-0.42, 4.38, 0), (2.33, 2.34, -0.21), (-0.42, 1.95, 0)], "flag")
        s.rod((-0.52, 2.04, 0), (2.38, 2.34, -0.21), 0.067, "door")
    elif j == 2:
        for i in range(9):
            x = (i - 4) * 0.64
            z = 0.63 - abs(i - 4) * 0.49
            h = 1.5 + 0.17 * (i % 3)
            s.pole((x, -0.1, z), (x + 0.10, h, z), 0.105, 0.075, "bark", 6, True)
            if i:
                xx = x - 0.64
                zz = 0.63 - abs(i - 5) * 0.49
                for y in (0.43, 0.81, 1.17):
                    s.rod((xx, y, zz), (x, y + 0.07, z), 0.048, "reed")
    elif j == 3:
        s.hoops(
            [
                (1.9, -0.15, "stonework"),
                (1.7, 1.1, "crest"),
                (1.03, 5.1, "crest"),
                (1.27, 5.32, "metal"),
                (1.2, 5.65, "slate"),
                (0.77, 5.7, "slate"),
            ],
            0,
            0,
            10,
        )
        s.pole((0, 5.68, 0), (0, 6.79, 0), 0.79, 0.81, "light", 8)
        s.pole((0, 6.78, 0), (0, 7.65, 0), 1.22, 0.09, "clay", 8)
    elif j == 4:
        for x, z in ((-1.72, 0), (1.46, 0.30), (0, -1.36)):
            s.block("Evaporation bed", (x, 0.19, z), (2.45, 0.38, 1.73), "stonework")
            s.block("Brine", (x, 0.39, z), (2.18, 0.04, 1.51), "water", False)
            s.pole(
                (x, 0.42, z),
                (x + 0.17, 1.35 + (z < 0) * 0.83, z),
                0.75,
                0.08,
                "crest",
                8,
                True,
            )
    else:
        for t in (-1, 1):
            s.pole((t * 1.6, 0, 0), (t * 1.18, 3.24, 0), 0.56, 0.34, "crag", 7, True)
            s.pole((t * 1.18, 3.18, 0), (t * 0.41, 4.55, 0), 0.35, 0.11, "crest", 6)
        s.rod((-1.38, 3.36, 0), (1.38, 3.36, 0), 0.17, "door")
        s.rod((0, 3.37, 0), (0, 2.67, 0), 0.13, "metal")
        s.hoops(
            [
                (1.02, 1.05, "metal"),
                (1.05, 1.23, "metal"),
                (0.66, 1.83, "metal"),
                (0.48, 2.52, "trim"),
                (0.21, 2.73, "metal"),
            ],
            0,
            0,
            12,
            False,
        )
        s.drum((0, 0.93, 0), 0.16, 0.43, "metal")


def foliage(s, x, y, z, size):
    for j in range(9):
        a = j * tau / 9
        b = (j + 1) * tau / 9
        ra = size * (0.92 + 0.15 * cos(j * 2.3))
        rb = size * (0.92 + 0.15 * cos((j + 1) % 9 * 2.3))
        p = (x + ra * cos(a), y, z + ra * sin(a))
        q = (x + rb * cos(b), y, z + rb * sin(b))
        s.face([p, q, (x + 0.14, y + size * 0.72, z)], "canopy", (cos(a), 0.8, sin(a)))
        s.face(
            [q, p, (x - 0.16, y - size * 0.39, z + 0.18)],
            "canopy",
            (cos(a), -0.7, sin(a)),
        )


def wood(s, j):
    if j == 0:
        wheel(s, 0, 2.0, 0.86, 1.77)
        for x in (-2.05, 2.05):
            s.block("Wheel cheek", (x, 1.24, 0), (0.35, 2.48, 0.64), "bark")
        s.block("Water race", (0, 3.55, -0.28), (5.95, 0.34, 0.95), "door")
        for z in (-0.72, 0.16):
            s.block("Flume side", (0, 3.79, z), (5.95, 0.53, 0.17), "bark")
        s.w.block(s.v((0, 1.91, 0.86)), (3.85, 3.65, 0.43))
    elif j == 1:
        for hand in (-1, 1):
            s.pole(
                (hand * 0.53, -0.16, 0),
                (hand * 1.25, 3.14, 0),
                0.72,
                0.53,
                "bark",
                9,
                True,
            )
            s.pole(
                (hand * 1.25, 3.14, 0),
                (hand * 2.02, 5.54, -0.34),
                0.53,
                0.22,
                "bark",
                8,
            )
            foliage(s, hand * 2.12, 5.68, -0.38, 1.87)
            foliage(s, hand * 0.92, 5.87, 0.43, 1.30)
        for y in (2.36, 2.65):
            s.rod((-1.16, y, 0), (1.16, y + 0.18, 0), 0.075, "reed")
    elif j == 2:
        s.hoops(
            [
                (2.05, 0, "crag"),
                (2.1, 0.65, "clay"),
                (1.47, 2.13, "clay"),
                (0.64, 2.92, "earth"),
                (0.46, 3.42, "slate"),
            ],
            0,
            0,
        )
        s.block("Kiln arch", (0, 0.96, 1.82), (1.32, 1.22, 0.31), "pillar", False)
        s.block("Coals", (0, 0.85, 1.998), (0.96, 0.83, 0.08), "light", False)
    elif j == 3:
        for x in (-1.31, 1.31):
            for z in (-1.11, 1.11):
                s.pole((x, -0.16, z), (x, 2.69, z), 0.14, 0.16, "bark", 8, True)
        s.block("Open loft", (0, 2.67, 0), (3.46, 0.31, 3.0), "door")
        s.rod((0, 2.85, 0), (1.32, 5.12, 0), 0.052, "reed")
        s.rod((1.32, 5.12, 0), (2.64, 7.43, -0.38), 0.028, "reed")
        p = [
            (2.3, 8.12, -0.41),
            (3.55, 7.59, -0.45),
            (2.83, 6.15, -0.4),
            (1.51, 7.52, -0.26),
        ]
        s.cloth(p, "flag")
        s.rod(p[0], p[2], 0.045, "bark")
    elif j == 4:
        for cx, cy in ((-1.11, 1.64), (1.11, 1.64), (0, 3.56)):
            for k in range(6):
                a = tau * (k + 0.5) / 6
                b = tau * (k + 1.5) / 6
                s.rod(
                    (cx + 1.28 * cos(a), cy + 1.28 * sin(a), 0),
                    (cx + 1.28 * cos(b), cy + 1.28 * sin(b), 0),
                    0.18,
                    "reed",
                    True,
                )
    else:
        base = (0, 0.02, 0)
        s.pole(base, (0, 2.61, 0), 0.19, 0.18, "crest", 8, True)
        last = (0, 2.57, 0)
        for k in range(15):
            a = pi + k * 0.35
            rad = 1.08 - k * 0.052
            q = (1.08 + rad * cos(a), 2.57 - rad * sin(a), 0)
            s.rod(last, q, 0.13, "crest")
            last = q
        for k in range(5):
            s.pole(
                (0, 0.73 + k * 0.37, 0),
                ((-1) ** k * (1.25 - 0.13 * k), 1.24 + k * 0.37, 0.03),
                0.19,
                0.026,
                "crest",
                5,
            )


def glass(s, j):
    if j == 0:
        s.hoops(
            [
                (2.16, 0, "crag"),
                (1.87, 1.28, "clay"),
                (1.43, 2.74, "clay"),
                (0.73, 3.28, "metal"),
                (0.63, 4.54, "metal"),
            ],
            0,
            0,
            10,
        )
        s.block("Mouth frame", (0, 1.24, 1.65), (2.05, 1.72, 0.49), "metal", False)
        s.block("Copper mouth", (0, 1.17, 1.93), (1.56, 1.24, 0.092), "light", False)
    elif j == 1:
        for k in range(7):
            a = k * tau / 7
            x = 1.25 * cos(a)
            z = 1.17 * sin(a)
            h = 1.93 + 0.51 * (k % 3)
            s.pole((x, 0.02, z), (x * 1.25, h, z * 1.25), 0.48, 0.31, "trim", 5, True)
            s.pole(
                (x * 1.25, h, z * 1.25),
                (x * 1.42, h + 0.78, z * 1.42),
                0.31,
                0.02,
                "crest",
                5,
            )
        s.pole((0, 0.02, 0), (0, 5.18, 0), 0.25, 0.11, "metal", 8, True)
        s.ring((0, 4.08, 0), 0.66, 0.98, 0.09, "metal")
    elif j == 2:
        # A mostly level humpback allows a tracked runner to cross from either abutment.
        for i in range(7):
            x = (i - 3) * 0.82
            h = 0.15 + 0.53 * (1 - abs(i - 3) / 3)
            s.block("Bridge course", (x, h / 2, 0), (0.82, h, 2.1), "stonework")
            if i % 2 == 0:
                for z in (-1, 1):
                    s.block(
                        "Parapet post", (x, h + 0.47, z), (0.24, 0.94, 0.24), "slate"
                    )
        for x in (-2.45, 2.45):
            lantern(s, x, 1.47, -1.00)
    elif j == 3:
        s.drum((0, 0.23, 0), 1.39, 0.46, "slate", 10, True)
        s.pole((0, 0.44, 0), (0, 4.48, 0), 0.36, 0.25, "door", 7, True)
        s.rod((-2.53, 3.76, 0), (3.03, 4.65, 0), 0.18, "metal")
        s.rod((0, 1.91, 0), (2.17, 4.47, 0), 0.15, "bark")
        for k in range(6):
            x = -2.26 + 0.53 * k
            h = 3.8 + (x + 2.53) * 0.16
            s.rod((x, h, 0), (x, h - 1.0 - 0.12 * (k % 3), 0), 0.049, "reed")
            s.pole(
                (x, h - 1.32 - 0.12 * (k % 3), 0),
                (x, h - 0.94 - 0.12 * (k % 3), 0),
                0.19,
                0.14,
                "metal",
                6,
            )
    elif j == 4:
        s.drum((0, 0.31, 0), 1.73, 0.62, "crag", 9, True)
        s.hoops(
            [
                (0.85, 0.62, "trim"),
                (1.22, 1.14, "trim"),
                (1.19, 2.32, "window"),
                (0.47, 3.01, "trim"),
                (0.42, 3.77, "metal"),
                (0.56, 3.84, "metal"),
            ],
            0,
            0,
            9,
        )
    else:
        for x in (-0.88, 0.88):
            s.pole((x, -0.1, 0), (x, 1.85, 0), 0.25, 0.19, "door", 7, True)
        s.ring((0, 3.03, 0), 1.65, 1.65, 0.17, "metal", 16)
        s.pole((0, 3.03, -0.15), (0, 3.03, 0.10), 1.30, 1.30, "slate", 16)
        s.rod((-1.63, 3.03, 0), (1.63, 3.03, 0), 0.063, "metal")


def snow(s, j):
    if j == 0:
        s.pole((0, -0.11, 0), (0, 4.20, 0), 0.28, 0.19, "bark", 8, True)
        for k in range(4):
            h = 2.16 + 0.48 * k
            sign = (-1) ** k
            s.rod((0, h, 0), (sign * 1.42, h + 0.11, -0.15), 0.061, "door")
            s.cloth(
                [
                    (0, h - 0.06, 0.01),
                    (sign * 1.37, h + 0.04, -0.12),
                    (sign * 1.67, h - 0.38, -0.22),
                    (sign * 0.42, h - 0.48, 0.07),
                ],
                "flag",
            )
    elif j == 1:
        for x in (-1.87, 1.87):
            for z in (-1.43, 1.43):
                s.pole((x, -0.13, z), (x, 2.86, z), 0.17, 0.13, "bark", 7, True)
        for k in (-1, 1):
            s.cloth(
                [
                    (-2.25, 2.68, k * 1.84),
                    (2.25, 2.68, k * 1.84),
                    (2.25, 3.82, 0),
                    (-2.25, 3.82, 0),
                ],
                "crest",
            )
        s.rod((-1.85, 2.78, 0), (1.85, 2.78, 0), 0.119, "door")
        s.rod((0, 2.79, 0), (0, 1.69, 0), 0.038, "metal")
        s.hoops(
            [
                (0.26, 0.83, "metal"),
                (0.61, 0.95, "metal"),
                (0.68, 1.37, "metal"),
                (0.46, 1.66, "metal"),
                (0.28, 1.69, "metal"),
            ],
            0,
            0,
            9,
            False,
        )
    elif j == 2:
        for k in range(9):
            h = 0.16 * (k + 1)
            s.block("Stair", (0, h / 2, 2.55 - 0.64 * k), (2.56, h, 0.64), "crest")
        s.block("Landing", (0, 0.72, -3.03), (3.18, 1.44, 1.56), "stonework")
        s.pole((0, 1.44, -3), (0, 4.71, -3), 0.19, 0.105, "metal", 8, True)
        s.ring((0, 4.44, -3), 0.47, 0.47, 0.073, "crest")
    elif j == 3:
        for k in range(3):
            a = k * tau / 3
            s.pole(
                (1.49 * cos(a), -0.08, 1.49 * sin(a)),
                (0, 2.49, 0),
                0.16,
                0.12,
                "door",
                7,
                True,
            )
        a = (-0.96, 2.24, -0.3)
        b = (1.84, 3.61, 0.3)
        s.pole(a, b, 0.32, 0.54, "metal", 10)
        s.pole(b, (2.00, 3.72, 0.36), 0.49, 0.49, "window", 10)
    elif j == 4:
        for x in (-1.35, 1.35):
            s.drum((x, 0.16, 0), 0.64, 0.32, "slate", 8, True)
            s.rod((x, 0.29, 0), (x, 2.61, 0), 0.135, "metal", True)
            s.pole((x, 2.81, -0.20), (x, 2.90, 0.06), 1.0, 0.93, "metal", 12)
            s.pole((x, 2.90, 0.06), (x, 2.93, 0.12), 0.85, 0.85, "window", 12)
    else:
        # Six panes stand above an open arcade that can be walked through.
        for k in range(6):
            a = k * tau / 6
            b = (k + 1) * tau / 6
            x, z = 1.74 * cos(a), 1.74 * sin(a)
            xx, zz = 1.74 * cos(b), 1.74 * sin(b)
            s.pole((x, -0.10, z), (x, 4.72, z), 0.16, 0.13, "metal", 7, True)
            s.cloth(
                [(x, 2.58, z), (xx, 2.58, zz), (xx, 4.26, zz), (x, 4.26, z)], "light"
            )
            s.rod((x, 2.55, z), (xx, 2.55, zz), 0.12, "door")
        s.pole((0, 4.42, 0), (0, 5.73, 0), 2.19, 0.05, "slate", 6)
