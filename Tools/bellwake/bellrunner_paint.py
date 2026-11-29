"""Paint the bellrunner's sixteen small costume and face swatches."""
from pathlib import Path
from random import Random
from PIL import Image, ImageDraw

TILES = ["face", "fur", "scarf", "coat", "copper", "brass", "leather", "lining",
         "dark", "cream", "muzzle", "ear", "badge", "bag", "glove", "boot"]


def paint():
    colors = ["#bc845a","#b27745","#a64839","#397778","#a66340","#ca9f55","#754732","#234e52",
              "#382f36","#ddc295","#e3c79c","#bb7960","#af8049","#8a573a","#663d31","#4a4444"]
    atlas = Image.new("RGB", (256, 256))
    for index,(name,color) in enumerate(zip(TILES,colors)):
        tile = Image.new("RGB", (64,64),color)
        d = ImageDraw.Draw(tile)
        rng = Random(740+index)
        rgb = tile.getpixel((0,0))
        for _ in range(220):
            x,y=rng.randrange(64),rng.randrange(64)
            shift=rng.choice([-9,-5,5,9])
            ink=tuple(max(0,min(255,c+shift)) for c in rgb)
            d.line((x,y,x+rng.randint(1,3),y+rng.choice([0,1])),fill=ink)
        if name=="face":
            d.polygon([(0,12),(11,15),(22,12),(30,17),(34,17),(42,12),(55,15),(63,12),(63,0),(0,0)],fill="#8b5d46")
            d.polygon([(26,2),(32,6),(37,3),(34,12),(32,17),(29,12)],fill="#e3bb79")
            # The pale whisker mask opens down the cheek. Leave the brow free
            # and use a single upper lashing so the iris never reads as a ring.
            half=tile.crop((0,0,32,64)); ink=ImageDraw.Draw(half)
            ink.polygon([(0,33),(6,28),(13,25),(21,26),(26,31),(29,39),(23,42),(16,39),(6,45),(8,41),(0,43)],fill="#d6b07d")
            ink.polygon([(4,23),(10,19),(16,18),(23,20),(24,22),(17,21),(12,21)],fill="#79533f")
            ink.polygon([(6,30),(11,26),(19,25),(24,28),(25,30),(21,34),(14,35),(9,33)],fill="#e3d6b4")
            ink.line([(6,30),(10,26),(16,25),(20,25),(24,28)],fill="#503b36",width=2)
            ink.line([(8,32),(11,34),(14,35)],fill="#9e7c60")
            ink.polygon([(0,47),(8,40),(14,40),(18,43),(22,42),(32,39),(32,64),(0,64)],fill="#ddb990")
            for x,y in [(6,43),(11,46),(8,50),(18,42)]:
                ink.line((x,y,x+2,y-1),fill="#997458")
            tile.paste(half,(0,0));tile.paste(half.transpose(Image.Transpose.FLIP_LEFT_RIGHT),(32,0))
            eyes=ImageDraw.Draw(tile)
            for x in (16,48):
                eyes.polygon([(x-4,27),(x-1,25),(x+3,26),(x+4,28),(x+3,32),(x+1,34),(x-2,34),(x-4,31)],fill="#577474")
                eyes.polygon([(x-2,27),(x,25),(x+2,26),(x+2,30),(x,32),(x-2,31)],fill="#31343a")
                eyes.line((x-1,26,x,26),fill="#fff0ca")
                eyes.point((x+2,32),fill="#c5a26b")
        elif name in ("fur","cream","muzzle"):
            for _ in range(34):
                x,y=rng.randrange(64),rng.randrange(64)
                d.line((x,y,x-1,y+2,x-3,y+4),fill=tuple(int(c*.89) for c in rgb))
            if name=="muzzle":
                for x in [6,10,14,49,53,57]:
                    y=23+(x*7%12);d.rectangle((x,y,x+1,y+1),fill="#896752")
        elif name=="ear":
            d.polygon([(3,60),(6,33),(29,2),(44,31),(60,56),(41,51),(31,59),(17,55)],fill="#69493f")
            d.polygon([(9,52),(11,34),(29,9),(38,32),(53,51),(39,45),(30,54),(21,49)],fill="#c88978")
            d.polygon([(16,44),(19,32),(28,20),(28,35),(37,42),(28,41),(23,47)],fill="#dfa489")
        elif name in ("scarf","coat","lining"):
            dark={"scarf":"#703647","coat":"#275956","lining":"#193e43"}[name]
            light={"scarf":"#d98961","coat":"#64a19a","lining":"#387173"}[name]
            d.polygon([(0,18),(17,26),(24,38),(39,43),(63,38),(63,41),(43,49),(24,45),(14,30)],fill=dark)
            d.line([(1,52),(15,53),(31,52),(49,54),(63,52)],fill=light,width=2)
            d.rectangle((0,57,63,61),fill=dark)
            for x in range(-4,67,8):
                d.line((x,58,x+3,57,x+6,59),fill="#d3ae73")
        elif name in ("copper","brass"):
            d.rectangle((0,9,63,12),fill="#ebc181")
            d.rectangle((0,47,63,50),fill="#7f573a")
            for x in range(4,63,12):
                d.line((x,22,x+4,26,x+1,30),fill="#966840",width=2)
        elif name=="dark":
            d.polygon([(5,19),(18,14),(31,13),(49,17),(57,22),(36,17),(20,17)],fill="#665253")
        elif name=="badge":
            # A suspended handbell pressed into a turquoise enamel lozenge.
            d.polygon([(32,1),(60,18),(60,44),(32,62),(3,44),(3,17)],fill="#efd094")
            d.polygon([(32,6),(55,20),(55,41),(32,55),(8,41),(8,21)],fill="#295756")
            d.ellipse((28,11,35,19),outline="#f4d486",width=2)
            d.polygon([(20,37),(24,30),(25,23),(29,19),(35,19),(39,24),(40,32),(45,39),(19,39)],fill="#edc67d")
            d.line((18,41,45,41),fill="#dca85a",width=2);d.ellipse((29,40,34,45),fill="#f1d496")
        elif name=="bag":
            d.polygon([(1,4),(62,4),(61,28),(36,40),(27,40),(1,28)],fill="#ad7550")
            d.line([(1,29),(31,43),(62,30)],fill="#573c36",width=3)
            for x in range(4,59,6):
                y=28+int((1-abs(x-32)/32)*12);d.line((x,y,x+2,y),fill="#dcac75")
            d.rectangle((28,20,35,49),fill="#523d36");d.rectangle((27,30,36,36),outline="#d3a25e",width=2)
        elif name in ("glove","boot","leather"):
            for x in [3,59]:
                d.line((x,2,x,61),fill="#463437",width=2)
                for y in range(4,58,6):
                    d.line((x+1,y,x+2,y+2),fill="#b98e69")
            if name=="boot":
                d.polygon([(0,43),(16,46),(37,44),(63,41),(63,55),(0,55)],fill="#775b49")
                d.rectangle((0,55,63,59),fill="#332e34")
            if name=="glove":
                d.polygon([(12,41),(15,20),(25,9),(32,13),(34,8),(45,14),(50,33),(39,47),(27,52)],fill="#935f41")
                d.line([(16,38),(19,23),(25,16),(32,20),(35,14),(42,19)],fill="#bd9069",width=2)
        atlas.paste(tile,(index%4*64,index//4*64))
    return atlas


if __name__=="__main__":
    target=Path(__file__).resolve().parents[2]/"Assets/Resources/Bellwake/Textures/BellrunnerCloth.png"
    paint().save(target,optimize=True)
