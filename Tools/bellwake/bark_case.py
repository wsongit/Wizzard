"""Build the cradle, fittings and pack miniatures in Blender's mesh editor coordinates."""
import json
import math
import random
from pathlib import Path
import bpy
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "Assets/Resources/Bellwake/Pack"
OUT.mkdir(exist_ok=True)
rng = random.Random(487)
palette = [(109,69,41),(62,36,29),(173,119,65),(38,54,49),(171,126,60),(38,105,96),(207,185,132),(148,66,45)]
atlas = Image.new("RGB",(256,128))
for i,base in enumerate(palette):
    tile=Image.new("RGB",(64,64))
    for y in range(64):
        for x in range(64):
            grain=math.sin(x*.52+math.sin(y*.086+x*.064)*1.1)
            n=rng.randrange(-6,7)+grain*(15 if i<3 else 4)
            tile.putpixel((x,y),tuple(int(max(0,min(255,c+n))) for c in base))
    pen=ImageDraw.Draw(tile)
    if i<3:
        for j in range(8):
            x,y=rng.randrange(64),rng.randrange(64)
            pen.line([(x,y),(x-2,y+7),(x-2,y+17),(x-4,y+22)], fill=tuple(c-19 for c in base),width=1)
    if i < 3:
        # Splintered cork ridges and small lichen curls survive nearest filtering.
        for j in range(13):
            x,y=rng.randrange(64),rng.randrange(-15,64)
            pts=[(x,y),(x-2,y+5),(x-3,y+13),(x-1,y+18)]
            pen.line(pts, fill=tuple(c-25 for c in base),width=2)
            pen.line([(a+2,b) for a,b in pts],fill=tuple(c+17 for c in base))
    atlas.paste(tile,((i%4)*64,(i//4)*64))
atlas.save(OUT/'CasePaint.png')
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
material=bpy.data.materials.new('CasePaint')
material.use_nodes=True
tex=material.node_tree.nodes.new('ShaderNodeTexImage')
tex.image=bpy.data.images.load(str(OUT/'CasePaint.png'));tex.image.pack();tex.interpolation='Closest'
material.node_tree.links.new(tex.outputs['Color'],material.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
parts=[]
def face(points,tile,brightness):
    n=len(part['pos'])//3
    widths=[max(q[a] for q in points)-min(q[a] for q in points) for a in range(3)]
    axes=sorted(range(3),key=lambda a:widths[a],reverse=True)[:2]
    for i,(x,y,z) in enumerate(points):
        u,v=((.04,.04),(.96,.04),(.96,.96),(.04,.96))[i%4]
        if len(points)>4:
            # Planar mapping on the polygon cap avoids pinched spokes at the centre.
            a,b=axes
            u=.04+.92*(points[i][a]-min(q[a] for q in points))/widths[a]
            v=.04+.92*(points[i][b]-min(q[b] for q in points))/widths[b]
        part['pos'].extend(round(a,6) for a in (x,y,z))
        part['uv'].extend(((tile%4+u)/4,(1-tile//4+v)/2))
        part['light'].append(brightness)
    for i in range(1,len(points)-1):part['indices'].extend((n,n+i,n+i+1))
def ring(a,b,tile,light=1):
    for i in range(len(a)):
        j=(i+1)%len(a)
        shade=.85+.15*math.cos(2*math.pi*i/len(a)-.9)
        face([a[i],a[j],b[j],b[i]],tile,light*shade)
def rect(x,y,w,h,z,k=.008):
    return [(x+u,y+v,z) for u,v in [(-w+k,-h),(w-k,-h),(w,-h+k),(w,h-k),(w-k,h),(-w+k,h),(-w,h-k),(-w,-h+k)]]
def plaque(x,y,w,h,z,tile,depth=.009,k=.006):
    a=rect(x,y,w,h,z,k);b=rect(x,y,w,h,z+depth,k)
    face(list(reversed(a)),tile,.55);ring(a,b,tile,.76);face(b,tile,1)
def start(name):
    global part
    part=dict(name=name,pos=[],indices=[],uv=[],light=[]);parts.append(part)
def lathe(rows,n,tile):
    rings=[[(r*math.cos(2*math.pi*i/n),y,r*math.sin(2*math.pi*i/n)) for i in range(n)] for r,y in rows]
    for a,b in zip(rings,rings[1:]):ring(list(reversed(a)),list(reversed(b)),tile)
    face(rings[0],tile,.7);face(list(reversed(rings[-1])),tile,1)
start('Tray')
# Four individual timber cells. The upper faces stop at the socket lips.
for x in (-.106,.106):
 for y in (-.065,.065):
    outer=rect(x,y,.106,.065,0,.001)
    mouth=rect(x,y,.090,.052,0,.012)
    bevel=rect(x,y,.084,.046,-.006,.010)
    floor=rect(x,y,.077,.040,-.029,.008)
    ring(outer,mouth,0);ring(mouth,bevel,2);ring(bevel,floor,1,.76);face(floor,3,.78)
# The bark blank tapers into a shield point below the last crossbar.
outline=[(-.213,-.113),(-.203,-.147),(-.155,-.168),(-.08,-.179),(0,-.207),
         (.08,-.179),(.155,-.168),(.203,-.147),(.213,-.113),(.202,.142),(-.202,.142)]
back=[(x,y,-.047) for x,y in outline];front=[(x,y,-.032) for x,y in outline]
face(list(reversed(back)),0,.72);ring(back,front,1,.75);face(front,0,.9)
plaque(0,0,.217,.138,-.047,0,.014)
for sign in (-1,1):
    for j in range(3):
        x=sign*(.020+j*.034);y=-.181+j*.005
        face([(x,y,-.030),(x+sign*.012,y+.010,-.030),
              (x+sign*.030,y+.011,-.030),(x+sign*.016,y+.002,-.030)],2,.98)
face([(-.009,-.177,-.029),(0,-.192,-.029),(.009,-.177,-.029),(0,-.167,-.029)],5,1)
for x in (-.221,.221):plaque(x,0,.009,.155,-.028,2,.036)
for y in (-.148,.148):plaque(0,y,.229,.017,-.03,0,.036)
for x in (-.201,.201):
 for y in (-.146,.146):plaque(x,y,.009,.009,.006,4,.004,.006)
# Contrasting marquetry around a seed-shaped crest; the centre remains open for the page name.
for x in (-.177,.177):
 face([(x-.009,.147,.008),(x,.137,.008),(x+.009,.147,.008),(x,.157,.008)],5,1)
# Overlapping bark scales form the living edges. The inset trim stays clear of the pockets.
for sign in (-1,1):
 for j in range(6):
    x=sign*.222;y=-.128+j*.045
    face([(x-sign*.005,y-.011,.009),(x+sign*.012,y+.004,.012),
          (x+sign*.015,y+.029,.01),(x-sign*.004,y+.019,.014)],0,.91+j%2*.09)
 for j in range(3):
    x=sign*(.019+j*.016)
    face([(x,.001,.006),(x+sign*.008,.006,.006),(x+sign*.013,.002,.006),(x+sign*.006,-.003,.006)],5,.9)
def seed(x,y,w,h,z,tile):
    face([(x-w,y,z),(x-w*.5,y+h*.63,z),(x+w,y+h,z),(x+w*.64,y+h*.12,z)],tile,1)
start('Bell');lathe([(.022,-.027),(.024,-.023),(.019,-.016),(.013,.007),(.006,.013),(.005,.021)],10,4)
lathe([(.023,-.023),(.025,-.02),(.022,-.018)],10,2)
lathe([(.009,.013),(.009,.017),(.006,.019)],8,2)
lathe([(.005,.019),(.008,.025),(.007,.03),(.004,.033)],8,1)
start('Book');plaque(0,0,.036,.027,-.008,6,.012);plaque(0,0,.038,.029,.004,5,.004)
plaque(-.028,0,.004,.028,.008,2,.002);plaque(.008,0,.009,.009,.008,4,.002)
seed(.006,-.005,.014,.017,.011,4)
for y in (-.02,.02):plaque(-.028,y,.007,.002,.011,4,.002,.001)
start('Leaf');face([(-.031,-.018,0),(.002,-.021,.003),(.031,.024,0),(-.003,.022,.005)],5,1)
face([(-.034,-.025,.004),(.027,.02,.006),(-.024,-.021,.006)],4,1)
start('Slip');plaque(0,0,.033,.026,-.006,6,.01)
for y in (.013,.007,0):plaque(-.004,y,.02,.001,.005,1,.001,.0005)
plaque(.015,-.014,.007,.007,.005,7,.003,.004)
start('Lamp');lathe([(.018,-.028),(.023,-.022),(.018,-.017)],8,4)
lathe([(.017,-.017),(.016,.017)],8,6);lathe([(.023,.018),(.021,.022),(.006,.031)],8,4)
start('Coin');lathe([(.024,-.004),(.026,0),(.024,.004)],10,4)
start('Arrow');face([(-.013,-.012,.013),(.005,0,.013),(-.013,.012,.013)],6,1)
for idx,p in enumerate(parts):
    mesh=bpy.data.meshes.new(p['name'])
    vs=list(zip(*[iter(p['pos'])]*3));tri=list(zip(*[iter(p['indices'])]*3))
    mesh.from_pydata([(x,-z,y) for x,y,z in vs],[],tri);mesh.materials.append(material)
    uv=mesh.uv_layers.new()
    for loop in mesh.loops:uv.data[loop.index].uv=p['uv'][loop.vertex_index*2:loop.vertex_index*2+2]
    obj=bpy.data.objects.new(p['name'],mesh);bpy.context.collection.objects.link(obj)
    if idx:obj.location.x=.34+idx*.09
(OUT/'BarkCase.json').write_text(json.dumps({'parts':parts,'relicNames':[d['relic'] for d in json.loads((ROOT/'Assets/Resources/Bellwake/Pilgrimage/Journey.json').read_text())['dungeons']]},separators=(',',':'))+'\n')
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'Blender/BarkCase.blend'))
