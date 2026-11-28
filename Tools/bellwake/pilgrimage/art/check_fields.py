"""Check packaged geometry by walking connected trail cells and ray-testing each survey site."""

import json
import sys
from collections import deque
from math import sqrt
from pathlib import Path

from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from atlas import DEST, REGIONS
from field_terrain import LIMIT, STEP, SurveyLand


def tree(data, start=0, end=None):
    coords = list(zip(*[iter(data["pos"])] * 3))
    faces = list(
        zip(*[iter(data["indices"][3 * start : None if end is None else 3 * end])] * 3)
    )
    return BVHTree.FromPolygons(coords, faces, all_triangles=True)


def verify(r):
    k = REGIONS[r]
    d = json.loads((DEST / (k + "Field.json")).read_text())
    record = json.loads((DEST.parent / "SurveySites.json").read_text())[k]
    land = SurveyLand(r)
    visible = tree(d)
    solid = tree(d["collision"])
    # Terrain faces are the first collision submesh. Every walkable coordinate is read
    # back from these serialized triangles, including positions between grid vertices.
    ground = tree(d["collision"], end=2 * (2 * LIMIT // STEP) ** 2)
    fittings = tree(d["collision"], start=2 * (2 * LIMIT // STEP) ** 2)

    def at(x, z):
        point, normal, _, _ = ground.ray_cast((x, 100, z), (0, -1, 0), 120)
        assert point is not None and normal.y > 0, (k, "hole/winding", x, z)
        return point.y, normal.y

    def clear(x, z, y):
        for dx, dz in ((0.26, 0), (-0.26, 0), (0, 0.26), (0, -0.26), (0, 0)):
            if (
                fittings.ray_cast((x + dx, y + 0.06, z + dz), (0, 1, 0), 1.70)[0]
                is not None
            ):
                return False
        for dx, dz in ((1, 0), (0, 1), (-1, 0), (0, -1)):
            for dy in (0.27, 1.3):
                if fittings.ray_cast((x, y + dy, z), (dx, 0, dz), 0.27)[0] is not None:
                    return False
        return True

    targets = []
    for gate in ("south", "north"):
        x, y, z = record[gate]
        g, n = at(x, z)
        assert abs(y - g) < 0.003 and clear(x, z, g)
        targets.append((x, z))
    for m in record["sites"]:
        x, y, z = m["point"]
        ex = x
        ez = z + 1.7
        gy, n = at(ex, ez)
        assert clear(ex, ez, gy), (k, m, "overlap")
        for h in (1.65, 1.0):
            origin = Vector((ex, gy + h, ez))
            delta = Vector(m["point"]) - origin
            for mesh in (solid, visible):
                assert (
                    mesh.ray_cast(origin, delta.normalized(), delta.length - 0.14)[0]
                    is None
                ), (k, m["name"], "blocked sight")
        targets.append((ex, ez))
    reach = {}
    worst = 1
    for x in range(-66, 67):
        for z in range(-66, 67):
            if land.path(x, z) > 4.4:
                continue
            y, n = at(x, z)
            if n < 0.84 or not clear(x, z, y):
                continue
            reach[x, z] = y
            worst = min(worst, n)
    start = tuple(map(round, targets[0]))
    q = deque([start])
    dist = {start: 0.0}
    while q:
        x, z = q.popleft()
        for dx, dz in ((1, 0), (0, 1), (0, -1), (-1, 0)):
            nxt = (x + dx, z + dz)
            if nxt not in reach or nxt in dist:
                continue
            dy = reach[nxt] - reach[x, z]
            if abs(dy) > 0.52:
                continue
            if (
                fittings.ray_cast(
                    (x, reach[x, z] + 0.69, z),
                    Vector((dx, dy, dz)).normalized(),
                    sqrt(1 + dy * dy),
                )[0]
                is not None
            ):
                continue
            dist[nxt] = dist[x, z] + sqrt(1 + dy * dy)
            q.append(nxt)
    for x, z in targets:
        assert (round(x), round(z)) in dist, (k, "No connected route", x, z)
    # The physical boundary must stop the capsule to the north, south, east and west.
    for dx, dz in ((1, 0), (0, 1), (-1, 0), (0, -1)):
        for a in range(-60, 61, 10):
            x, z = 68 * dx + a * dz, 68 * dz + a * dx
            y, n = at(x, z)
            assert solid.ray_cast((x, y + 1.5, z), (dx, 0, dz), 4)[0] is not None, (
                k,
                "boundary",
                x,
                z,
            )
    print(
        k,
        len(dist),
        "connected trail cells; south to farthest landmark",
        round(max(dist[round(x), round(z)] for x, z in targets[2:])),
        "m by cardinal trail steps;",
        len(d["indices"]) // 3,
        "render triangles;",
        len(d["light"]),
        "render vertices.",
    )


for r in range(4):
    verify(r)
