"""Sixteen hand-drawn pigment squares for the bellroot and river animals."""
from pathlib import Path
from random import Random
from PIL import Image, ImageDraw

TILES=["wing","mothfur","lamp","mask","carapace","stripe","copper","horn",
       "hide","throat","web","eye","gill","leg","facet","beetleface"]


def paint():
    colors=["#bb926a","#847881","#f7b558","#665560","#427d80","#306269","#996749","#544752",
            "#6c8674","#c7a67c","#728f87","#bb9b55","#bd856d","#747168","#535867","#526770"]
    out=Image.new('RGB',(256,256))
    for i,(name,c) in enumerate(zip(TILES,colors)):
        tile=Image.new('RGB',(64,64),c);d=ImageDraw.Draw(tile);rng=Random(70+i)
        rgb=tile.getpixel((0,0))
        for _ in range(260):
            x,y=rng.randrange(64),rng.randrange(64);s=rng.choice([-9,-5,4,7])
            d.line((x,y,x+rng.randrange(1,4),y+1),fill=tuple(max(0,min(255,v+s)) for v in rgb))
        if name=="wing":
            # Angular arcs trace the pattern of the river bends. A pair of
            # lantern eyespots read above the horizon as Pip banks and turns.
            d.polygon([(0,6),(31,3),(63,9),(63,22),(40,27),(21,26),(7,33),(0,34)],fill="#634e59")
            d.polygon([(0,10),(38,5),(63,12),(63,17),(40,19),(28,17),(17,22),(0,25)],fill="#e8c89b")
            d.polygon([(0,32),(21,25),(33,25),(44,28),(63,21),(63,33),(43,38),(28,34),(21,31),(0,43)],fill="#7a6466")
            d.polygon([(2,37),(20,28),(31,28),(41,31),(63,27),(62,30),(42,34),(28,31),(20,31)],fill="#f8cb83")
            for x,y,r in [(44,19,10),(29,46,7)]:
                d.ellipse((x-r,y-r,x+r,y+r),fill="#724c55");d.ellipse((x-r+2,y-r+2,x+r-2,y+r-2),fill="#df9a61")
                d.ellipse((x-r+4,y-r+4,x+r-4,y+r-4),fill="#384753")
                d.rectangle((x-1,y-4,x+1,y-2),fill="#fff0b4")
            for x in range(3,62,8):
                d.line((2,36,x,62),fill="#a27963")
        if name in ('mothfur','mask'):
            for x in range(2,65,7):
                y=22+(x*5)%10
                d.line((x,y,x+2,y+8,x+4,y+3),fill="#b2a197",width=2)
        if name in ('carapace','stripe'):
            d.polygon([(0,35),(11,28),(23,29),(35,21),(45,22),(56,16),(64,14),(64,24),(50,27),(34,29),(21,37),(10,35),(0,44)],fill="#76aba0")
            d.line([(1,40),(11,34),(22,35),(34,27),(45,27),(63,19)],fill="#d7b67d",width=2)
            d.line([(4,17),(16,16),(31,7),(54,5)],fill="#9dbba7",width=2)
            d.line([(3,54),(20,45),(38,44),(52,36),(63,37)],fill="#254c58",width=3)
            for x,y in [(7,22),(28,15),(45,11),(52,30),(18,44),(56,45)]:
                d.ellipse((x,y,x+3,y+2),fill="#d9b885")
        if name in ('hide','gill','leg','web'):
            for _ in range(25):
                x,y=rng.randrange(64),rng.randrange(64);r=rng.choice([1,2,3])
                d.ellipse((x,y,x+r*2,y+r),fill=tuple(int(v*.72) for v in rgb))
                d.line((x+1,y,x+r,y),fill=tuple(min(255,int(v*1.17)) for v in rgb))
        if name in ('throat','gill','web','lamp'):
            for k in range(5):
                y=7+k*11
                d.line([(0,y),(17,y-3),(31,y+1),(47,y-2),(63,y-1)],fill=tuple(int(v*.83) for v in rgb),width=2)
        if name=="eye":
            d.ellipse((4,5,60,59),fill="#684e46")
            d.ellipse((7,9,57,54),fill="#ecc67b")
            d.ellipse((10,13,52,51),fill="#b28c60")
            d.polygon([(9,27),(17,23),(31,25),(45,22),(55,27),(48,35),(31,35),(19,36)],fill="#263b3e")
            d.ellipse((14,18,20,23),fill="#fff0c3")
        if name=="facet":
            base=[(31,3),(53,11),(61,28),(55,49),(33,60),(12,52),(3,37),(8,14)]
            d.polygon(base,fill="#70495a")
            for y in range(10,54,8):
                for x in range(11,55,9):
                    cx=x+((y//8)%2)*4
                    d.polygon([(cx-3,y),(cx,y-3),(cx+3,y),(cx+3,y+3),(cx,y+5),(cx-3,y+3)],fill=rng.choice(["#865363","#955f66","#ab736c","#bd806f"]))
            d.ellipse((13,13,27,21),fill="#f2cea1");d.ellipse((30,11,35,15),fill="#e9c49b")
        if name in ('horn','copper','beetleface'):
            for y in [11,19,41,50]:
                d.line([(0,y),(14,y-1),(33,y+3),(49,y),(63,y-2)],fill=tuple(min(255,int(v*1.2)) for v in rgb),width=2)
        out.paste(tile,(i%4*64,i//4*64))
    return out


if __name__=='__main__':
    paint().save(Path(__file__).resolve().parents[2]/'Assets/Resources/Bellwake/Textures/RiverFauna.png',optimize=True)
