"""Build the thirty-two tabletop relics in Blender and export their painted meshes."""

import json
import sys
from pathlib import Path

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from atlas import DEST, ROOT
from fields import material
from mesh import Workshop
from relics import NAMES
import relic_east_models
import relic_west_models


def place_on_table(scene):
    # Both runtimes put the mesh origin at the centre of the stand's painted seal.
    vertices = [v for obj in scene.objects for v in obj.data.vertices]
    xs, ys, zs = zip(*(v.co for v in vertices))
    offset = Vector(((max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2, min(zs)))
    for vertex in vertices:
        vertex.co -= offset


def main():
    catalogue = json.loads((DEST.parent / "Journey.json").read_text())["dungeons"]
    assert [volume["relic"] for volume in catalogue] == NAMES
    output = DEST.parent / "Relics"
    output.mkdir(exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    paint = material("Watershed relic paintings")
    for index, volume in enumerate(catalogue):
        name = volume["relic"]
        scene = bpy.context.scene if index == 0 else bpy.data.scenes.new(name)
        scene.name = f"{index + 1:02d} · {name}"
        scene.unit_settings.system = "METRIC"
        workshop = Workshop(scene, volume["region"])
        workshop.group = name
        sculptor = relic_west_models if index < 16 else relic_east_models
        sculptor.sculpt(workshop, index)
        workshop.bake(paint)
        place_on_table(scene)
        workshop.export(f"{index:02d}", output, include_collision=False)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                space = area.spaces.active
                space.region_3d.view_distance = 1.45
                space.region_3d.view_location = (0, 0, 0.23)
                space.region_3d.view_rotation = Vector((-0.32, 1.0, -0.38)).to_track_quat("-Z", "Y")
                space.shading.color_type = "TEXTURE"
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / "Blender/PilgrimRelics.blend"), compress=True)


if __name__ == "__main__":
    main()
