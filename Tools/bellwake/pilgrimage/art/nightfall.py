"""Paint continuous equirectangular skies and the four survey-dome murals."""

import math
import random
from zlib import crc32

import numpy as np
from PIL import Image, ImageDraw

WIDTH, HEIGHT = 768, 384
PROFILES = {
    # Zenith, horizon, distant ridge, wooded ridge, closest trees
    "valley": (
        (24, 29, 58),
        (119, 113, 132),
        (71, 73, 100),
        (52, 64, 78),
        (34, 48, 57),
    ),
    "wood": ((17, 32, 54), (106, 124, 132), (69, 89, 104), (46, 72, 79), (31, 49, 56)),
    "coast": ((21, 32, 63), (118, 128, 148), (77, 94, 116), (55, 77, 91), (39, 57, 68)),
    "marsh": ((23, 34, 57), (126, 123, 145), (82, 90, 105), (59, 77, 83), (39, 56, 62)),
    "kiln": ((36, 28, 56), (150, 113, 123), (94, 77, 97), (74, 64, 77), (50, 47, 58)),
    "snow": (
        (21, 32, 65),
        (135, 150, 178),
        (90, 106, 139),
        (63, 82, 107),
        (40, 58, 75),
    ),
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
    alt = np.sin(phi)
    elevation = np.maximum(alt, 0)
    # A slight violet belt below the cloud bases leaves clear mountain silhouettes.
    t = (1 - elevation**0.64)[..., None]
    rgb = top + (horizon - top) * t
    glow = np.cos(angle - seed % 41 / 7) * np.cos(phi)
    rgb += (glow * t[:, :, 0] ** 2)[..., None] * np.array([6.0, 3.0, 0.0])
    x = np.cos(phi) * np.cos(angle) / (elevation + 0.28)
    y = np.cos(phi) * np.sin(angle) / (elevation + 0.28)
    rng = np.random.default_rng(seed)
    knots = rng.uniform(-1, 1, (64, 64))
    whorl = grain(x * 2 + 13, y * 1.7, knots)
    field = np.zeros_like(elevation)
    for f, a in ((2.4, 1.0), (5.4, 0.53), (12.3, 0.23), (28, 0.10)):
        field += a * grain(x * f + whorl * 0.65, y * f * 0.65 + f, knots)
    form = np.clip((field + 0.13) * 1.52, 0, 1)
    strength = np.clip((elevation - 0.035) * 4, 0, 1)
    # The broken lower lip is silvery; the body has a cool, darker interior.
    lip = np.clip((np.roll(form, -2, axis=0) - form) * 2.8, 0, 1) * strength
    cover = (form * strength)[..., None]
    body = np.array([52, 61, 90]) + 19 * t
    rgb = (
        rgb * (1 - cover * 0.60)
        + body * cover * 0.60
        + lip[..., None] * np.array([15, 17, 21])
    )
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
    d.line((x, y, x, y - h), fill=color)
    for fraction, spread in ((0.86, 0.11), (0.68, 0.17), (0.46, 0.23)):
        peak = y - h * fraction
        d.polygon(
            [
                (x, peak - h * 0.12),
                (x + h * spread, peak + h * 0.30),
                (x + 1, peak + h * 0.24),
                (x - h * spread, peak + h * 0.32),
            ],
            fill=color,
        )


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
                height = rng.uniform(6, 12) * (1 + 0.85 * layer) * (0.66 + 0.8 * grove)
                kind = (
                    fir
                    if profile in ("snow", "kiln")
                    or rng.random() < (0.75 if profile == "wood" else 0.37)
                    else alder
                )
                for offset in (-w, 0, w):
                    kind(d, x + offset, line[x] + 2, height, color)
            x += rng.randrange(2, 6)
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
                d.point((xx, yy - 4), fill=(210, 169, 114))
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
    """Place fine stars by solid angle, with a few brighter bearings."""
    width, height = WIDTH * 2, HEIGHT * 2
    pixels = np.zeros((height, width, 3), dtype=np.uint8)
    rng = random.Random(4215)
    for _ in range(540):
        latitude = math.asin(rng.uniform(0.14, 0.999))
        x = rng.random() * width
        y = height * (0.5 - latitude / math.pi)
        magnitude = rng.random() ** 4
        intensity = 72 + 154 * magnitude
        # A subpixel footprint gives a few bright anchors between the fainter
        # dust-like pinpoints. Longitude stretches towards the celestial pole.
        ry = 0.45 + 0.23 * magnitude
        rx = ry / math.cos(latitude)
        tint = rng.choice(((0.95, 0.97, 1.0), (1.0, 0.96, 0.88), (0.92, 0.96, 1.0)))
        for row in range(math.floor(y - 2 * ry), math.ceil(y + 2 * ry) + 1):
            for col in range(math.floor(x - 2 * rx), math.ceil(x + 2 * rx) + 1):
                distance = ((row - y) / ry) ** 2 + ((col - x) / rx) ** 2
                value = intensity * math.exp(-0.5 * distance)
                previous = pixels[row, col % width]
                previous[:] = np.maximum(previous, [int(value * c) for c in tint])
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
    sky += halo[..., None] * (18, 21, 27)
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
