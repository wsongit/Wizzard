"""Paint the residents' faces and bolts of cloth onto a single original 512 px sheet."""

import math
import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from resident_designs import COSTUMES, FACES, face_patch
from resident_portraits import paint_features, paint_jerkin

# Face placement is shared with the UV builder. Each portrait appears once.
# skin, hair, jacket, edging, scarf, inner cloth
DYES = (
    ("d7a27f", "392e36", "345a7d", "a5c8b6", "d88438", "eddebb"),
    ("a87553", "302731", "32654f", "bfd29a", "d69441", "ddcfaa"),
    ("dba47b", "70382e", "a14d35", "e4b563", "3c7678", "efdbac"),
    ("ae795b", "3b2e39", "366676", "9bc8c5", "c57552", "dacfae"),
    ("deb490", "654a3f", "634a73", "cab2bf", "dbaa5e", "e2d9b6"),
    ("b98064", "342836", "925d42", "dbba8a", "609a99", "efdab6"),
    ("c79775", "98978c", "465d56", "bbc298", "ad4846", "e2d6b6"),
    ("dca782", "49343a", "94603e", "ebc77f", "456880", "eadfbf"),
)
PIGMENTS = (
    "skin",
    "hair",
    "coat",
    "edge",
    "scarf",
    "linen",
    "trousers",
    "shoe",
    "metal",
    "felt",
    "hairlight",
    "wood",
    "cuff",
    "satchel",
    "gold",
    "ink",
)


def rgb(word):
    return tuple(bytes.fromhex(word))


def shade(c, n):
    return tuple(max(0, min(255, round(v + n))) for v in c)


def palette(i):
    skin, hair, coat, edge, scarf, linen = map(rgb, DYES[i])
    return (
        skin,
        hair,
        coat,
        edge,
        scarf,
        linen,
        shade(coat, -24),
        rgb("513e36"),
        rgb("748181"),
        shade(scarf, -14),
        shade(hair, 23),
        rgb("8e6847"),
        shade(coat, 15),
        rgb("82543c"),
        rgb("c4a367"),
        rgb("392e30"),
    )


def eyelids(sheet, portrait, face_index, skin, hair, tilt):
    # Half-lid and shut-lid strips sit in unused cells of the costume sheet.
    # The middle of the face stays live across the swap, including the modeled nose.
    for pose in (0, 1):
        eye = portrait.copy()
        d = ImageDraw.Draw(eye)
        for side in (-1, 1):
            for relative in range(4, 23):
                x = 32 + side * relative
                upper = round(
                    28
                    - 3.4 * math.sin((relative - 4) * math.pi / 18)
                    + tilt * (relative - 5) / 17
                )
                arch = math.sin((relative - 4) * math.pi / 18)
                crease = round(
                    (29.4 + 1.3 * arch if pose else 28.4 - 2.0 * arch)
                    + tilt * (relative - 5) / 30
                )
                bottom = 33 if pose else crease + 1
                for y in range(upper - 2, bottom + 1):
                    skin_at_eye = portrait.getpixel((x, 36))
                    eye.putpixel((x, y), shade(skin_at_eye, (crease - y) * 0.9 - 2))
                if 5 <= relative <= 21:
                    d.point((x, crease), fill=shade(hair, -13))
                    if 7 <= relative <= 18:
                        d.point((x, crease - 1), fill=shade(skin, -19))
                    if not pose and 7 <= relative <= 19:
                        # Leave a sliver of iris visible below the descending lid.
                        lower = round(29.4 + 1.8 * arch)
                        iris = (84, 89, 65) if 10 <= relative <= 15 else (226, 211, 182)
                        for yy in range(crease + 1, lower + 1):
                            eye.putpixel(
                                (x, yy), (49, 43, 35) if relative in (12, 13) else iris
                            )
                    if pose and 8 <= relative <= 18:
                        d.point((x, crease + 1), fill=shade(skin, 8))
        # A mirrored eye uses its full drawing resolution. The 64px portrait is
        # still the source for the surrounding eyelids, cheeks and asymmetrical marks.
        strip = np.asarray(eye.crop((36, 23, 57, 36)))
        strip = np.pad(strip, ((1, 2), (1, 1), (0, 0)), mode="edge")
        row, column = divmod(face_index * 2 + pose, 19)
        x = column * 23 if column < 11 else 320 + (column - 11) * 23
        sheet.paste(Image.fromarray(strip), (x, 448 + row * 16))


def paint(path):
    sheet = Image.new("RGB", (512, 512))
    for face_index, (name, visage) in enumerate(FACES.items()):
        kind = COSTUMES[name].kit
        colors = palette(kind)
        skin, hair = colors[:2]
        face = Image.new("RGB", (64, 64))
        pixels = face.load()
        rng = random.Random(1103 + kind)
        for y in range(64):
            for x in range(64):
                side = (abs(x - 31) / 32) ** 1.7
                blush = math.exp(-(((abs(x - 32) - 16) / 7) ** 2) - ((y - 39) / 6) ** 2)
                base = shade(
                    skin, 7 - 16 * side + (28 - y) * 0.09 + rng.uniform(-1.7, 1.7)
                )
                pixels[x, y] = (
                    min(255, int(base[0] + 6 * blush)),
                    max(0, int(base[1] - 6 * blush)),
                    max(0, int(base[2] - 5 * blush)),
                )
        paint_features(face, name, visage, colors)
        tilt = visage.brow
        sheet.paste(face, face_patch(name))
        eyelids(sheet, face, face_index, skin, hair, tilt)
    for kind in range(8):
        colors = palette(kind)
        with Image.open(
            Path(__file__).parent / "surface_sources" / "resident-trims.png"
        ) as trim:
            for ink, base in enumerate(colors):
                x, y = ink % 4 * 64, ink // 4 * 64
                patch = trim.crop((x, y, x + 64, y + 64)).resize(
                    (30, 6), Image.Resampling.LANCZOS
                )
                pigments = np.asarray(patch, dtype=float)
                variation = pigments - np.median(pigments, axis=(0, 1))
                contrast = (
                    0.17,
                    0.60,
                    0.70,
                    0.62,
                    0.67,
                    0.66,
                    0.54,
                    0.72,
                    0.56,
                    0.55,
                    0.57,
                    0.57,
                    0.72,
                    0.61,
                    0.46,
                    0.46,
                )[ink]
                pixels = np.uint8(np.clip(np.rint(base + variation * contrast), 0, 255))
                sheet.paste(
                    Image.fromarray(
                        np.pad(pixels, ((1, 1), (1, 1), (0, 0)), mode="edge")
                    ),
                    (kind * 32, 128 + ink * 8),
                )
        # Crop each full garment painting independently so the hem survives mipping.
        with Image.open(
            Path(__file__).parent / "surface_sources" / "resident-tailoring.png"
        ) as atlas:
            x, y = kind % 4 * 96, kind // 4 * 144
            cloth = atlas.crop((x, y, x + 96, y + 144)).resize(
                (58, 90), Image.Resampling.LANCZOS
            )
        samples = np.asarray(cloth, dtype=float)
        middle = np.median(samples, axis=(0, 1))
        pigment = np.asarray(colors[2]) + (samples - middle) * 0.85
        pigment = np.uint8(np.clip(np.rint(pigment), 0, 255))
        pigment = np.asarray(paint_jerkin(Image.fromarray(pigment), kind, colors))
        sheet.paste(
            Image.fromarray(np.pad(pigment, ((3, 3), (3, 3), (0, 0)), mode="edge")),
            ((kind % 4) * 64, 256 + (kind // 4) * 96),
        )
    sheet.save(path, optimize=True)


if __name__ == "__main__":
    from pathlib import Path

    paint(
        Path(__file__).resolve().parents[2]
        / "Assets/Resources/Bellwake/Textures/ResidentCloth.png"
    )
