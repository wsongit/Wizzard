"""Paint the six-pocket folio at its native texel size before Blender unwraps it."""
import random
from PIL import Image, ImageDraw, ImageFont

INK="#20191e"
GOLD=("#52352d","#935e35","#d3984a","#f6d787")
WOOD=("#301e25","#54302c","#754035","#9c5940","#b9794c")
# One low-resolution painting per leaf: shadows, ground, midtone and lit stitches.
LEAVES=[
    ("Items","SELECT ITEM",("#142831","#284348","#3e6460","#8aa194")),
    ("Watch","WATCH PAPERS",("#241f32","#44364b","#6a5060","#ac8c8d")),
    ("Gear","EQUIPMENT",("#202639","#354459","#546b83","#8ea3aa")),
    ("Relics","KEEPSAKES",("#1c2236","#323d5c","#505982","#8d86a3")),
]
CENTRES=[(x,y) for y in (67,119) for x in (106,156,206)]
FONT="/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"

def polygon(d, points, fill, outline=None):
    d.polygon(points,fill=fill,outline=outline)

def diamond(d,x,y,r,color):
    polygon(d,[(x,y-r),(x+r,y),(x,y+r),(x-r,y)],color)

def lettering(im,xy,text,size,fill):
    # Rasterize once at the target size with a 1-bit mask: edges remain pixel steps.
    font=ImageFont.truetype(FONT,size)
    mask=Image.new("1",im.size)
    ImageDraw.Draw(mask).text(xy,text,font=font,fill=1,anchor="mm")
    shadow=Image.new("1",im.size)
    shadow.paste(mask,(1,1))
    im.paste(INK,(0,0),shadow)
    im.paste(fill,(0,0),mask)

def rim(d,box,colors):
    x,y,r,b=box
    for i,c in enumerate(colors):
        d.rectangle((x+i,y+i,r-i,b-i),outline=c)

def curl(d,x,y,sx,sy,color):
    pts=[(0,0),(0,9),(3,12),(8,12),(11,9),(11,6),(8,4),(5,5),(5,8),(7,8)]
    d.line([(x+a*sx,y+b*sy) for a,b in pts],fill=color)
    d.line([(x+sx,y),(x+14*sx,y),(x+18*sx,y+3*sy)],fill=color)

def scene(im,kind,pal):
    d=ImageDraw.Draw(im); r=random.Random(18)
    d.rectangle((19,42,76,144),fill="#252c43")
    for y,c in [(62,"#39445b"),(79,"#515769"),(99,"#626872")]:d.rectangle((19,y,76,144),fill=c)
    for _ in range(24):
        x,y=r.randint(21,74),r.randint(44,79);d.point((x,y),fill="#c9b895")
    polygon(d,[(24,51),(28,47),(35,46),(32,49),(31,53),(33,56),(28,56),(25,54)],"#edd6a4")
    for y,shade in [(94,"#42465a"),(101,"#303a47"),(112,"#202f39")]:
        ridge=[(x,y-r.randrange(3,19)) for x in range(19,77,4)]
        polygon(d,[(19,144),*ridge,(76,y-6),(76,144)],shade)
    for _ in range(14):
        x=r.randrange(21,75); y=r.randrange(90,139);h=r.randrange(5,15)
        polygon(d,[(x,y-h),(x-2,y-4),(x-1,y-4),(x-3,y),(x+3,y),(x+1,y-4)],"#203334")
    def shape(points,c): polygon(d,points,c,INK)
    if kind=="Items":
        # The pine marten in profile. Two notched ears, cream bib, scarf, satchel and ringed tail.
        shape([(40,112),(34,117),(28,116),(23,109),(21,113),(23,122),(31,128),(40,126),(45,118)],"#ac6e43")
        d.line([(24,116),(27,122),(32,124),(37,122)],fill="#dfab66",width=2)
        shape([(40,107),(53,107),(56,122),(57,129),(64,130),(62,134),(51,134),(48,118),(45,130),(46,134),(34,134),(34,131),(39,127)],"#594549")
        d.line([(42,114),(41,126),(38,130)],fill="#a08366",width=2)
        shape([(40,85),(52,82),(59,90),(57,107),(61,114),(51,117),(43,114),(35,116),(38,103),(35,97)],"#51766e")
        polygon(d,[(42,88),(50,87),(47,105),(39,111),(42,99)],"#8aa28b")
        shape([(40,85),(33,90),(30,99),(25,103),(24,108),(29,109),(38,104),(43,93)],"#49665f")
        d.line([(27,103),(26,107),(30,106)],fill="#c28d5a",width=2)
        shape([(39,88),(36,82),(34,71),(34,59),(41,62),(46,66),(49,58),(53,58),(55,68),(59,72),(61,77),(68,80),(66,85),(54,89),(51,94),(44,91)],"#ae7248")
        polygon(d,[(36,61),(41,65),(37,70)],"#e5b07a")
        polygon(d,[(50,64),(53,61),(53,68)],"#e5b07a")
        polygon(d,[(39,73),(45,68),(51,69),(47,73),(42,76)],"#d59b60")
        polygon(d,[(45,82),(53,77),(59,78),(65,81),(64,84),(55,86),(49,91),(43,87)],"#f1cb88")
        d.line([(52,75),(56,73),(59,75)],fill=INK,width=2);d.point((56,74),fill="#fff2cb")
        d.rectangle((64,79,67,81),fill=INK)
        shape([(36,85),(45,88),(56,85),(53,91),(43,95),(35,92),(29,96),(20,97),(23,93),(20,91),(29,92)],"#ad4a3f")
        d.line([(33,91),(42,91),(51,88)],fill="#ee9461")
        d.line([(39,91),(53,107)],fill="#382932",width=3)
        shape([(45,103),(56,102),(59,110),(55,116),(46,115)],"#a46b43")
        d.line([(46,105),(51,109),(57,105)],fill="#e1ae62");d.point((52,109),fill="#ffe2a0")
        shape([(56,92),(61,96),(64,100),(59,103),(54,99)],"#829680")
    elif kind=="Watch":
        shape([(26,136),(26,77),(32,67),(40,60),(52,59),(63,65),(70,75),(70,136)],"#5b5362")
        shape([(32,129),(32,79),(37,71),(45,66),(52,65),(61,71),(65,80),(65,129)],"#2e2635")
        for y in (80,94,109): d.line([(28,y),(32,y-1)],fill="#ada094")
        d.rectangle((34,114,64,120),fill="#946845")
        for x,y in [(39,91),(49,81),(58,97)]:
            d.rectangle((x-2,y+7,x+2,112),fill="#dca86e")
            polygon(d,[(x-3,y+6),(x-2,y+1),(x+1,y-5),(x+2,y+2),(x+1,y+7)],"#f5b358")
            d.line([(x,y+5),(x+1,y)],fill="#ffe6aa")
    elif kind=="Gear":
        shape([(26,76),(48,66),(69,75),(67,98),(59,114),(47,125),(34,112),(27,97)],"#bb935a")
        shape([(30,79),(48,71),(65,79),(62,99),(55,111),(47,118),(37,108),(32,96)],"#784633")
        d.line([(48,110),(48,85),(42,82),(37,84),(38,89),(43,90),(47,87),(53,81),(59,83),(57,89),(53,91)],fill="#ecb263",width=2)
    else:
        shape([(24,132),(28,89),(35,78),(42,77),(41,72),(52,70),(55,75),(63,76),(69,89),(71,132),(62,132),(59,92),(55,86),(40,86),(35,94),(33,132)],"#77727e")
        for x,y in [(29,99),(36,83),(55,79),(62,101),(65,117)]:
            d.line([(x,y),(x+4,y-1)],fill="#c4b39b",width=2)
        d.line([(48,85),(48,96)],fill="#cba668")
        shape([(41,109),(44,102),(45,96),(51,96),(53,103),(57,110),(56,112),(40,112)],"#d7a859")
        d.line([(39,113),(56,113)],fill="#f0d788")
    for x in (23,65):
        for j in range(3): d.line([(x+j*2,139),(x+j*2+2,135-j%2)],fill="#9c9269")
    rim(d,(17,40,78,146),[INK,GOLD[1],GOLD[3],INK])

def leaf_paint(kind,title,pal):
    im=Image.new("RGB",(256,192),WOOD[1]);d=ImageDraw.Draw(im);r=random.Random(190)
    for x in range(-10,256,3):
        pts=[(x+r.randrange(-2,3),y) for y in range(-4,201,7)]
        d.line(pts,fill=r.choice(WOOD),width=r.choice((1,2)))
    for _ in range(110):
        x,y=r.randrange(256),r.randrange(192)
        d.line([(x,y),(x+1,y+2),(x+1,y+7)],fill=WOOD[0])
    # Hammered edging and chased repeat along the exposed outer bark.
    rim(d,(6,6,249,185),[INK,GOLD[1],GOLD[2],WOOD[0]])
    rim(d,(12,33,243,150),[INK,GOLD[2],GOLD[0]])
    d.rectangle((15,36,240,147),fill=pal[1])
    for y in range(37,148,5):
        for x in range(16+(y%3),241,6):d.line([(x,y),(x+1,y-1)],fill=pal[2])
    for x in (9,246):
        for y in range(38,150,9):
            d.line([(x,y),(x+2,y+3),(x,y+6),(x-2,y+3),(x,y)],fill=GOLD[2])
    for y,sy in [(9,1),(182,-1)]:
        for x,sx in [(9,1),(246,-1)]:curl(d,x,y,sx,sy,GOLD[3])
    # A silk title cartouche with folded ends, gold piping and shadow.
    shape=[(40,12),(64,13),(70,8),(185,8),(191,13),(216,12),(209,21),(216,29),(188,28),(183,32),(73,32),(67,28),(40,29),(47,21)]
    polygon(d,shape,INK);polygon(d,[(42,14),(70,15),(72,10),(183,10),(190,15),(213,14),(206,21),(212,27),(189,26),(182,30),(74,30),(67,26),(44,27),(49,21)],"#883e41")
    for x,s in [(44,1),(211,-1)]:
        polygon(d,[(x,15),(x+22*s,16),(x+23*s,25),(x+7*s,23),(x+3*s,25),(x+7*s,20)],"#562838")
        d.line([(x+3*s,15),(x+17*s,16)],fill="#ca7755")
    d.line([(72,12),(183,12)],fill="#e6ab74");d.line([(73,28),(182,28)],fill="#4f2836")
    lettering(im,(128,20),title,14,"#fff0c1")
    scene(im,kind,pal)
    for x,y in CENTRES:
        rim(d,(x-23,y-23,x+23,y+23),[INK,GOLD[1],GOLD[2],pal[0]])
        d.rectangle((x-18,y-18,x+18,y+18),fill=pal[0])
        for yy in range(y-17,y+18,4):
            for xx in range(x-17+(yy%2),x+18,5): d.point((xx,yy),fill=pal[1])
        for dx,dy in [(-1,-1),(1,-1),(-1,1),(1,1)]:
            d.line([(x+dx*14,y+dy*10),(x+dx*14,y+dy*14),(x+dx*10,y+dy*14)],fill=pal[1])
        for rad in (6,3):
            d.line([(x,y-rad),(x+rad,y),(x,y+rad),(x-rad,y),(x,y-rad)],fill=pal[1])
    rim(d,(42,155,213,181),[INK,GOLD[1],GOLD[2],INK])
    d.rectangle((46,159,209,177),fill=pal[0])
    for x in [17,237]:
        diamond(d,x,166,10,INK);diamond(d,x,165,9,GOLD[1]);diamond(d,x,164,7,GOLD[2]);diamond(d,x,164,5,pal[0])
    return im

def shield_back():
    im=Image.new("RGB",(128,96),WOOD[1]);d=ImageDraw.Draw(im);r=random.Random(746)
    for x in range(-8,137,2):
        pts=[(x+r.randint(-2,2),y) for y in range(-3,106,5)]
        d.line(pts,fill=r.choice(WOOD),width=r.choice((1,2,2)))
    for x,y in [(20,20),(90,13),(28,65),(101,58)]:
        for w in (3,6,9):
            d.line([(x,y-2*w),(x+w//2,y-w),(x+w,y),(x,y+w),(x-2,y+2*w)],fill=WOOD[0])
    pts=[(67,77),(56,70),(50,61),(52,54),(62,47),(69,44),(72,37),(69,30),(62,27),(53,28),(47,35),(47,43),(53,47),(59,45),(62,39),(57,36),(53,40)]
    for width,color in [(7,INK),(5,"#ac503c"),(2,"#e18551")]:d.line(pts,fill=color,width=width)
    for points in [[(52,66),(38,62),(32,49),(46,54)],[(59,71),(76,64),(84,51),(70,56)]]:
        polygon(d,points,"#cb6849",INK)
    return im
