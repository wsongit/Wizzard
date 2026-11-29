"""Build four authored open-air survey maps in Blender, then export lightweight triangle assets."""

import json
import random
import sys
from math import cos, sin, tau
from pathlib import Path

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from atlas import DEST, REGIONS, ROOT
from field_terrain import NORTH, SITES, SOUTH, SurveyLand, backdrop, terrain
from mesh import Workshop
from site_names import NAMES
from sites import Site, coast, foliage, glass, lantern, snow, wood
from skylines import SKYLINES


def tree(w, land, x, z, size, variant, rng):
    h = land.floor(x, z)
    s = Site(w, x, h, z)
    r = land.r
    if r == 3:
        # Different snow loads flatten the lower branches on the lee side.
        s.pole((0, -0.28, 0), (0.14, size, 0), 0.30, 0.09, "bark", 7, True)
        for layer in range(3):
            y = size * (0.32 + layer * 0.21)
            rad = size * (0.25 - layer * 0.046)
            pts = []
            for k in range(9):
                a = k * tau / 9 + variant + 0.33 * layer
                rr = rad * (0.91 + 0.12 * rng.random())
                pts.append((rr * cos(a), y + (0.17 if k % 2 else -0.05), rr * sin(a)))
            for k, p in enumerate(pts):
                q = pts[(k + 1) % len(pts)]
                peak = (0.12, y + size * 0.31, 0.06)
                s.face(
                    [p, q, peak],
                    "crest" if k % 4 and layer else "canopy",
                    (p[0], 0.6, p[2]),
                )
                s.face([q, p, (0, y - 0.18, 0)], "canopy", (0, -1, 0))
        return
    lean = (0.65 if r == 0 else 0.2) * cos(variant)
    a = (0, -0.21, 0)
    b = (lean * 0.41, size * 0.37, 0.11)
    c = (lean, size * 0.74, -0.21)
    s.pole(a, b, 0.30 + 0.02 * (variant % 3), 0.23, "bark", 7, True)
    s.pole(b, c, 0.24, 0.14, "bark", 7, True)
    for k in range(3):
        ang = variant * 0.71 + k * tau / 3
        rr = size * (0.20 + 0.07 * (variant % 2))
        xx = lean + rr * cos(ang)
        zz = rr * sin(ang)
        y = size * (0.69 + 0.16 * (k % 2))
        s.pole(b, (xx, y - 0.11, zz), 0.16, 0.065, "bark", 6)
        foliage(s, xx, y, zz, size * (0.20 + 0.045 * ((k + variant) % 3)))
    foliage(s, c[0], size * 0.88, c[2], size * 0.23)


def rock(w, land, x, z, s, v, rng):
    y = land.floor(x, z)
    si = Site(w, x, y, z)
    base = []
    mid = []
    crest = []
    for k in range(7):
        a = k * tau / 7 + v
        rad = s * (0.82 + 0.18 * rng.random())
        base.append((rad * cos(a), -0.33, rad * 0.79 * sin(a)))
        mid.append(
            (rad * cos(a) * 1.03, s * (0.31 + 0.21 * rng.random()), rad * 0.77 * sin(a))
        )
        crest.append(
            (
                s * 0.18 + rad * cos(a) * 0.56,
                s * (0.60 + 0.18 * rng.random()),
                rad * 0.41 * sin(a),
            )
        )
    for j, p in enumerate(base):
        k = (j + 1) % len(base)
        normal = (p[0], 0.1, p[2])
        si.face([p, base[k], mid[k], mid[j]], "crag", normal)
        si.face([mid[j], mid[k], crest[k], crest[j]], "scree", normal)
    si.face(crest, "crest" if land.r == 3 else "crag", (0, 1, 0))
    # A convex collider follows the exposed silhouette of the rock.
    for j, p in enumerate(base):
        k = (j + 1) % len(base)
        for pts in ((p, mid[j], mid[k], base[k]), (mid[j], crest[j], crest[k], mid[k])):
            poly = [si.v(v) for v in pts]
            a, b, c = map(Vector, poly[:3])
            if (b - a).cross(c - a).dot(Vector((p[0], 0, p[2]))) < 0:
                poly.reverse()
            w.solid.append(poly)
    q = [Vector(si.v(v)) for v in crest]
    if (q[1] - q[0]).cross(q[2] - q[0]).y < 0:
        q.reverse()
    w.solid.append(q)


def vegetation(w, land):
    rng = random.Random(1288 + land.r * 391)
    sites = [*SITES, NORTH, SOUTH]
    occupied = []
    w.field_shadows = []

    def vacant(x, z, gap):
        if any((x - a) ** 2 + (z - b) ** 2 < gap * gap for a, b in sites):
            return False
        return all(
            (x - a) ** 2 + (z - b) ** 2 > (2.26 + rr) ** 2 for a, b, rr in occupied
        )

    r = land.r
    treecount = [27, 93, 17, 60][r]
    for mode, total in (("tree", treecount), ("rock", (22, 17, 52, 27)[r])):
        placed = 0
        for _ in range(12000):
            if placed >= total:
                break
            x, z = rng.uniform(-62, 62), rng.uniform(-61, 61)
            if abs(x) < 6 and abs(z) > 48:
                continue
            size = rng.uniform(3.9, 7.7) if mode == "tree" else rng.uniform(1.0, 3.1)
            if (
                not vacant(x, z, 9.5)
                or land.path(x, z) < 3.35 + (0.3 * size if mode == "tree" else size)
                or land.water(x, z) < 0.1
            ):
                continue
            w.group = ("Trees " if mode == "tree" else "Outcrops ") + str(placed // 12)
            if mode == "tree":
                tree(w, land, x, z, size, placed % 7, rng)
            else:
                rock(w, land, x, z, size, rng.random() * tau, rng)
            occupied.append((x, z, 1.5 if mode == "tree" else size))
            placed += 1
            w.field_shadows.append(
                (
                    x,
                    z,
                    size * 0.35 if mode == "tree" else size * 0.54,
                    size * (0.65 if mode == "tree" else 0.25),
                )
            )
    w.group = "Ground cover"
    for i in range((260, 390, 140, 170)[r]):
        x, z = rng.uniform(-64, 64), rng.uniform(-64, 64)
        if land.path(x, z) < 2.95 or any(
            (x - a) ** 2 + (z - b) ** 2 < 23 for a, b in sites
        ):
            continue
        y = land.floor(x, z) - 0.08
        for k in range(5):
            a = k * tau / 5 + rng.random() * 0.4
            rr = rng.uniform(0.17, 0.52)
            tip = Vector(
                (x + rr * cos(a), y + rng.uniform(0.35, 0.70), z + rr * sin(a))
            )
            root = Vector((x, y, z))
            side = Vector((-0.11 * sin(a), 0, 0.11 * cos(a)))
            mid = (tip + root) * 0.5 + Vector((0, 0.12, 0))
            for poly in ([root, mid + side, tip], [root, tip, mid - side]):
                w.face(poly, "bloom" if i % 8 == 0 else "reed")
                w.face(list(reversed(poly)), "reed")


def entrance(w, land, r, p, north):
    x, z = p
    y = land.floor(x, z)
    s = Site(w, x, y, z)
    for hand in (-1, 1):
        s.pole(
            (hand * 2.8, -0.17, 0),
            (hand * 2.8, 3.88, 0),
            0.30,
            0.22,
            "bark" if r == 1 else "stonework",
            8,
            True,
        )
        s.block("Gate foot", (hand * 2.8, 0.30, 0), (0.9, 0.6, 0.95), "slate")
        lantern(s, hand * 2.8, 4.3, 0)
    s.rod((-3, 3.69, 0), (3, 3.69, 0), 0.18, "door")
    # Make the gate plaque readable from either direction.
    s.board(r, 7 if north else 6, 0, 3.59, 0.25)
    s.block("Threshold", (0, 0.025, 0), (4.4, 0.05, 0.64), "inlay", False)


def marker(w, s, r, j):
    s.pole((0, -0.15, 0), (0, 0.93, 0), 0.28, 0.17, "pillar", 8, True)
    s.block("Enamel cap", (0, 1.01, 0), (1.27, 0.26, 0.54), "metal")
    s.board(r, j, 0, 1.29, 0)


def scene_for(region, ix):
    scene = bpy.context.scene if ix == 0 else bpy.data.scenes.new(region + "Field")
    scene.name = region + "Field"
    return scene


def material(name="Panorama and field paintings"):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    nodes.clear()
    tex = nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(DEST / "PilgrimPaint.png"))
    tex.image.pack()
    shade = nodes.new("ShaderNodeVertexColor")
    shade.layer_name = "Candlelight"
    mix = nodes.new("ShaderNodeMixRGB")
    mix.blend_type = "MULTIPLY"
    mix.inputs[0].default_value = 1
    glow = nodes.new("ShaderNodeEmission")
    out = nodes.new("ShaderNodeOutputMaterial")
    for a, b in (
        (tex.outputs[0], mix.inputs[1]),
        (shade.outputs[0], mix.inputs[2]),
        (mix.outputs[0], glow.inputs[0]),
        (glow.outputs[0], out.inputs["Surface"]),
    ):
        mat.node_tree.links.new(a, b)
    return mat


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mat = material()
    data = {}
    for r, key in enumerate(REGIONS):
        scene = scene_for(key, r)
        land = SurveyLand(r)
        w = Workshop(scene, key)
        terrain(w, land)
        backdrop(w, r)
        vegetation(w, land)
        entrance(w, land, r, SOUTH, False)
        entrance(w, land, r, NORTH, True)
        SKYLINES[r](w)
        anchors = []
        for i, (x, z) in enumerate(SITES):
            w.group = NAMES[r][i]
            [coast, wood, glass, snow][r](
                Site(w, x, land.floor(x, z - 2.6), z - 2.6), i
            )
            w.field_shadows.append((x, z - 2.6, 2.55, 2.2))
            # The sign itself, on the south shoulder of the site's bench, is the survey target.
            nz = z + 2.6
            y = land.floor(x, nz)
            marker(w, Site(w, x, y, nz), r, i)
            anchors.append(
                {
                    "name": NAMES[r][i],
                    "point": [x, round(y + 1.29, 4), round(nz + 0.14, 4)],
                }
            )
        data[key] = {
            "span": 144,
            "south": [SOUTH[0], round(land.floor(*SOUTH), 4), SOUTH[1]],
            "north": [NORTH[0], round(land.floor(*NORTH), 4), NORTH[1]],
            "sites": anchors,
        }
        w.bake(mat)
        w.export(key + "Field", DEST)
    (DEST.parent / "SurveySites.json").write_text(
        json.dumps(data, indent=2, ensure_ascii=False) + "\n"
    )
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(
        filepath=str(ROOT / "Blender/PilgrimFields.blend"), compress=True
    )


if __name__ == "__main__":
    main()
