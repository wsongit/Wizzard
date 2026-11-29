"""Build the watch keeper's pocket lantern and its editable Blender source.

blender -b --python-exit-code 1 --python Tools/bellwake/watchlight.py
"""
from math import cos, pi, sin, tau
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parents[2]
MODEL = ROOT / "Assets/Resources/Bellwake/Wayfarer/Watchlight.fbx"
# The torso's origin is above the belt. +X is the free hip, -Y is coat front.
MOUNT = (.124, -.160, -.210)
PAINT = {
    "horn": (1,1,30,30), "side horn": (2,1,8,30), "bronze": (33,1,62,14), "brass": (33,17,62,30),
    "leather": (1,33,30,62), "iron": (33,33,46,62), "enamel": (49,33,62,62),
}


def material():
    mat = bpy.data.materials.new("WatchlightPaint")
    mat.use_nodes = True
    tree = mat.node_tree
    node = tree.nodes.new("ShaderNodeTexImage")
    node.image = bpy.data.images.load(str(ROOT / "Assets/Resources/Bellwake/Textures/WatchlightPaint.png"))
    node.image.pack()
    node.interpolation = "Closest"
    shader = tree.nodes.get("Principled BSDF")
    tree.links.new(node.outputs["Color"], shader.inputs["Base Color"])
    shader.inputs["Roughness"].default_value = .90
    # The wick is drawn in the horn. A weak emissive wash survives moonlight
    # without adding a scene light, transparency sort or a second draw.
    tree.links.new(node.outputs["Color"], shader.inputs["Emission Color"])
    shader.inputs["Emission Strength"].default_value = .16
    return mat


def model(collection):
    vertices, faces, ink, groups = [], [], [], {}

    def face(points, swatch, group, coords=None):
        begin = len(vertices)
        vertices.extend(points)
        faces.append(tuple(range(begin, begin+len(points))))
        groups.setdefault(group, []).extend(faces[-1])
        if coords is None:
            if len(points)==4:
                coords = [(0,0),(1,0),(1,1),(0,1)]
            else:
                coords = [(.5+.46*cos(tau*i/len(points)), .5+.46*sin(tau*i/len(points))) for i in range(len(points))]
        x0,y0,x1,y1=PAINT[swatch]
        ink.append([((x0+.5+(x1-x0)*u)/64, 1-(y1+.5-(y1-y0)*v)/64) for u,v in coords])

    def ring(z, radius):
        return [(radius*cos(tau*i/6), radius*.87*sin(tau*i/6), z) for i in range(6)]

    def edges(lower, upper, swatch, group):
        for i in range(6):
            j = (i+1)%6
            face([lower[i],lower[j],upper[j],upper[i]],swatch,group)

    base = ring(.004,.034)
    heel = ring(.008,.045)
    bottom = ring(.016,.046)
    lip = ring(.020,.041)
    face(base[::-1],"iron","Foot")
    edges(base,heel,"iron","Foot")
    edges(heel,bottom,"enamel","Enamel bands")
    edges(bottom,lip,"brass","Foot")
    pane_top=ring(.078,.044)
    # The front and rear panes show the one wick. The adjacent panes pick up
    # its amber reflection, so a three-quarter view never shows three flames.
    for i in range(6):
        j=(i+1)%6
        swatch="horn" if i in (1,4) else "side horn"
        face([lip[i],lip[j],pane_top[j],pane_top[i]],swatch,"Horn panels")
    # Folded corner seams are metal strips on the convex horn, flush at their tips.
    for i in range(6):
        a,b=Vector(lip[i]),Vector(pane_top[i])
        edge=Vector((-sin(tau*i/6), .87*cos(tau*i/6), 0))*.0038
        outer=Vector((cos(tau*i/6),.87*sin(tau*i/6),0))*.0028
        face([a-edge, a+outer, b+outer, b-edge],"bronze","Folded corners")
        face([a+outer, a+edge, b+edge, b+outer],"brass","Folded corners")

    apron=ring(.079,.049)
    cornice=ring(.085,.050)
    top=ring(.103,.022)
    crown=ring(.107,.021)
    edges(pane_top,apron,"iron","Roof")
    edges(apron,cornice,"enamel","Enamel bands")
    # Build a real triangular pierced vent into each bronze roof panel.
    for i in range(6):
        j = (i+1)%6
        a,b,c,d = map(Vector,(cornice[i],cornice[j],top[j],top[i]))
        def at(u,v): return a.lerp(b,u).lerp(d.lerp(c,u),v)
        p,q,r = at(.26,.28),at(.74,.28),at(.50,.79)
        face([a,b,q,p],"bronze","Pierced cap")
        face([b,c,r,q],"brass","Pierced cap")
        face([c,d,r],"bronze","Pierced cap")
        face([d,a,p,r],"bronze","Pierced cap")
    edges(top,crown,"brass","Roof")
    face(crown,"iron","Roof")
    face(ring(.082,.046),"iron","Vent backing")

    # Square-section wrought-iron bail. Its open centre shows the belt behind it.
    path=[(-.033,.088),(-.032,.110),(-.023,.126),(-.008,.132),
          (.008,.132),(.023,.126),(.032,.110),(.033,.088)]
    sections=[]
    for i,(x,z) in enumerate(path):
        left=Vector(path[max(0,i-1)]);right=Vector(path[min(i+1,len(path)-1)])
        tangent=(right-left).normalized()
        dx,dz=tangent.y*.0038,-tangent.x*.0038
        sections.append([(x+dx,.007,z+dz),(x-dx,.007,z-dz),(x-dx,-.002,z-dz),(x+dx,-.002,z+dz)])
    for a,b in zip(sections,sections[1:]):
        for i in range(4):
            j=(i+1)%4
            face([a[j],b[j],b[i],a[i]],"iron","Iron bail")

    # A leather tab passes ALONG the belt face then folds ahead of the iron.
    profile=[(.045,.157),(.017,.149),(-.005,.144),(-.010,.138),(-.008,.128),
             (.000,.124),(.009,.126),(.017,.136),(.027,.142),(.047,.145)]
    width=.012
    for (y,z),(yy,zz) in zip(profile,profile[1:]+profile[:1]):
        face([(-width,y,z),(-width,yy,zz),(width,yy,zz),(width,y,z)],"leather","Stitched belt tab")
    for sign in [-1,1]:
        outline=[(sign*width,y,z) for y,z in profile]
        face(outline if sign>0 else outline[::-1],"leather","Stitched belt tab")

    mesh=bpy.data.meshes.new("Hinged horn watch lantern")
    mesh.from_pydata(vertices,[],faces)
    mesh.update()
    obj=bpy.data.objects.new("Watchlight",mesh)
    collection.objects.link(obj)
    mesh.materials.append(material())
    uv=mesh.uv_layers.new(name="Lantern painting")
    for f,coords in zip(mesh.polygons,ink):
        for i,p in zip(f.loop_indices,coords):
            uv.data[i].uv=p
    for name,indices in groups.items():
        obj.vertex_groups.new(name=name).add(indices,1.0,"REPLACE")
    return obj


def attach(torso):
    """Append the packed studio model, preserving edits made in Blender."""
    source=ROOT/"Blender/Bellwake/Watchlight.blend"
    with bpy.data.libraries.load(str(source)) as (library,loaded):
        loaded.objects=["Watchlight"]
    lamp=loaded.objects[0]
    torso.users_collection[0].objects.link(lamp)
    lamp.parent=torso


def export_fbx():
    # Saved vertices use the torso pivot so the Unity wearer can parent at identity.
    bpy.ops.export_scene.fbx(filepath=str(MODEL), object_types={"MESH"},
                             axis_forward="-Z", axis_up="Y", bake_anim=False, path_mode="STRIP")


def make_source():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    lamp = model(scene.collection)
    lamp.data.transform(Matrix.Translation(Vector(MOUNT)))
    bpy.context.view_layer.objects.active = lamp
    lamp.select_set(True)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=="VIEW_3D":
                area.spaces.active.region_3d.view_distance=.28
                area.spaces.active.region_3d.view_location=Vector(MOUNT)+Vector((0,0,.080))
                area.spaces.active.shading.color_type="TEXTURE"
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/"Blender/Bellwake/Watchlight.blend"), compress=True)
    export_fbx()


if __name__=="__main__":
    make_source()
