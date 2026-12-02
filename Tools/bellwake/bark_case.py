"""Build the carved pause folio, its painted leaves and the objects that lift out of it."""
import json
import math
import sys
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
from PIL import Image, ImageDraw

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(Path(__file__).parent))
from bark_paint import CENTRES, GOLD, INK, LEAVES, diamond, leaf_paint, polygon, shield_back

OUT=ROOT/"Assets/Resources/Bellwake/Pack"
ATLAS=512
atlas=Image.new("RGB",(ATLAS,ATLAS),INK)
parts=[]
def start(name):
    global part
    part=dict(name=name,pos=[],indices=[],uv=[],light=[]);parts.append(part)
def face(verts,tex,light=1):
    """UV positions are atlas pixels, with the origin at top left."""
    n=len(part["pos"])//3
    for (x,y,z),(u,v) in zip(verts,tex):
        part["pos"].extend(round(k,5) for k in (x,y,z))
        part["uv"].extend((round(u/ATLAS,6),round(1-v/ATLAS,6)))
        part["light"].append(round(light,3))
    if len(verts)<=4:
        tris=[(0,j,j+1) for j in range(1,len(verts)-1)]
    else:
        tris=tessellate_polygon([[Vector(v) for v in verts]])
    for tri in tris:
        a,b,c=(Vector(verts[i]) for i in tri)
        if (b-a).cross(c-a).length_squared>1e-19:
            part["indices"].extend(n+i for i in tri)
def board(x,y,z):
    return ((x-128)*.002,(96-y)*.002,z)
def octagon(x0,y0,x1,y1,k):
    return [(x0+k,y0),(x1-k,y0),(x1,y0+k),(x1,y1-k),(x1-k,y1),(x0+k,y1),(x0,y1-k),(x0,y0+k)]
def board_face(points,z,origin,light=1):
    face([board(x,y,z) for x,y in points],[(origin[0]+x,origin[1]+y) for x,y in points],light)
def slope(a,b,za,zb,origin):
    for i in range(len(a)):
        j=(i+1)%len(a)
        pts=[a[i],a[j],b[j],b[i]]
        face([board(*p,z) for p,z in zip(pts,(za,za,zb,zb))],
             [(origin[0]+x,origin[1]+y) for x,y in pts],[.98,.83,.68,.64,.7,.9,1,1][i])
def slab(x0,y0,x1,y1,z,origin):
    board_face([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],z,origin)

# The backing is one shield-shaped piece. Map its reverse to a separate painting.
atlas.paste(shield_back(),(0,384))
outline=[(7,3),(249,3),(254,10),(254,151),(244,170),(216,182),(166,187),(128,202),(90,187),(40,182),(12,170),(2,151),(2,10)]
start("Tray")
for z,light in [(-.041,.95),(-.027,1)]:
    face([board(x,y,z) for x,y in outline],[(.5+x*.494,384.5+y*.46) for x,y in outline],light)
for i,a in enumerate(outline):
    b=outline[(i+1)%len(outline)]
    face([board(*a,-.041),board(*b,-.041),board(*b,-.027),board(*a,-.027)],
         [(1,391),(30,391),(30,403),(1,403)],.72)

# Cut actual holes in each leaf: surrounding plate, sunken leather, then bevels.
for k,(kind,title,pal) in enumerate(LEAVES):
    origin=((k%2)*256,(k//2)*192)
    atlas.paste(leaf_paint(kind,title,pal),origin)
    start("Plate"+kind)
    # Brass side rails and top/bottom corners follow the outline of the bark blank.
    board_face([(7,3),(249,3),(254,10),(254,43),(2,43),(2,10)],0,origin)
    board_face([(2,143),(254,143),(254,151),(244,170),(216,182),(166,187),(90,187),(40,182),(12,170),(2,151)],0,origin)
    # The tip remains bare heartwood. Face and backing meet along the same edge.
    tip=[(90,187),(166,187),(128,202)]
    face([board(x,y,0) for x,y in tip],[(.5+x*.494,384.5+y*.46) for x,y in tip],1)
    for i,a in enumerate(outline):
        b=outline[(i+1)%len(outline)]
        face([board(*a,-.027),board(*b,-.027),board(*b,0),board(*a,0)],
             [(8,409),(38,409),(38,415),(8,415)],.83)
    for rect in [(2,43,82,143),(230,43,254,143)]:slab(*rect,0,origin)
    # Exactly tile the 3 x 2 grid. Every cell has its own wall and recessed floor.
    for x,y in CENTRES:
        a=octagon(x-24,y-24,x+24,y+24,0)
        lip=octagon(x-22,y-22,x+22,y+22,3)
        bed=octagon(x-18,y-18,x+18,y+18,2)
        slope(a,lip,0,.001,origin);slope(lip,bed,.001,-.017,origin)
        board_face(bed,-.017,origin,.95)
    for x in (130,180):slab(x,43,x+2,143,0,origin)
    slab(82,91,230,95,0,origin)

# Each hand-sized object receives its own pixel painting. Shallow raised parts, hollow
# handles and faceted bodies remain visible from the back and in a tracked hand.
TILE=48
# Palette strips for the edges seen when inspecting an object side-on.
for row,ramp in enumerate([["#694d3e","#ab8761","#e1bd87","#705040"],
                          ["#49303a","#865642","#c69353","#f6d280"],
                          ["#264b48","#456e50","#88aa63","#5d8050"],
                          ["#3c475d","#789099","#d0ddd1","#68757c"]]):
    pen=ImageDraw.Draw(atlas)
    for y in range(6):
        pen.line([(136,460+row*8+y),(141,460+row*8+y)],fill=ramp[y%4])
def icon(name,index):
    global art,d,origin
    start(name);origin=(144+(index%7)*50,386+(index//7)*54)
    art=Image.new("RGB",(TILE,TILE),INK);d=ImageDraw.Draw(art)
def xyz(p,z):
    return ((p[0]-24)*.00184,(24-p[1])*.00184,z)
def uv(p):return (origin[0]+p[0]+.5,origin[1]+p[1]+.5)
def solid(points,color,low,high,edge=.72,outline=True):
    polygon(d,points,color,INK if outline else None)
    a=[xyz(p,low) for p in points];b=[xyz(p,high) for p in points]
    tex=[uv(p) for p in points]
    face(b,tex);face(a[::-1],tex[::-1],.82)
    for i in range(len(points)):
        j=(i+1)%len(points)
        row=2 if part["name"]=="Leaf" else 3 if part["name"]=="Fork" else 0 if part["name"] in ("Book","Slip","Alder","Sill","Cup") else 1
        y=460+row*8+.5
        face([a[i],a[j],b[j],b[i]],[(136.5,y),(140.5,y),(140.5,y+5),(136.5,y+5)],edge)
def stroke(points,c,width=1):d.line(points,fill=c,width=width)
def finish():atlas.paste(art,origin)
def tab(x,y,w,h):
    return [(x+1,y),(x+w-1,y),(x+w,y+1),(x+w,y+h-1),(x+w-1,y+h),(x+1,y+h),(x,y+h-1),(x,y+1)]
def body(rows,cols=8):
    rings=[]
    for y,r in rows:
        rings.append([(24+r*math.cos((i+.5)*2*math.pi/cols),y,
                       r*.00125*math.sin((i+.5)*2*math.pi/cols)) for i in range(cols)])
    def side(q):return xyz(q[:2],q[2])
    for a,b in zip(rings,rings[1:]):
        for i in range(cols):
            j=(i+1)%cols;points=[a[i],a[j],b[j],b[i]]
            face([side(q) for q in points],[uv(q[:2]) for q in points],.88+.12*abs(math.sin(i*2*math.pi/cols)))
    for ring in [rings[0],rings[-1]]:
        face([side(q) for q in ring],[uv(q[:2]) for q in ring],.68)
icon("Book",0)
solid([(6,11),(32,5),(41,10),(41,36),(17,43),(6,37)],"#85533f",-.008,0)
solid([(9,14),(33,8),(39,11),(39,35),(16,41),(9,36)],"#e5cb91",0,.004)
for y in range(17,37,3):stroke([(11,y),(15,y+2),(37,y-4)],"#ae8965")
solid([(6,10),(31,4),(39,7),(39,32),(13,39),(6,35)],"#297779",.004,.008)
stroke([(8,11),(14,14),(37,8)],"#99d4b8");stroke([(14,15),(14,36),(37,30)],"#123c4e",2)
stroke([(17,15),(35,10),(35,28),(17,33),(17,15)],"#c59854")
for j in (14,24,31):stroke([(7,j),(11,j+2)],"#edc77a",2)
# A gilt open eye and bent reed on the cover.
polygon(d,[(19,23),(24,17),(31,17),(28,23),(23,26)],"#e7bd72")
diamond(d,25,21,2,"#264b53");stroke([(20,28),(30,24)],"#e7bd72")
solid([(33,18),(41,16),(41,20),(35,22)],"#d29a51",.008,.011)
d.point((37,19),fill="#ffe2a0");finish()

icon("Bell",1)
# Open iron suspension loop with a visible hole above the bronze skirt.
for points in [[(18,15),(17,7),(20,4),(22,7),(21,15)],[(20,4),(29,4),(32,7),(30,9),(26,7),(21,7)],[(30,7),(32,7),(31,15),(28,15)]]:
    solid(points,"#b58e66",-.003,.004)
stroke([(19,7),(21,5),(27,5)],"#fff0ab")
polygon(d,[(16,13),(31,13),(32,19),(37,28),(41,32),(40,37),(31,40),(16,40),(8,36),(7,32),(13,25)],"#9a593b")
polygon(d,[(17,15),(23,15),(21,26),(15,31),(11,32),(15,24)],"#f1be62")
polygon(d,[(24,15),(28,16),(29,26),(34,31),(23,30)],"#d49049")
stroke([(16,17),(30,17)],"#ffe39a");stroke([(14,28),(24,26),(34,28)],"#573441")
stroke([(9,32),(16,34),(30,34),(39,31)],"#ffe49a",2)
stroke([(10,36),(18,38),(31,38),(39,35)],"#53363a",2)
for x in [16,24,32]:diamond(d,x,31,1,"#fff0ad")
body([(14,6),(17,8),(22,9),(28,13),(32,18),(35,18),(38,15),(37,11)])
solid(tab(21,37,6,6),"#755240",-.003,.003);stroke([(22,39),(25,40)],"#f2c07b")
finish()

icon("Leaf",2)
solid([(6,35),(9,26),(13,21),(11,17),(19,16),(20,10),(26,12),(33,6),(38,4),(39,14),(36,19),(39,20),(33,25),(35,27),(25,31),(23,35),(13,34),(8,39)],"#548d5c",-.002,.004)
polygon(d,[(10,32),(15,23),(20,18),(24,14),(28,16),(37,7),(34,17),(24,25)],"#a0be68")
stroke([(7,39),(17,29),(26,22),(36,10)],"#ead78a",2)
for pts in [[(17,28),(16,22)],[(21,26),(29,26)],[(25,21),(24,17)],[(29,17),(34,16)]]:stroke(pts,"#356b52")
solid([(7,37),(12,34),(15,36),(12,39),(8,41),(4,42)],"#c18a51",.005,.007);finish()

def paper(name,index,seal,stamp):
    icon(name,index)
    solid([(8,7),(37,7),(39,12),(36,14),(38,37),(34,41),(7,39),(9,34),(7,12)],"#c9a674",-.004,.003)
    polygon(d,[(10,10),(34,10),(34,14),(36,36),(9,36),(11,31)],"#efdab0")
    stroke([(8,9),(34,9),(36,11)],"#fff1c7")
    for j,length in [(15,18),(18,13),(21,17),(25,10),(28,12)]:
        stroke([(13,j),(17,j-1),(21,j),(13+length,j-1)],"#987657")
    stroke([(10,33),(21,35),(34,32)],"#b19471")
    polygon(d,[(27,30),(30,32),(29,41),(26,38),(23,40)],"#a43d40")
    solid([(25,27),(31,25),(36,29),(35,34),(30,37),(24,34)],seal,.003,.008)
    stroke(stamp,"#fff0bb");finish()
paper("Slip",3,"#a74342",[(27,32),(29,29),(31,28),(32,32),(29,33)])
paper("Alder",4,"#397550",[(26,32),(32,28),(31,32),(28,33)])
paper("Sill",5,"#406e94",[(26,31),(28,30),(30,32),(33,30)])
paper("Cup",6,"#88578a",[(27,29),(28,33),(31,33),(33,29),(27,29)])

icon("Lamp",7)
for pts in [[(15,15),(14,10),(17,5),(19,6),(18,14)],[(17,5),(21,3),(29,4),(33,9),(30,10),(27,7),(21,6)],[(30,9),(33,9),(33,15),(30,16)]]:solid(pts,"#ad8251",-.003,.003)
polygon(d,[(11,19),(17,13),(31,13),(37,19),(34,34),(37,37),(34,41),(14,41),(11,38),(14,34)],"#8f6446")
polygon(d,[(15,20),(23,18),(24,34),(16,34)],"#ef9c45")
polygon(d,[(25,19),(32,20),(31,33),(25,35)],"#fff0aa")
stroke([(18,31),(19,26),(21,24),(21,31)],"#ffdf80",2)
for pts in [[(13,20),(23,21),(35,19)],[(14,34),(24,36),(34,33)],[(12,38),(24,40),(36,37)]]:stroke(pts,"#f1c47b",2)
stroke([(23,21),(24,35)],"#754c3b",2);stroke([(16,21),(17,31)],"#fff2ac")
body([(14,6),(18,15),(21,14),(33,11),(36,15),(39,14),(41,10)],6);finish()

icon("Coin",8)
solid([(15,8),(31,8),(39,16),(39,30),(30,39),(16,39),(8,31),(8,17)],"#d2a15a",-.004,.004)
d.line([(13,17),(19,12),(30,12),(35,17),(35,29),(29,35),(18,35),(12,29),(12,18)],fill="#80573e")
diamond(d,24,23,7,"#ffdf8a");diamond(d,24,23,4,"#9f6b49");finish()
icon("Arrow",9)
solid([(14,10),(24,10),(38,24),(24,38),(14,38),(27,24)],"#ffe4a0",.002,.007)
stroke([(16,12),(24,12),(35,24)],"#fff6ce");finish()

icon("Fork",10)
solid([(11,5),(15,5),(16,22),(19,25),(23,25),(26,21),(26,5),(31,5),(31,23),
       (27,29),(24,31),(24,41),(17,42),(17,30),(12,26)],"#82969c",-.004,.003)
stroke([(13,7),(14,22),(17,26)],"#dae4d5");stroke([(28,7),(28,22),(24,27)],"#dae4d5")
solid([(16,31),(24,30),(25,40),(22,44),(17,43)],"#985240",.003,.006)
for y in (33,36,39):stroke([(18,y+1),(23,y-1)],"#e0ac6d")
finish()

icon("Whistle",11)
solid([(4,29),(15,27),(18,20),(25,17),(28,11),(34,10),(38,14),(44,16),(39,19),
       (36,19),(34,27),(29,32),(20,34),(14,33),(6,36)],"#a76540",-.006,.006)
polygon(d,[(16,28),(22,22),(30,19),(27,25),(22,29)],"#578477",INK)
stroke([(18,28),(26,23)],"#9ac19a")
polygon(d,[(29,15),(33,12),(36,15),(38,16),(33,18),(30,17)],"#e2b875")
d.point((34,14),fill=INK);stroke([(8,31),(15,29)],"#edbc78")
for x,y in [(22,20),(26,18)]:d.rectangle((x,y,x+1,y+1),fill=INK)
finish()

# Selection corners are a single mesh that moves around the slot on focus.
start("Cursor")
for sx in [-1,1]:
    for sy in [-1,1]:
        pts=[(x*sx,y*sy,.007) for x,y in [(.046,.027),(.046,.046),(.027,.046),(.032,.041),(.041,.041),(.041,.032)]]
        face(pts,[(496,500)]*len(pts))
atlas.paste("#ffdd7d",(494,498,500,504))
atlas.save(OUT/"CasePaint.png")
bpy.ops.object.select_all(action="SELECT");bpy.ops.object.delete(use_global=False)
material=bpy.data.materials.new("Painted bark, silk and bronze");material.use_nodes=True
tex=material.node_tree.nodes.new("ShaderNodeTexImage")
tex.image=bpy.data.images.load(str(OUT/"CasePaint.png"));tex.image.pack();tex.interpolation="Closest"
material.node_tree.links.new(tex.outputs["Color"],material.node_tree.nodes.get("Principled BSDF").inputs["Base Color"])
for idx,p in enumerate(parts):
    m=bpy.data.meshes.new(p["name"]);verts=list(zip(*[iter(p["pos"])]*3))
    m.from_pydata([(x,-z,y) for x,y,z in verts],[],list(zip(*[iter(p["indices"])]*3)));m.materials.append(material)
    layer=m.uv_layers.new()
    for loop in m.loops:layer.data[loop.index].uv=p["uv"][loop.vertex_index*2:loop.vertex_index*2+2]
    obj=bpy.data.objects.new(p["name"],m);bpy.context.collection.objects.link(obj)
    if 1<idx<=4:obj.location.x=(idx-1)*.55
    if idx>4:obj.location=(.12*(idx-5),0,.33)
catalogue=json.loads((ROOT/"Assets/Resources/Bellwake/Pilgrimage/Journey.json").read_text())
(OUT/"BarkCase.json").write_text(json.dumps(dict(parts=parts,relicNames=[d["relic"] for d in catalogue["dungeons"]]),separators=(",",":"))+"\n")
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/"Blender/BarkCase.blend"))
