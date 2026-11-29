"""The bell-road custom in four materials: alder, reed, fired copper and slate."""
import math

from mathutils import Vector
import bpy
from atelier import geometry, load_paint, marker
from votive_paint import TILES


def tile_uv(pigment, u, v):
    i=TILES.index(pigment)
    return ((32*(i%4)+1.5+29*u)/128,1-(32*(i//4)+30.5-29*v)/128)


class Shrine:
    def __init__(self, x, y, yaw, scale=1):
        self.x,self.y,self.scale=x,y,scale
        self.c,self.s=math.cos(yaw),math.sin(yaw)
        load_paint("RoadVotives")

    def mesh(self, name, pts, faces, materials, uv=None, group="Set"):
        world=[(self.x+self.scale*(a*self.c-b*self.s),self.y+self.scale*(a*self.s+b*self.c),self.scale*c) for a,b,c in pts]
        loops=[]
        for j,face in enumerate(faces):
            material=materials if isinstance(materials,str) else materials[j]
            if uv is None or uv[j] is None:
                p=[Vector(pts[i]) for i in face]
                n=(p[1]-p[0]).cross(p[2]-p[0])
                axes=[i for i in range(3) if i!=max(range(3),key=lambda a:abs(n[a]))]
                bounds=[(min(q[k] for q in p),max(q[k] for q in p)) for k in axes]
                coords=[[(q[k]-lo)/max(.00001,hi-lo) for k,(lo,hi) in zip(axes,bounds)] for q in p]
            else:
                coords=uv[j]
            loops.extend(tile_uv(material,*w) for w in coords)
        return geometry(name,world,faces,"RoadVotives",group,loops)

    def pipe(self,name,route,mat,n=6):
        centers=[Vector(q[:3]) for q in route]
        pts=[]
        before=None
        for i,(p,q) in enumerate(zip(centers,route)):
            direction=(centers[min(i+1,len(route)-1)]-centers[max(i-1,0)]).normalized()
            if before is None:
                ref=Vector((0,1,0)) if abs(direction.y)<.90 else Vector((1,0,0))
                side=direction.cross(ref).normalized()
            else:
                side=(before-direction*direction.dot(before)).normalized()
            before=side
            up=direction.cross(side)
            for j in range(n):
                a=j*math.tau/n
                pts.append(p+q[3]*(side*math.cos(a)+up*math.sin(a)))
        faces=[tuple(reversed(range(n)))]
        uv=[None]
        for i in range(len(route)-1):
            for j in range(n):
                a=n*i+j;b=n*i+(j+1)%n
                faces.append((a,b,b+n,a+n))
                uv.append([(0,0),(1,0),(1,1),(0,1)])
        faces.append(tuple(range(len(pts)-n,len(pts))));uv.append(None)
        return self.mesh(name,pts,faces,mat,uv)

    def vessel(self,name,x,y,profile,materials,n=10):
        pts=[(x+r*math.cos(j*math.tau/n),y+r*math.sin(j*math.tau/n),z) for z,r in profile for j in range(n)]
        faces=[tuple(reversed(range(n)))];inks=[materials[0]]; uv=[None]
        for i,material in enumerate(materials):
            for j in range(n):
                a=n*i+j;b=n*i+(j+1)%n
                faces.append((a,b,b+n,a+n))
                inks.append(material)
                uv.append([(j/n,0),((j+1)/n,0),((j+1)/n,1),(j/n,1)])
        faces.append(tuple(range(len(pts)-n,len(pts))));inks.append(materials[-1]);uv.append(None)
        return self.mesh(name,pts,faces,inks,uv)

    def shield(self,name,outline,mat,rise=.02):
        pts=[Vector(q) for q in outline];n=len(pts)
        # The local front of each district's shrine faces its street or causeway.
        if sum(a.x*b.z-b.x*a.z for a,b in zip(pts,pts[1:]+pts[:1]))<0:pts.reverse()
        center=sum(pts,Vector())/n
        pts.extend([center+Vector((0,-rise,0)),center+Vector((0,max(.002,.4*rise),0))])
        faces=[f for j in range(n) for f in ((j,(j+1)%n,n),((j+1)%n,j,n+1))]
        return self.mesh(name,pts,faces,mat)

    def lamp(self,x,y,z,scale=1,glass="amber"):
        def lift(profile):
            return [(z+h*scale,r*scale) for h,r in profile]
        # The bottom flare, brass lip, seed glass and crimped lid form one
        # closed mesh. The small wick stays visible between the two ribs.
        self.vessel("Votive • turned bell cup",x,y,lift([(0,.036),(.045,.114),(.075,.118),
                (.088,.094),(.210,.068),(.247,.083),(.272,.050),(.295,.027)]),
                ["copper","gilt","patina",glass,"gilt","copper","gilt"],9)
        for side in (-1,1):
            self.pipe("Votive • hammered basket rib",[(x+side*.104*scale,y-.021*scale,z+.054*scale,.010*scale),
                       (x+side*.079*scale,y-.036*scale,z+.214*scale,.009*scale)],"copper",4)
        return z+.295*scale

    def pendant(self,x,y,z,cord=.20,scale=1,glass="amber"):
        top=self.lamp(x,y,z,scale,glass)
        self.pipe("Votive • waxed cord",[(x,y,top,.010*scale),(x+.014*scale,y+.012*scale,top+cord,.009*scale)],"binding",5)

    def ribbon(self,x,y,z,length):
        for hand in (-1,1):
            self.shield("Votive • river-knot tape",[(x+hand*.01,y,z),(x+hand*.059,y-.004,z-.01),
              (x+hand*.083,y-.031,z-.48*length),(x+hand*.14,y-.014,z-length),
              (x+hand*.114,y-.014,z-length+.018),(x+hand*.096,y-.014,z-length-.006),
              (x+hand*.065,y-.038,z-.49*length)],"cloth",.004)

    def fungus(self,x,y,z,span,angle):
        # Shelf has a cream underside and bands on top, shaped like a fan.
        pts=[];n=8
        for h,k in [(0,.15),(.10,.96),(.19,1),(.32,.62),(.34,.12)]:
            for j in range(n):
                a=math.tau*j/n
                along=(.45+.54*math.cos(a))*span*k
                cross=math.sin(a)*span*.49*k
                pts.append((x+along*math.cos(angle)-cross*math.sin(angle),
                        y+along*math.sin(angle)+cross*math.cos(angle),z+span*h))
        faces=[tuple(reversed(range(n)))];cols=["gills"]
        for row,col in enumerate(["gills","weathered","fungus","fungus"]):
            for j in range(n):
                a=row*n+j;b=row*n+(j+1)%n
                faces.append((a,b,b+n,a+n));cols.append(col)
        faces.append(tuple(range(len(pts)-n,len(pts))));cols.append("fungus")
        self.mesh("Votive • alder bracket fungus",pts,faces,cols)


def alder():
    tree=Shrine(-11,7,.51)
    # A broken-trunk shrine. The niche is shallow and has a solid rear wall;
    # the original tree's box footing still occupies the middle of the trunk.
    outline=[(-.95,-.58,-.09),(-.93,-.46,.46),(-.72,-.34,1.20),
             (-.62,-.30,2.06),(-.45,-.28,2.73),(-.08,-.24,2.49),
             (.17,-.24,2.67),(.37,-.23,3.09),(.61,-.30,2.88),(.69,-.32,1.97),
             (.67,-.42,1.19),(.92,-.50,.33),(.96,-.64,-.08)]
    hole=[(-.42,-.56,.49),(-.48,-.51,.78),(-.42,-.46,1.18),
          (-.35,-.42,1.61),(-.24,-.42,1.87),(-.08,-.40,2.01),
          (.04,-.40,2.07),(.18,-.40,1.97),(.30,-.45,1.77),(.37,-.48,1.54),
          (.42,-.51,1.21),(.43,-.57,.77),(.37,-.61,.50)]
    n=len(outline)
    back=[(x*.88,.53,z) for x,y,z in outline]
    inner=[(x*.91,.15,z+.014) for x,y,z in hole]
    pts=outline+hole+inner+back
    faces=[];inks=[]
    # Outline runs clockwise from the front; reverse each exterior face.
    for i in range(n):
        j=(i+1)%n
        faces.extend([(j,i,n+i,n+j),(n+j,n+i,2*n+i,2*n+j),(i,j,3*n+j,3*n+i)])
        inks.extend(["bark","innerwood","weathered" if i in (4,5,6,7) else "bark"])
    faces.extend([tuple(reversed(range(2*n,3*n))),tuple(range(3*n,4*n))]);inks.extend(["innerwood","bark"])
    tree.mesh("Votive • split alder shrine",pts,faces,inks)
    for sign in (-1,1):
        for j in range(2):
            x=sign*(.48+.08*j); y=-.05+j*.19
            tree.pipe("Votive • flare of alder root",[(x,y,1.04-.22*j,.22),
                (sign*(.78+.10*j),y-.06,.32,.18),(sign*(1.26+.17*j),y-.24+j*.40,-.041,.073)],"bark",7)
    tree.pipe("Votive • hanging rail",[(-.39,-.35,1.47,.047),(-.18,-.42,1.81,.032),
            (.11,-.43,1.79,.029),(.368,-.39,1.57,.047)],"weathered",6)
    tree.pendant(-.015,-.411,1.19,.224,1.28)
    tree.pendant(-.244,-.36,.999,.436,.92)
    tree.pendant(.217,-.390,1.069,.386,.82)
    tree.ribbon(.37,-.45,1.54,.34)
    for args in [(-.62,.01,.54,.47,2.91),(-.61,.05,.74,.30,3.42),
                 (-.78,-.09,.34,.43,3.90),(.49,-.09,1.19,.31,-.18),(.55,.03,1.34,.23,.37),
                 (-.73,-.51,.45,.37,-2.00),(-.64,-.48,.67,.27,-1.84),(.56,-.49,1.09,.24,-1.09)]:
        tree.fungus(*args)
    # A few clusters grow at the feet of the living arch, indicating the way.
    grove=Shrine(0,0,0)
    for side in (-1,1):
        for j,(h,sz) in enumerate(((.36,.42),(.60,.30),(.81,.24))):
            grove.fungus(side*(3.55+.07*j),-5.97+.10*j,h,sz,-math.pi/2+side*.66)


def water():
    shrine=Shrine(10.04,-5.90,-1.12)
    # The reed votive is fixed into the corner of the existing raceway coping.
    for s in (-1,1):
        shrine.pipe("Votive • green willow bow",[(s*.18,0,.47,.035),(s*.21,.04,1.04,.027),
            (s*.15,.055,1.52,.023),(0,.058,1.68,.017)],"reed",6)
    shrine.pipe("Votive • willow crossbar",[(-.17,.025,1.50,.021),(.18,.025,1.50,.021)],"weathered",5)
    shrine.pendant(-.06,.013,.976,.166,1.19,"blueglass")
    shrine.ribbon(.15,.002,1.46,.34)
    for x,y,h in [(.26,.15,1.37),(.19,.23,1.21),(.33,.19,1.14)]:
        shrine.pipe("Votive • river reed",[(x-.06,y,.30,.016),(x,y,h,.010)],"reed",5)
        shrine.pipe("Votive • velvet seed spike",[(x-.008,y,h-.1,.027),(x+.012,y,h+.048,.019)],"copper",6)


def kiln():
    shrine=Shrine(-11.87,-9,math.pi/2)
    shrine.shield("Votive • fired tile", [(-.44,-.02,1.01),(-.45,-.02,1.95),(-.29,-.02,2.20),
        (0,-.02,2.36),(.42,-.02,2.01),(.45,-.02,1.01),(0,-.02,.88)], "patina",.049)
    shrine.shield("Votive • stamped sun", [(-.31,-.061,1.56),(0,-.072,2.14),(.31,-.061,1.56),
        (0,-.07,1.12)], "copper",.028)
    for h in (1.01,1.94):
        shrine.pipe("Votive • forged wall bracket",[(0,-.02,h,.047),(0,-.28,h+.03,.034),(0,-.39,h+.108,.029)],"copper",6)
    shrine.pendant(0,-.375,1.14,.52,1.27)
    for x in (-.19,.19):
        shrine.vessel("Votive • cooled glass drop",x,-.111,[(1.32,.012),(1.389,.053),(1.45,.029),(1.50,.012)],["blueglass","blueglass","gilt"],7)


def cup_rubbing():
    # A slate tablet against the first pier's southwest facet. Coordinates in
    # this little carving use x across the surface and height above the cup.
    yaw=-math.pi/8
    stone=Shrine(3.882,-13.488,yaw)
    level=1.25
    outline=[(-.266,-.191),(-.232,-.254),(.200,-.254),(.267,-.195),
             (.267,.186),(.205,.260),(-.208,.260),(-.266,.197)]
    n=len(outline)
    pts=[(u*scale,depth,level+h*scale) for depth,scale in ((-.728,.97),(-.764,1),(-.778,.94))
         for u,h in outline]
    faces=[tuple(reversed(range(n)))]
    pigments=["slate"]
    for row,ink in enumerate(("slate","silver")):
        for j in range(n):
            a=row*n+j; b=row*n+(j+1)%n
            faces.append((a,b,b+n,a+n));pigments.append(ink)
    faces.append(tuple(range(2*n,3*n)));pigments.append("slate")
    stone.mesh("Votive • threshold tally tablet",pts,faces,pigments)

    def incise(name, points, width):
        # Three facets describe each V-cut: a dark lip, a stone-white bevel
        # and the narrow bright scratch, with a closed rear for contacts.
        vertices=[]
        route=[Vector((u,h)) for u,h in points]
        for i,p in enumerate(route):
            d=(route[min(i+1,len(route)-1)]-route[max(i-1,0)]).normalized()
            cross=Vector((-d.y,d.x))
            for offset,depth in ((-1,-.780),(-.58,-.783),(.49,-.782),(1,-.780),(0,-.779)):
                q=p+cross*(offset*width)
                vertices.append((q.x,depth,level+q.y))
        sides=[];inks=[];N=5
        for j in range(len(points)-1):
            for i,ink in enumerate(("innerwood","silver","gilt","slate","slate")):
                a=N*j+i;b=N*j+(i+1)%N
                sides.append((a,b,b+N,a+N));inks.append(ink)
        sides.extend((tuple(reversed(range(N))),tuple(range(len(vertices)-N,len(vertices)))))
        inks.extend(("slate","slate"))
        stone.mesh("Votive • "+name,vertices,[face[::-1] for face in sides],inks)

    # The ellipse, turning base and open handle keep the cup recognizable
    # even when viewed obliquely from the aisle.
    incise("tea bowl rim", [(-.153,.088),(-.112,.112),(-.023,.124),(.067,.120),
        (.099,.098),(.058,.080),(-.052,.074),(-.145,.087)],.013)
    incise("bowl and foot", [(-.146,.079),(-.124,.014),(-.088,-.029),(-.040,-.050),
        (.014,-.046),(.057,-.016),(.096,.083)],.013)
    incise("curved cup handle",[(.104,.066),(.141,.084),(.185,.067),(.190,.035),
        (.162,.002),(.091,-.006),(.066,.004)],.012)
    incise("saucer",[(-.151,-.069),(-.113,-.086),(-.043,-.096),(.057,-.092),(.116,-.073)],.010)
    for u,h in ((-.085,.159),(-.013,.167),(.059,.156)):
        incise("watchman's notch",[(u,h),(u+.028,h+.052)],.010)
    incise("old fracture",[(.142,-.205),(.168,-.173),(.153,-.144),(.176,-.106)],.008)
    for u,h in ((.151,-.187),(.159,-.148),(.167,-.120)):
        incise("mended slate",[(u-.017,h+.003),(u+.017,h-.007)],.005)

    # Three flourishes of gold leaf are read separately when the lamp is
    # brought close. Their six triangles share the ordinary painting.
    points=[];faces=[]
    for x,h in ((-.115,-.150),(-.047,-.165),(.020,-.146)):
        start=len(points)
        points.extend((u,-.790,level+v) for u,v in
                      ((x-.021,h),(x,h-.009),(x+.027,h+.029),(x+.004,h+.020)))
        faces.extend(((start,start+1,start+2),(start,start+2,start+3)))
    script=stone.mesh("Votive • lantern return scratches",points,faces,"gilt",group="WatchScript")
    script["batch"]="WatchScript"
    depth=.790
    marker("WatchInscription",stone.x+math.sin(yaw)*depth,stone.y-math.cos(yaw)*depth,level)
    bpy.context.scene.objects["WatchInscription"].rotation_euler.z=yaw


def belfry():
    # Shields are lashed to the two entry columns. Their lights frame the path,
    # below eye level to preserve the sightline to the clockwork keeper.
    for side in (-1,1):
        shrine=Shrine(side*3.882,-13.488,-side*math.pi/2)
        y=-.83
        shrine.shield("Votive • wardens' slate", [(-.31,y,1.27),(-.35,y,1.89),
            (-.16,y,2.11),(0,y,2.16),(.32,y,1.91),(.31,y,1.28),(0,y,1.13)],"slate",.035)
        for s in (-1,1):
            shrine.shield("Votive • silver wing",[(s*.031,y-.057,1.79),(s*.140,y-.054,1.95),
                  (s*.256,y-.043,2.04),(s*.228,y-.044,1.86),(s*.092,y-.058,1.68)],"silver",.012)
            shrine.pipe("Votive • hammered yoke",[(s*.22,y-.013,1.84,.025),
                     (s*.189,y-.20,1.99,.021),(0,y-.31,1.967,.019)],"gilt",6)
        shrine.pendant(0,y-.307,1.39,.248,1.12)
        shrine.ribbon(.223,y-.20,1.925,.30)
    cup_rubbing()


def dress(key):
    makers={"RootChoir":alder,"Reedwater":water,"CinderLens":kiln,"StillBelfry":belfry}
    if key in makers:
        makers[key]()
