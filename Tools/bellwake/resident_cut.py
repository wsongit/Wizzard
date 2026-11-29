"""Silhouette patterns and trade tokens carved by the district costumers."""

# A named casting choice keeps a returning resident the same across districts.
PATTERNS = {
    "Ada": "heron",
    "Ara": "hearth",
    "Bess": "badger",
    "Brannic": "badger",
    "Eda": "lark",
    "Elin": "heron",
    "Fenel": "reed",
    "Iona": "hearth",
    "Issa": "heron",
    "Ivo": "sparrow",
    "Jass": "lark",
    "Jori": "hearth",
    "Mara": "reed",
    "Marn": "badger",
    "Mirren": "heron",
    "Nan": "hearth",
    "Nell": "lark",
    "Nema": "heron",
    "Oli": "sparrow",
    "Orrel": "reed",
    "Rime": "badger",
    "Senn": "lark",
    "Tern": "reed",
    "Wen": "sparrow",
    "Willa": "reed",
    "Registrar": "heron",
    "Hale": "badger",
    "Perrin": "sparrow",
    "Cobb": "hearth",
    "Lin": "lark",
    "Sorrel": "reed",
    "Fin": "sparrow",
    "Orin": "badger",
}
# Crown width, face height, cheek depth, coat sweep.
SHAPES = {
    "heron": (1.12, 1.18, 1.11, 1.21),
    "hearth": (1.29, 1.09, 1.16, 1.20),
    "badger": (1.34, 1.10, 1.20, 1.13),
    "lark": (1.13, 1.16, 1.09, 1.21),
    "reed": (1.17, 1.11, 1.13, 1.29),
    "sparrow": (1.30, 1.20, 1.12, 1.14),
}

HEAD = {
    "brow cheek and chin",
    "bridge and turned nose",
    "pointed ear rim",
    "temple and nape",
    "swept fringe",
    "wind-cut side lock",
    "tilted felt brim",
    "broken crown",
    "hat ribbon",
    "skew-cut feather",
    "folded headcloth",
    "trailing scarf tip",
    "cloak cheek return",
    "bound chignon",
    "overlaid braid hank",
    "linen knot tie",
    "trimmed beard",
    "shaped beard tip",
    "swept moustache",
}


def cut(name, part, point):
    if name not in PATTERNS:
        return point
    x, y, z = point
    width, height, depth, sweep = SHAPES[PATTERNS[name]]
    if part in HEAD:
        if part == "tilted felt brim":
            x *= 1.16
            y *= 1.20
        elif part in ("overlaid braid hank", "trailing scarf tip", "skew-cut feather"):
            x *= 1.15
            z += (z - 1.73) * 0.32
        elif part == "broken crown":
            tip = max(0, (z - 1.75) / 0.12)
            x -= tip * 0.040
            z += tip * 0.034
        elif part == "shaped beard tip":
            z += min(0, z - 1.49) * 0.39
        elif part == "pointed ear rim":
            # The ear angle is part of this resident's profile even in silhouette.
            rim = max(0, (abs(x) - 0.15) / 0.066)
            z += rim * (0.037 if PATTERNS[name] in ("lark", "reed") else -0.023)
        return x * width, y * depth, 1.435 + (z - 1.435) * height
    if part in ("cut coat", "work apron", "overlapping shoulder cape"):
        hem = max(0, min(1, (1.14 - z) / 0.52))
        return x * (1.0 + (sweep - 1) * hem), y * (1.0 + 0.09 * hem), z
    if part == "turned shoe":
        outer = max(0, min(1, (0.18 - z) / 0.13))
        return x * (1.0 + 0.13 * outer), y * (1.0 + 0.18 * outer), z
    return point


def trade_token(c):
    """One pinned object per role with a profile visible above a hat or beside a cheek."""
    pattern = PATTERNS.get(c.name)
    if not pattern:
        return
    # The head shell was widened around the neck. Fit the token to its temple.
    wide, tall, deep, _ = SHAPES[pattern]

    def pin(name, polygon, pigment, bend):
        coords = [
            (x * wide, y * deep, 1.435 + (z - 1.435) * tall) for x, y, z in polygon
        ]
        c.fold(name, coords, pigment, bend)

    if pattern == "heron":
        pin(
            "survey needle",
            [
                (-0.145, -0.058, 1.732),
                (-0.184, -0.04, 1.817),
                (-0.297, 0.011, 1.912),
                (-0.245, -0.011, 1.831),
                (-0.170, -0.059, 1.728),
            ],
            "gold",
            0.008,
        )
        pin(
            "blue vane",
            [
                (-0.181, -0.048, 1.784),
                (-0.221, -0.025, 1.872),
                (-0.301, 0.013, 1.888),
                (-0.248, -0.010, 1.835),
                (-0.260, 0.005, 1.822),
            ],
            "scarf",
            0.012,
        )
    elif pattern == "reed":
        pin(
            "plaited willow pin",
            [
                (0.151, -0.066, 1.703),
                (0.157, -0.066, 1.785),
                (0.234, -0.023, 1.932),
                (0.227, -0.032, 1.843),
                (0.192, -0.046, 1.768),
            ],
            "edge",
            0.013,
        )
        pin(
            "unfolding willow pin",
            [
                (0.166, -0.068, 1.738),
                (0.218, -0.05, 1.821),
                (0.285, -0.028, 1.849),
                (0.243, -0.044, 1.778),
                (0.194, -0.059, 1.746),
            ],
            "scarf",
            0.01,
        )
    elif pattern == "hearth":
        pin(
            "enamel fire comb",
            [
                (-0.15, -0.071, 1.693),
                (-0.204, -0.059, 1.748),
                (-0.220, -0.039, 1.824),
                (-0.187, -0.055, 1.80),
                (-0.176, -0.055, 1.857),
                (-0.151, -0.065, 1.802),
                (-0.124, -0.085, 1.82),
                (-0.134, -0.088, 1.753),
            ],
            "scarf",
            0.015,
        )
        pin(
            "brass comb heel",
            [
                (-0.154, -0.080, 1.701),
                (-0.201, -0.069, 1.75),
                (-0.175, -0.079, 1.766),
                (-0.132, -0.092, 1.725),
            ],
            "gold",
            0.011,
        )
    elif pattern == "badger":
        pin(
            "hammered horn clasp",
            [
                (0.146, -0.078, 1.721),
                (0.226, -0.062, 1.74),
                (0.258, -0.041, 1.814),
                (0.215, -0.05, 1.792),
                (0.16, -0.081, 1.777),
            ],
            "metal",
            0.017,
        )
        pin(
            "tarnished clasp edge",
            [
                (0.161, -0.091, 1.731),
                (0.216, -0.075, 1.75),
                (0.242, -0.052, 1.79),
                (0.202, -0.074, 1.763),
                (0.155, -0.092, 1.75),
            ],
            "gold",
            0.007,
        )
    elif pattern == "sparrow":
        pin(
            "folded message wing",
            [
                (-0.134, -0.087, 1.727),
                (-0.214, -0.061, 1.748),
                (-0.266, -0.018, 1.841),
                (-0.187, -0.062, 1.810),
                (-0.203, -0.031, 1.876),
                (-0.155, -0.052, 1.834),
                (-0.125, -0.081, 1.769),
            ],
            "linen",
            0.014,
        )
        pin(
            "red wax seal",
            [
                (-0.162, -0.098, 1.715),
                (-0.182, -0.093, 1.74),
                (-0.161, -0.098, 1.766),
                (-0.138, -0.105, 1.748),
                (-0.14, -0.105, 1.726),
            ],
            "scarf",
            0.008,
        )
    else:
        pin(
            "woven wind loop",
            [
                (0.145, -0.095, 1.740),
                (0.195, -0.076, 1.789),
                (0.236, -0.047, 1.792),
                (0.218, -0.064, 1.749),
                (0.175, -0.092, 1.72),
            ],
            "edge",
            0.012,
        )
        pin(
            "streamer",
            [
                (0.177, -0.097, 1.745),
                (0.226, -0.062, 1.765),
                (0.271, -0.037, 1.678),
                (0.246, -0.054, 1.688),
                (0.252, -0.051, 1.629),
                (0.208, -0.079, 1.675),
            ],
            "scarf",
            0.011,
        )


# Azimuth and forward tilt for the working hand, and lift of the free hand.
# The upper sleeve and forearm pivot around the same elbow; tools stay rigidly
# attached to the fist in every pose, including the speaker's animated gesture.
GESTURES = {
    "heron": (-42, -19, -31, 14),
    "hearth": (23, -20, -14, 35),
    "badger": (12, 13, 2, 22),
    "lark": (42, -12, -5, 12),
    "reed": (-12, 7, 12, 31),
    "sparrow": (31, -32, -29, 43),
}
ARM = {
    "set-in sleeve",
    "elbow and turned cuff",
    "work-worn knuckles",
    "folded thumb",
    "folio cover",
    "kiln sample",
    "folded napkin",
    "binding",
    "palm strap",
    "plaited lanyard",
    "key bow",
    "key tooth",
    "hand lantern",
    "sounding weight",
    "worn haft",
    "boat hook",
    "turned hook",
    "ladle bowl",
    "forge hammer",
    "dividers leg",
    "willow graft",
    "graft leaf",
    "shuttle tip",
    "flax wound shuttle",
}


def arm_pose(name, part, point):
    if part not in ARM or name not in PATTERNS:
        return point
    from math import radians

    from mathutils import Matrix, Vector
    from resident_designs import COSTUMES

    side = 1 if point[0] > 0 else -1
    dress = COSTUMES[name]
    s = side * 0.237 * dress.build + dress.lean
    shoulder = Vector((s, 0.014, 1.317))
    elbow = Vector((s + side * 0.064, 0.011 if side < 0 else -0.015, 1.053))
    yaw, elbow_lift, pitch, free = GESTURES[PATTERNS[name]]
    if side < 0:
        yaw, elbow_lift, pitch = 24, -free, -0.4 * free
    upper = Matrix.Rotation(radians(pitch), 3, "X") @ Matrix.Rotation(
        radians(-side * abs(yaw) / 3), 3, "Y"
    )
    fore = Matrix.Rotation(radians(yaw), 3, "Z") @ Matrix.Rotation(
        radians(elbow_lift), 3, "X"
    )
    local = Vector(point)
    if part != "set-in sleeve":
        local = elbow + fore @ (local - elbow)
    return shoulder + upper @ (local - shoulder)
