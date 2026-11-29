"""Build the original Watershed cast in Blender and export its playable meshes."""

import json
import math
import re
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector
from PIL import Image

BASE = Path(__file__).resolve().parent
sys.path[:0] = [str(BASE), str(BASE.parent), str(BASE / "art")]
import atelier
import east
import west
from mesh import game
from tavi_art import make_tavi
from witness_designs import CAST
from witness_paint import paint_sheet
from witness_sculpt import sculpt

ROOT = atelier.RES / "Pilgrimage"


def material():
    texture_path = ROOT / "Art/PilgrimCast.png"
    atlas = Image.new("RGB", (1024, 512))
    atlas.paste(paint_sheet(), (0, 0))
    with Image.open(atelier.RES / "Textures/TaviAtelier.png") as sister:
        atlas.paste(
            sister.convert("RGB").resize((512, 512), Image.Resampling.NEAREST), (512, 0)
        )
    atlas.save(texture_path, optimize=True)
    paint = bpy.data.materials.new("Watershed cloth and portraits")
    paint.use_nodes = True
    brush = paint.node_tree.nodes.new("ShaderNodeTexImage")
    brush.image = bpy.data.images.load(str(texture_path))
    brush.image.pack()
    brush.interpolation = "Closest"
    shader = paint.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Roughness"].default_value = 1
    paint.node_tree.links.new(brush.outputs["Color"], shader.inputs["Base Color"])
    return paint


def original(scene, design, index, material):
    carving = sculpt(design, index)
    # Height is measured to the crown. Tall hats, horns and antennae extend above it.
    pose = Matrix.Rotation(math.radians(-7), 4, "Z") @ Matrix.Scale(
        design.height / 1.70, 4
    )
    mesh = bpy.data.meshes.new(design.name + " · carved figure")
    mesh.from_pydata([pose @ Vector(p) for p in carving.pos], [], carving.polys)
    mesh.materials.append(material)
    mesh.update()
    layer = mesh.uv_layers.new(name="Paint")
    assert len(carving.uv) == len(layer.data)
    for loop, (u, v) in zip(layer.data, carving.uv, strict=True):
        loop.uv = (u * 0.5, v)
    obj = bpy.data.objects.new(design.name, mesh)
    scene.collection.objects.link(obj)
    return [obj]


def sister(scene, material):
    atelier.load_paint("TaviAtelier")
    atelier.batches.clear()
    make_tavi(0, 0, 0, 1.84, -8, repaint=False)
    pieces = [p for group in atelier.batches.values() for p in group]
    for obj in pieces:
        for loop in obj.data.uv_layers.active.data:
            loop.uv.x = (1 + loop.uv.x) * 0.5
        obj.data.materials[0] = material
        scene.collection.objects.link(obj)
        bpy.context.scene.collection.objects.unlink(obj)
    return pieces


def export(pieces, path):
    lookup = {}
    data = {"pos": [], "uv": [], "light": [], "indices": []}
    for obj in pieces:
        mesh = obj.data
        mesh.calc_loop_triangles()
        paint = mesh.uv_layers.active.data
        for tri in mesh.loop_triangles:
            n = tri.normal
            light = round(
                max(0.61, min(1, 0.85 + n.z * 0.085 - n.y * 0.085 - n.x * 0.045)), 3
            )
            for li in tri.loops:
                v = mesh.vertices[mesh.loops[li].vertex_index].co
                x, y, z = game(v)
                u, t = paint[li].uv
                # Stand beside the speaking desk with a clear view of the entrance.
                key = tuple(round(q, 5) for q in (x - 0.97, y, z - 4.3, u, t, light))
                if key not in lookup:
                    lookup[key] = len(lookup)
                    data["pos"].extend(key[:3])
                    data["uv"].extend(key[3:5])
                    data["light"].append(light)
                data["indices"].append(lookup[key])
    path.write_text(json.dumps(data, separators=(",", ":")) + "\n")


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    source = bpy.context.scene
    cloth = material()
    out = ROOT / "Cast"
    out.mkdir(exist_ok=True)
    dungeons = [*west.DUNGEONS, *east.DUNGEONS]
    assert len(dungeons) == len(CAST) + 1
    scenes = []
    for i, d in enumerate(dungeons):
        scene = bpy.data.scenes.new(d["keeper"])
        scenes.append(scene)
        if i < len(CAST):
            assert d["keeper"].split(",")[0] == CAST[i].name
            pieces = original(scene, CAST[i], i, cloth)
        else:
            assert d["keeper"].startswith("Tavi,")
            pieces = sister(scene, cloth)
        name = re.sub("[^a-z0-9]+", "-", d["title"].lower()).strip("-")
        export(pieces, out / (name + ".json"))
    bpy.context.window.scene = scenes[0]
    bpy.data.scenes.remove(source)
    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            area.spaces.active.shading.color_type = "TEXTURE"
            view = area.spaces.active.region_3d
            view.view_distance = 3.3
            view.view_location = (0, 0, 0.91)
            view.view_rotation = Vector((-0.12, 1, -0.02)).to_track_quat("-Z", "Y")
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(
        filepath=str(atelier.ROOT / "Blender/PilgrimKeepers.blend"), compress=True
    )


if __name__ == "__main__":
    main()
