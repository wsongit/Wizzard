"""Build the scale apparatus seen on the centre pedestal in the restoration rooms."""

import json
import math
from pathlib import Path
import sys
import bpy

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "art"))
from atlas import ROOT, DEST
from mesh import Workshop


def apparatus(w, kind):
    def box(n, p, s, m):
        w.box(n, p, s, m, False)

    def stem(n, a, b, r1, r2, m, nside=8):
        w.stem(n, a, b, r1, r2, m, nside)

    def disk(n, p, r, h, m):
        w.disk(n, *p, r, h, m, 12)

    def pole(x, z, h):
        stem("Turned support", (x, 0.06, z), (x, h, z), 0.043, 0.035, "metal")

    def wheel(p, r, ink):
        x, y, z = p
        for i in range(12):
            a = i * math.tau / 12
            b = a + math.tau / 12
            p0 = (x + math.cos(a) * r, y + math.sin(a) * r, z)
            p1 = (x + math.cos(b) * r, y + math.sin(b) * r, z)
            stem("Wheel rim", p0, p1, 0.023, 0.023, ink, 5)
            if i % 2 == 0:
                stem("Spoke", (x, y, z), p0, 0.016, 0.012, "metal", 5)

    box("Dovetailed foot", (0, 0.045, 0), (0.82, 0.09, 0.53), "door")
    if kind == "sluice":
        for x, h, r in [(-0.22, 0.53, 0.16), (0.21, 0.28, 0.21)]:
            stem("Measuring vessel", (x, 0.10, 0), (x, h, 0), r * 0.78, r, "metal")
            disk("Lip", (x, h + 0.012, 0), r + 0.014, 0.027, "trim")
            disk("Water", (x, h + 0.028, 0), r - 0.019, 0.009, "window")
        stem(
            "Pouring spout",
            (-0.10, 0.48, 0.02),
            (0.12, 0.40, 0.02),
            0.052,
            0.042,
            "metal",
        )
        wheel((-0.24, 0.28, 0.18), 0.10, "trim")
    elif kind == "lantern":
        for i in range(5):
            a = i * math.tau / 5
            x = 0.29 * math.sin(a)
            z = 0.22 * math.cos(a)
            for y, r, h, m in [
                (0.16, 0.081, 0.14, "metal"),
                (0.31, 0.078, 0.20, "light"),
                (0.43, 0.098, 0.045, "roof"),
            ]:
                disk("Beacon", (x, y, z), r, h, m)
        pole(0, 0, 0.52)
        box("Spinning shutter", (0, 0.51, 0), (0.34, 0.05, 0.065), "metal")
    elif kind == "balance":
        for i, x in enumerate((-0.29, 0, 0.29)):
            pole(x, 0, 0.64)
            for j in range(3 - i):
                disk(
                    "Stamped weight",
                    (x, 0.13 + 0.081 * j, 0),
                    0.134 - 0.024 * j,
                    0.075,
                    "carving",
                )
        box("Lintel", (0, 0.65, 0), (0.74, 0.07, 0.09), "metal")
    elif kind == "weave":
        for x in (-0.34, 0.34):
            box("Loom upright", (x, 0.36, 0), (0.080, 0.65, 0.10), "pillar")
        for y in (0.14, 0.62):
            stem("Roller", (-0.35, y, 0), (0.35, y, 0), 0.053, 0.053, "metal")
        box("Woven ribbon", (0, 0.37, 0.018), (0.53, 0.29, 0.034), "fabric")
        for j in range(9):
            x = (j - 4) * 0.061
            stem("Warp", (x, 0.16, 0), (x, 0.62, 0), 0.009, 0.009, "light", 4)
    elif kind == "tide" or kind == "ferryman":
        box("Model river", (0, 0.11, 0), (0.74, 0.06, 0.48), "window")
        w.prism(
            [(-0.34, 0.16), (-0.23, 0.23), (0.30, 0.23), (0.21, 0.14), (-0.23, 0.14)],
            (-0.12, 0.13),
            "door",
        )
        stem("Stepped mast", (-0.04, 0.22, 0), (-0.04, 0.69, 0), 0.022, 0.015, "metal")
        w.prism(
            [(-0.025, 0.66), (0.26, 0.31), (-0.025, 0.31)], (-0.024, 0.004), "fabric"
        )
        if kind == "ferryman":
            for j in range(3):
                disk("Cargo", (-0.27 + 0.17 * j, 0.19, 0.165), 0.052, 0.094, "earth")
        else:
            for x in (-0.28, 0.32):
                pole(x, 0.19, 0.28)
                disk("Buoy lamp", (x, 0.32, 0.19), 0.042, 0.08, "light")
    elif kind == "chime":
        for x in (-0.35, 0.35):
            pole(x, 0, 0.66)
        stem("Bell rail", (-0.41, 0.64, 0), (0.41, 0.64, 0), 0.035, 0.035, "metal")
        for j, x in enumerate((-0.235, 0, 0.235)):
            y = 0.27 + j * 0.05
            stem("Suspender", (x, 0.62, 0), (x, y + 0.15, 0), 0.012, 0.012, "door")
            stem("Bell", (x, y, 0), (x, y + 0.18, 0), 0.106, 0.042, "metal")
            disk("Clapper", (x, y - 0.014, 0), 0.031, 0.042, "light")
    elif kind == "code":
        for x in (-0.34, 0.34):
            pole(x, 0, 0.39)
        stem("Axle", (-0.40, 0.32, 0), (0.40, 0.32, 0), 0.04, 0.04, "metal")
        for j in range(3):
            x = -0.23 + 0.23 * j
            stem(
                "Cipher drum",
                (x - 0.089, 0.32, 0),
                (x + 0.089, 0.32, 0),
                0.169,
                0.169,
                "slate",
                8,
            )
            for k in range(4):
                a = k * math.tau / 4
                box(
                    "Enamel pip",
                    (x, 0.32 + 0.157 * math.sin(a), 0.157 * math.cos(a)),
                    (0.065, 0.038, 0.039),
                    "light",
                )
    elif kind == "starwatch":
        pole(0, 0, 0.56)
        wheel((0, 0.38, 0), 0.28, "metal")
        stem(
            "Telescope", (-0.23, 0.28, -0.02), (0.23, 0.59, -0.02), 0.059, 0.10, "metal"
        )
        stem(
            "Lens", (0.228, 0.588, -0.02), (0.25, 0.605, -0.02), 0.086, 0.086, "window"
        )
    elif kind == "calibrate":
        pole(0, 0, 0.60)
        box("Beam", (0, 0.58, 0), (0.77, 0.048, 0.054), "metal")
        for x in (-0.30, 0.30):
            for z in (-0.10, 0.10):
                stem("Chain", (x, 0.56, 0), (x, 0.30, z), 0.009, 0.009, "light", 5)
            stem("Pan", (x, 0.23, 0), (x, 0.30, 0), 0.08, 0.139, "metal")
            disk("Standard weight", (x, 0.34, 0), 0.054, 0.072, "carving")
    elif kind == "prism":
        for x, z, h in [(-0.28, 0.1, 0.25), (0, -0.085, 0.49), (0.29, 0.06, 0.33)]:
            pole(x, z, h)
            w.prism(
                [
                    (x - 0.09, h),
                    (x - 0.14, h + 0.12),
                    (x, h + 0.33),
                    (x + 0.12, h + 0.13),
                    (x + 0.076, h),
                ],
                (z - 0.05, z + 0.05),
                "window",
            )
    elif kind == "exchange":
        for z in (-0.12, 0.12):
            for dz in (-0.057, 0.057):
                box("Rail", (0, 0.12, z + dz), (0.75, 0.03, 0.02), "metal")
        for j, (x, z) in enumerate(
            [(-0.25, -0.12), (0, -0.12), (0.24, -0.12), (-0.16, 0.12)]
        ):
            box(
                "Wagon",
                (x, 0.21, z),
                (0.17, 0.13, 0.13),
                "fabric" if j % 2 else "carving",
            )
            for xx in (x - 0.055, x + 0.055):
                stem(
                    "Axle",
                    (xx, 0.15, z - 0.075),
                    (xx, 0.15, z + 0.075),
                    0.034,
                    0.034,
                    "metal",
                )
    else:
        raise ValueError(kind)


def main():
    out = DEST.parent / "Fixtures"
    out.mkdir(exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    tex = bpy.data.images.load(str(DEST / "PilgrimPaint.png"))
    tex.pack()
    mat = bpy.data.materials.new("Painted mechanisms")
    mat.use_nodes = True
    node = mat.node_tree.nodes.new("ShaderNodeTexImage")
    node.image = tex
    mat.node_tree.links.new(
        node.outputs["Color"],
        mat.node_tree.nodes.get("Principled BSDF").inputs["Base Color"],
    )
    models = (
        "sluice",
        "lantern",
        "balance",
        "weave",
        "tide",
        "chime",
        "ferryman",
        "code",
        "starwatch",
        "calibrate",
        "prism",
        "exchange",
    )
    regions = (
        "coast",
        "wood",
        "glass",
        "wood",
        "coast",
        "snow",
        "coast",
        "glass",
        "snow",
        "glass",
        "glass",
        "wood",
    )
    for i, (kind, region) in enumerate(zip(models, regions)):
        scene = bpy.context.scene if i == 0 else bpy.data.scenes.new(kind)
        scene.name = kind
        w = Workshop(scene, region)
        w.group = kind
        apparatus(w, kind)
        w.bake(mat)
        w.export(kind, out)
        file = out / (kind + ".json")
        m = json.loads(file.read_text())
        del m["collision"]
        for j in range(0, len(m["pos"]), 3):
            m["pos"][j + 1] = round(m["pos"][j + 1] + 0.88, 5)
            m["pos"][j + 2] = round(m["pos"][j + 2] - 4.08, 5)
        file.write_text(json.dumps(m, separators=(",", ":")) + "\n")
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(
        filepath=str(ROOT / "Blender/PilgrimMechanisms.blend"), compress=True
    )


if __name__ == "__main__":
    main()
