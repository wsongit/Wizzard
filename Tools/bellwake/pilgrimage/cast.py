"""Cast and costume the keepers with Bellwake's existing Blender figure atelier."""

import json
from pathlib import Path
import re
from PIL import Image
import sys
import bpy
from mathutils import Vector

BASE = Path(__file__).resolve().parent
sys.path[:0] = [str(BASE), str(BASE.parent), str(BASE / "art")]
import east, west, atelier
from residents import make
from resident_designs import COSTUMES
from mesh import game
from tavi_art import make_tavi

# Face, wardrobe colour, hair/hat, tailoring, carried prop, height in metres.
CAST = [
    ("Nell", 3, "cap", "vest", "log", 1.66),
    ("Bess", 6, "brim", "apron", "sprig", 1.74),
    ("Jori", 0, "scarf", "smock", "plumb", 1.57),
    ("Senn", 5, "peak", "longcoat", "seal", 1.80),
    ("Elin", 3, "braid", "apron", "hook", 1.68),
    ("Brannic", 2, "crop", "vest", "hammer", 1.84),
    ("Mirren", 0, "brim", "oilskin", "linen", 1.64),
    ("Orrel", 6, "hood", "mantle", "lantern", 1.81),
    ("Ivo", 1, "crop", "smock", "log", 1.51),
    ("Nan", 7, "knot", "apron", "ladle", 1.60),
    ("Rime", 5, "hood", "vest", "key", 1.86),
    ("Jass", 2, "cap", "doublet", "winder", 1.72),
    ("Mara", 4, "braid", "apron", "linen", 1.62),
    ("Marn", 6, "brim", "longcoat", "rule", 1.83),
    ("Ada", 1, "scarf", "skirt", "sprig", 1.67),
    ("Ina", 7, "knot", "mantle", "seal", 1.73),
    ("Nell", 2, "brim", "oilskin", "plumb", 1.66),
    ("Oli", 7, "cap", "smock", "sprig", 1.58),
    ("Ara", 6, "scarf", "vest", "rule", 1.70),
    ("Jori", 4, "crop", "apron", "tile", 1.69),
    ("Bess", 3, "peak", "vest", "hammer", 1.79),
    ("Fenel", 2, "hood", "longcoat", "lantern", 1.83),
    ("Mara", 5, "knot", "apron", "sprig", 1.65),
    ("Ossa", 0, "braid", "mantle", "winder", 1.75),
    ("Rime", 5, "hood", "oilskin", "hammer", 1.85),
    ("Eda", 7, "scarf", "longcoat", "log", 1.61),
    ("Issa", 3, "brim", "mantle", "plumb", 1.72),
    ("Elin", 4, "braid", "skirt", "linen", 1.63),
    ("Iona", 2, "cap", "apron", "ladle", 1.60),
    ("Orrel", 6, "peak", "longcoat", "tile", 1.79),
    ("Senn", 1, "hood", "oilskin", "lantern", 1.83),
    ("Tavi", 2, "scarf", "apron", "hammer", 1.64),
]


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    material = atelier.load_paint("ResidentCloth")
    texture = next(n.image for n in material.node_tree.nodes if n.type == "TEX_IMAGE")
    texture.pack()
    tavi_mat = atelier.load_paint("TaviAtelier")
    next(n.image for n in tavi_mat.node_tree.nodes if n.type == "TEX_IMAGE").pack()
    atlas = Image.new("RGB", (1024, 512))
    for tile, n in enumerate(("ResidentCloth", "TaviAtelier")):
        with Image.open(atelier.RES / "Textures" / (n + ".png")) as img:
            atlas.paste(
                img.convert("RGB").resize((512, 512), Image.Resampling.NEAREST),
                (512 * tile, 0),
            )
    atlas.save(atelier.RES / "Pilgrimage/Art/PilgrimCast.png", optimize=True)
    out = atelier.RES / "Pilgrimage/Cast"
    out.mkdir(exist_ok=True)
    for i, (d, (face, kit, head, garment, tool, height)) in enumerate(
        zip([*west.DUNGEONS, *east.DUNGEONS], CAST, strict=True)
    ):
        name = re.sub("[^a-z0-9]+", "-", d["title"].lower()).strip("-")
        # Two local collectors use the existing Nell likeness; her second expedition
        # replaces the harbour vest and register with an oilskin and sounding weight.
        atelier.batches.clear()
        if face == "Tavi":
            make_tavi(0, 0, 0, 1.84, -8, repaint=False)
        else:
            template = COSTUMES[face]
            COSTUMES[face] = template._replace(
                kit=kit, head=head, garment=garment, tool=tool
            )
            make(face, Vector((0, 0, 0)), height, -0.16, ["Body", "Head", "Hand"])
            COSTUMES[face] = template
        pieces = [o for part in atelier.batches.values() for o in part]
        scene = bpy.data.scenes.new(d["keeper"])
        scene.collection.objects.link(pieces[0])
        verts = {}
        pos = []
        uv = []
        lights = []
        indices = []
        for j, obj in enumerate(pieces):
            if j:
                scene.collection.objects.link(obj)
            bpy.context.scene.collection.objects.unlink(obj)
            mesh = obj.data
            mesh.calc_loop_triangles()
            for tri in mesh.loop_triangles:
                normal = tri.normal
                light = round(
                    max(
                        0.58,
                        min(
                            1,
                            0.81 + normal.z * 0.1 - normal.y * 0.095 - normal.x * 0.055,
                        ),
                    ),
                    3,
                )
                for li in tri.loops:
                    v = mesh.vertices[mesh.loops[li].vertex_index].co
                    x, y, z = game(v)
                    u, t = mesh.uv_layers.active.data[li].uv
                    key = tuple(
                        round(q, 5)
                        for q in (
                            x - 0.97,
                            y,
                            z - 4.3,
                            (u + int(face == "Tavi")) * 0.5,
                            t,
                            light,
                        )
                    )
                    if key not in verts:
                        verts[key] = len(verts)
                        pos.extend(key[:3])
                        uv.extend(key[3:5])
                        lights.append(light)
                    indices.append(verts[key])
        (out / (name + ".json")).write_text(
            json.dumps(
                dict(pos=pos, uv=uv, light=lights, indices=indices),
                separators=(",", ":"),
            )
            + "\n"
        )
    # Open the first actor's scene when the source is inspected in Blender.
    bpy.context.window.scene = bpy.data.scenes[
        [*west.DUNGEONS, *east.DUNGEONS][0]["keeper"]
    ]
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(
        filepath=str(atelier.ROOT / "Blender/PilgrimKeepers.blend"), compress=True
    )


if __name__ == "__main__":
    main()
