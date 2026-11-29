"""Blender carvings for the valley's four original keepers. +Y is behind the actor."""
import math

from mathutils import Matrix, Vector
from atelier import geometry, load_paint

ATLAS = "KeeperVisages"


class Carving:
    def __init__(self, panel, transform, group):
        self.panel = panel
        self.transform = transform
        self.group = group
        load_paint(ATLAS)

    def swatch(self, color, u, v):
        return ((64*self.panel + 16*(color%4) + 2 + 12*u)/256,
                1-(64 + 16*(color//4) + 14 - 12*v)/256)

    def mesh(self, name, coords, faces, color, uv=None):
        if uv is None:
            uv = []
            for face in faces:
                pts = [Vector(coords[i]) for i in face]
                normal = (pts[1]-pts[0]).cross(pts[2]-pts[0])
                axes = [i for i in range(3) if i != max(range(3),key=lambda a: abs(normal[a]))]
                lo, hi = ([fn(p[a] for p in pts) for a in axes] for fn in (min,max))
                uv.extend(self.swatch(color, *[(p[a]-lo[j])/max(.000001,hi[j]-lo[j]) for j,a in enumerate(axes)]) for p in pts)
        return geometry(name, [self.transform @ Vector(p) for p in coords], faces, ATLAS, self.group, uv)

    def rings(self, name, rows, colors, sectors=10, portrait=False, flank=False):
        # -60 through +60 degrees presents the image to the player. The remaining
        # surface has ordinary painted material even when the keeper turns away.
        pts = [(x + w*math.sin((i-sectors//2)*math.tau/sectors),
                y - d*math.cos((i-sectors//2)*math.tau/sectors), z)
               for x,y,z,w,d in rows for i in range(sectors)]
        faces = [tuple(reversed(range(sectors)))]
        uv = [self.swatch(colors[0],.5+.47*math.sin(i*math.tau/sectors),.5+.47*math.cos(i*math.tau/sectors)) for i in reversed(range(sectors))]
        bottom,top = rows[0][2],rows[-1][2]
        for j in range(len(rows)-1):
            for i in range(sectors):
                b=j*sectors; n=(i+1)%sectors
                faces.append((b+i,b+n,b+n+sectors,b+i+sectors))
                face_panel = portrait and sectors//3 <= i < sectors*2//3
                for col,row in ((i,j),(i+1,j),(i+1,j+1),(i,j+1)):
                    h=(rows[row][2]-bottom)/(top-bottom)
                    if flank:
                        # The coat is painted once from chest to rump on each side.
                        u=abs(col-sectors/2)/(sectors/2)
                        uv.append(((64*self.panel+2+59*u)/256,1-(131+57*(1-h))/256))
                    elif face_panel:
                        # Give more texels to the front than to the temples.
                        u=(col-sectors//3)/(sectors//3)
                        uv.append(((64*self.panel+2+59*u)/256,1-(3+57*(1-h))/256))
                    else:
                        uv.append(self.swatch(colors[min(j,len(colors)-1)],col-i,row-j))
        faces.append(tuple(range(len(pts)-sectors,len(pts))))
        uv.extend(self.swatch(colors[-1],.5+.47*math.sin(i*math.tau/sectors),.5+.47*math.cos(i*math.tau/sectors)) for i in range(sectors))
        return self.mesh(name,pts,faces,colors[0],uv)

    def plate(self, name, outline, wash, depth, wing=False):
        pts = list(map(Vector,outline))
        if sum(a.x*b.z-b.x*a.z for a,b in zip(pts,pts[1:]+pts[:1])) < 0:
            pts.reverse()
        center=sum(pts,Vector())/len(pts)
        n=len(pts)
        coords=pts+[center+Vector((0,-depth,0)),center+Vector((0,max(.003,.65*depth),0))]
        faces=[f for i in range(n) for f in ((i,(i+1)%n,n),((i+1)%n,i,n+1))]
        uv=None
        if wing:
            # Continuous across all the membrane facets, on both sides.
            xs=[abs(v.x) for v in coords]; zs=[v.z for v in coords]
            def pixel(i):
                u=(xs[i]-min(xs))/(max(xs)-min(xs))
                h=(zs[i]-min(zs))/(max(zs)-min(zs))
                return ((64*self.panel+2+59*u)/256,1-(195+57*(1-h))/256)
            uv=[pixel(i) for f in faces for i in f]
        return self.mesh(name,coords,faces,wash,uv)

    def cane(self,name,a,b,d0,d1,color,n=6):
        a,b=map(Vector,(a,b))
        direction=(b-a).normalized()
        ref=Vector((0,1,0)) if abs(direction.y)<.85 else Vector((1,0,0))
        side=direction.cross(ref).normalized()
        up=direction.cross(side)
        pts=[p+r*(side*math.cos(i*math.tau/n)+up*math.sin(i*math.tau/n)) for p,r in ((a,d0),(b,d1)) for i in range(n)]
        faces=[tuple(reversed(range(n))),tuple(range(n,2*n))]
        faces.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
        return self.mesh(name,pts,faces,color)

    def lens(self,name,x,y,z,w,h,color,n=10):
        self.plate(name,[(x+w*math.cos(i*math.tau/n), y, z+h*math.sin(i*math.tau/n)) for i in range(n)],color,.009)


def hare(carver):
    c=carver
    c.rings("Hare of the listening wood",[(0,-.016,1.245,.091,.088),(0,-.032,1.294,.151,.130),
        (0,-.023,1.372,.198,.155),(0,-.005,1.454,.202,.160),(0,.01,1.538,.160,.144),
        (0,.03,1.558,.109,.109)],[2,2,0,0,14],12,True)
    for s in (-1,1):
        # One old ear folds at the tip and leans down into the wind.
        t=.09 if s<0 else 0
        outline=[(s*.081,.017,1.497),(s*.108,.035,1.650),(s*.167,.057,1.844-t),
                 (s*(.200+t),.08,1.913-1.4*t),(s*(.246+t),.088,1.884-1.2*t),
                 (s*.224,.061,1.703),(s*.159,.024,1.520)]
        c.plate("Listening ear",outline,0,.030)
        c.plate("Rose inner ear",[(s*.135,.010,1.582),(s*.148,.011,1.703),
                (s*(.202+t),.040,1.858-1.2*t),(s*.197,.016,1.690),(s*.166,.006,1.595)],8,.014)
        c.plate("Silver cheek ruff",[(s*.132,-.085,1.40),(s*.201,-.052,1.391),
                (s*.220,-.06,1.337),(s*.183,-.073,1.347),(s*.190,-.065,1.318),(s*.142,-.091,1.328)],15,.018)
    c.rings("Slouched moss field cap",[(0,.035,1.502,.189,.16),(-.015,.040,1.529,.212,.16),
        (-.035,.071,1.575,.182,.139),(-.085,.098,1.611,.132,.102),
        (-.144,.099,1.628,.041,.040)],[5,6,5,5],12)
    c.rings("Copper stitched cap welt",[(0,.03,1.497,.189,.161),(-.003,.034,1.510,.202,.167),
        (-.012,.037,1.521,.205,.164)],[10,5],12)
    c.lens("Stamped acorn badge",-.136,-.099,1.539,.026,.027,12,8)


def otter(c):
    c.rings("River otter ferryman",[(0,-.022,1.264,.105,.111),(0,-.023,1.319,.159,.145),
        (0,-.013,1.395,.212,.177),(0,.008,1.473,.212,.17),(0,.017,1.548,.172,.147),
        (0,.031,1.585,.118,.124)],[2,2,0,0,1],12,True)
    for s in (-1,1):
        c.lens("Rounded water ear",s*.186,-.015,1.477,.051,.066,1)
        c.lens("Fur lined ear",s*.200,-.031,1.478,.026,.040,9)
        for k in range(2):
            c.cane("Silver river whisker",(s*.130,-.14,1.364+.013*k),
                (s*(.231+k*.020),-.143,1.337+.046*k),.0034,.0017,15,5)
    c.rings("Waxed lockmaster brim",[(0,.04,1.524,.216,.176),(0,.044,1.537,.246,.204),
        (0,.045,1.558,.239,.204),(0,.027,1.574,.170,.154)],[9,12,7],12)
    c.rings("Folded ochre sou'wester",[(0,.031,1.556,.172,.150),(-.009,.041,1.615,.178,.141),
        (-.031,.066,1.665,.131,.118),(-.041,.083,1.697,.076,.081)],[7,7,12],10)
    c.cane("Storm cord",(-.197,-.048,1.537),(-.166,-.078,1.345),.008,.006,9)
    c.lens("Canal guild roundel",.134,-.070,1.589,.03,.026,5,8)


def glassworker(c):
    c.rings("Ossa's portrait",[(0,-.01,1.394,.082,.081),(0,-.025,1.445,.123,.119),
        (0,-.025,1.53,.171,.153),(0,-.017,1.626,.182,.151),(0,.003,1.719,.163,.151),
        (0,.016,1.769,.128,.132)],[1,0,0,0,3],12,True)
    # The two pieces make a single strong profile; the bridge sits between
    # the painted brows, and the broad tip meets its painted nostrils.
    c.plate("Faceted nose", [(-.020,-.168,1.612),(.018,-.169,1.607),(.041,-.168,1.537),
        (.022,-.179,1.526),(-.025,-.180,1.530),(-.038,-.168,1.544)],2,.028)
    for s in (-1,1):
        c.lens("Glassworker ear",s*.163,-.004,1.562,.037,.051,0)
        c.cane("Glass drop hook",(s*.185,-.015,1.535),(s*.193,-.022,1.503),.006,.006,8)
        c.plate("Blue glass eardrop",[(s*.192,-.034,1.513),(s*.213,-.035,1.48),
            (s*.196,-.040,1.451),(s*.18,-.034,1.482)],7,.012)
    c.rings("Plait foundation",[(0,.042,1.687,.164,.146),(0,.043,1.753,.190,.167),
        (.015,.059,1.821,.161,.133),(.031,.066,1.850,.101,.097)],[3,11,3],10)
    for i in range(5):
        a=i*math.tau/5
        x=.105*math.cos(a);y=.064+.078*math.sin(a)
        c.rings("Coiled rope braid",[(x,y,1.736,.064,.068),(x,y,1.796,.099,.085),
            (x+.017,y,1.858,.096,.088),(x+.015,y+.012,1.896,.051,.049)],[3,11,3],7)
    c.rings("Kiln wrap",[(0,.008,1.683,.18,.161),(0,.016,1.703,.192,.167),
        (0,.024,1.743,.186,.165)],[14,6],12)
    for s in (-1,1):
        # Raised spectacles leave the expressive eyes clear under the rim.
        c.lens("Kiln spectacle frame",s*.076,-.139,1.719,.062,.047,8)
        c.lens("Teal kiln lens",s*.076,-.151,1.719,.048,.033,13)
        c.cane("Glass glint",(s*.090,-.162,1.733),(s*.069,-.164,1.739),.004,.003,4)
    c.cane("Spectacle bridge",(-.033,-.154,1.715),(.033,-.154,1.715),.010,.009,8)
    for j in range(3):
        x=-.159-.012*j; z=1.688-j*.077
        c.rings("Side plait",[(x,0,z-.064,.030,.032),(x,-.009,z-.025,.049,.043),
            (x,0,z+.032,.041,.039)],[11,3],7)
    c.rings("Copper braid keeper",[(-.185,0,1.465,.035,.036),(-.185,0,1.49,.041,.039)],[8],8)


def owl(c):
    c.rings("Porcelain nightwatch face",[(0,-.260,2.76,.119,.196),(0,-.268,2.86,.265,.221),
            (0,-.243,3.065,.410,.258),(0,-.222,3.274,.478,.288),
            (0,-.207,3.446,.420,.265),(0,-.170,3.525,.231,.223)],[1,2,0,2,1],12,True)
    for s in (-1,1):
        c.plate("Brushed copper brow vane",[(s*.025,-.466,3.355),(s*.219,-.428,3.470),
            (s*.447,-.294,3.543),(s*.522,-.20,3.570),(s*.431,-.348,3.426),
            (s*.159,-.464,3.363)],7,.024)
        c.plate("Echo receiver vane",[(s*.281,-.145,3.476),(s*.51,-.095,3.705),
            (s*.629,.026,3.766),(s*.55,.027,3.505),(s*.397,-.101,3.34)],6,.062)
        c.plate("Receiver inlay",[(s*.395,-.155,3.478),(s*.536,-.081,3.664),
            (s*.516,-.083,3.536)],12,.010)
    c.plate("Polished clapper beak",[(0,-.505,3.233),(.085,-.474,3.135),
        (0,-.550,2.97),(-.087,-.474,3.135)],8,.143)


def head(kind, transform, group="SpeakerHead"):
    [hare, otter, glassworker, owl][kind](Carving(kind,transform,group))


def tail(transform, group="Speaker"):
    c=Carving(1,transform,group)
    # Flattened, tapered tail hangs behind the coat, clear of the handshake.
    c.rings("Lock swimmer's tail",[(.173,.52,.16,.036,.044),(.151,.48,.213,.076,.079),
        (.100,.396,.322,.093,.111),(.048,.289,.448,.103,.122),(.007,.203,.576,.117,.130),
        (0,.131,.752,.094,.112)],[1,1,0,0,1],9)


def place(x,y,z):
    return Matrix.Translation((x,y,z))


def workwear(kind, transform, group="Speaker"):
    c=Carving(kind,transform,group)
    if kind == 0:
        # The leaves fasten into a capelet. Each one has a folded ridge and
        # an overlapping tip, like the bracken around the old choir.
        for i in range(9):
            a=(i-4)*math.tau/9
            dx,dy=math.sin(a),-math.cos(a)
            tangent=Vector((math.cos(a),math.sin(a),0))
            def leafpoint(r,z,t=0):
                return Vector((r*dx,.012+r*.74*dy,z))+t*tangent
            c.plate("Bracken mantle leaf",[leafpoint(.16,1.247),leafpoint(.25,1.185,.085),
                leafpoint(.28,1.11,.071),leafpoint(.31,1.039),leafpoint(.28,1.108,-.071),
                leafpoint(.24,1.174,-.080)],6 if i%3 else 10,.014)
        c.plate("Mended red tail of ribbon",[(.018,-.147,1.205),(.074,-.153,1.18),
            (.114,-.218,1.035),(.088,-.218,1.052),(.079,-.227,1.031),(.033,-.205,1.120)],7,.008)
    if kind == 1:
        tail(transform,group)
        for dx,z in ((-.107,1.13),(-.107,1.048)):
            c.cane("Reed toggle",(dx-.037,-.188,z),(dx+.032,-.201,z+.006),.011,.012,12)
        c.lens("Sounding guild seal",.140,-.143,1.180,.040,.044,7,8)
        c.plate("Wave stamped on seal",[(.115,-.155,1.176),(.134,-.158,1.189),(.142,-.159,1.181),
            (.159,-.156,1.191),(.150,-.157,1.173),(.137,-.159,1.176),(.119,-.155,1.169)],5,.003)
    if kind == 2:
        c.plate("Folded glassworker shoulder guard",[(-.065,-.097,1.391),(-.200,-.115,1.437),
                (-.311,-.068,1.403),(-.338,-.069,1.286),(-.260,-.135,1.303),
                (-.168,-.164,1.336)],5,.027)
        c.plate("Steel shoulder edging",[(-.155,-.161,1.343),(-.262,-.142,1.300),
                (-.338,-.078,1.285),(-.327,-.076,1.268),(-.257,-.141,1.281)],8,.008)
        c.lens("Master blower's badge",.074,-.186,1.197,.038,.047,8)
        c.plate("Drop of vitreous blue",[(.074,-.204,1.235),(.098,-.204,1.205),
            (.094,-.204,1.178),(.074,-.204,1.168),(.054,-.204,1.184)],7,.009)
