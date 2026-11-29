"""Pixel-painted fronts and 8-pixel material swatches for the Watershed cast."""

from PIL import Image, ImageColor, ImageDraw
from witness_designs import CAST, DYES

SWATCHES = (
    "skin",
    "skinShade",
    "skinLight",
    "hair",
    "hairLight",
    "coat",
    "lining",
    "edge",
    "boots",
    "hide",
    "linen",
    "pants",
    "iron",
    "wood",
    "brass",
    "glaze",
)


def rgb(code):
    return ImageColor.getrgb("#" + code)


def blend(a, b, amount):
    return tuple(round(x + (y - x) * amount) for x, y in zip(a, b))


def inks(w):
    skin, hair = rgb(w.skin), rgb(w.hair)
    coat, lining, edge = map(rgb, DYES[w.dye])
    return dict(
        zip(
            SWATCHES,
            (
                skin,
                blend(skin, (72, 46, 55), 0.41),
                blend(skin, (255, 220, 177), 0.43),
                hair,
                blend(hair, (229, 190, 152), 0.36),
                coat,
                lining,
                edge,
                rgb("453a3d"),
                rgb("84563f"),
                rgb("ddd1af"),
                blend(coat, rgb("393847"), 0.59),
                rgb("698184"),
                rgb("98673f"),
                rgb("d3a356"),
                rgb("8ab6b0"),
            ),
        )
    )


def face(w, i, p):
    im = Image.new("RGB", (64, 64), p["skin"])
    d = ImageDraw.Draw(im)
    skin, shadow, light = (p[key] for key in ("skin", "skinShade", "skinLight"))
    ink = blend(shadow, (33, 28, 40), 0.70)
    blush = blend(skin, (181, 91, 78), 0.47)
    ivory = (247, 235, 200)
    eye_colors = ("50716c", "696348", "637385", "927442", "507681")
    iris = rgb(eye_colors[i % 5])

    # The cheek planes continue into the sculpted temples and the under-chin.
    d.polygon(
        [(0, 0), (10, 0), (9, 22), (5, 36), (11, 49), (23, 62), (0, 64)], fill=shadow
    )
    d.polygon(
        [(63, 0), (52, 0), (54, 24), (59, 29), (55, 41), (48, 54), (38, 63), (63, 63)],
        fill=shadow,
    )
    d.polygon(
        [(11, 10), (30, 4), (50, 13), (44, 21), (26, 21), (18, 23), (10, 20)],
        fill=blend(skin, light, 0.48),
    )
    d.polygon(
        [(7, 39), (17, 34), (25, 37), (21, 41), (11, 43)], fill=blend(skin, blush, 0.8)
    )
    d.polygon(
        [(39, 38), (50, 34), (56, 36), (54, 41), (44, 43)], fill=blend(skin, blush, 0.7)
    )
    animal = w.kin != "human"
    if w.kin in ("vole", "ibex"):
        muzzle = blend(light, (240, 222, 181), 0.38)
        d.polygon(
            [
                (7, 41),
                (18, 36),
                (26, 40),
                (32, 37),
                (39, 39),
                (46, 36),
                (55, 41),
                (47, 54),
                (34, 58),
                (21, 55),
            ],
            fill=muzzle,
        )
        for x in (12, 46):
            d.line([(x, 41), (x + 4, 42), (x + 7, 41)], fill=shadow)
    if w.kin == "moth":
        d.polygon(
            [
                (5, 14),
                (22, 21),
                (31, 35),
                (42, 20),
                (61, 13),
                (55, 34),
                (43, 43),
                (30, 48),
                (16, 38),
            ],
            fill=blend(shadow, p["hair"], 0.50),
        )
        d.polygon([(25, 13), (32, 20), (39, 13), (32, 29)], fill=ivory)
    if w.kin == "heron":
        for side in (-1, 1):
            d.polygon(
                [
                    (32 + side * 30, 19),
                    (32 + side * 16, 23),
                    (32 + side * 6, 33),
                    (32 + side * 19, 30),
                    (32 + side * 29, 34),
                ],
                fill=blend(shadow, p["hair"], 0.65),
            )

    widths = {"human": 6.4, "moth": 8, "heron": 6.8, "vole": 6.2, "ibex": 6.5}
    for side in (-1, 1):
        cx, cy = 32 + 13 * side, 29 + (i == 1 and side == 1)
        half = widths[w.kin]
        h = 3 if w.expression in ("elder", "steady", "stern") else 5
        if w.kin == "moth":
            h = 7

        def pts(coords, cx=cx, cy=cy, side=side):
            return [(round(cx + side * x), round(cy + y)) for x, y in coords]

        corners = [
            (half + 2, -2),
            (half - 2, -h),
            (0, -h - 1),
            (-half + 2, -h + 1),
            (-half, 1),
            (-half + 3, h),
            (1, h + 1),
            (half - 2, h - 1),
        ]
        d.polygon(pts(corners), fill=ink)
        d.polygon(
            pts(
                [
                    (half - 1, -2),
                    (half - 3, -h + 2),
                    (-1, -h + 1),
                    (-half + 2, -h + 3),
                    (-half + 1, 1),
                    (-half + 3, h - 1),
                    (1, h),
                    (half - 2, h - 2),
                ]
            ),
            fill=(235, 221, 185) if w.kin == "moth" else ivory,
        )
        px = cx - 1 + (1 if w.expression == "watchful" else 0)
        d.ellipse(
            (px - 3, cy - h + 1, px + 3, cy + h - 1),
            fill=iris if w.kin != "moth" else p["brass"],
        )
        d.rectangle((px - 1, cy - h + 2, px + 1, cy + h - 2), fill=(37, 38, 41))
        d.point((px - 1, cy - h + 2), fill=(255, 249, 221))
        tilt = {
            "stern": 3,
            "steady": 2,
            "eager": -2,
            "kind": -2,
            "elder": -1,
            "gentle": -2,
            "wry": 2 if side < 0 else -3,
            "alert": 0,
            "watchful": 2,
        }[w.expression]
        d.polygon(
            pts(
                [
                    (-half, -h - 4 + tilt),
                    (-2, -h - 8),
                    (half, -h - 7 - tilt),
                    (half + 1, -h - 5 - tilt),
                    (0, -h - 5),
                    (-half + 1, -h - 2 + tilt),
                ]
            ),
            fill=p["hair"],
        )
        if w.expression in ("elder", "wry"):
            d.line(pts([(half + 2, h), (half + 4, h - 1)]), fill=shadow)
            d.line(pts([(-half + 1, h + 2), (0, h + 3)]), fill=shadow)

    if not animal:
        d.polygon(
            [(30, 31), (33, 31), (36, 41), (32, 43), (29, 42)],
            fill=blend(skin, shadow, 0.56),
        )
        d.line([(29, 40), (31, 41), (34, 41)], fill=light)
        d.line([(25, 43), (27, 42)], fill=shadow)
        d.line([(35, 43), (37, 42)], fill=shadow)
    smile = -2 if w.expression in ("kind", "wry", "eager", "gentle") else 0
    d.line([(25, 49 + smile), (29, 50), (33, 50), (38, 48 + smile)], fill=ink, width=1)
    d.line([(28, 52), (32, 53), (35, 52)], fill=blend(light, blush, 0.36))
    if not animal and (i in (0, 2, 8, 16, 18, 22, 26)):
        for x, y in [(12, 39), (14, 40), (17, 38), (47, 39), (49, 37), (52, 38)]:
            d.point((x, y), fill=blend(shadow, blush, 0.35))
    if w.expression == "elder":
        for y in (16, 19):
            d.line([(21, y), (29, y - 1), (37, y)], fill=blend(skin, shadow, 0.60))
    return im


def textile(w, i, p):
    """A sewn opening, embroidery and four individual guild badges."""
    im = Image.new("RGB", (32, 48), p["coat"])
    d = ImageDraw.Draw(im)
    deep = blend(p["coat"], p["pants"], 0.65)
    blend(p["coat"], p["linen"], 0.15)
    d.polygon([(0, 0), (5, 4), (7, 22), (4, 39), (8, 47), (0, 47)], fill=deep)
    d.polygon([(31, 0), (26, 6), (23, 18), (25, 34), (22, 47), (31, 47)], fill=deep)
    d.polygon([(6, 0), (15, 3), (21, 1), (17, 12), (13, 13)], fill=p["lining"])
    d.line([(7, 0), (15, 11), (22, 0)], fill=p["edge"], width=1)
    d.line([(16, 12), (17, 42)], fill=deep)
    for y in (15, 21, 27, 33):
        d.line([(15, y), (18, y)], fill=p["edge"])
    guild = i // 8
    sigils = (
        [[(2, 6), (6, 7), (10, 6)], [(4, 5), (6, 2), (7, 5)]],
        [[(3, 7), (8, 2)], [(3, 4), (3, 7), (7, 7)], [(6, 2), (8, 2), (8, 4)]],
        [[(3, 4), (6, 1), (9, 4), (6, 7), (3, 4)], [(6, 3), (6, 5)]],
        [[(6, 1), (6, 8)], [(2, 4), (10, 4)], [(4, 2), (8, 6)]],
    )
    for stroke in sigils[guild]:
        d.line([(x + 18, y + 11) for x, y in stroke], fill=p["edge"])
    d.rectangle((0, 39, 31, 43), fill=p["lining"])
    for x in range(-2, 36, 6):
        d.line([(x, 40), (x + 2, 42), (x + 4, 40)], fill=p["edge"])
    return im


def drapery(w, i, p):
    if w.name in ("Aro", "Tollin", "Lev", "Hedd"):
        base = p["linen"] if w.name == "Hedd" else p["hide"]
    else:
        base = p["coat"]
    im = Image.new("RGB", (32, 48), base)
    d = ImageDraw.Draw(im)
    dark = blend(base, p["boots"], 0.50)
    bright = blend(base, p["edge"], 0.40)
    for x in (3, 12, 23):
        d.polygon([(x, 0), (x + 1, 14), (x + 4, 45), (x + 2, 44)], fill=dark)
        d.line([(x + 1, 2), (x + 2, 18), (x + 5, 43)], fill=bright)
    if w.name in ("Aro", "Tollin", "Lev", "Hedd"):
        d.rectangle((9, 24, 22, 32), outline=dark)
        d.line([(10, 24), (21, 24), (17, 27), (12, 27), (10, 24)], fill=bright)
        for x in (9, 22):
            d.point((x, 24), fill=p["brass"])
    elif w.kin == "moth":
        for x in (5, 15, 25):
            d.polygon([(x, 29), (x + 3, 32), (x, 36), (x - 3, 32)], fill=p["lining"])
            d.line(
                [(x - 2, 32), (x, 30), (x + 2, 32), (x, 34), (x - 2, 32)],
                fill=p["edge"],
            )
    for y in (39, 44):
        d.line([(0, y), (31, y)], fill=dark)
    for x in range(-1, 35, 5):
        d.line([(x, 40), (x + 2, 43), (x + 4, 40)], fill=p["edge"])
    return im


def paint_sheet():
    sheet = Image.new("RGB", (512, 512))
    for i, w in enumerate(CAST):
        x, y = i % 8 * 64, i // 8 * 128
        p = inks(w)
        sheet.paste(face(w, 0 if i == 16 else i, p), (x, y))
        cloth = textile(w, i, p)
        sheet.paste(cloth, (x, y + 64))
        sleeve = drapery(w, i, p)
        sheet.paste(sleeve, (x + 32, y + 64))
        d = ImageDraw.Draw(sheet)
        for j, name in enumerate(SWATCHES):
            u, v = x + j % 8 * 8, y + 112 + (j // 8) * 8
            c = p[name]
            d.rectangle((u, v, u + 7, v + 7), fill=c)
            d.polygon(
                [(u, v + 6), (u + 3, v + 5), (u + 5, v + 7), (u, v + 7)],
                fill=blend(c, (46, 36, 49), 0.15),
            )
            d.line(
                [(u + 2, v + 2), (u + 4, v + 1)], fill=blend(c, (249, 224, 183), 0.14)
            )
    return sheet
