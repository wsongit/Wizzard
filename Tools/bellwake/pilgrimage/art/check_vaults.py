"""Find real capsule-clear walking connections on every level of the Blender vault meshes."""

import argparse
import hashlib
import json
import sys
from collections import deque
from math import cos, hypot, sin, tau
from pathlib import Path

from mathutils import Vector
from mathutils.bvhtree import BVHTree

base = Path(__file__).resolve().parents[4] / "Assets/Resources/Bellwake/Pilgrimage/Art"


def tree(d):
    p = list(zip(*[iter(d["pos"])] * 3))
    f = list(zip(*[iter(d["indices"])] * 3))
    return BVHTree.FromPolygons(p, f, all_triangles=True)


def validate(name, markers, walk_maps=None):
    mesh_bytes = (base / (name + ".json")).read_bytes()
    mesh = json.loads(mesh_bytes)
    solid = tree(mesh["collision"])
    visible = tree(mesh)
    # Check above the highest player deck so a platform can't mask a hole in the roof.
    for x in range(-16, 17, 2):
        for z in range(-16, 17, 2):
            assert solid.ray_cast((x, 8.35, z), (0, 1, 0), 11)[0] is not None, (
                name,
                "roof",
                x,
                z,
            )
    for i in range(96):
        axis = (cos(tau * i / 96), 0, sin(tau * i / 96))
        assert solid.ray_cast((0, 7.8, 0), axis, 30)[0] is not None, (
            name,
            "outer wall",
            i,
        )

    def clear(x, y, z):
        for dx, dz in ((0, 0), (0.255, 0), (-0.255, 0), (0, 0.255), (0, -0.255)):
            if (
                solid.ray_cast((x + dx, y + 0.17, z + dz), (0, 1, 0), 1.53)[0]
                is not None
            ):
                return False
        return all(
            solid.ray_cast((x, y + h, z), (dx, 0, dz), 0.257)[0] is None
            for h in (0.22, 1.42)
            for dx, dz in ((0, 1), (0, -1), (1, 0), (-1, 0))
        )

    if name.endswith("Vault1"):
        # The entrance aims straight down the middle of the covered low arcade.
        # Preserve a seated/standing player's width on either side of that sightline.
        for x in range(-74, -36):
            for z in (-0.49, 0, 0.49):
                assert clear(x / 4, 0, z), (name, "west arcade entrance", x / 4, z)

    def levels(x, z):
        y = 6.7
        floors = []
        for _ in range(35):
            hit, n, _, _ = solid.ray_cast((x, y, z), (0, -1, 0), y + 0.13)
            if hit is None:
                break
            if n.y > 0.85 and clear(x, hit.y, z):
                floors.append(hit.y)
            y = hit.y - 0.013
            if y < -0.04:
                break
        return floors

    # Many cells have a second floor above the first. Treat their heights as separate nodes.
    level = {}
    for ix in range(-39, 40):
        for iz in range(-39, 40):
            yy = levels(ix * 0.5, iz * 0.5)
            if yy:
                level[ix, iz] = yy

    def node(p):
        x, y, z = p
        options = []
        for ix in range(round(2 * x) - 1, round(2 * x) + 2):
            for iz in range(round(2 * z) - 1, round(2 * z) + 2):
                for j, h in enumerate(level.get((ix, iz), [])):
                    if abs(h - y) < 0.28:
                        options.append((hypot(ix * 0.5 - x, iz * 0.5 - z), (ix, iz, j)))
        assert options and min(options)[0] < 0.70, (name, "No approachable marker", p)
        return min(options)[1]

    targets = [node(p) for p in [*markers["doors"], markers["stationFeet"]]]
    q = deque(targets[:1])
    seen = {q[0]}
    edges = {}
    while q:
        current = q.popleft()
        ix, iz, j = current
        h = level[ix, iz][j]
        if walk_maps is not None:
            edges[current] = []
        for kx, kz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            xx, zz = ix + kx, iz + kz
            for l, hh in enumerate(level.get((xx, zz), [])):
                dest = xx, zz, l
                if (walk_maps is None and dest in seen) or abs(hh - h) > 0.258:
                    continue
                direction = Vector((kx * 0.5, hh - h, kz * 0.5))
                if (
                    solid.ray_cast(
                        (ix * 0.5, h + 0.48, iz * 0.5),
                        direction.normalized(),
                        direction.length,
                    )[0]
                    is not None
                ):
                    continue
                if walk_maps is not None:
                    edges[current].append(dest)
                if dest not in seen:
                    seen.add(dest)
                    q.append(dest)
    assert all(t in seen for t in targets), (
        name,
        "Disconnected marker",
        [(j, t) for j, t in enumerate(targets) if t not in seen],
    )
    for p in [*markers["doors"], markers["stationFeet"]]:
        x, y, z = p
        assert clear(x, y, z) and any(abs(h - y) < 0.075 for h in levels(x, z)), (
            name,
            "spawn head or floor",
            p,
        )
    for h in (1.05, 1.65):
        x, y, z = markers["stationFeet"]
        eye = Vector((x, y + h, z))
        d = Vector(markers["station"]) - eye
        assert visible.ray_cast(eye, d.normalized(), d.length - 0.14)[0] is None, (
            name,
            "hidden control",
        )
    if walk_maps is not None:
        keys = sorted(seen)
        ids = {k: i for i, k in enumerate(keys)}
        graph = {
            "collisionSHA256": hashlib.sha256(
                json.dumps(mesh["collision"], separators=(",", ":")).encode()
            ).hexdigest(),
            "renderJSONSHA256": hashlib.sha256(mesh_bytes).hexdigest(),
            "nodes": [
                [ix * 0.5, round(level[ix, iz][j], 5), iz * 0.5] for ix, iz, j in keys
            ],
            "links": [[ids[t] for t in edges[k]] for k in keys],
        }
        walk_maps.mkdir(parents=True, exist_ok=True)
        (walk_maps / (name + ".json")).write_text(
            json.dumps(graph, separators=(",", ":"))
        )
    print(
        name,
        len(seen),
        "connected positions;",
        sum(len(v) > 1 for v in level.values()),
        "overlapping walkable levels",
        flush=True,
    )


parser = argparse.ArgumentParser()
parser.add_argument("--walk-maps", type=Path)
arguments = parser.parse_args(
    sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
)
for k, v in json.loads((base / "VaultSites.json").read_text()).items():
    validate(k, v, arguments.walk_maps)
