"""Build Brineward Sound, the Alder Commons, the Ember March and Winterwatch Basin."""

import json
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
from atlas import DEST, REGIONS, ROOT, texel
from fields import material
from field_terrain import distance_segment, split
from mesh import Workshop
from sites import Site
from waysides import POINTS, NOTES, exhibit
from relief import DISTRICTS

LIMIT = 360
STEP = 12
REGIONAL_SITES = (
    ((-228, 204), (204, 241), (-280, 8), (276, -25), (-192, -239), (203, -226)),
    ((-192, 242), (235, 185), (-265, -31), (281, 32), (-224, -220), (168, -265)),
    ((-208, 208), (231, 236), (-289, -53), (274, -9), (-165, -252), (227, -209)),
    ((-245, 174), (172, 245), (-280, 36), (264, -48), (-206, -249), (210, -230)),
)
SOUTH = (0, 327)
NORTH = (0, -327)


def bench(site, r, n):
    # Open work buildings, with the mechanism visible and accessible from the road.
    s = site
    s.block("sill", (0, 0.18, -4), (9, 0.52, 6), "stonework")
    for x in (-3.75, 3.75):
        for z in (-6.45, -1.55):
            s.pole((x, 0, z), (x, 3.55, z), 0.22, 0.17, "bark", 7, True)
    for z in (-6.5, -1.5):
        s.block("lintel", (0, 3.55, z), (8.38, 0.34, 0.35), "door")
    for side in (-1, 1):
        p = [
            (side * 5.1, 3.28, -7.5),
            (0, 5.48, -7.5),
            (0, 5.48, -0.6),
            (side * 5.1, 3.28, -0.6),
        ]
        s.cloth(p, "roof" if n % 2 else "fabric")
    if n == 0:
        for x in (-2.6, 2.6):
            s.pole((x, 0.42, -3), (x, 2.85, -3), 0.10, 0.08, "metal")
        for k in range(7):
            x = -2.5 + k * 0.82
            s.rod((x, 2.75, -3), (x + 0.45, 1.2, -2.8), 0.035, "reed")
            s.rod((x + 0.45, 1.2, -2.8), (x + 0.82, 2.75, -3), 0.035, "fabric")
        s.block("drying rack", (0, 2.8, -3), (5.7, 0.13, 0.14), "door")
    elif n == 1:
        s.ring((0, 2.05, -2.45), 1.55, 1.55, 0.15, "metal")
        for k in range(8):
            a = k * math.tau / 8
            s.rod(
                (0, 2.05, -2.45),
                (1.44 * math.cos(a), 2.05 + 1.44 * math.sin(a), -2.45),
                0.08,
                "trim",
            )
    elif n == 2:
        for k in range(3):
            x = (k - 1) * 2.28
            s.pole((x, 0.44, -3), (x, 1.65, -3), 0.94, 0.86, "clay", 9)
            s.drum((x, 1.67, -3), 0.79, 0.04, "water", 10)
    elif n == 3:
        for x in (-2.4, 0, 2.4):
            s.block("counter", (x, 1.04, -3), (1.75, 1.2, 1.3), "door")
            s.pole((x, 1.66, -3), (x, 2.36, -3), 0.37, 0.29, "window", 6)
            s.drum((x, 2.39, -3), 0.39, 0.11, "metal", 6)
    elif n == 4:
        s.pole((-2, 0.2, -4), (-2, 4.5, -4), 0.29, 0.19, "bark", 8, True)
        s.rod((-2, 4.25, -4), (2.8, 3.55, -2.4), 0.19, "door")
        s.rod((-2, 1.7, -4), (1.65, 3.75, -2.8), 0.12, "door")
        s.rod((2.35, 3.62, -2.6), (2.35, 1.65, -2.6), 0.045, "reed")
        s.block("load", (2.35, 1.1, -2.6), (1.3, 1.0, 1.2), "carving")
    else:
        for j in range(5):
            s.block(
                "platform step",
                (0, 0.32 + j * 0.15, -1.4 - j * 0.48),
                (5.4, 0.45 + j * 0.3, 0.53),
                "pillar",
            )
        s.ring((0, 2.1, -4), 0.72, 0.84, 0.10, "metal")
    # The silhouette identifies the facility above the grass long before its plaque can be read.
    if r == 0:
        if n in (0, 5):
            for x in (-4.6, 4.6):
                s.pole((x, 0, -5), (x, 8, -5), 0.21, 0.10, "bark", 7, True)
                s.cloth([(x, 7.9, -5), (x + 2.8, 4.7, -5.5), (x, 4.5, -5)], "fabric")
        elif n in (1, 3):
            s.pole((0, 0, -9), (0, 7.8, -9), 1.25, 0.78, "stonework", 8, True)
            s.drum((0, 8.45, -9), 1.05, 1.3, "light", 8)
            s.pole((0, 9.1, -9), (0, 10, -9), 1.45, 0.08, "roof", 8)
        else:
            for a in range(4):
                s.drum((-4.9, 0.65, -8 - a * 1.7), 0.7, 1.35, "door", 9, True)
    elif r == 1:
        if n in (1, 2):
            s.ring((-5.4, 2.6, -6), 2.65, 2.65, 0.21, "door")
            for k in range(12):
                a = k * math.tau / 12
                xx = -5.4 + 2.60 * math.cos(a)
                yy = 2.7 + 2.60 * math.sin(a)
                s.rod((-5.4, 2.6, -6), (xx, yy, -6), 0.14, "bark")
                s.block("water paddle", (xx, yy, -6), (0.43, 0.36, 1.2), "door", False)
        elif n in (0, 5):
            s.pole((-4.45, 0.05, -8), (-4.45, 3.1, -8), 3.2, 0.38, "earth", 8, True)
            s.pole((-4.45, 2.7, -8), (-4.45, 4.8, -8), 0.36, 0.3, "metal", 7)
        else:
            for x in (-4, 0, 4):
                s.pole((x, 0, -10), (x, 3, -10), 0.7, 0.4, "bark", 6, True)
                for side in (-1, 1):
                    s.pole(
                        (x, 2.5, -10),
                        (x + side * 1.45, 4.5, -10),
                        0.29,
                        0.12,
                        "bark",
                        5,
                    )
                    s.pole(
                        (x + side * 1.45, 3.7, -10),
                        (x + side * 1.45, 5.7, -10),
                        1.3,
                        0.32,
                        "canopy",
                        6,
                    )
    elif r == 2:
        if n in (0, 2, 5):
            for x in (-4.4, 3.7):
                s.pole((x, -0.15, -10), (x, 3.8, -10), 2.2, 1.45, "clay", 8, True)
                s.pole((x, 3.7, -10), (x, 9.7, -10), 0.85, 0.51, "stonework", 7)
                s.block("firebox", (x, 1, -8.38), (1.04, 1.3, 0.30), "light", False)
        else:
            for j in range(4):
                x = -3.3 + j * 2.1
                s.pole((x, 0, -9), (x + 0.28, 3.8 + j % 2, -9), 0.74, 0.34, "signal", 5)
                s.pole(
                    (x + 0.28, 3.8 + j % 2, -9),
                    (x + 0.6, 5.3 + j % 2, -9),
                    0.34,
                    0.02,
                    "crest",
                    5,
                )
    else:
        if n in (1, 5):
            s.pole((0, 0, -10), (0, 6.4, -10), 1.75, 1.13, "stonework", 8, True)
            for z, rad in ((-10, 2.7), (-9.6, 1.95)):
                s.ring((0, 7.5, z), rad, rad, 0.15, "metal")
            s.rod((-1.7, 6.2, -9.2), (1.7, 8.8, -9.2), 0.18, "light")
        else:
            for x in (-3.5, 3.5):
                s.pole((x, 0, -9), (x, 7.7, -9), 0.34, 0.23, "pillar", 7, True)
            s.rod((-3.5, 7.6, -9), (3.5, 7.6, -9), 0.27, "bark")
            for x in (-1.25, 1.25):
                s.rod((x, 7.6, -9), (x, 3, -9), 0.06, "reed")
            s.block("hanging cradle", (0, 2.8, -9), (3.15, 0.4, 1.8), "door", False)
    s.pole((0, 0, 0), (0, 1.37, 0), 0.17, 0.13, "pillar", 8, True)
    s.drum((0, 1.39, 0), 0.34, 0.11, "trim", 8)
    s.drum((0, 1.48, 0), 0.21, 0.08, "light", 6)


def district(region, r, scene, paint):
    rng = random.Random(2101 + r)
    pts = REGIONAL_SITES[r]
    hubs = [SOUTH, *pts, NORTH, (0, 30), (-18, -88)]
    paths = []
    for a, b in (
        (0, 1),
        (0, 2),
        (1, 3),
        (2, 4),
        (3, 5),
        (4, 6),
        (5, 7),
        (6, 7),
        (1, 8),
        (2, 8),
        (3, 8),
        (4, 8),
        (3, 9),
        (4, 9),
        (5, 9),
        (6, 9),
        (8, 9),
    ):
        p, q = hubs[a], hubs[b]
        mid = (
            (p[0] + q[0]) / 2 + rng.randrange(-22, 23),
            (p[1] + q[1]) / 2 + rng.randrange(-18, 19),
        )
        paths.extend(((p, mid), (mid, q)))

    def hill(x, z):
        phase = r * 1.6
        h = (
            28
            + 3.8 * math.sin(x * 0.020 + phase) * math.cos(z * 0.013)
            + 5.9 * math.sin(z * 0.017 + phase)
        )
        h += 8.5 * math.cos(x * 0.009 - z * 0.007 + phase)
        h += 0.17 * max(0, max(abs(x), abs(z)) - 310)
        return h

    # All terrain vertices under a foundation share a level pad. The surrounding
    # slope eases back into the hill on the same continuous collision surface.
    levels = [(x, z - 3, hill(x, z - 3)) for x, z in (*pts, *POINTS)]

    def height(x, z):
        terrain = hill(x, z)
        for sx, sz, pad in levels:
            distance = math.hypot(x - sx, z - sz)
            if distance < 46:
                blend = max(0, (distance - 26) / 20)
                blend = blend * blend * (3 - 2 * blend)
                return pad + (terrain - pad) * blend
        return terrain

    def floor(x, z):
        x0 = math.floor(x / STEP) * STEP
        z0 = math.floor(z / STEP) * STEP
        u, v = (x - x0) / STEP, (z - z0) / STEP
        a, b, c, d = (
            height(x0 + i, z0 + j)
            for i, j in ((0, 0), (STEP, 0), (0, STEP), (STEP, STEP))
        )
        return (
            a + (b - a) * u + (d - b) * v if u >= v else a + (d - c) * u + (c - a) * v
        )

    w = Workshop(scene, region)
    w.group = "Meadows and wagon roads"

    def corner(x, z):
        return (
            x,
            height(x, z),
            z,
            min(distance_segment((x, z), p, q) for p, q in paths) - 7,
        )

    grid = {
        (x, z): corner(x, z)
        for x in range(-LIMIT, LIMIT + 1, STEP)
        for z in range(-LIMIT, LIMIT + 1, STEP)
    }
    for (x, z), a in grid.items():
        if x == LIMIT or z == LIMIT:
            continue
        b, c, d = grid[x + STEP, z], grid[x, z + STEP], grid[x + STEP, z + STEP]
        for tri in ((a, d, b), (a, c, d)):
            coords = [v[:3] for v in tri]
            w.solid.append(coords)
            normal = (
                (Vector(coords[1]) - Vector(coords[0]))
                .cross(Vector(coords[2]) - Vector(coords[0]))
                .normalized()
            )
            track, grass = split(tri, 3, 0)
            for poly, ink in (
                (track, "track"),
                (
                    grass,
                    "verge" if math.sin(z * 0.014 + x * 0.041 + r) > 0.83 else "turf",
                ),
            ):
                if len(poly) < 3:
                    continue

                def uv(p):
                    u = (p[0] - x) / STEP
                    v = (p[2] - z) / STEP
                    return texel(
                        region,
                        ink,
                        1 - u if x // STEP % 2 else u,
                        1 - v if z // STEP % 2 else v,
                    )

                w.groups[w.group].append(
                    ([p[:3] for p in poly], [uv(p) for p in poly], normal, ink)
                )
    for k in range(4):
        w.frame = k
        w.block((0, 64, -359), (720, 192, 2))
    w.frame = 0
    w.group = "Shelterbelts"
    for thicket in range((45, 85, 42, 65)[r]):
        bx, bz = rng.uniform(-345, 345), rng.uniform(-345, 345)
        for _ in range(rng.randint(3, 9)):
            x, z = bx + rng.uniform(-13, 13), bz + rng.uniform(-12, 12)
            if (
                min(math.hypot(x - p[0], z - p[1]) for p in [*hubs, *POINTS]) < 18
                or min(distance_segment((x, z), p, q) for p, q in paths) < 10
            ):
                continue
            ht = rng.uniform(3.2, 9.4)
            s = Site(w, x, floor(x, z) - 0.13, z)
            if r == 2 and thicket % 3:
                s.pole(
                    (0, -0.2, 0), (0.42, ht * 0.60, 0), ht * 0.52, 0.62, "crag", 5, True
                )
                s.pole(
                    (0, ht * 0.60 - 0.2, 0), (0.48, ht * 0.84, 0), 0.66, 0.08, "clay", 5
                )
            else:
                s.pole((0, 0, 0), (0.12, ht * 0.70, -0.08), 0.32, 0.21, "bark", 6, True)
                for j in range(2 if r == 3 else 3):
                    dx = 0 if r == 3 else (j - 1) * ht * 0.16
                    h = ht * (0.4 + 0.13 * j)
                    rad = ht * (0.35 - 0.044 * j)
                    s.pole(
                        (dx, h, 0),
                        (dx + 0.2, h + ht * 0.24, 0),
                        rad,
                        0.05 if r == 3 else rad * 0.65,
                        "crest" if r == 3 and j else "canopy",
                        6,
                    )
                    if r != 3:
                        s.pole(
                            (dx + 0.2, h + ht * 0.24, 0),
                            (dx + 0.1, h + ht * 0.37, 0),
                            rad * 0.65,
                            0.075,
                            "canopy",
                            6,
                        )
    w.group = "Roadside plants"
    plants = random.Random(101 + r)
    for a, b in paths:
        dx, dz = b[0] - a[0], b[1] - a[1]
        length = math.hypot(dx, dz)
        for m in range(7, int(length), 12):
            verge = plants.choice((-1, 1)) * plants.uniform(8.7, 11.4)
            x = a[0] + dx * m / length - dz * verge / length
            z = a[1] + dz * m / length + dx * verge / length
            if min(math.hypot(x - sx, z - sz) for sx, sz, _ in levels) < 13:
                continue
            y = floor(x, z) - 0.06
            for leaf in range(3):
                a0 = leaf * math.tau / 3 + plants.random() * 0.47
                vx, vz = math.cos(a0), math.sin(a0)
                leaf_height = plants.uniform(0.38, 0.92)
                w.face(
                    [
                        (x - vz * 0.22, y, z + vx * 0.22),
                        (x + vx * 0.57, y + leaf_height, z + vz * 0.57),
                        (x + vz * 0.22, y, z - vx * 0.22),
                    ],
                    ("reed", "canopy", "clay", "crest")[r],
                    (vx, 0.7, vz),
                )
    w.group = "Distant escarpments"
    for j in range(60):
        a = j * math.tau / 60
        b = (j + 1) * math.tau / 60

        def ridge(t):
            h = 79 + 29 * math.sin(t * 9 + r) + 12 * math.sin(t * 13 + 0.2)
            return (math.cos(t) * 538, h, math.sin(t) * 538)

        p, q = ridge(a), ridge(b)
        lo = lambda v: (v[0] * 0.91, -16, v[2] * 0.91)
        w.face([lo(p), p, q, lo(q)], "crag", (-math.cos(a), 0, -math.sin(a)))
    names = DISTRICTS[region][1]
    anchors = []
    for n, (x, z) in enumerate(pts):
        w.group = names[n]
        y = floor(x, z)
        bench(Site(w, x, y, z), r, n)
        anchors.append(dict(name=names[n], point=[x, round(y + 1.51, 3), z + 0.3]))
    for n, (x, z) in enumerate(POINTS):
        name, record = NOTES[region][n]
        w.group = name
        y = floor(x, z)
        exhibit(Site(w, x, y, z), r, n)
        anchors.append(
            dict(name=name, record=record, point=[x, round(y + 1.4, 3), z + 3.85])
        )
    for pos in (SOUTH, NORTH):
        x, z = pos
        s = Site(w, x, floor(x, z), z)
        w.group = "Road gates"
        for xx in (-2, 2):
            s.pole((xx, -0.3, 0), (xx, 4.05, 0), 0.24, 0.17, "pillar", 8, True)
        s.block("lintel", (0, 4.15, 0), (4.8, 0.45, 0.45), "metal")
    w.bake(paint)
    w.export(region + "Return", DEST)
    return dict(
        span=LIMIT * 2,
        south=[0, round(floor(*SOUTH), 3), SOUTH[1]],
        north=[0, round(floor(*NORTH), 3), NORTH[1]],
        sites=anchors,
    )


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    paint = material("Paints of the Long Return")
    maps = {}
    for r, region in enumerate(REGIONS):
        name = DISTRICTS[region][0]
        s = bpy.context.scene if not r else bpy.data.scenes.new(name)
        s.name = name
        maps[region] = district(region, r, s, paint)
    (DEST.parent / "ReturnSites.json").write_text(json.dumps(maps, indent=2) + "\n")
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(
        filepath=str(ROOT / "Blender/LongReturn.blend"), compress=True
    )


if __name__ == "__main__":
    main()
