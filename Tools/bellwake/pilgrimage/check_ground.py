"""Check the exported return-road foundations, collision seams and perimeter."""

from collections import Counter
from itertools import pairwise
import json
import math
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
DATA = ROOT / "Assets/Resources/Bellwake/Pilgrimage"


def inspect(region, field):
    mesh = json.loads((DATA / "Art" / (region + "Return.json")).read_bytes())
    c = mesh["collision"]
    triangles = np.asarray(c["pos"]).reshape(-1, 3)[
        np.asarray(c["indices"]).reshape(-1, 3)
    ]
    # Recognise terrain by its horizontal grid, independent of export order.
    grid = np.all(np.isclose(triangles[:, :, [0, 2]] % 12, 0), axis=(1, 2))
    deltas = np.ptp(triangles[:, :, [0, 2]], axis=1)
    land = triangles[grid & np.all(deltas == 12, axis=1)]
    assert len(land) == 7200, region
    seams = Counter()
    height = {}
    total_area = 0
    max_slope = 0
    for triangle in land:
        normal = np.cross(triangle[1] - triangle[0], triangle[2] - triangle[0])
        assert normal[1] > 0 and np.min(triangle[:, 1]) > 1
        total_area += normal[1] / 2
        max_slope = max(
            max_slope, math.degrees(math.acos(normal[1] / np.linalg.norm(normal)))
        )
        verts = []
        for x, y, z in triangle:
            point = (int(x), int(z))
            assert height.setdefault(point, y) == y
            verts.append(point)
        for a, b in pairwise(verts + verts[:1]):
            seams[tuple(sorted((a, b)))] += 1
    assert total_area == field["span"] ** 2
    for (a, b), count in seams.items():
        border = any(a[i] == b[i] and abs(a[i]) == 360 for i in range(2))
        assert count == (1 if border else 2), (region, a, b, count)
    assert max_slope < 38
    for site in field["sites"]:
        x, _, z = site["point"]
        pad = [
            y
            for (gx, gz), y in height.items()
            if abs(gx - x) < 9 and abs(gz - (z - 5)) < 9
        ]
        assert pad and max(pad) - min(pad) < 0.01, (region, site["name"], pad)
    border_max = max(y for (x, z), y in height.items() if max(abs(x), abs(z)) >= 348)
    wall_tops = []
    for axis in (0, 2):
        other = 2 - axis
        for side in (-358, 358):
            walls = triangles[
                np.all(triangles[:, :, axis] == side, axis=1)
                & (np.ptp(triangles[:, :, other], axis=1) >= 719)
            ]
            assert len(walls) == 2 and np.min(walls[:, :, 1]) < 0, (region, axis, side)
            wall_tops.append(float(np.max(walls[:, :, 1])))
    assert min(wall_tops) - border_max > 10, (region, wall_tops, border_max)
    return dict(
        region=region,
        terrainTriangles=len(land),
        pairedInteriorSeams=sum(n == 2 for n in seams.values()),
        maxSlopeDegrees=round(max_slope, 2),
        workshopAndRegisterPads=len(field["sites"]),
        minimumBoundaryClearanceMetres=round(min(wall_tops) - border_max, 2),
    )


if __name__ == "__main__":
    fields = json.loads((DATA / "ReturnSites.json").read_text())
    print(
        json.dumps(
            [inspect(region, field) for region, field in fields.items()], indent=2
        )
    )
