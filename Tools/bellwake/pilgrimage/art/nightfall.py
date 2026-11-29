"""Paint continuous equirectangular skies and the four survey-dome murals."""

import math
import random
from zlib import crc32

import numpy as np
from PIL import Image, ImageDraw

WIDTH, HEIGHT = 768, 384
PROFILES = {
    # Zenith, horizon, far hills, middle slopes and foremost woods.
    "valley": ((15,26,47),(139,114,103),(72,72,86),(48,59,65),(28,41,43)),
    "wood": ((12,29,44),(97,126,116),(59,81,84),(41,67,65),(23,43,42)),
    "coast": ((16,32,56),(116,142,153),(67,95,113),(44,70,84),(25,48,59)),
    "marsh": ((22,27,47),(137,111,131),(88,83,101),(58,64,76),(36,46,51)),
    "kiln": ((33,26,51),(166,111,98),(111,78,91),(76,56,66),(48,40,52)),
    "snow": ((15,29,57),(148,167,179),(91,113,145),(62,83,110),(35,52,72)),
}
BIOMES = {"shores": "coast", "valleys": "valley", "woods": "wood", "marshes": "marsh"}


def district(name, biome):
    if name in ("RimePost", "Cairnwatch"):
        return "snow"
    if name == "SaffronKilns":
        return "kiln"
    return BIOMES[biome]


def grain(x, y, tiles):
    """Continuous sampling on a repeating, coarse, painted noise lattice."""
    ix, iy = np.floor(x).astype(int), np.floor(y).astype(int)
    u, v = x - ix, y - iy
    u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    n = tiles.shape[0]
    upper = tiles[iy % n, ix % n] * (1 - u) + tiles[iy % n, (ix + 1) % n] * u
    lower = (
        tiles[(iy + 1) % n, ix % n] * (1 - u) + tiles[(iy + 1) % n, (ix + 1) % n] * u
    )
    return upper * (1 - v) + lower * v


def clouds(profile, seed):
    top, horizon = np.array(PROFILES[profile][:2], dtype=float)
    v, u = np.mgrid[:HEIGHT, :WIDTH]
    phi = (0.5 - v / HEIGHT) * np.pi
    angle = u / WIDTH * 2 * np.pi
    elev = np.maximum(np.sin(phi), 0)
    tint = (1 - elev ** 0.70)[..., None]
    rgb = top + (horizon - top) * tint
    # A bank of reflected lantern colour behind the most inhabited horizon.
    warmth = {"valley": 1, "kiln": 1.35, "marsh": .6, "wood": .38, "coast": .40, "snow": .32}[profile]
    bearing = np.maximum(0, np.cos(angle - seed % 37 / 6)) ** 2
    rgb += (warmth * bearing * np.exp(-((elev - .19) / .22) ** 2))[..., None] * (23, 9, 1)

    # Work in a continuous ceiling projection. A cloud that crosses the longitude
    # seam, or lies directly above the camera, remains a single engraved shape.
    x = np.cos(phi) * np.cos(angle) / (elev + .33)
    y = np.cos(phi) * np.sin(angle) / (elev + .33)
    rng = np.random.default_rng(seed)
    knots = rng.uniform(-1, 1, (64, 64))
    slant = rng.uniform(-.7, .7)
    x, y = x * math.cos(slant) + y * math.sin(slant), -x * math.sin(slant) + y * math.cos(slant)
    billow = grain(x * 2.2 + 17, y * 2.5, knots)
    drift = y + .18 * billow + .12 * np.sin(2.1 * x + seed % 13)
    field = .85 * grain(x * 1.60 + 12, drift * 4.4, knots)
    field += .44 * grain(x * 4.4, drift * 10.5 + 29, knots)
    field += .15 * grain(x * 11.6 + 14, drift * 22.4, knots)
    threshold = {"coast": .13, "wood": .04, "marsh": -.07, "kiln": -.03, "snow": .18, "valley": .09}[profile]
    density = field - threshold
    fade = np.clip((elev - .025) / .14, 0, 1)
    cover = np.clip(density * 9 + .50, 0, 1) * fade
    chalk = {"coast": (84,107,128), "wood": (69,94,98), "marsh": (99,89,118),
             "kiln": (117,85,111), "snow": (82,100,140), "valley": (85,90,114)}[profile]
    ink = np.array(chalk) + (1-elev)[...,None] * np.array([23,18,14])
    # Three value masses give each cloud a flat painted shoulder and a deep belly.
    relief = np.clip((density - .14) * 3.3, 0, 1) * .63 + np.clip((density - .48) * 5, 0, 1) * .37
    ink -= relief[..., None] * np.array([36,33,33])
    rgb = rgb * (1 - cover[...,None]) + ink * cover[...,None]
    edge = np.clip(1 - np.abs(density-.023)/.065, 0, 1) * fade
    incised = np.clip(1 - np.abs(density-.40)/.037, 0, 1) * fade
    light = np.clip((np.roll(field,-2,axis=0)-np.roll(field,2,axis=0))*4,0,1)
    rgb += (edge * (.14+.86*light))[...,None] * (39,41,45)
    rgb -= (incised * (.40+.60*(1-light)))[...,None] * (16,15,17)
    # Short brush marks follow the flow within the darker masses. Low contrast
    # keeps the level-of-detail transition soft when a headset moves.
    stroke = np.sin(34 * drift + 2.8 * billow + 3.5 * x)
    broken = np.clip((grain(x*8+41,drift*17,knots)+.18)*2.3,0,1)
    rgb -= (np.clip((stroke-.56)*3.6,0,1)*broken*relief*cover)[...,None] * (10,10,12)
    return Image.fromarray(np.uint8(np.clip(rgb, 0, 255)))


def ridge(rng, mid, relief, knots):
    samples = [rng.uniform(-1, 1) for _ in range(knots)]
    x = np.arange(WIDTH)
    rough = np.interp(x, np.linspace(0, WIDTH, knots + 1), samples + samples[:1])
    phase = rng.uniform(0, 6)
    return mid + relief * (
        0.48 * np.sin(x / WIDTH * math.tau * 3 + phase)
        + 0.26 * np.sin(x / WIDTH * math.tau * 7 - phase)
        + 0.42 * rough
    )


def fir(d, x, y, h, color):
    h = max(4, int(h))
    lean = h * .055 * math.sin(x * math.tau / WIDTH * 19)
    def point(width, height):
        return round(x + width * h + lean * height), round(y - height * h)
    d.line((point(.0, .0), point(0, 1)), fill=color, width=max(1, round(h*.075)))
    for peak, width in ((1,.11),(.86,.16),(.71,.22),(.56,.26)):
        d.polygon([point(0,peak), point(width*.65,peak-.20), point(width,peak-.33),
                   point(width*.40,peak-.30), point(width*.33,peak-.34), point(0,peak-.29),
                   point(-width*.52,peak-.34), point(-width*.48,peak-.30),point(-width,peak-.34),
                   point(-width*.65,peak-.23)],fill=color)
    if h>=16:
        tint=tuple(min(255,int(c*1.12+3)) for c in color)
        for apex, width in ((.93,.07),(.77,.115),(.63,.145)):
            d.line((point(-.018,apex),point(-width,apex-.19)),fill=tint)


def alder(d, x, y, h, color):
    d.line((x, y, x - 1, y - h * 0.66), fill=color, width=max(1, round(h * 0.11)))
    for side, h0 in ((-1, 0.64), (1, 0.76), (0, 1)):
        xx = x + side * h * 0.21
        yy = y - h * h0
        d.line((x, y - h * 0.24, xx, yy), fill=color, width=max(1, round(h * 0.08)))
        r = h * 0.19
        d.polygon(
            [
                (xx - r, yy + r * 0.7),
                (xx - r * 1.2, yy),
                (xx - r * 0.46, yy - r),
                (xx + r * 0.4, yy - r * 0.82),
                (xx + r, yy - r * 0.15),
                (xx + r * 0.83, yy + r * 0.6),
            ],
            fill=color,
        )


def outlines(img, profile, rng):
    w, h = img.size
    _, _, far, mid, near = PROFILES[profile]
    d = ImageDraw.Draw(img)

    def fill(line, color):
        d.polygon([(0, h)] + list(zip(range(w), line)) + [(w, h)], fill=color)

    farline = ridge(
        rng, 154 if profile == "snow" else 163, 28 if profile == "snow" else 20, 44
    )
    second = ridge(rng, 177 if profile != "coast" else 184, 16, 72)
    shore = ridge(rng, 194, 8 if profile != "coast" else 2, 80)
    fill(farline, far)
    if profile in ("snow", "valley", "kiln"):
        for x in range(w):
            before = farline[x - 1]
            lit = max(0, before - farline[x])
            if lit > 0.13:
                d.line(
                    (x, farline[x] + 1, x, farline[x] + lit * 6),
                    fill=tuple(c + (19 if profile == "snow" else 7) for c in far),
                )
    # Broad escarpment facets run down the mountains instead of a repeated
    # vertical terrace. Draw in wraparound space so that a cliff stays whole.
    if profile not in ("coast","marsh"):
        for x in range(0,w,12):
            s=int(x+rng.randrange(9)); depth=rng.randrange(7,17); length=rng.randrange(4,12)
            c=np.array(far)+(12 if profile=="snow" else 6)*np.array([1,1,1])
            for wrap in (-w,0,w):
                x0=int(s+wrap); y0=int(farline[s])+1
                xx=(s+length)%w;yy=int(farline[xx])+1
                d.polygon([(x0,y0),(x0+length,yy),(x0+length+2,yy+3),
                           (x0+length//3,y0+depth),(x0+length//3+1,y0+5)], fill=tuple(c.tolist()))
                if profile=="snow":
                    d.line((x0,y0,x0+length,yy),fill=(132,149,166),width=1)
    fill(second, mid)
    for layer, line, color in ((0, second, mid), (1, shore, near)):
        if layer:
            fill(line, color)
        x = rng.randrange(3)
        while x < w:
            a = math.tau * x / w
            grove = 0.46 + 0.3 * math.sin(a * 5 + 1.14) + 0.24 * math.cos(a * 11 - 0.4)
            use_tree = (
                rng.random() < (0.48 if profile == "coast" else 0.97) * grove + 0.10
            )
            if use_tree:
                height = rng.uniform(6, 13) * (1 + 1.08 * layer) * (0.66 + 0.8 * grove)
                kind = (
                    fir
                    if profile in ("snow", "kiln")
                    or rng.random() < (0.75 if profile == "wood" else 0.37)
                    else alder
                )
                for offset in (-w, 0, w):
                    kind(d, x + offset, line[x] + 2, height, color)
            x += rng.randrange(2, 6)
    # The ridgeline catches tiny pools of light around the settlements; the
    # foreground below remains dark enough to frame the warmer playable stores.
    # The tiny inhabited silhouettes double as recognizable compass bearings.
    for i, x in enumerate(sorted(rng.sample(range(35, w - 35, 61), 3))):
        y = int(shore[x]) + 2
        stone = tuple(c + 4 for c in near)
        if profile in ("coast", "kiln") or i == 1:
            tip = y - rng.randrange(11, 16)
            d.rectangle((x - 2, tip, x + 2, y), fill=stone)
            if profile != "kiln":
                d.polygon([(x - 4, tip), (x, tip - 6), (x + 4, tip)], fill=near)
            d.rectangle((x - 1, tip + 2, x, tip + 3), fill=(203, 159, 102))
        if profile != "kiln":
            for xx in (x + 6, x + 16):
                yy = int(shore[xx]) + 2
                d.rectangle((xx - 3, yy - 5, xx + 4, yy + 1), fill=stone)
                d.polygon(
                    [(xx - 5, yy - 5), (xx, yy - 11), (xx + 5, yy - 5)], fill=near
                )
                d.rectangle((xx-1, yy-4, xx, yy-3), fill=(227,176,113))
                if profile in ("valley","wood"):
                    d.line((xx-2,yy+1,xx+1,yy+1),fill=tuple(c+12 for c in near))
    if profile == "coast":
        # The far islands end at still water. Real game geometry covers the nadir.
        y = 203
        d.rectangle((0, y, w, h), fill=(45, 65, 79))
        for _ in range(125):
            x = rng.randrange(w)
            yy = rng.randrange(y + 1, y + 23)
            d.line((x, yy, x + rng.randrange(2, 8), yy), fill=(57, 76, 89))


def panorama(name, profile):
    seed = crc32(name.encode())
    img = clouds(profile, seed)
    outlines(img, profile, random.Random(seed))
    return img


def star_chart():
    """Static, angular light footprints shared by the two eye views."""
    width, height = WIDTH * 2, HEIGHT * 2
    pixels = np.zeros((height, width, 3), dtype=np.uint8)
    rng = random.Random(4215)

    def star(azimuth,latitude,magnitude,anchor=False):
        x=azimuth/math.tau*width
        y=height*(.5-latitude/math.pi)
        ry=(.85+.22*magnitude) if anchor else (.49+.20*magnitude)
        rx=ry/max(math.cos(latitude),.04)
        tint=rng.choice(((.90,.96,1.0),(1.0,.90,.74),(.89,1.0,.96)))
        gain=238 if anchor else 75+139*magnitude
        for row in range(max(0,math.floor(y-3*ry)), min(height,math.ceil(y+3*ry)+1)):
            for col in range(math.floor(x-3*rx), math.ceil(x+3*rx)+1):
                ds=((col-x)/rx)**2+((row-y)/ry)**2
                light=gain*math.exp(-.5*ds)
                if anchor:
                    light+=14*math.exp(-.12*ds)
                previous=pixels[row,col%width]
                previous[:]=np.maximum(previous,[min(255,int(light*c)) for c in tint])

    for _ in range(462):
        star(rng.random()*math.tau,math.asin(rng.uniform(.14,.999)),rng.random()**3)
    # River Skiff, Bell Clapper and Rowan Branch: distinctive bearings plotted
    # into the world's shared chart. No flashing sprites or lines join the stars.
    for az,alt,stars in [
        (28,51,[(-9,3),(-4,-4),(3,-5),(9,2),(-1,9)]),
        (142,57,[(-4,8),(0,3),(4,-3),(1,-8),(-5,-7)]),
        (262,43,[(-10,-7),(-4,-2),(2,3),(7,10),(9,1),(1,-4)]),
    ]:
        for i,(dx,dy) in enumerate(stars):
            star(math.radians(az+dx),math.radians(alt+dy), .60+.11*(i%4), True)
    return Image.fromarray(pixels)


def courtyard_panorama(name, profile, stars):
    """An open roof or window has a fixed view of the same night as the road."""
    sky = np.asarray(panorama(name, profile), dtype=float)
    # Far structures and wooded ridges are silhouettes. Put the star layer well
    # above those shapes and thin it where moonlit clouds cover the vault.
    rows, cols = np.mgrid[:HEIGHT, :WIDTH]
    latitude = (0.5 - rows / HEIGHT) * math.pi
    longitude = cols / WIDTH * math.tau
    sky_weight = np.clip((145 - rows) / 18, 0, 1)
    cloud_weight = np.clip((109 - sky.mean(axis=2)) / 65, 0.30, 1)
    sky += np.asarray(stars) * (0.83 * sky_weight * cloud_weight)[..., None]
    # Silver crescent at the lodestar bearing. Work in angles so a headset
    # sees a circular lunar disc even at its latitude above the horizon.
    azimuth, altitude = 2.30, 0.51
    dx = ((longitude - azimuth + math.pi) % math.tau - math.pi) * math.cos(altitude)
    dy = latitude - altitude
    radius = np.hypot(dx, dy)
    halo = np.exp(-((radius / 0.067) ** 2))
    edge = np.clip((0.037 - radius) / 0.007, 0, 1)
    shade = np.clip((0.034 - np.hypot(dx + 0.016, dy - 0.010)) / 0.008, 0, 1)
    crescent = (edge * (1 - shade))[..., None]
    ring = np.exp(-((radius-.13)/.012)**2)
    sky += halo[..., None] * (22, 27, 35) + ring[..., None] * (10, 13, 18)
    sky = sky * (1 - crescent) + np.array((216, 222, 212)) * crescent
    return Image.fromarray(np.uint8(np.clip(sky, 0, 255)))


def survey_sky(region):
    """The mesh dome uses a 92-pixel vertical band from zenith to below the skyline."""
    profile = ("coast", "wood", "kiln", "snow")[region]
    img = panorama("Watershed " + profile, profile)
    rng = random.Random(819 + region)
    d = ImageDraw.Draw(img)
    for _ in range(290):
        x, y = rng.randrange(WIDTH), rng.randrange(6, 139)
        brightness = rng.randrange(80, 172)
        d.point((x, y), fill=(brightness, brightness + 3, brightness + 12))
    x, y = ((133, 82), (330, 65), (485, 91), (572, 59))[region]
    moon = Image.new("RGBA", img.size)
    m = ImageDraw.Draw(moon)
    m.ellipse((x - 9, y - 9, x + 9, y + 9), fill=(206, 219, 215))
    if region in (1, 3):
        m.ellipse((x - 5, y - 12, x + 12, y + 5), fill=(0, 0, 0, 0))
    img.paste(moon, (0, 0), moon)
    return img.crop((0, 0, WIDTH, 213)).resize((1024, 94), Image.Resampling.LANCZOS)
