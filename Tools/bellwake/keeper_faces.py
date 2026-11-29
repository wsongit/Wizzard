"""Paint the four keepers' 64-pixel faces and model swatches at game resolution."""
from pathlib import Path
from PIL import Image, ImageDraw

# The first colors are the three planes of the cheek. Remaining colors belong
# to the keeper's species and trade. Rows are independent in the texture atlas.
PALETTES = [
    ["#ad895a", "#846245", "#d6bb88", "#44372d", "#efe5af", "#3b6046", "#86a160", "#b95947",
     "#c68b74", "#835652", "#73865b", "#513e32", "#dcba75", "#2e4540", "#9b7148", "#e2cca5"],
    ["#996346", "#794b39", "#d6b88f", "#3a3838", "#fff1bb", "#1e595b", "#53948b", "#d69a36",
     "#6d8380", "#a5774c", "#d3b181", "#574849", "#f2c45f", "#3f5760", "#804b38", "#f2d6a2"],
    ["#b36e4e", "#8a4a43", "#db946b", "#392f41", "#fff0be", "#57546d", "#db774b", "#418589",
     "#d89852", "#71423c", "#9f5862", "#493f54", "#f2ce85", "#437482", "#743e36", "#f0ad7c"],
    ["#c8be98", "#8e9c92", "#e7d4a2", "#303845", "#f9e1a1", "#466866", "#739187", "#b78151",
     "#e0a258", "#8a6748", "#526775", "#4c5057", "#ffe395", "#81979c", "#526965", "#efe0ba"],
]

def paint_face(index):
    p = PALETTES[index]
    image = Image.new("RGB", (64, 64), p[0])
    draw = ImageDraw.Draw(image)
    def poly(points, c):
        draw.polygon(points, fill=p[c])
    def line(points, c, width=1):
        draw.line(points, fill=p[c], width=width)
    def pair(points, c):
        poly(points, c)
        poly([(63-x,y) for x,y in points], c)

    # Directional blocks of color suggest the cheekbones, temples and chin,
    # even when no scene light is incident on one side of the face.
    pair([(0, 8),(7,14),(9,23),(6,36),(12,43),(13,50),(20,56),(19,63),(0,63)],1)
    pair([(5,33),(15,30),(23,32),(27,36),(23,38),(16,36),(8,39)],2)
    poly([(16,54),(29,56),(45,52),(39,60),(24,62)],1)

    if index == 0:  # woodland hare: split muzzle, broad sweep of cream and a russet eye
        pair([(3,39),(12,34),(22,34),(31,38),(32,45),(26,49),(17,52),(9,48)],2)
        pair([(9,40),(23,37),(28,39),(25,44),(14,47),(13,45),(7,46)],15)
        pair([(1,19),(7,12),(19,10),(26,16),(23,18),(15,15),(8,17)],2)
        pair([(6,23),(12,18),(21,18),(26,22),(25,29),(17,32),(10,29)],3)
        for x,y in [(16,24),(48,23)]:
            draw.ellipse((x-6,y-4,x+6,y+6), fill=p[4])
            draw.ellipse((x-2,y-4,x+4,y+5), fill=p[14])
            draw.ellipse((x,y-3,x+3,y+4), fill=p[3])
            draw.rectangle((x-2,y-3,x,y-2),fill=p[4])
        poly([(26,37),(30,35),(37,36),(36,39),(32,42),(28,40)],9)
        line([(32,42),(32,47),(27,50),(22,49)],3)
        line([(32,47),(37,49),(42,47)],3)
        for x,y in [(13,40),(18,42),(21,40),(42,40),(46,42),(49,39)]:
            draw.point((x,y),fill=p[1])
        pair([(9,30),(16,32),(21,31),(19,34),(13,34)],1)
    elif index == 1:  # river otter: a broad muzzle and one cocked eyelid
        pair([(0,26),(8,21),(22,23),(30,33),(27,36),(12,35),(4,39)],1)
        pair([(6,39),(14,33),(25,32),(32,36),(34,44),(28,51),(17,52),(7,46)],2)
        pair([(7,42),(14,37),(23,36),(26,39),(21,44),(11,46)],15)
        pair([(4,20),(11,15),(21,15),(26,20),(20,19),(11,20)],3)
        for x,y,dy in [(16,25,1),(46,24,0)]:
            poly([(x-7,y),(x-3,y-4),(x+5,y-3),(x+7,y),(x+4,y+4+dy),(x-3,y+4)],3)
            poly([(x-5,y),(x-2,y-2),(x+4,y-2),(x+5,y),(x+2,y+2),(x-3,y+2)],4)
            draw.ellipse((x-1,y-2,x+3,y+3),fill=p[3])
            draw.point((x,y-1),fill=p[4])
        poly([(23,35),(27,32),(36,32),(41,35),(39,39),(32,42),(26,39)],3)
        line([(27,34),(32,33),(36,34)],8,2)
        line([(32,42),(32,47),(26,50),(19,49)],3)
        line([(32,47),(38,49),(44,46)],3)
        for x,y in [(12,40),(16,37),(21,40),(13,44),(50,40),(46,37),(42,40),(51,44)]:
            draw.rectangle((x,y,x+1,y+1),fill=p[1])
    elif index == 2:  # glassworker: bright planes, strong brows and soot-stained temples
        pair([(0,13),(5,10),(9,18),(7,24),(2,36),(0,33)],3)
        pair([(7,19),(12,14),(22,14),(27,18),(25,20),(16,18),(10,21)],3)
        for x,y,dy in [(17,25,1),(46,24,0)]:
            poly([(x-8,y),(x-4,y-4),(x+3,y-5),(x+8,y-1),(x+4,y+4),(x-3,y+4)],3)
            poly([(x-6,y),(x-2,y-2),(x+3,y-3),(x+6,y-1),(x+2,y+2),(x-2,y+2)],4)
            draw.ellipse((x-2,y-3,x+2,y+2),fill=p[9])
            line([(x,y-2),(x,y+1)],3,2)
            draw.point((x-1,y-2),fill=p[4])
        poly([(28,21),(32,20),(34,29),(39,35),(36,39),(27,39),(25,36),(28,33)],1)
        poly([(29,26),(32,25),(33,32),(36,35),(34,37),(28,36)],2)
        poly([(22,46),(29,43),(32,44),(36,43),(43,44),(40,48),(32,51),(26,49)],10)
        line([(22,46),(29,46),(33,47),(40,45),(43,44)],3)
        line([(28,49),(34,49),(37,48)],15)
        for x,y in [(7,30),(11,33),(13,31),(47,31),(50,29),(54,32)]:
            draw.point((x,y),fill=p[1])
    else:  # double-eccentric enamel clockwork eyes
        pair([(2,6),(20,10),(31,19),(31,30),(24,40),(12,44),(4,36),(1,25)],6)
        pair([(4,13),(20,16),(28,23),(27,32),(20,38),(10,36),(5,31)],9)
        for x in (16,47):
            for r,c in ((10,3),(8,7),(6,12),(4,8),(2,3)):
                draw.ellipse((x-r,26-r,x+r,26+r),fill=p[c])
            line([(x-4,23),(x-3,21),(x,20)],4,2)
        pair([(2,10),(7,9),(20,14),(30,21),(28,24),(16,18),(6,15)],15)
        poly([(28,34),(33,31),(37,37),(34,50),(31,54),(28,46)],7)
        line([(32,37),(32,49)],12,1)
        for x,y in [(5,43),(10,47),(14,51),(55,46),(49,52)]:
            line([(x,y),(x+2,y+2)],9)
        line([(23,3),(24,8),(22,10),(25,14)],1)
    return image

def familiar_paint(index, wing):
    """Front-to-back, hem-to-backlight paintings fitted once to each flank."""
    import random
    colors = PALETTES[index]
    image = Image.new('RGB',(64,64))
    from_top = [14,13,11,10][index]
    at_belly = [2,15,6,1][index]
    rgb = lambda col: tuple(int(colors[col][i:i+2],16) for i in (1,3,5))
    night,belly = rgb(from_top),rgb(at_belly)
    rng = random.Random(109+index+(4 if wing else 0))
    for y in range(64):
        for x in range(64):
            tide = y - (x-32)*.09 + 2*((x//8)%2)
            t = min(1, max(0, (tide-24)/38))
            wear = rng.choice((-3,0,0,3))
            image.putpixel((x,y), tuple(int(max(0,min(255,(1-t)*a+t*b+wear))) for a,b in zip(night,belly)))
    d=ImageDraw.Draw(image)
    def stroke(points, shade, width=1):
        d.line(points,fill=colors[shade],width=width)
    if index==0:
        # Clusters sit in the middle of the long side of the body.
        for x,y in [(10,25),(18,20),(24,28),(31,18),(35,32),(43,22),(52,27),(22,35),(48,35)]:
            d.polygon([(x-2,y),(x,y-3),(x+3,y-4),(x+1,y+2),(x-2,y+3)],fill=colors[2])
            stroke([(x-1,y),(x+1,y-2)],15)
        for x,y in [(4,17),(14,15),(32,12),(50,17),(38,38),(22,41),(56,23)]:
            stroke([(x,y),(x+3,y-3)],1)
    elif index==1:
        for r in range(3):
            for j in range(5):
                x=4+12*j+(r%2)*4; y=14+r*8
                stroke([(x-2,y),(x+2,y+3),(x+8,y-2)],5,2)
                stroke([(x+1,y+1),(x+6,y-2)],8)
        stroke([(0,41),(15,42),(31,40),(45,41),(63,36)],15,3)
        for x in range(7,56,12):
            stroke([(x,47),(x+4,49),(x+8,45)],2)
    elif index==2:
        for x,y,r in [(5,17,4),(16,24,5),(29,17,4),(41,23,6),(55,16,5),(9,35,3),(31,31,3),(53,35,3)]:
            d.polygon([(x-r,y),(x-2,y-r),(x+r,y-r+1),(x+r+1,y+1),(x,y+r)],fill=colors[5])
            d.rectangle((x-1,y-1,x+1,y+1),fill=colors[7])
            d.point((x-1,y-2),fill=colors[4])
        for x in range(3,64,9):
            stroke([(x,46),(x+3,49),(x+7,46)],9)
    elif wing:
        d.polygon([(1,1),(64,1),(63,15),(34,11),(13,17)],fill=colors[6])
        for x in (12,30,48):
            stroke([(x,9),(x+2,15),(x+9,21),(x+16,22)],2,2)
            stroke([(x+4,13),(x+10,17)],3)
        for x,y in [(7,41),(17,38),(29,42),(36,33),(51,37)]:
            d.point((x,y),fill=colors[2])
    else:
        for x,y in [(7,12),(15,14),(22,12),(25,24),(37,20),(43,11),(50,24),(14,30),(31,35)]:
            stroke([(x-2,y),(x,y+3),(x+3,y-1)],13)
    return image


def paint(path):
    image = Image.new("RGB",(256,256))
    for index, palette in enumerate(PALETTES):
        image.paste(paint_face(index),(64*index,0))
        image.paste(familiar_paint(index,False),(64*index,128))
        image.paste(familiar_paint(index,True),(64*index,192))
        d=ImageDraw.Draw(image)
        for i, base in enumerate(palette):
            x=64*index+16*(i%4); y=64+16*(i//4)
            d.rectangle((x,y,x+15,y+15),fill=base)
            rgb=tuple(int(base[c:c+2],16) for c in (1,3,5))
            for row in range(16):
                for col in range(16):
                    v=2*((col*7+row*3+(col//4)*(row//3))%5-2)
                    d.point((x+col,y+row),fill=tuple(max(0,min(255,c+v)) for c in rgb))
    image.quantize(colors=160, dither=Image.Dither.NONE).save(path,optimize=True)

if __name__ == '__main__':
    paint(Path(__file__).resolve().parents[2] / 'Assets/Resources/Bellwake/Textures/KeeperVisages.png')
