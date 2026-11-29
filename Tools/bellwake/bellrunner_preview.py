"""Assemble the wearable pieces for the browser's model viewer, in metres.

blender -b --python-exit-code 1 --python Tools/bellwake/bellrunner_preview.py [-- portrait.png]
"""
from pathlib import Path
import math
import sys
import bpy
from mathutils import Euler, Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from bellrunner import Tailor, arm, body, hand, head
import watchlight


def export_preview(portrait=None):
    root=Path(__file__).resolve().parents[2]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    mat=bpy.data.materials.new("BellrunnerCloth")
    mat.use_nodes=True
    node=mat.node_tree.nodes.new('ShaderNodeTexImage')
    node.image=bpy.data.images.load(str(root/'Assets/Resources/Bellwake/Textures/BellrunnerCloth.png'))
    node.interpolation='Closest'
    shader=mat.node_tree.nodes.get('Principled BSDF')
    mat.node_tree.links.new(node.outputs['Color'],shader.inputs['Base Color'])
    shader.inputs['Roughness'].default_value=.93
    t=Tailor(scene.collection,mat)


    def part(name,build):
        before=set(scene.objects)
        build()
        store=[o for o in scene.objects if o not in before and o.name not in ("LeftBoot","RightBoot")]
        return t.gather(store,name,(0,0,0))


    torso=part("Bellrunner",lambda: body(t))
    torso.location.z=.36
    for name in ("LeftBoot","RightBoot"):
        scene.objects[name].location.z+=.36
    face=part("RunnerHead",lambda: head(t))
    face.location.z=.49
    for side,label in [(-1,'Left'),(1,'Right')]:
        shoulder=Vector((side*.174,.004,.467))
        wrist=Vector((side*.212,-.030,.213) if side<0 else (side*.229,-.065,.251))
        sleeve=part(label+'Arm',lambda:arm(t))
        sleeve.rotation_euler=(shoulder-wrist).to_track_quat('Z','Y').to_euler()
        sleeve.location=(shoulder+wrist)*.5
        sleeve.scale=(.86,.85,(shoulder-wrist).length)
        palm=part(label+'Palm',lambda:hand(t,side))
        palm.location=wrist
        palm.rotation_euler=Euler((math.radians(-81),math.radians(side*15),math.radians(side*27)))
        palm.scale=(.77,)*3
    watchlight.attach(torso)
    out=root/'Tools/bellwake/.web-assets/BellrunnerPreview.glb'
    out.parent.mkdir(exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',export_animations=False,export_cameras=False,export_lights=False)
    if portrait is not None:
        cam=bpy.data.objects.new("Portrait lens",bpy.data.cameras.new('Portrait'))
        scene.collection.objects.link(cam);scene.camera=cam
        target=Vector((0,.012,.405))
        cam.location=(.90,-3.35,1.02)
        cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
        cam.data.type='ORTHO';cam.data.ortho_scale=.98
        scene.world=bpy.data.worlds.new('Midnight studio')
        scene.world.use_nodes=True
        scene.world.node_tree.nodes.get('Background').inputs['Color'].default_value=(.60,.69,.80,1)
        scene.world.node_tree.nodes.get('Background').inputs['Strength'].default_value=.30
        for name,loc,color,watts,area in [('Lantern',(-1.4,-1.9,2.5),(1,.82,.65),85,1.8),
                        ('Open sky',(1.6,-1.8,1.8),(.76,.90,1),50,1.8),
                        ('Moon rim',(.75,1.8,2.1),(.65,.81,1),110,1.4)]:
            lamp=bpy.data.lights.new(name,'AREA');lamp.energy=watts;lamp.color=color;lamp.size=area
            obj=bpy.data.objects.new(name,lamp);scene.collection.objects.link(obj);obj.location=loc
            obj.rotation_euler=(target-obj.location).to_track_quat('-Z','Y').to_euler()
        scene.render.engine='CYCLES';scene.cycles.samples=16;scene.cycles.use_denoising=False
        scene.view_settings.view_transform='Standard'
        scene.render.film_transparent=True
        scene.render.image_settings.file_format='PNG'
        scene.render.image_settings.color_mode='RGBA'
        scene.render.resolution_x=600;scene.render.resolution_y=700;scene.render.resolution_percentage=100
        scene.render.filepath=str(portrait)
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    portrait = Path(sys.argv[sys.argv.index("--") + 1]) if "--" in sys.argv else None
    export_preview(portrait)
