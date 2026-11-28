"""Cut the road, wet banks and grass into one triangulated, walkable land surface."""

import itertools
import math

from atlas import texel
from mathutils import Vector

SITES = ((-32, 39), (32, 37), (-48, 1), (48, -2), (-30, -43), (30, -44))
SOUTH = (0, 62)
NORTH = (0, -62)
LIMIT = 72
STEP = 3


def distance_segment(p, a, b):
    dx = b[0] - a[0]
    dz = b[1] - a[1]
    q = min(1, max(0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dz) / (dx * dx + dz * dz)))
    return math.hypot(p[0] - a[0] - dx * q, p[1] - a[1] - dz * q)


class SurveyLand:
    def __init__(self, r):
        self.r = r
        # Nodes on the two ascent routes, bisecting path, and five cross-contour shortcuts.
        bend = (-1, 1, 0.7, -0.9)[r]
        a = (5 * bend, 45)
        b = (-4 * bend, 25)
        c = (6 * bend, 3)
        d = (-7 * bend, -20)
        e = (3 * bend, -45)
        paths = [
            (SOUTH, a, b, c, d, e, NORTH),
            (
                a,
                (-16, 47),
                SITES[0],
                (-42, 23),
                SITES[2],
                (-45, -17),
                (-36, -29),
                SITES[4],
                (-16, -54),
                NORTH,
            ),
            (
                a,
                (21, 45),
                SITES[1],
                (43, 23),
                SITES[3],
                (42, -22),
                SITES[5],
                (17, -53),
                NORTH,
            ),
            (SITES[0], (-19, 31), b, (18, 31), SITES[1]),
            (SITES[2], (-28, 7), c, (27, 2), SITES[3]),
            (SITES[4], (-20, -31), d, (15, -29), SITES[5]),
        ]
        self.segments = [(u, v) for path in paths for u, v in itertools.pairwise(path)]
        self.grid = {}
        for iz in range(-LIMIT, LIMIT + 1, STEP):
            for ix in range(-LIMIT, LIMIT + 1, STEP):
                self.grid[ix, iz] = (
                    ix,
                    self.grade(ix, iz),
                    iz,
                    self.path(ix, iz) - 2.45,
                    self.water(ix, iz),
                )

    def path(self, x, z):
        return min(distance_segment((x, z), a, b) for a, b in self.segments)

    def water(self, x, z):
        # Salt creek, shaded woodland brook, basalt fissure, and a glacial runnel.
        centre = (
            (-17, -21, 21, 22)[self.r]
            + 5 * math.sin(z * 0.047 + self.r * 0.6)
            + 3.4 * math.cos(z * 0.091)
        )
        margin = max(0, (abs(z) - 51) / 9)
        stripe = abs(x - centre) - (3.25, 2.3, 2.05, 2.4)[self.r] + margin**2 * 7
        local = 80
        if self.r == 0:
            local = math.hypot((x - 32) * 0.76, (z - 34.5) * 1.48) - 4.2
        if self.r == 1:
            local = math.hypot((x + 32) * 0.87, (z - 36.4) * 1.18) - 3.3
        if self.r == 2:
            local = max(abs(x + 48 + 0.35 * math.sin(z)) - 0.95, abs(z + 1.6) - 6.0)
        return min(stripe, local)

    def hills(self, x, z):
        g = lambda cx, cz, w: math.exp(-((x - cx) ** 2 + (z - cz) ** 2) / (w * w))
        r = self.r
        if r == 0:
            h = (
                3.55
                + 7.8 * g(52, -3, 29)
                + 5.6 * g(-42, -42, 27)
                + 1.2 * math.sin(z * 0.044)
            )
        if r == 1:
            h = (
                5.3
                + 7.9 * g(-34, 16, 26)
                + 6.4 * g(26, -45, 31)
                + 1.55 * math.sin(x * 0.053 + z * 0.042)
            )
        if r == 2:
            h = (
                3.4
                + 8.5 * g(-46, -22, 30)
                + 10 * g(35, -37, 31)
                + 4.5 * g(5, 50, 28)
                + 1.1 * math.sin(z * 0.085)
            )
        if r == 3:
            h = (
                7.2
                + 11 * g(-47, -9, 31)
                + 8 * g(35, -48, 33)
                - 2.55 * math.cos(x * 0.04 + z * 0.041)
            )
        h += 0.56 * math.cos(0.09 * z + 0.042 * x) + 0.43 * math.sin(
            0.073 * x + 0.06 * z
        )
        h -= 1.1 * math.exp(-(max(0, self.water(x, z)) ** 2) / 35)
        return h

    def grade(self, x, z):
        h = self.hills(x, z)
        # Stable benches are broad enough to support the entire mill, crane and observatory.
        for sx, sz in (*SITES, SOUTH, NORTH):
            d = math.hypot(x - sx, z - (sz - 1.0))
            t = min(1, max(0, (d - 6.2) / 7.8))
            t = t * t * (3 - 2 * t)
            if t < 1:
                h = t * h + (1 - t) * self.hills(sx, sz - 1)
        edge = max(abs(x), abs(z))
        side = min(1, (abs(x) + 1) / 12) if abs(z) > abs(x) else 1
        h += (
            side
            * (max(0, edge - 60) / 12) ** 2
            * (13 + 3 * math.cos(x * 0.16 + z * 0.09))
        )
        return h

    def floor(self, x, z):
        # Exact triangle interpolation, also used for every anchor, tree and rail base.
        ix = min(
            LIMIT - STEP, max(-LIMIT, math.floor((x + LIMIT) / STEP) * STEP - LIMIT)
        )
        iz = min(
            LIMIT - STEP, max(-LIMIT, math.floor((z + LIMIT) / STEP) * STEP - LIMIT)
        )
        u = (x - ix) / STEP
        v = (z - iz) / STEP
        a = self.grid[ix, iz][1]
        b = self.grid[ix + STEP, iz][1]
        c = self.grid[ix, iz + STEP][1]
        d = self.grid[ix + STEP, iz + STEP][1]
        if u >= v:
            return a + (b - a) * u + (d - b) * v
        return a + (d - c) * u + (c - a) * v


def split(poly, idx, cut):
    if not poly:
        return [], []
    left = []
    right = []
    prev = poly[-1]
    last = prev[idx] <= cut
    for p in poly:
        new = p[idx] <= cut
        if last != new:
            w = (cut - prev[idx]) / (p[idx] - prev[idx])
            pt = tuple(a + w * (b - a) for a, b in zip(prev, p))
            left.append(pt)
            right.append(pt)
        (left if new else right).append(p)
        prev = p
        last = new
    return left, right


def field_uv(region, tile, x, z, p):
    u, v = (p[0] - x) / STEP, (p[2] - z) / STEP
    return texel(
        region, tile, 1 - u if (x // STEP) % 2 else u, v if (z // STEP) % 2 else 1 - v
    )


def terrain(w, land):
    w.group = "Single walkable ground"
    r = land.r
    for z in range(-LIMIT, LIMIT, STEP):
        for x in range(-LIMIT, LIMIT, STEP):
            a, b, c, d = [
                land.grid[x + dx, z + dz]
                for dx, dz in ((0, 0), (STEP, 0), (0, STEP), (STEP, STEP))
            ]
            for tri in ([a, d, b], [a, c, d]):
                pts = [p[:3] for p in tri]
                normal = (
                    (Vector(pts[1]) - Vector(pts[0]))
                    .cross(Vector(pts[2]) - Vector(pts[0]))
                    .normalized()
                )
                w.solid.append(tuple(pts))
                track, out = split(tri, 3, 0)
                edge, grass = split(out, 3, 1.05)
                water, grass = split(grass, 4, 0)
                shore, grass = split(grass, 4, 1.1)
                # Keep brine under the ferry, a millpond at the wheel, and a glowing
                # seam beneath the Lantern Bridge. Their road skirts the basin.
                sx, sz = SITES[(1, 0, 2, 0)[r]]
                if r != 3 and math.hypot(x - sx, z - (sz - 2.6)) < 8.5:
                    pond, track = split(track, 4, 0)
                    wet, edge = split(edge, 4, 0)
                else:
                    pond, wet = [], []
                patches = (
                    (pond, "water"),
                    (wet, "water"),
                    (track, "stonework" if min(p[4] for p in tri) < -1.2 else "track"),
                    (edge, "verge"),
                    (shore, "marsh"),
                    (water, "water"),
                    (grass, "crag" if normal.y < 0.84 else "turf"),
                )
                for poly, tile in patches:
                    if len(poly) < 3:
                        continue

                    # Mirroring the tile across each shared edge keeps the field continuous.
                    # Regional vegetation casts long baked shadows which break up this detail.
                    uv = [field_uv(w.region, tile, x, z, p) for p in poly]
                    w.groups[w.group].append(([p[:3] for p in poly], uv, normal, tile))
    # The hard boundary follows the last terrain strip. Its height exceeds the ridge crest.
    for k in range(4):
        w.frame = k
        w.block((0, 28, -71.4), (144, 62, 1.2))
    w.frame = 0


def backdrop(w, r):
    w.group = "Painted horizon"
    # Full 360-degree horizon and zenith, including behind the two gates.
    n = 56
    for j in range(n):
        a, b = math.tau * j / n, math.tau * (j + 1) / n
        for (radius, y, v), (rr, yy, vv) in zip(
            ((185, -28, 1), (182, 24, 0.77), (145, 110, 0.12)),
            ((182, 24, 0.77), (145, 110, 0.12), (0.01, 154, 0.005)),
        ):
            pts = [
                (radius * math.cos(a), y, radius * math.sin(a)),
                (radius * math.cos(b), y, radius * math.sin(b)),
                (rr * math.cos(b), yy, rr * math.sin(b)),
                (rr * math.cos(a), yy, rr * math.sin(a)),
            ]
            uv = [
                ((j + u) / n, 1 - (512 + r * 128 + 1.5 + 92 * val) / 1024)
                for u, val in ((0, v), (1, v), (1, vv), (0, vv))
            ]
            normal = (
                (Vector(pts[1]) - Vector(pts[0]))
                .cross(Vector(pts[2]) - Vector(pts[0]))
                .normalized()
            )
            if normal.dot(Vector((-math.cos(a), 0.0, -math.sin(a)))) < 0:
                pts.reverse()
                uv.reverse()
                normal.negate()
            w.groups[w.group].append((pts, uv, normal, "sky"))
    w.group = "Outlying ridges"
    n = 64
    for j in range(n):
        a, b = j * math.tau / n, (j + 1) * math.tau / n

        def ring(ang, level):
            edge = 73.5 / max(abs(math.sin(ang)), abs(math.cos(ang)))
            radius = edge + (-0.3, 8, 20, 46)[level]
            h = (
                (6, 24, 28, 9)[level]
                + (3.6, 5.2, 9.6, 4.3)[level] * math.sin(7 * ang + r)
                + 4 * math.cos(11 * ang + level * 0.5)
            )
            return (radius * math.cos(ang), h, radius * math.sin(ang))

        for i in range(3):
            poly = [ring(a, i), ring(b, i), ring(b, i + 1), ring(a, i + 1)]
            w.face(poly[:3], "crest" if r == 3 and i == 1 else "crag", (0, 1, 0))
            w.face(
                [poly[0], poly[2], poly[3]],
                "crest" if r == 3 and i == 1 else "crag",
                (0, 1, 0),
            )
