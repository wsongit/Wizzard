"""Validate atlas UVs, collision winding, live door/station sightlines and traversable ground."""

import json
from collections import deque
from pathlib import Path

from mathutils import Vector
from mathutils.bvhtree import BVHTree

folder = (
    Path(__file__).resolve().parents[4] / "Assets/Resources/Bellwake/Pilgrimage/Art"
)


def triangles(data):
    p = list(zip(*[iter(data["pos"])] * 3))
    t = list(zip(*[iter(data["indices"])] * 3))
    return BVHTree.FromPolygons(p, t, all_triangles=True)


def validate(path):
    d = json.loads(path.read_text())
    region = ("coast", "wood", "glass", "snow").index(path.stem[:-1])
    assert len(d["uv"]) == 2 * len(d["light"]) and len(d["pos"]) == 3 * len(d["light"])
    assert min(d["indices"]) >= 0 and max(d["indices"]) < len(d["light"])
    uv = list(zip(*[iter(d["uv"])] * 2))
    assert all(region / 8 < (1 - v) < (region + 1) / 8 and 0 < u < 1 for u, v in uv)
    for i in range(0, len(d["indices"]), 3):
        cells = {
            (int(16 * uv[k][0]), int(16 * (1 - uv[k][1])))
            for k in d["indices"][i : i + 3]
        }
        assert len(cells) == 1, (path, i)
    collision = triangles(d["collision"])
    art = triangles(d)

    def ray(o, dir, dist):
        return collision.ray_cast(o, dir, dist)[0] is not None

    def clear(x, z):
        # Vertical samples on the capsule, plus a short outward ray at collar and ankle heights.
        for dx, dz in [(0, 0), (0.24, 0), (-0.24, 0), (0, 0.24), (0, -0.24)]:
            if ray((x + dx, 0.025, z + dz), (0, 1, 0), 1.72):
                return False
        return all(
            not ray((x, y, z), (dx, 0, dz), 0.259)
            for dx, dz in [(0, 1), (1, 0), (0, -1), (-1, 0)]
            for y in (0.18, 1.08, 1.6)
        )

    # Include exact declared spawns and check the straight east-west aisle used by both runners.
    for x, z in ((0, 6.2), (0, 7.03), (0, -7.03), (7.03, 0), (-7.03, 0)):
        assert clear(x, z), (path, "spawn", x, z)
    for side in (-0.45, 0, 0.45):
        for i in range(-32, 33):
            assert clear(i * 0.23, side), (path, "gate aisle", i, side)
    # Check foot approach, the station's central ray and crouched ray. A north/south path
    # around the central station is required, so connectivity is tested with occupancy.
    positions = [
        ((0, 8), (0, 1.45, 9.25)),
        ((0, -8), (0, 1.45, -9.25)),
        ((8, 0), (9.25, 1.45, 0)),
        ((-8, 0), (-9.25, 1.45, 0)),
        ((-3, -1.75), (-3, 1, -3)),
        ((0, -2.5), (0, 1, -4)),
        ((3, -1.75), (3, 1, -3)),
    ]
    for (x, z), target in positions:
        assert clear(x, z), (path, "approach", x, z)
        for h in (0.95, 1.65):
            eye = Vector((x, h, z))
            v = Vector(target) - eye
            for tree in (collision, art):
                assert tree.ray_cast(eye, v.normalized(), v.length - 0.13)[0] is None, (
                    path,
                    "aim",
                    target,
                    h,
                )
    delta = 0.5
    allowed = {
        (x, z)
        for x in range(-18, 19)
        for z in range(-18, 19)
        if clear(x * delta, z * delta)
    }
    seen = {(0, 12)}
    q = deque(seen)
    while q:
        x, z = q.popleft()
        for a, b in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)):
            if (a, b) in allowed and (a, b) not in seen:
                q.append((a, b))
                seen.add((a, b))
    assert all(
        (round(x / delta), round(z / delta)) in seen for (x, z), _ in positions
    ), (path, "path")
    # An upright's base cap can coincide with the floor. Isolate upward-facing walking
    # triangles to test floor continuity underneath those fittings as well.
    cp = list(zip(*[iter(d["collision"]["pos"])] * 3))
    floor = [
        f
        for f in zip(*[iter(d["collision"]["indices"])] * 3)
        if all(abs(cp[i][1]) < 0.001 for i in f)
        and (Vector(cp[f[1]]) - Vector(cp[f[0]]))
        .cross(Vector(cp[f[2]]) - Vector(cp[f[0]]))
        .y
        > 0
    ]
    slab = BVHTree.FromPolygons(cp, floor, all_triangles=True)
    for x in range(-10, 11):
        for z in range(-10, 11):
            hit, normal, _, _ = slab.ray_cast(
                (x * 0.95, 0.01, z * 0.95), (0, -1, 0), 0.035
            )
            assert hit is not None and normal.y > 0.99, (path, "floor", x, z)
    return len(seen), len(d["indices"]) // 3, len(d["collision"]["indices"]) // 3


for region in ("coast", "wood", "glass", "snow"):
    for variant in range(4):
        f = folder / (region + str(variant) + ".json")
        print(f.stem, *validate(f), flush=True)
