"""Build and export Bellwake's sixteen original pilgrimage chamber sets using Blender."""

import math
import sys
from pathlib import Path

import bpy

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from atlas import DEST, REGIONS, ROOT
from landmarks import furnish
from mesh import Workshop


def chamber(w, r, v):
    # Celestial vaults, woodland rafters, kiln chambers and tidal halls each have their own section.
    roof = [6.45, 6.8, 7.65, 8.25][r] + (0.15, 0.62, -0.35, 0.9)[v]
    w.group = "Paved routes and hearthstones"
    w.block((0, -0.14, 0), (20.2, 0.28, 20.2))
    w.block((0, roof + 0.1, 0), (20.2, 0.2, 20.2))
    for i in range(8):
        for j in range(8):
            x = -10 + i * 2.5
            z = -10 + j * 2.5
            if v == 0:
                pattern = i in (3, 4) or j in (3, 4)
            elif v == 1:
                pattern = abs(i - 3.5) + abs(j - 3.5) in (3, 4)
            elif v == 2:
                pattern = i in (1, 6) or j in (1, 6)
            else:
                pattern = i == j or i == 7 - j
            ink = "floor" if pattern else ("slate" if (i + j) % 5 else "earth")
            w.face(
                [(x, 0, z), (x + 2.5, 0, z), (x + 2.5, 0, z + 2.5), (x, 0, z + 2.5)],
                ink,
                (0, 1, 0),
            )
            w.face(
                [
                    (x, roof, z),
                    (x + 2.5, roof, z),
                    (x + 2.5, roof, z + 2.5),
                    (x, roof, z + 2.5),
                ],
                "roof",
                (0, -1, 0),
            )
    for k in range(4):
        w.frame = k
        w.group = ["North gallery", "West gallery", "South gallery", "East gallery"][k]
        w.block((0, roof / 2, -10.13), (20.52, roof, 0.26))
        for i in range(8):
            x = -10 + i * 2.5
            for j in range(3):
                y = j * roof / 3
                w.face(
                    [
                        (x, y, -10),
                        (x + 2.5, y, -10),
                        (x + 2.5, y + roof / 3, -10),
                        (x, y + roof / 3, -10),
                    ],
                    "wall",
                    (0, 0, 1),
                )
        w.box("Wall footing", (0, 0.22, -9.96), (20.05, 0.44, 0.34), "slate", False)
        w.box(
            "Painted frieze",
            (0, roof - 0.70, -9.96),
            (20.05, 0.42, 0.21),
            "trim",
            False,
        )
        gate(w, r)
        if r == 1:
            for x in (-5.8, 5.8):
                w.stem(
                    "Alder trunk",
                    (x, 0, -9.19),
                    (x + 0.45, 3.63, -9.45),
                    0.53,
                    0.39,
                    "pillar",
                    8,
                    True,
                )
                for s in (-1, 1):
                    w.stem(
                        "Bough",
                        (x + 0.45, 3.5, -9.45),
                        (x + 2 * s, roof - 0.52, -9.53),
                        0.33,
                        0.21,
                        "pillar",
                        7,
                    )
        else:
            for x in (-6.55, 6.55):
                w.box(
                    "Dressed column foot", (x, 0.32, -9.66), (1.02, 0.64, 0.71), "slate"
                )
                if r == 2:
                    w.stem(
                        "Basalt pier",
                        (x, 0.4, -9.68),
                        (x, roof - 0.42, -9.75),
                        0.56,
                        0.35,
                        "pillar",
                        5,
                        True,
                    )
                else:
                    w.stem(
                        "Carved support",
                        (x, 0.42, -9.68),
                        (x, roof - 0.5, -9.75),
                        0.42,
                        0.37,
                        "pillar",
                        8,
                        True,
                    )
                w.box(
                    "Corbelled capital",
                    (x, roof - 0.54, -9.74),
                    (1.18, 0.42, 0.62),
                    "metal",
                    False,
                )
        # Shutters and panels are recessed between the buttresses.
        for i, x in enumerate((-4.1, 4.1)):
            if (v + k + i) % 3 == 0:
                w.box(
                    "Woven hanging",
                    (x, 2.93, -9.85),
                    (1.50, 2.65, 0.10),
                    "fabric",
                    False,
                )
                w.box(
                    "Hanging rail", (x, 4.29, -9.78), (1.83, 0.14, 0.14), "metal", False
                )
            else:
                w.box(
                    "Shutter frame",
                    (x, 3.34, -9.85),
                    (1.96, 2.20, 0.19),
                    "pillar",
                    False,
                )
                w.box(
                    "Leadlight landscape",
                    (x, 3.34, -9.70),
                    (1.73, 1.94, 0.13),
                    "window" if (i + v) % 2 == 0 else "mural",
                    False,
                )
                w.box("Sill", (x, 2.22, -9.72), (2.12, 0.17, 0.4), "slate", False)
        lamp(w, -2.12, 2.64, -9.38, r)
        lamp(w, 2.12, 2.64, -9.38, r)
    w.frame = 0
    w.group = "Overhead construction"
    for z in (-6, 0, 6):
        if r == 0:
            for side in (-1, 1):
                w.stem(
                    "Bent ship rib",
                    (side * 9.4, roof - 2, z),
                    (side * 6, roof - 0.55, z),
                    0.22,
                    0.25,
                    "door",
                    6,
                )
                w.stem(
                    "Bent ship rib",
                    (side * 6, roof - 0.55, z),
                    (0, roof - 0.18, z),
                    0.25,
                    0.24,
                    "door",
                    6,
                )
        elif r == 1:
            w.stem(
                "Cross pole",
                (-9.7, roof - 0.4, z),
                (9.7, roof - 0.64, z + 0.65),
                0.26,
                0.23,
                "pillar",
                8,
            )
            w.stem(
                "Suspension branch",
                (-9.7, roof - 1.6, z + 1),
                (0, roof - 0.48, z + 0.29),
                0.19,
                0.18,
                "pillar",
                7,
            )
        elif r == 2:
            for s in (-1, 1):
                w.stem(
                    "Kiln springer",
                    (s * 9.78, roof - 2.65, z),
                    (s * 6.3, roof - 0.83, z),
                    0.26,
                    0.30,
                    "pillar",
                    5,
                )
                w.stem(
                    "Kiln rib",
                    (s * 6.3, roof - 0.83, z),
                    (0, roof - 0.31, z),
                    0.30,
                    0.24,
                    "pillar",
                    5,
                )
        else:
            for side in (-1, 1):
                w.stem(
                    "Vault rib",
                    (side * 9.5, roof - 2.09, z),
                    (side * 4.75, roof - 0.52, z),
                    0.16,
                    0.17,
                    "metal",
                    7,
                )
                w.stem(
                    "Vault rib",
                    (side * 4.75, roof - 0.52, z),
                    (0, roof - 0.2, z),
                    0.17,
                    0.16,
                    "metal",
                    7,
                )
    w.group = "The three workstands"
    for x, z in ((-3, -3), (0, -4), (3, -3)):
        w.disk("Pad", x, 0.085, z, 0.72, 0.17, "slate", 8, True)
        w.stem("Workstand", (x, 0.15, z), (x, 0.72, z), 0.46, 0.34, "pillar", 8, True)
        w.disk("Cap", x, 0.78, z, 0.62, 0.16, "metal", 8, True)
        w.disk("Deposition seal", x, 0.869, z, 0.43, 0.018, "carving", 8)
    # Four corner bays remain outside every gate-to-gate walk and station approach.
    for k in range(4):
        w.frame = k
        w.group = "Fittings " + str(k + 1)
        bay = [coastbay, woodbay, glassbay, snowbay][r]
        bay(w, 6.8, -6.68, (k + v) % 4)
        if k == v:
            w.frame = k
            w.group = "District landmark"
            landmark(w, r, v, roof)
    w.frame = 0
    w.group = "Hall signature"
    furnish(w, r, v, roof)


def gate(w, r):
    w.box("Doorframe", (0, 1.59, -9.76), (2.64, 3.18, 0.40), "pillar", True)
    for x in (-0.47, 0.47):
        w.box("Oak door leaf", (x, 1.34, -9.50), (0.93, 2.68, 0.09), "door", False)
        w.box("Latch boss", (x * 0.49, 1.13, -9.43), (0.15, 0.15, 0.11), "metal", False)
    for x in (-1.15, 1.15):
        w.box("Jamb", (x, 1.36, -9.50), (0.27, 2.72, 0.43), "pillar", False)
        w.box("Impost", (x, 2.60, -9.48), (0.45, 0.25, 0.52), "metal", False)
    w.arch(0, -9.54, 1.0, 2.59, 0.32, 0.39, "slate" if r in (0, 2) else "pillar", 9)
    w.box("Transom", (0, 2.78, -9.58), (1.8, 0.25, 0.20), "trim", False)


def lamp(w, x, y, z, r):
    w.box("Lamp bracket", (x, y - 0.29, z - 0.28), (0.16, 0.16, 0.69), "metal", False)
    w.stem(
        "Lantern lower bell", (x, y - 0.46, z), (x, y - 0.2, z), 0.09, 0.26, "metal", 6
    )
    w.stem("Lantern panes", (x, y - 0.20, z), (x, y + 0.22, z), 0.23, 0.27, "light", 6)
    w.stem("Rain cap", (x, y + 0.22, z), (x, y + 0.45, z), 0.33, 0.06, "metal", 6)


def table(w, x, z):
    w.box("Workbench", (x, 1.03, z), (2.39, 0.18, 1.00), "door")
    for dx in (-0.92, 0.92):
        for dz in (-0.33, 0.33):
            w.box("Table leg", (x + dx, 0.48, z + dz), (0.18, 0.96, 0.18), "pillar")


def books(w, x, y, z):
    for j in range(6):
        h = 0.4 + (0.05, 0.14, 0)[j % 3]
        w.box(
            "Bound log",
            (x + j * 0.19, y + h / 2, z),
            (0.15, h, 0.35),
            "fabric" if j % 2 else "door",
            False,
        )


def bucket(w, x, y, z):
    w.stem("Coopered pail", (x, y, z), (x, y + 0.69, z), 0.32, 0.43, "door", 10, True)
    w.disk("Rim hoop", x, y + 0.64, z, 0.449, 0.07, "metal", 10)


def wheel(w, x, y, z, r):
    w.ring(x, y, z, r, r, 0.11, "door", 14)
    w.stem("Axle", (x, y, z - 0.34), (x, y, z + 0.19), 0.19, 0.19, "metal", 8)
    for i in range(4):
        dx, dz = r * math.cos(i * math.pi / 4), r * math.sin(i * math.pi / 4)
        w.stem(
            "Spoke", (x - dx, y - dz, z), (x + dx, y + dz, z), 0.067, 0.067, "metal", 6
        )


def coastbay(w, x, z, k):
    if k == 0:
        w.box("Tide winch bed", (x, 0.29, z), (2.79, 0.58, 1.55), "wall")
        for dx in (-0.87, 0.87):
            w.stem(
                "Crank support",
                (x + dx, 0.44, z),
                (x + dx, 1.78, z),
                0.18,
                0.16,
                "door",
                6,
            )
        wheel(w, x, 1.67, z + 0.18, 1.06)
        w.block((x, 1.57, z + 0.19), (2.29, 2.09, 0.33))
    elif k == 1:
        table(w, x, z)
        w.box("Tide log", (x - 0.48, 1.16, z), (0.83, 0.09, 0.57), "register", False)
        books(w, x + 0.1, 1.12, z - 0.11)
        bucket(w, x - 1.45, 0.03, z + 0.1)
    elif k == 2:
        w.box("Salt pan", (x, 0.30, z), (2.18, 0.6, 1.67), "wall")
        w.box("Salt bed", (x, 0.625, z), (1.88, 0.05, 1.36), "earth", False)
        for i in range(6):
            px = x + (-0.64, 0.08, 0.63)[i % 3]
            pz = z - 0.34 + 0.55 * (i // 3)
            w.stem(
                "Crystallised salt",
                (px, 0.64, pz),
                (px + 0.09, 0.92 + 0.09 * (i % 2), pz),
                0.23,
                0.035,
                "floor",
                5,
            )
    else:
        for i in range(3):
            bucket(w, x - 0.75 + i * 0.72, 0.03, z + (0.34 if i % 2 else 0))
        w.stem(
            "Oar grip",
            (x - 0.86, 0.25, z - 0.65),
            (x + 0.62, 2.33, z - 0.9),
            0.06,
            0.08,
            "door",
            6,
        )
        w.stem(
            "Oar blade",
            (x + 0.62, 2.33, z - 0.9),
            (x + 1.02, 2.93, z - 1),
            0.20,
            0.08,
            "door",
            5,
        )


def woodbay(w, x, z, k):
    if k == 0:
        for j in range(4):
            px = x - 0.70 + 0.42 * j
            w.stem(
                "Organ seed pipe",
                (px, 0.2, z),
                (px + 0.17, 1.31 + j * 0.44, z),
                0.19,
                0.15,
                "pillar",
                7,
                True,
            )
            w.disk(
                "Bronze collar", px + 0.17, 1.26 + j * 0.44, z, 0.168, 0.12, "metal", 7
            )
        w.box("Resonance chest", (x, 0.26, z), (2.2, 0.52, 1.18), "door")
    elif k == 1:
        table(w, x, z)
        w.box("Herbal", (x, 1.16, z), (0.73, 0.07, 0.5), "register", False)
        for jar in range(2):
            px = x + 0.55 * jar - 0.8
            w.stem(
                "Apothecary jar",
                (px, 1.13, z + 0.08),
                (px, 1.55, z + 0.08),
                0.16,
                0.12,
                "trim",
                7,
            )
    elif k == 2:
        w.box("Loom floor beam", (x, 0.19, z), (2.06, 0.34, 1.23), "pillar")
        for dx in (-0.87, 0.87):
            w.box("Loom upright", (x + dx, 1.39, z), (0.19, 2.74, 0.28), "pillar")
        w.box("Woven chart", (x, 1.73, z), (1.48, 1.50, 0.08), "fabric", False)
        w.box("Cloth beam", (x, 2.51, z), (1.98, 0.21, 0.32), "door")
    else:
        w.box("Lichen bed", (x, 0.25, z), (2.47, 0.5, 1.42), "slate")
        for clump in range(6):
            px = x - 0.76 + 0.72 * (clump % 3)
            pz = z - 0.33 + 0.55 * (clump // 3)
            ht = 0.52 + 0.27 * (clump % 3)
            w.stem(
                "Mushroom stalk",
                (px, 0.46, pz),
                (px, ht + 0.47, pz),
                0.08,
                0.085,
                "pillar",
                6,
            )
            w.stem(
                "Velvet cap",
                (px, ht + 0.43, pz),
                (px, ht + 0.72, pz),
                0.35,
                0.05,
                "trim",
                8,
            )


def glassbay(w, x, z, k):
    if k == 0:
        w.stem("Crucible foot", (x, 0, z), (x, 0.59, z), 0.69, 0.55, "slate", 8, True)
        w.stem("Crucible", (x, 0.55, z), (x, 1.36, z), 0.56, 0.94, "metal", 9, True)
        w.disk("Molten face", x, 1.374, z, 0.79, 0.024, "light", 9)
    elif k == 1:
        table(w, x, z)
        for j in range(3):
            px = x - 0.7 + 0.66 * j
            w.stem(
                "Blown glass bulb", (px, 1.14, z), (px, 1.51, z), 0.19, 0.27, "trim", 7
            )
            w.stem("Shoulder", (px, 1.51, z), (px, 1.68, z), 0.27, 0.104, "trim", 7)
            w.disk("Neck", px, 1.85, z, 0.10, 0.34, "light", 7)
    elif k == 2:
        w.box("Cooling plinth", (x, 0.28, z), (2.04, 0.56, 1.51), "slate")
        for j in range(5):
            a = math.tau * j / 5
            px = x + 0.51 * math.cos(a)
            pz = z + 0.42 * math.sin(a)
            ht = 0.93 + 0.31 * (j % 3)
            w.stem(
                "Green glass",
                (px, 0.54, pz),
                (px + 0.1, ht + 0.6, pz - 0.09),
                0.28,
                0.19,
                "trim",
                5,
                True,
            )
            w.stem(
                "Shard tip",
                (px + 0.1, ht + 0.6, pz - 0.09),
                (px + 0.14, ht + 0.96, pz - 0.14),
                0.19,
                0.015,
                "light",
                5,
            )
    else:
        w.stem("Bell form", (x, 0.02, z), (x, 0.86, z), 0.78, 0.44, "metal", 10, True)
        w.stem("Bell crown", (x, 0.86, z), (x, 1.22, z), 0.44, 0.21, "metal", 10)
        w.box("Mould rack", (x, 1.39, z), (2.31, 0.26, 0.31), "pillar")


def snowbay(w, x, z, k):
    if k == 0:
        w.disk("Astrolabe foot", x, 0.29, z, 0.73, 0.58, "slate", 10, True)
        w.disk("Spindle", x, 0.97, z, 0.17, 1.36, "metal", 8, True)
        w.ring(x, 1.85, z, 0.87, 0.87, 0.08, "metal", 14)
        w.ring(x, 1.85, z, 0.50, 0.85, 0.055, "trim", 12)
        w.stem(
            "Sight arm",
            (x - 0.82, 1.3, z + 0.12),
            (x + 0.85, 2.4, z + 0.12),
            0.065,
            0.065,
            "metal",
            6,
        )
    elif k == 1:
        table(w, x, z)
        w.box("Star chart", (x, 1.15, z), (0.95, 0.07, 0.62), "register", False)
        books(w, x + 0.22, 1.12, z - 0.12)
    elif k == 2:
        for dx, dz in [(-0.67, 0.42), (0.67, 0.42), (0, -0.69)]:
            w.stem(
                "Telescope leg",
                (x + dx, 0, z + dz),
                (x, 1.47, z),
                0.093,
                0.089,
                "pillar",
                6,
                True,
            )
        a = (x - 0.76, 1.51, z)
        b = (x + 0.79, 2.32, z - 0.22)
        w.stem("Telescope", a, b, 0.18, 0.36, "metal", 9)
        w.stem(
            "Objective lens", b, (b[0] + 0.07, b[1] + 0.04, b[2]), 0.31, 0.31, "trim", 9
        )
    else:
        w.box("Climate cabinet", (x, 1.31, z), (1.52, 2.61, 0.76), "pillar")
        w.box("Weather face", (x, 1.75, z + 0.4), (1.21, 1.26, 0.06), "carving", False)
        w.box("Clock drawer", (x, 0.45, z + 0.4), (1.20, 0.49, 0.08), "door", False)


def landmark(w, r, v, roof):
    # A monumental feature high on one wall gives each room its own orientation.
    z = -9.33
    y = roof - 2.05
    if r == 0:
        w.ring(0, y + 0.55, z, 1.58, 1.30, 0.14, "metal", 15)
        for j in range(-2, 3):
            w.stem(
                "Tide pointers",
                (j * 0.37, y - 0.40, z),
                (j * 0.37, y + 0.34 + 0.24 * (j + 2), z),
                0.044,
                0.055,
                "light",
                5,
            )
    elif r == 1:
        w.stem(
            "Hanging root",
            (0, roof - 0.15, z),
            (0, y + 0.44, z + 0.2),
            0.18,
            0.08,
            "pillar",
            7,
        )
        for j in range(9):
            a = math.tau * j / 9
            x = math.cos(a)
            yy = 0.7 * math.sin(a)
            w.stem(
                "Leaf wreath",
                (x * 0.4, y + 0.48 + yy * 0.4, z),
                (x * 1.47, y + 0.48 + yy * 1.35, z + 0.12),
                0.23,
                0.025,
                "trim",
                5,
            )
    elif r == 2:
        for j in range(-2, 3):
            w.stem(
                "Crown of glass",
                (j * 0.41, y + 0.1, z),
                (j * 0.58, y + 0.94 + 0.19 * (2 - abs(j)), z),
                0.26,
                0.045,
                "trim" if j % 2 == 0 else "light",
                5,
            )
    else:
        w.ring(0, y + 0.55, z, 1.39, 1.39, 0.11, "metal", 17)
        w.ring(0, y + 0.55, z + 0.10, 1.05, 0.63, 0.071, "trim", 15)
        w.stem(
            "Meridian",
            (0, y - 0.66, z + 0.10),
            (0, y + 1.73, z + 0.10),
            0.052,
            0.052,
            "light",
            6,
        )


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    base = bpy.context.scene
    mat = bpy.data.materials.new("Pilgrim paintings and candlelight")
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
    for source, target in [
        (tex.outputs[0], mix.inputs[1]),
        (shade.outputs[0], mix.inputs[2]),
        (mix.outputs[0], glow.inputs[0]),
        (glow.outputs[0], out.inputs["Surface"]),
    ]:
        mat.node_tree.links.new(source, target)
    for ri, region in enumerate(REGIONS):
        for v in range(4):
            name = region + str(v)
            scene = base if ri == v == 0 else bpy.data.scenes.new(name)
            scene.name = name
            scene.unit_settings.system = "METRIC"
            w = Workshop(scene, region)
            chamber(w, ri, v)
            w.bake(mat)
            w.export(name, DEST)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(
        filepath=str(ROOT / "Blender/PilgrimChambers.blend"), compress=True
    )


if __name__ == "__main__":
    main()
