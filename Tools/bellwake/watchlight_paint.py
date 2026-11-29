"""Paint the translucent horn, metal and leather on the courier's watchlight."""
from pathlib import Path
from random import Random

from PIL import Image, ImageDraw

TARGET = Path(__file__).resolve().parents[2] / "Assets/Resources/Bellwake/Textures/WatchlightPaint.png"


def paint():
    paper = Image.new("RGB", (64, 64))
    pen = ImageDraw.Draw(paper)
    # Each side of the lantern catches a warm reflection through cloudy horn.
    for y in range(32):
        for x in range(32):
            from_wick = ((x-15.0)/19)**2 + ((y-18.0)/24)**2
            light = max(0.0, 1.0-from_wick)
            grain = ((3*x + (y//3) * 5) % 7) - 3
            paper.putpixel((x,y), (round(153+82*light+grain),round(83+81*light+grain),round(47+38*light)))
    pen.polygon([(2,4),(7,3),(4,18),(2,21)],fill="#e8b873")
    pen.line([(24,12),(28,6),(26,15)],fill="#eac384")
    pen.polygon([(8,24),(9,20),(13,16),(16,10),(16,8),(18,12),(17,17),(20,15),(22,20),(21,24),(18,27),(12,27)],fill="#ffb544")
    pen.polygon([(12,24),(13,20),(16,17),(16,15),(18,20),(18,22),(20,21),(18,25),(15,26)],fill="#fff1a7")
    pen.rectangle((9,27,22,28),fill="#85644c")
    pen.rectangle((11,25,19,26),fill="#fcda84")
    pen.rectangle((15,24,16,26),fill="#66463a")
    rng=Random(134)
    for (box,base,shades) in [
        ((32,0,63,15),"#97724e",["#bb925c","#89634c","#c59d66"]),
        ((32,16,63,31),"#bd8e56",["#dfb975","#a37650","#caa369"]),
        ((0,32,31,63),"#7c4a35",["#ab6b46","#6a4436","#9b6240"]),
        ((32,32,47,63),"#424a53",["#5a6366","#323b46","#63666c"]),
        ((48,32,63,63),"#386f7b",["#6195a0","#2e596c","#77b0b2"])]:
        x0,y0,x1,y1=box
        pen.rectangle(box,fill=base)
        for _ in range((x1-x0)*(y1-y0)//14):
            x,y=rng.randint(x0,x1-3),rng.randint(y0+1,y1-1)
            pen.line([(x,y),(x+2,y-1)],fill=rng.choice(shades))
    for y in (2,13,18,29):
        pen.line((33,y,62,y), fill="#dab17b" if y in (2,18) else "#825d49")
    for x in (4,27):
        pen.line((x,33,x,62),fill="#553f37")
        for y in range(35,61,6):
            pen.line((x,y,x+1,y+2),fill="#e7b884")
    pen.rectangle((11,54,21,59),fill="#56382d")
    pen.rectangle((12,53,20,58),fill="#c39d62")
    pen.line((13,54,18,54),fill="#f3cc89")
    pen.line((50,36,61,36),fill="#85c6c3")
    return paper


if __name__ == "__main__":
    paint().save(TARGET,optimize=True)
