"""Paint small, reusable tiles for the valley's handmade votive lamps."""
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw

TILES = (
    "bark", "innerwood", "weathered", "lichen", "copper", "patina", "gilt", "amber",
    "cloth", "binding", "reed", "fungus", "gills", "silver", "slate", "blueglass",
)
COLORS = (
    (89, 67, 53), (102, 66, 43), (147, 106, 63), (91, 111, 74),
    (154, 92, 64), (77, 118, 108), (204, 156, 88), (245, 185, 83),
    (152, 83, 66), (175, 148, 95), (128, 140, 87), (171, 130, 94),
    (185, 158, 118), (143, 151, 150), (79, 81, 96), (131, 198, 179),
)

def paint(path):
    rng = random.Random(81693)
    sheet = Image.new("RGB", (128,128))
    side = 32
    for i,name in enumerate(TILES):
        tile=Image.new("RGB",(side,side))
        base=COLORS[i]
        for y in range(side):
            for x in range(side):
                noise=rng.choice((-4,-2,0,2,4))
                if i<4:
                    a=x+1.6*math.sin(.23*y+1.3*math.cos(x*.37))
                    val=8*math.sin(1.9*a)+10*math.sin(.61*a)+noise
                elif name in ("amber","blueglass"):
                    val=26*math.sin((x+.24*y)*math.tau/32)+9*math.cos(y*.41)+noise
                elif name=="binding":
                    val=12*math.sin((x+1.6*y)*.8)+noise
                elif name in ("gills","fungus"):
                    val=16*math.cos(math.hypot(x-16,y*1.4)*(.99 if name=="fungus" else 2.0))+noise
                else:
                    val=6*math.sin(x*.37+y*.24)+5*math.cos(x*.27-y*.41)+noise
                tile.putpixel((x,y),tuple(int(max(0,min(255,c+val))) for c in base))
        ink=ImageDraw.Draw(tile)
        if name in ("bark","innerwood","weathered"):
            for k in range(8):
                x,y=rng.randrange(32),rng.randrange(26)
                ink.line([(x,y),(x-2,y+3),(x-1,y+6),(x-3,y+10)],fill=(67,52,46),width=1)
            if name=="bark":
                for xy in [(6,7),(20,18)]:
                    x,y=xy
                    ink.line([(x-3,y),(x-1,y-4),(x+1,y-5),(x+4,y-1),(x+2,y+3),(x,y+5),(x-3,y)],fill=(67,55,42))
                # Only parts of the rough outer bole carry this pale, crusty growth.
                for x,y in ((4,17),(7,21),(13,25),(24,5),(27,8)):
                    ink.line([(x-2,y),(x-1,y-2),(x+2,y-1),(x+2,y+1),(x,y+2)],fill=(92,99,73))
                    ink.point((x-1,y-1),fill=(142,143,106))
        elif name in ("copper","patina","gilt","silver"):
            for y in (5,22):
                ink.line([(0,y),(5,y),(7,y-2),(10,y+1),(12,y+1),(14,y-1),(17,y),(23,y),(25,y-2),(28,y+1),(31,y+1)],fill=tuple(min(255,c+18) for c in base))
            for x in (3,18):
                ink.line([(x,12),(x+2,11),(x+4,12),(x+2,14),(x,12)],fill=tuple(max(0,c-15) for c in base))
        elif name in ("amber","blueglass"):
            ink.line([(7,5),(6,11),(7,19)],fill=(255,219,131) if name=="amber" else (201,231,206),width=2)
        elif name=="cloth":
            for x in range(0,32,8):
                ink.line([(x-3,15),(x+1,11),(x+5,15),(x+1,19),(x-3,15)],fill=(217,169,104))
            for y in (7,24): ink.line([(0,y),(31,y)],fill=(108,63,56))
        sheet.paste(tile,((i%4)*32,(i//4)*32))
    sheet.quantize(128,dither=Image.Dither.NONE).save(path,optimize=True)

if __name__ == "__main__":
    paint(Path(__file__).resolve().parents[2]/"Assets/Resources/Bellwake/Textures/RoadVotives.png")
