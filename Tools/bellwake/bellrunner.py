"""Blender model of a pine-marten bell courier, assembled from the wearable rig parts."""
import math
import bpy
from mathutils import Matrix, Vector
from bellrunner_paint import TILES


class Tailor:
    def __init__(self, collection, material, tiles=TILES):
        self.collection = collection
        self.material = material
        self.tiles = tiles

    def patch(self, mesh, face, tile, coords):
        index = self.tiles.index(tile)
        layer = mesh.uv_layers.active or mesh.uv_layers.new(name="Tailoring")
        for loop, (u,v) in zip(face.loop_indices,coords):
            # Leave a two-texel gutter to keep neighbouring fabric out of the mip levels.
            layer.data[loop].uv=((index%4*64+2.5+59*u)/256, 1-(index//4*64+61.5-59*v)/256)

    def rings(self, name, rows, tile, n=10, smooth=True, front=None):
        points=[]
        for x,y,z,rx,ry in rows:
            for i in range(n):
                a=math.tau*i/n
                points.append((x+rx*math.cos(a),y+ry*math.sin(a),z))
        faces=[tuple(reversed(range(n)))]
        for level in range(len(rows)-1):
            for i in range(n):
                j=level*n+i;k=level*n+(i+1)%n
                faces.append((j,k,k+n,j+n))
        faces.append(tuple(range((len(rows)-1)*n,len(rows)*n)))
        mesh=bpy.data.meshes.new(name)
        mesh.from_pydata(points,[],faces);mesh.update()
        obj=bpy.data.objects.new(name,mesh);self.collection.objects.link(obj)
        mesh.materials.append(self.material)
        for face in mesh.polygons:
            idx=face.index
            if idx in (0,len(faces)-1):
                self.patch(mesh,face,tile,[(.5+.49*math.cos(math.tau*(v%n)/n),.5+.49*math.sin(math.tau*(v%n)/n)) for v in face.vertices])
            elif front and face.normal.y < -.04:
                paint,left,right,low,high=front
                self.patch(mesh,face,paint,[((points[v][0]-left)/(right-left),(points[v][2]-low)/(high-low)) for v in face.vertices])
                face.use_smooth=smooth
            else:
                level,sector=divmod(idx-1,n)
                low,high=level/(len(rows)-1),(level+1)/(len(rows)-1)
                self.patch(mesh,face,tile,[(sector/n,low),((sector+1)/n,low),((sector+1)/n,high),(sector/n,high)])
                face.use_smooth=smooth
        return obj

    def seed(self,name,x,y,z,rx,ry,rz,ink,n=8):
        return self.rings(name,[(x,y,z+h*rz,rx*r,ry*r) for h,r in [(-1,.18),(-.61,.8),(.08,1),(.70,.72),(1,.16)]],ink,n)

    def sleeve(self,name,start,end,profile,tile,n=8,smooth=False):
        a,b=Vector(start),Vector(end)
        obj=self.rings(name,[(0,0,(b-a).length*t,rx,ry) for t,rx,ry in profile],tile,n,smooth)
        obj.location=a;obj.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler()
        return obj

    def front_panel(self,name,outline,y,depth,tile):
        """Solid leather flap with the face paint projected in its own plane."""
        n=len(outline)
        # The outline is counterclockwise viewed from the front (-Y).
        area=sum(x*q-z*p for (x,z),(p,q) in zip(outline,outline[1:]+outline[:1]))
        if area<0: outline=list(reversed(outline))
        points=[(x,y+dy,z) for dy in [0,depth] for x,z in outline]
        faces=[tuple(range(n)),tuple(range(n,2*n))[::-1]]
        faces.extend(((i+1)%n,i,n+i,n+(i+1)%n) for i in range(n))
        data=bpy.data.meshes.new(name);data.from_pydata(points,[],faces);data.update()
        obj=bpy.data.objects.new(name,data);self.collection.objects.link(obj);data.materials.append(self.material)
        xs=[p[0] for p in outline];zs=[p[1] for p in outline]
        for f in data.polygons:
            if f.index<2:
                self.patch(data,f,tile,[((points[v][0]-min(xs))/(max(xs)-min(xs)),(points[v][2]-min(zs))/(max(zs)-min(zs))) for v in f.vertices])
            else:
                self.patch(data,f,tile,[(0,0),(1,0),(1,.1),(0,.1)])
        return obj

    @staticmethod
    def gather(objects, name, pivot):
        bpy.ops.object.select_all(action='DESELECT')
        for obj in objects:obj.select_set(True)
        dest=objects[0];bpy.context.view_layer.objects.active=dest
        if len(objects)>1:bpy.ops.object.join()
        bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
        dest.data.transform(Matrix.Translation(-Vector(pivot)))
        dest.location=pivot;dest.name=name
        return dest


def body(t):
    t.rings('Box-pleated courier coat',[(0,.005,-.223,.153,.115),(0,.012,-.197,.205,.147),(0,.014,-.096,.175,.124),
         (0,.006,-.023,.159,.120),(0,.004,.080,.181,.121),(0,0,.139,.185,.113),(0,0,.176,.116,.083)],'coat',12)
    t.rings('Undershirt and collar',[(0,0,.112,.144,.109),(0,0,.165,.135,.105),(0,0,.205,.09,.073)],'lining',10)
    t.rings('Short red rain cape',[(.002,-.001,.029,.209,.153),(.003,.001,.083,.219,.157),
            (0,.008,.121,.206,.138),(0,.015,.163,.169,.122),(0,.023,.181,.113,.088)],'scarf',12,False)
    t.rings('Fold of the red cowl',[(0,.016,.135,.16,.118),(0,.019,.155,.174,.128),
            (0,.022,.187,.136,.103),(0,.026,.193,.112,.088)],'scarf',12)
    t.front_panel('Folded kerchief end',[(-.132,.145),(-.068,.149),(-.032,.118),(-.049,.077),(-.092,.022),(-.129,.057)],-.146,.021,'scarf')
    t.front_panel('Overlap of the coat hem',[(-.061,-.095),(.013,-.091),(.036,-.18),(-.012,-.220),(-.071,-.204)],-.136,.02,'coat')
    for z in [-.159,-.113,.006]:
        t.seed('Antique copper button',-.022,-.145,z,.009,.0045,.009,'brass')
    t.rings('Broad tool belt',[(0,.008,-.090,.177,.13),(0,.008,-.047,.172,.125)],'leather',12)
    t.front_panel('Belt buckle',[(-.037,-.086),(.034,-.086),(.038,-.051),(.001,-.044),(-.040,-.052)],-.124,.012,'brass')
    t.front_panel('Buckle tongue',[(-.024,-.078),(.023,-.078),(.024,-.058),(-.022,-.058)],-.127,.005,'leather')
    t.front_panel('Satchel shoulder strap',[(-.109,-.062),(-.073,-.071),(.146,.115),(.122,.136)],-.141,.024,'leather')
    t.front_panel('Clasp with enamel house bell',[(.064,.117),(.098,.142),(.132,.123),(.133,.091),(.102,.067),(.068,.081)],-.157,.016,'badge')
    t.front_panel('Waxed map pouch',[(-.210,-.125),(-.173,-.148),(-.084,-.132),(-.077,-.047),(-.119,-.025),(-.210,-.049)],-.094,.072,'bag')
    t.seed('Full brush of the tail',.09,.138,-.13,.071,.105,.094,'fur')
    t.sleeve('Curved tail brush',(.095,.166,-.14),(.136,.303,-.018),[(0,.068,.069),(.3,.084,.076),(.6,.086,.080),(.87,.077,.074),(1,.054,.056)],'fur',8,True)
    t.sleeve('Cream tail tip',(.136,.282,-.042),(.118,.326,.087),[(0,.074,.070),(.48,.066,.063),(1,.014,.012)],'cream',8,True)
    for side,label in [(-1,'LeftBoot'),(1,'RightBoot')]:
        x=side*.103
        shoe=t.rings('Turnshoe',[(x,-.035,-.360,.058,.086),(x,-.052,-.344,.071,.101),
            (x,-.046,-.317,.068,.098),(x,-.014,-.286,.052,.063),(x,.001,-.224,.052,.053),
            (x,.004,-.193,.045,.047)],'boot',10)
        cuff=t.rings('Rolled gaiter',[(x,0,-.276,.053,.061),(x,.003,-.259,.063,.065),
            (x,.005,-.213,.057,.053),(x,.005,-.188,.048,.046)],'lining',8)
        tab=t.front_panel('Instep strap',[(x-.046,-.282),(x+.052,-.268),(x+.045,-.25),(x-.046,-.263)],-.059,.022,'leather')
        toe=t.seed('Waxed toecap',x,-.109,-.327,.056,.051,.022,'leather')
        buckle=t.front_panel('Gaiter buckle',[(x-.022,-.274),(x+.012,-.268),(x+.013,-.253),(x-.021,-.257)],-.066,.009,'brass')
        t.gather([shoe,cuff,tab,toe,buckle],label,(x,0,-.187))


def head(t):
    t.rings('Painted masked face',[(0,-.018,.003,.060,.049),(0,-.022,.035,.106,.092),
       (0,-.013,.077,.130,.125),(0,-.004,.132,.155,.143),(0,.007,.182,.157,.137),
       (0,.019,.227,.140,.117),(0,.022,.264,.090,.079),(0,.021,.273,.050,.046)],'fur',16,True,('face',-.159,.159,.003,.273))
    for s in [-1,1]:
        x=s*.134
        # Broad bases turn outward to form the marten's unmistakable rounded ears.
        ear=[(x,.021,.180,.038,.037),(s*.157,.019,.216,.050,.035),
             (s*.177,.028,.263,.046,.032),(s*.182,.043,.309,.034,.023),
             (s*.181,.053,.329,.015,.013),(s*.176,.055,.332,.008,.008)]
        lo=min(a-rx for a,y,z,rx,ry in ear);hi=max(a+rx for a,y,z,rx,ry in ear)
        t.rings('Swept ochre ear',ear,'fur',10,True,('ear',lo,hi,.18,.333))
        t.sleeve('Swept cheek tuft',(s*.102,-.042,.102),(s*.159,-.006,.073),[(0,.040,.045),(.6,.038,.032),(1,.003,.006)],'cream',7,True)
    t.rings('Cream chin',[(0,-.107,.028,.04,.036),(0,-.122,.042,.062,.062),
         (0,-.129,.068,.068,.066),(0,-.120,.083,.056,.056)],'cream',10,True)
    t.rings('Smile under the snout',[(0,-.13,.058,.044,.051),(0,-.136,.062,.058,.064),
        (0,-.137,.07,.060,.063)],'dark',10)
    for s in [-1,1]:
        x=s*.033
        t.seed('Whisker pad',x,-.134,.084,.061,.071,.033,'muzzle',10)
    t.rings('Charcoal button nose',[(0,-.190,.086,.011,.009),(0,-.191,.097,.031,.021),
        (0,-.190,.111,.041,.022),(0,-.186,.117,.027,.017)],'dark',8)
    # A soft travelling cap sits well behind the painted eyes.
    t.rings('Stitched berry cap',[(0,.031,.206,.141,.122),(-.008,.039,.224,.147,.128),
        (-.015,.054,.265,.132,.116),(-.034,.075,.291,.102,.086),(-.054,.079,.300,.055,.054)],'scarf',12)
    t.rings('Bound cap rim',[(0,.022,.207,.145,.125),(-.004,.028,.227,.147,.124)],'leather',12)
    t.sleeve('Turned-up cap brim',(-.115,-.074,.221),(.08,-.072,.223),[(0,.012,.01),(.2,.020,.022),(.72,.023,.018),(1,.006,.008)],'scarf',7)
    t.sleeve('Cap tassel',(-.061,.091,.283),(-.115,.135,.205),[(0,.028,.028),(.48,.035,.028),(1,.009,.008)],'scarf',7)
    t.seed('Brass tassel bead',-.117,.136,.202,.013,.013,.014,'brass')


def hand(t, side):
    t.seed('Padded work mitt',0,-.010,.013,.081,.072,.044,'leather',10)
    t.rings('Hand guard',[(0,-.016,.023,.063,.051),(0,-.017,.040,.076,.058),
            (0,-.017,.055,.053,.044),(0,-.017,.060,.034,.026)],'glove',10)
    for j,length in enumerate((.062,.071,.065,.052)):
        x=side*(.054-j*.0355); y=.038-.001*j
        a=(x,y,.010);b=(x+side*.004,y+length,.002);tip=(b[0],b[1]+.024,-.020)
        t.sleeve('Fingerless glove',a,b,[(0,.022,.022),(.30,.022,.021),(.58,.020,.020),(1,.018,.018)],'leather',7,True)
        t.sleeve('Soft finger pad',tuple(Vector(b).lerp(Vector(a),.30)),tip,
                 [(0,.019,.018),(.65,.019,.017),(1,.010,.012)],'fur',7,True)
    t.sleeve('Wrapped thumb',(-side*.047,-.027,.005),(-side*.096,.023,-.015),
             [(0,.030,.029),(.5,.028,.026),(1,.021,.020)],'leather',8,True)
    t.seed('Thumb pad',-side*.096,.031,-.017,.022,.023,.019,'fur',8)
    t.sleeve('Wrist binding',(0,-.091,.013),(0,-.060,.014),
             [(0,.053,.045),(.22,.057,.049),(.70,.060,.049),(1,.058,.048)],'scarf',10)
    # Asymmetric brass stamp / seam give the hands different backs in first person.
    center=(side*.019,-.039,.059)
    mark=t.front_panel('Guild seal' if side<0 else 'Mended palm plate',
            [(-.022,-.013),(0,-.023),(.022,-.011),(.021,.013),(0,.023),(-.020,.013)],
            0,.004,'badge' if side<0 else 'brass')
    mark.rotation_euler.x=-math.pi/2;mark.location=center


def arm(t):
    t.rings('Tapered wool sleeve',[(0,0,-.50,.041,.040),(0,0,-.452,.060,.056),
        (0,0,-.33,.068,.065),(0,0,-.16,.074,.072),(0,0,.04,.078,.076),
        (0,0,.18,.090,.088),(0,0,.33,.094,.09),(0,0,.46,.068,.065),(0,0,.50,.038,.04)],'coat',10)
    t.rings('Leather working bracer',[(0,0,-.449,.061,.057),(0,0,-.417,.064,.062),
             (0,0,-.19,.077,.074),(0,0,-.16,.0745,.074)],'leather',10)
    for z,r in [(-.385,.067),(-.235,.075)]:
        t.rings('Buckle strap',[(0,0,z,r,r-.001),(0,0,z+.020,r+.001,r)],'copper',10)
    t.rings('Rolled teal cuff',[(0,0,.202,.092,.091),(0,0,.22,.098,.094),
             (0,0,.286,.100,.096),(0,0,.303,.095,.092)],'lining',10)
