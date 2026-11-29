"""Pip, the watercourse beetle and the throat-singing mire skipper."""
import math
import bpy
from mathutils import Vector


def wing(t,name,outline):
    n=len(outline);points=[(x,y,z+dz) for dz in (-.004,.004) for x,y,z in outline]
    faces=[tuple(range(n)),tuple(range(n,2*n))[::-1]]
    faces.extend(((i+1)%n,i,n+i,n+(i+1)%n) for i in range(n))
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(points,[],faces);mesh.update()
    obj=bpy.data.objects.new(name,mesh);t.collection.objects.link(obj);mesh.materials.append(t.material)
    if mesh.polygons[1].normal.z<0:
        for poly in mesh.polygons:poly.flip()
    xs=[abs(p[0]) for p in outline];ys=[p[1] for p in outline]
    for face in mesh.polygons:
        coords=[((xs[v%n]-min(xs))/(max(xs)-min(xs)),(max(ys)-ys[v%n])/(max(ys)-min(ys))) for v in face.vertices] if face.index<2 else [(0,0),(1,0),(1,.12),(0,.12)]
        t.patch(mesh,face,'wing',coords)
    return obj


def moth(t,light_material):
    t.seed('Pip velvet hood',0,-.046,.016,.058,.072,.055,'mask',10)
    t.seed('Pollen ruff',0,0,.015,.066,.055,.051,'mothfur',10)
    light=t.rings('Warm lamp abdomen',[(0,.058,-.038,.017,.032),(0,.068,-.02,.044,.073),
        (0,.065,.006,.053,.083),(0,.063,.027,.043,.071),(0,.065,.036,.026,.042)],'lamp',10)
    light.data.materials[0]=light_material
    # Put the entire old lamp texture on the abdomen. Its emission is shared
    # with the lantern render in native Unity.
    uv=light.data.uv_layers.active
    for loop in uv.data:loop.uv=((loop.uv.x-.5)*4,(loop.uv.y-.75)*4)
    for s,side in [(-1,'Left'),(1,'Right')]:
        t.seed('Night eye',s*.034,-.100,.023,.018,.015,.019,'horn')
        t.seed('Eye glint',s*.035,-.113,.03,.006,.003,.006,'lamp')
        t.sleeve('Velvet feeler',(s*.024,-.09,.049),(s*.080,-.126,.109),[(0,.007,.006),(.6,.005,.005),(1,.004,.003)],'mask',6)
        for j in range(3):
            v=j/3;a=Vector((s*.037,-.104,.059)).lerp(Vector((s*.08,-.126,.109)),v)
            t.sleeve('Feather tip',a,tuple(a+Vector((s*(.023-.004*j),.008,.018))),[(0,.006,.005),(.60,.008,.004),(1,.002,.002)],'mothfur',6)
        outline=[(.032,-.045,.015),(.090,-.072,.04),(.191,-.108,.065),(.296,-.092,.093),
            (.313,-.069,.094),(.253,-.018,.080),(.201,.017,.058),(.14,.044,.049),
            (.207,.056,.050),(.212,.081,.060),(.165,.099,.048),(.129,.099,.037),
            (.103,.147,.030),(.096,.183,.023),(.075,.169,.023),(.080,.117,.024),(.045,.071,.015)]
        vane=wing(t,side+'Wing',[(s*x,y,z) for x,y,z in outline])
        t.gather([vane],side+'Wing',(s*.032,0,.014))


def eye(t,x,y,z,rx,ry,rz,paint='eye'):
    t.rings('Ochre watchful eye',[(x,y,z+h*rz,rx*r,ry*r) for h,r in [(-1,.16),(-.58,.81),(.1,1),(.7,.74),(1,.16)]],
            'horn',10,True,(paint,x-rx,x+rx,z-rz,z+rz))


def beetle(t):
    t.seed('Armoured belly',0,.021,.164,.215,.299,.125,'leg',12)
    parts=[t.rings('Jasper shell',[(0,.015,.142,.178,.265),(0,.022,.190,.252,.333),
        (0,.020,.275,.264,.325),(0,.043,.347,.218,.278),(0,.047,.394,.132,.199),
        (0,.047,.409,.043,.090)],'carapace',12)]
    parts.append(t.rings('Shell flange',[(0,.024,.174,.246,.328),(0,.024,.183,.260,.339),(0,.024,.199,.256,.334)],'copper',12))
    for s in [-1,1]:
        parts.append(t.sleeve('Raised enamel ridge',(s*.046,-.16,.338),(s*.085,.20,.321),[(0,.021,.014),(.45,.034,.021),(1,.014,.009)],'stripe',8))
    t.gather(parts,'Shell',(0,.020,.245))
    t.rings('Visored beetle head',[(0,-.259,.087,.08,.085),(0,-.261,.121,.150,.132),(0,-.268,.201,.170,.143),
        (0,-.245,.269,.143,.118),(0,-.232,.292,.066,.069)],'beetleface',10)
    t.sleeve('Brow horn',(0,-.373,.21),(0,-.424,.314),[(0,.041,.035),(.6,.028,.024),(1,.018,.015)],'copper',8)
    for s in [-1,1]:
        t.sleeve('Fork of the brow horn',(0,-.421,.305),(s*.038,-.445,.338),[(0,.018,.016),(1,.003,.004)],'horn',6)
        eye(t,s*.107,-.361,.201,.053,.031,.046,'facet')
        for j in range(3):
            x=s*(.185-.019*abs(j-1));y=(j-1)*.18
            hip=(x,y,.170);knee=(s*(.282+.035*(j==1)),y+.041,.133);foot=(s*(.327+.018*(j==1)),y-.051,.022)
            t.sleeve('Hinged upper leg',hip,knee,[(0,.035,.033),(.65,.038,.032),(1,.031,.031)],'leg',7)
            t.sleeve('Bent river foot',knee,foot,[(0,.032,.031),(.68,.025,.021),(1,.014,.014)],'copper',7)
            t.seed('Rock-gripping toe',foot[0],foot[1]-.02,.017,.020,.048,.017,'horn')


def skipper(t):
    t.rings('Dappled water coat',[(0,.051,.029,.145,.190),(0,.061,.085,.225,.270),(0,.08,.169,.252,.294),
            (0,.089,.238,.199,.253),(0,.093,.278,.106,.192)],'hide',12)
    moving=[t.rings('Orange air sac',[(0,-.145,.06,.101,.116),(0,-.170,.102,.194,.172),
        (0,-.171,.147,.242,.185),(0,-.151,.188,.231,.166),(0,-.140,.204,.158,.137)],'throat',12),
        t.rings('Dark mouth line',[(0,-.176,.17,.191,.174),(0,-.175,.177,.226,.184),(0,-.165,.186,.20,.178)],'horn',12)]
    t.gather(moving,'Broad jaw',(0,-.099,.162))
    t.rings('Broad marsh brow',[(0,-.170,.174,.222,.179),(0,-.168,.204,.237,.188),(0,-.137,.250,.200,.148),
         (0,-.129,.269,.134,.111)],'hide',12)
    for s in [-1,1]:
        x=s*.127
        t.seed('Raised eye socket',x,-.183,.258,.081,.077,.083,'hide',10)
        eye(t,x,-.235,.280,.055,.046,.052)
        t.seed('Small nostril',s*.045,-.331,.229,.012,.011,.005,'horn')
        t.sleeve('Dappled eye arch',(s*.085,-.215,.314),(s*.170,-.176,.303),
                 [(0,.011,.011),(.42,.017,.016),(1,.008,.009)],'hide',7)
        t.sleeve('Bronze cheek stripe',(s*.178,-.299,.183),(s*.238,-.133,.208),
                 [(0,.008,.008),(.42,.013,.012),(1,.007,.006)],'gill',6)
        t.sleeve('Waist stripe',(s*.237,-.070,.177),(s*.189,.262,.179),
                 [(0,.021,.019),(.48,.027,.019),(1,.007,.005)],'gill',7)
        for u in range(3):
            t.seed('Dorsal pebble',s*(.095+.027*u),.098+.048*u,.258-.024*u,
                   .023,.032,.014,'leg',7)
        for j in range(3):
            y=-.127+.05*j
            a=(s*.188,y,.205-.004*j);b=(s*(.308+.009*j),y+.055+.014*j,.303-.041*j)
            t.sleeve('Fan-shaped breathing gill',a,b,[(0,.036,.021),(.55,.036,.017),(1,.005,.004)],'gill',7)
        t.seed('Folding haunch',s*.211,.170,.104,.100,.156,.101,'leg',10)
        for j,(x,y) in enumerate([(.258,.14),(.181,-.120)]):
            knee=(s*x,y,.115 if j==0 else .143);heel=(s*(x+.047),y-.105,.032)
            t.sleeve('Folded ankle',knee,heel,[(0,.044,.039),(.65,.034,.03),(1,.021,.020)],'leg',8)
            for u in [-1,0,1]:
                toe=(heel[0]+s*(.018+u*.024),heel[1]-.055+abs(u)*.01,.011)
                t.sleeve('Splayed webbed toe',heel,toe,[(0,.019,.012),(.68,.017,.012),(1,.009,.008)],'web',6)
