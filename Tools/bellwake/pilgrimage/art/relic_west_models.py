"""Carved, stitched and hammered keepsakes from the Salt Coast and Alder Wood.

Dimensions are in metres in Workshop's X/right, Y/up, Z/front coordinates.
"""

from itertools import pairwise
from math import cos, pi, sin, tau


def line(w, name, points, radius, ink, sides=5):
    for a, b in pairwise(points):
        w.stem(name, a, b, radius, radius, ink, sides)


def polygon(w, outline, back, front, ink):
    """Extrude a counterclockwise XY silhouette with outward-facing edges."""
    if (
        sum(
            a[0] * b[1] - b[0] * a[1]
            for a, b in zip(outline, outline[1:] + outline[:1])
        )
        < 0
    ):
        outline = list(reversed(outline))
    w.prism(outline, (back, front), ink)


def ellipse(cx, cy, rx, ry, count=12, angle=0):
    return [
        (cx + rx * cos(angle + tau * i / count), cy + ry * sin(angle + tau * i / count))
        for i in range(count)
    ]


def round_face(w, cx, cy, z, radius, thickness, ink, sides=12):
    polygon(w, ellipse(cx, cy, radius, radius, sides), z, z + thickness, ink)


def turned(w, sections, sides, center=(0, 0), phase=0):
    """Lathe rings (height, radius, ink to next ring), with just two end caps."""
    x, z = center
    rings = [
        [
            (
                x + r * cos(phase + i * tau / sides),
                y,
                z + r * sin(phase + i * tau / sides),
            )
            for i in range(sides)
        ]
        for y, r, _ in sections
    ]
    for band, (low, high) in enumerate(pairwise(rings)):
        for i, p in enumerate(low):
            j = (i + 1) % sides
            w.face([p, high[i], high[j], low[j]], sections[band][2])
    w.face(rings[0], sections[0][2], (0, -1, 0))
    w.face(rings[-1], sections[-1][2], (0, 1, 0))


def clipped_slab(w, width, depth, lower, upper, bevel, ink):
    x, z = width / 2, depth / 2
    rim = [
        (-x + bevel, -z),
        (x - bevel, -z),
        (x, -z + bevel),
        (x, z - bevel),
        (x - bevel, z),
        (-x + bevel, z),
        (-x, z - bevel),
        (-x, -z + bevel),
    ]
    b = [(u, lower, v) for u, v in rim]
    t = [(u, upper, v) for u, v in rim]
    w.face(b, ink, (0, -1, 0))
    w.face(t, ink, (0, 1, 0))
    for i in range(8):
        j = (i + 1) % 8
        w.face([b[i], t[i], t[j], b[j]], ink)


def ferry_stamp(w):
    clipped_slab(w, 0.49, 0.32, 0, 0.024, 0.036, "slate")
    clipped_slab(w, 0.51, 0.34, 0.024, 0.093, 0.039, "metal")
    clipped_slab(w, 0.48, 0.31, 0.093, 0.112, 0.035, "bloom")
    turned(
        w,
        [
            (0.112, 0.106, "bark"),
            (0.128, 0.13, "door"),
            (0.164, 0.133, "bark"),
            (0.207, 0.104, "bark"),
            (0.281, 0.068, "bark"),
            (0.332, 0.075, "bark"),
            (0.391, 0.128, "bark"),
            (0.444, 0.143, "bark"),
            (0.487, 0.123, "bark"),
            (0.516, 0.066, "bark"),
        ],
        10,
    )
    # The ferryman's little skiff, embossed on the brass shoulder of the die.
    polygon(
        w,
        [(-0.081, 0.065), (0.081, 0.065), (0.047, 0.038), (-0.045, 0.038)],
        0.1704,
        0.174,
        "slate",
    )
    polygon(
        w, [(-0.012, 0.069), (0.034, 0.069), (-0.012, 0.089)], 0.1704, 0.174, "register"
    )
    for x in (-0.166, 0.166):
        round_face(w, x, 0.061, 0.1702, 0.012, 0.005, "bloom", 7)


def pearwood_wedge(w):
    # The broad, wrapped heel sits on the altar. The blade thins in both axes.
    sections = [
        (-0.139, 0.0, 0.082, 0.072),
        (-0.143, 0.044, 0.104, 0.082),
        (-0.122, 0.163, 0.098, 0.077),
        (-0.054, 0.287, 0.074, 0.069),
        (0.033, 0.418, 0.059, 0.044),
        (0.172, 0.566, 0.011, 0.009),
    ]
    rings = [
        [(x - rx, y, 0), (x, y, rz), (x + rx, y, 0), (x, y, -rz)]
        for x, y, rx, rz in sections
    ]
    for a, b in pairwise(rings):
        for i in range(4):
            j = (i + 1) % 4
            w.face([a[i], a[j], b[j], b[i]], ("track", "bark", "door", "bark")[i])
    w.face(rings[0], "bark", (0, -1, 0))
    w.face(rings[-1], "track", (0, 1, 0))
    for x, y in ((-0.136, 0.104), (-0.123, 0.135)):
        w.stem(
            "Leaf-dyed binding",
            (x, y, 0),
            (x + 0.007, y + 0.023, 0),
            0.104,
            0.104,
            "fabric",
            8,
        )
    # A scion tied in with the wedge still bears one leaf.
    line(
        w,
        "Graft",
        [(-0.14, 0.106, -0.04), (-0.22, 0.197, -0.013), (-0.188, 0.278, 0.005)],
        0.011,
        "bark",
    )
    polygon(
        w,
        [
            (-0.199, 0.234),
            (-0.229, 0.273),
            (-0.225, 0.319),
            (-0.192, 0.295),
            (-0.180, 0.259),
        ],
        0.002,
        0.012,
        "canopy",
    )


def sounding_spoon(w):
    cx, cy = -0.107, 0.156
    outline = ellipse(cx, cy, 0.152, 0.136, 14)
    inner = ellipse(cx, cy, 0.125, 0.109, 14)
    well = ellipse(cx, cy - 0.01, 0.065, 0.057, 14)
    for i in range(14):
        j = (i + 1) % 14

        def at(points, k, z):
            return (*points[k], z)

        w.face(
            [
                at(outline, i, 0.061),
                at(outline, j, 0.061),
                at(inner, j, 0.066),
                at(inner, i, 0.066),
            ],
            "crest",
            (0, 0, 1),
        )
        w.face(
            [
                at(inner, i, 0.066),
                at(inner, j, 0.066),
                at(well, j, 0.008),
                at(well, i, 0.008),
            ],
            "scree",
            (0, 0, 1),
        )
        w.face(
            [at(outline, i, 0.061), at(outline, j, 0.061), (cx, cy, -0.059)],
            "scree",
            (0, 0, -1),
        )
    w.face([(*p, 0.008) for p in well], "crag", (0, 0, 1))
    polygon(
        w,
        [
            (-0.037, 0.247),
            (0.006, 0.235),
            (0.215, 0.467),
            (0.252, 0.481),
            (0.257, 0.526),
            (0.220, 0.548),
            (0.184, 0.523),
            (0.171, 0.49),
        ],
        -0.018,
        0.026,
        "scree",
    )
    line(
        w,
        "Hammered shaft ridge",
        [(-0.004, 0.257, 0.031), (0.116, 0.399, 0.031), (0.208, 0.497, 0.031)],
        0.008,
        "crest",
    )
    polygon(
        w,
        [
            (-0.226, 0.068),
            (-0.206, 0.024),
            (-0.199, 0),
            (-0.146, 0),
            (-0.128, 0.028),
            (-0.158, 0.073),
        ],
        -0.027,
        0.053,
        "slate",
    )
    round_face(w, 0.224, 0.505, 0.0265, 0.015, 0.004, "slate", 8)
    line(
        w,
        "Sounding line",
        [
            (0.223, 0.503, 0.037),
            (0.282, 0.465, 0.044),
            (0.277, 0.414, 0.048),
            (0.262, 0.397, 0.052),
        ],
        0.008,
        "register",
    )


def brass_counterseal(w):
    count = 16
    angle = pi / count
    radius = 0.269
    y = radius * cos(angle)
    polygon(w, ellipse(0, y, radius, radius, count, angle), -0.052, 0.032, "metal")
    polygon(w, ellipse(0, y, 0.246, 0.246, count, angle), 0.032, 0.045, "bloom")
    polygon(w, ellipse(0, y, 0.221, 0.221, count, angle), 0.045, 0.051, "metal")
    for i in range(13):
        a = i * tau / 13
        line(
            w,
            "Struck tally",
            [(r * cos(a), y + r * sin(a), 0.054) for r in (0.183, 0.208)],
            0.0065,
            "register",
        )
    polygon(w, ellipse(0, y, 0.137, 0.137, 6, pi / 2), 0.0515, 0.068, "door")
    polygon(w, ellipse(0, y, 0.121, 0.121, 6, pi / 2), 0.068, 0.074, "metal")
    for offset in (-0.034, 0.022):
        line(
            w,
            "Paired customs mark",
            [
                (-0.077, y + offset, 0.078),
                (0.014, y + offset + 0.047, 0.078),
                (0.075, y + offset + 0.017, 0.078),
            ],
            0.009,
            "bloom",
        )


def moon_lantern(w):
    # Four folded brass panes surround the amber wick; the front has a punched moon.
    turned(
        w,
        [
            (0, 0.134, "metal"),
            (0.032, 0.163, "trim"),
            (0.079, 0.174, "metal"),
            (0.089, 0.171, "metal"),
        ],
        8,
        phase=pi / 8,
    )
    for sx in (-1, 1):
        for sz in (-1, 1):
            w.stem(
                "Folded corner",
                (sx * 0.123, 0.075, sz * 0.123),
                (sx * 0.149, 0.334, sz * 0.149),
                0.019,
                0.021,
                "metal",
                5,
            )
    back = -0.141
    panel = [(-0.122, 0.083), (0.122, 0.083), (0.149, 0.326), (-0.149, 0.326)]
    polygon(w, panel, back - 0.012, back, "trim")
    for sx in (-1, 1):
        w.face(
            [
                (sx * 0.123, 0.084, -0.12),
                (sx * 0.123, 0.084, 0.12),
                (sx * 0.149, 0.327, 0.144),
                (sx * 0.149, 0.327, -0.144),
            ],
            "trim",
            (sx, 0, 0),
        )
    # Eight quads leave an actual opening through the front sheet. The offset mask
    # overlaps its rim, showing a crescent of light through the opening.
    hole = ellipse(0, 0.205, 0.09, 0.092, 8, pi / 8)
    boundary = []
    for i in range(8):
        a = pi / 8 + i * tau / 8
        dx, dy = cos(a), sin(a)
        length = min(0.136 / abs(dx), 0.121 / abs(dy))
        boundary.append((dx * length, 0.205 + dy * length))
    for i, p in enumerate(boundary):
        j = (i + 1) % 8
        w.face(
            [(*p, 0.151), (*boundary[j], 0.151), (*hole[j], 0.151), (*hole[i], 0.151)],
            "metal",
            (0, 0, 1),
        )
    polygon(w, ellipse(0.035, 0.236, 0.074, 0.077, 10), 0.1515, 0.157, "metal")
    polygon(w, ellipse(0, 0.205, 0.093, 0.096, 10), 0.107, 0.112, "light")
    for x, y in ((-0.092, 0.123), (0.093, 0.297), (-0.088, 0.285)):
        round_face(w, x, y, 0.152, 0.008, 0.003, "bloom", 4)
    turned(
        w,
        [
            (0.324, 0.222, "metal"),
            (0.351, 0.230, "trim"),
            (0.372, 0.176, "metal"),
            (0.421, 0.091, "bark"),
            (0.432, 0.086, "metal"),
        ],
        8,
        phase=pi / 8,
    )
    w.ring(0, 0.492, 0, 0.093, 0.091, 0.012, "metal", 12)
    w.stem(
        "Crown staple", (0, 0.419, -0.026), (0, 0.432, 0.026), 0.016, 0.016, "metal", 6
    )


def salt_ticket(w):
    edge = [
        (-0.287, 0.035),
        (-0.248, 0),
        (0.238, 0),
        (0.283, 0.042),
        (0.283, 0.244),
        (0.232, 0.285),
        (-0.245, 0.285),
        (-0.287, 0.239),
    ]
    polygon(w, edge, -0.061, 0.035, "crag")
    inset = [(x * 0.965, 0.1425 + (y - 0.1425) * 0.91) for x, y in edge]
    polygon(w, inset, 0.035, 0.049, "water")
    polygon(
        w,
        [(-0.190, 0.145), (-0.100, 0.216), (-0.022, 0.179), (-0.112, 0.110)],
        0.050,
        0.057,
        "crest",
    )
    for i in range(3):
        line(
            w,
            "Kiln score",
            [
                (-0.208 + i * 0.103, 0.052, 0.052),
                (-0.133 + i * 0.103, 0.080, 0.052),
                (-0.074 + i * 0.103, 0.109, 0.052),
            ],
            0.0055,
            "crag",
        )
    for x in (0.128, 0.183, 0.224):
        round_face(w, x, 0.211, 0.050, 0.013, 0.006, "scree", 4)


def sailmakers_thimble(w):
    sides = 12
    sections = [
        (0, 0.187, "scree"),
        (0.019, 0.201, "crest"),
        (0.041, 0.201, "scree"),
        (0.057, 0.180, "crag"),
        (0.077, 0.179, "scree"),
        (0.103, 0.183, "scree"),
        (0.361, 0.139, "scree"),
        (0.419, 0.119, "scree"),
        (0.454, 0.077, "crest"),
        (0.464, 0.034, "scree"),
    ]
    turned(w, sections, sides, phase=-pi / 2 - pi / sides)
    # Depressed lozenges shim each of the flat hammer panels. Rows are staggered.
    for row in range(4):
        y = 0.140 + row * 0.055
        outer = 0.183 - (0.044 / 0.258) * (y - 0.103)
        apothem = outer * cos(pi / sides)
        for i in range(sides):
            a = i * tau / sides
            dx, dz = sin(a), cos(a)
            tangent = (cos(a), -sin(a))
            shift = 0.016 if (row + i) % 2 else -0.016
            x = dx * (apothem + 0.003) + tangent[0] * shift
            z = dz * (apothem + 0.003) + tangent[1] * shift
            w.face(
                [
                    (x - tangent[0] * 0.017, y, z - tangent[1] * 0.017),
                    (x + dx * 0.002, y - 0.012, z + dz * 0.002),
                    (x + tangent[0] * 0.017, y, z + tangent[1] * 0.017),
                    (x - dx * 0.002, y + 0.017, z - dz * 0.002),
                ],
                "crag",
                (dx, 0, dz),
            )


def feather_tally(w):
    clipped_slab(w, 0.48, 0.197, 0, 0.088, 0.031, "bark")
    for x in (-0.175, -0.082, 0.039, 0.142):
        line(
            w,
            "Sanctuary nick",
            [(x, 0.024, 0.099), (x + 0.013, 0.070, 0.099)],
            0.006,
            "track",
        )
    # A stepped trailing edge is cut into the feather; two ink colours divide the vane.
    spine = [
        (-0.158, 0.071),
        (-0.127, 0.203),
        (-0.008, 0.365),
        (0.111, 0.476),
        (0.221, 0.562),
    ]
    left = [
        (-0.161, 0.118),
        (-0.170, 0.244),
        (-0.130, 0.276),
        (-0.131, 0.307),
        (-0.075, 0.384),
        (-0.008, 0.434),
        (-0.018, 0.453),
        (0.096, 0.511),
        (0.221, 0.562),
    ]
    right = [
        (0.221, 0.562),
        (0.183, 0.447),
        (0.116, 0.417),
        (0.133, 0.391),
        (0.075, 0.341),
        (0.030, 0.326),
        (0.051, 0.298),
        (-0.017, 0.252),
        (-0.049, 0.245),
        (-0.052, 0.211),
        (-0.115, 0.151),
        (-0.158, 0.071),
    ]
    polygon(w, left + list(reversed(spine[:-1])), -0.008, 0.012, "crest")
    polygon(w, spine + right[1:-1], -0.010, 0.014, "scree")
    line(w, "Gull quill", [(x, y, 0.018) for x, y in spine], 0.010, "crag")
    for a, b in [
        ((-0.097, 0.242), (-0.151, 0.259)),
        ((-0.036, 0.337), (-0.084, 0.361)),
        ((0.051, 0.419), (0.079, 0.375)),
        ((0.111, 0.476), (0.137, 0.443)),
    ]:
        line(w, "Feather barb", [(*a, 0.017), (*b, 0.017)], 0.005, "crest")


def honeycomb_tile(w):
    profile = [
        (-0.276, 0.214),
        (-0.165, 0),
        (0.156, 0),
        (0.279, 0.208),
        (0.164, 0.432),
        (-0.157, 0.452),
    ]
    polygon(w, profile, -0.052, 0.040, "metal")
    inset = [(x * 0.93, 0.221 + (y - 0.221) * 0.91) for x, y in profile]
    polygon(w, inset, 0.040, 0.048, "bloom")
    for x, y in [(-0.095, 0.286), (0.054, 0.312), (0.099, 0.168), (-0.054, 0.142)]:
        outer = ellipse(x, y, 0.078, 0.073, 6)
        inner = ellipse(x, y, 0.057, 0.054, 6)
        for i in range(6):
            j = (i + 1) % 6
            w.face(
                [
                    (*outer[i], 0.054),
                    (*outer[j], 0.054),
                    (*inner[j], 0.062),
                    (*inner[i], 0.062),
                ],
                "metal",
                (0, 0, 1),
            )
        polygon(w, inner, 0.049, 0.051, "register")
    line(
        w,
        "Winter post route",
        [
            (-0.213, 0.135, 0.066),
            (-0.100, 0.265, 0.066),
            (-0.027, 0.205, 0.066),
            (0.103, 0.208, 0.066),
            (0.204, 0.302, 0.066),
        ],
        0.010,
        "canopy",
    )
    for x, y in ((-0.213, 0.135), (0.204, 0.302)):
        round_face(w, x, y, 0.063, 0.017, 0.006, "signal", 6)


def tally_wheel(w):
    sides = 16
    a = pi / sides
    cy = 0.267 * cos(a)
    outer = ellipse(0, cy, 0.267, 0.267, sides, a)
    rim = ellipse(0, cy, 0.218, 0.218, sides, a)
    hub = ellipse(0, cy, 0.097, 0.097, sides, a)
    bore = ellipse(0, cy, 0.046, 0.046, sides, a)

    def band(one, z, two, v, ink, normal=None):
        for i in range(sides):
            j = (i + 1) % sides
            w.face(
                [(*one[i], z), (*one[j], z), (*two[j], v), (*two[i], v)], ink, normal
            )

    band(outer, -0.06, outer, 0.037, "bark")
    band(bore, -0.06, outer, -0.06, "bark", (0, 0, -1))
    band(outer, 0.037, rim, 0.060, "track", (0, 0, 1))
    band(rim, 0.060, hub, 0.060, "bark", (0, 0, 1))
    band(hub, 0.060, bore, 0.082, "metal", (0, 0, 1))
    band(bore, 0.082, bore, -0.06, "door")
    for i in range(12):
        t = i * tau / 12
        reach = 0.206 if i % 3 == 0 else 0.179
        line(
            w,
            "Hearth count",
            [(cos(t) * r, cy + sin(t) * r, 0.065) for r in (0.148, reach)],
            0.009 if i % 3 == 0 else 0.006,
            "register",
        )
    polygon(
        w,
        [(-0.028, cy + 0.223), (0, cy + 0.182), (0.028, cy + 0.223)],
        0.063,
        0.071,
        "inlay",
    )


def alder_peg(w):
    # A small flat shaved heel, forked working end and two green twine bindings.
    w.stem(
        "Shaved peg heel", (-0.054, 0, 0), (-0.054, 0.092, 0), 0.050, 0.065, "track", 7
    )
    w.stem(
        "Alder peg", (-0.054, 0.075, 0), (0.013, 0.310, -0.008), 0.064, 0.076, "bark", 7
    )
    for end in [(-0.225, 0.497, 0.008), (0.181, 0.543, -0.037)]:
        w.stem("Fork", (0.005, 0.276, -0.009), end, 0.068, 0.055, "bark", 7)
        x, y, z = end
        w.stem(
            "Fresh end grain", end, (x * 1.025, y + 0.014, z), 0.054, 0.045, "track", 7
        )
    for x, y in ((-0.043, 0.121), (-0.032, 0.159)):
        w.stem(
            "Bound flax",
            (x, y, 0),
            (x + 0.008, y + 0.023, 0),
            0.070,
            0.069,
            "fabric",
            8,
        )
    line(
        w,
        "Split bark",
        [(0.024, 0.300, 0.057), (0.081, 0.389, 0.039), (0.157, 0.482, 0.025)],
        0.008,
        "track",
    )


def birch_playbill(w):
    outline = [
        (-0.215, 0.073),
        (-0.178, 0.032),
        (0.115, 0),
        (0.190, 0.025),
        (0.162, 0.077),
        (0.187, 0.449),
        (0.151, 0.515),
        (-0.135, 0.532),
        (-0.205, 0.490),
        (-0.178, 0.406),
    ]
    polygon(w, outline, -0.028, 0.020, "register")
    # Rolled ends expose dark birch bark on their reverse sides.
    for a, b, r in [
        ((-0.188, 0.476, -0.008), (0.155, 0.497, -0.008), 0.036),
        ((-0.183, 0.061, -0.008), (0.152, 0.035, -0.008), 0.031),
    ]:
        w.stem("Birch curl", a, b, r, r, "track", 8)
    polygon(
        w,
        [(-0.151, 0.382), (0.124, 0.415), (0.117, 0.366), (-0.146, 0.330)],
        0.021,
        0.029,
        "clay",
    )
    # Two small shadow players, the second one reaching back towards the first.
    for x, y, m in [(-0.07, 0.198, "bark"), (0.063, 0.248, "crag")]:
        round_face(w, x, y + 0.043, 0.023, 0.018, 0.005, m, 8)
        polygon(
            w,
            [
                (x - 0.029, y - 0.047),
                (x + 0.026, y - 0.047),
                (x + 0.012, y + 0.022),
                (x - 0.012, y + 0.022),
            ],
            0.022,
            0.028,
            m,
        )
    line(
        w,
        "Outstretched arm",
        [(-0.067, 0.212, 0.032), (-0.015, 0.190, 0.032), (0.065, 0.253, 0.032)],
        0.007,
        "bark",
    )
    line(
        w,
        "Stage boards",
        [(-0.139, 0.102, 0.026), (0.121, 0.126, 0.026)],
        0.006,
        "bark",
    )


def moth_fan(w):
    cx, cy = 0, 0.052
    for i, ink in enumerate(("canopy", "water", "crag", "clay", "flag")):
        a = (62 - i * 31) * pi / 180

        def wing(u, v, angle=a):
            return (
                cx + u * cos(angle) - v * sin(angle),
                cy + u * sin(angle) + v * cos(angle),
            )

        z = -0.024 + i * 0.014
        contour = [
            wing(u, v)
            for u, v in [
                (-0.025, 0),
                (-0.063, 0.202),
                (-0.069, 0.287),
                (-0.040, 0.343),
                (0.016, 0.352),
                (0.061, 0.307),
                (0.055, 0.214),
                (0.021, 0),
            ]
        ]
        polygon(w, contour, z, z + 0.012, ink)
        tracks = [wing(0, 0.028), wing(0.006, 0.162), wing(0.014, 0.294)]
        line(w, "Dyed wing rib", [(*p, z + 0.014) for p in tracks], 0.0055, "register")
        p = wing(-0.016, 0.273)
        round_face(w, *p, z + 0.014, 0.022, 0.004, "slate", 8)
        round_face(w, *p, z + 0.018, 0.010, 0.002, "register", 8)
    round_face(w, cx, cy, -0.045, 0.052, 0.108, "metal", 12)
    round_face(w, cx, cy, 0.064, 0.024, 0.009, "bloom", 8)


def birch_map(w):
    # Three thick folded bark panels have a continuous raised line across both joints.
    x = (-0.305, -0.110, 0.080, 0.295)
    z = (0.004, 0.079, -0.048, 0.022)
    bottom = (0.032, 0, 0.039, 0.018)
    top = (0.396, 0.435, 0.389, 0.431)

    def surface(u):
        i = next((k for k in range(2) if u < x[k + 1]), 2)
        t = (u - x[i]) / (x[i + 1] - x[i])
        return z[i] + (z[i + 1] - z[i]) * t

    for i in range(3):
        j = i + 1
        front = [
            (x[i], bottom[i], z[i]),
            (x[j], bottom[j], z[j]),
            (x[j], top[j], z[j]),
            (x[i], top[i], z[i]),
        ]
        back = [(u, y, v - 0.019) for u, y, v in front]
        w.face(front, "register", (0, 0, 1))
        w.face(back, "track", (0, 0, -1))
        edges = [(0, 1), (2, 3)]
        if i == 0:
            edges.append((3, 0))
        if j == 3:
            edges.append((1, 2))
        for a, b in edges:
            w.face([front[a], back[a], back[b], front[b]], "track")
    road = [
        (-0.256, 0.125),
        (-0.193, 0.186),
        (-0.110, 0.245),
        (-0.021, 0.169),
        (0.080, 0.263),
        (0.152, 0.315),
        (0.243, 0.280),
    ]
    line(
        w,
        "Embossed road",
        [(u, v, surface(u) + 0.019) for u, v in road],
        0.015,
        "metal",
    )
    fork = [(-0.193, 0.186), (-0.110, 0.123), (-0.054, 0.126)]
    line(
        w,
        "Forked approach",
        [(u, v, surface(u) + 0.018) for u, v in fork],
        0.010,
        "bark",
    )
    for u, v in ((-0.215, 0.321), (0.041, 0.095), (0.208, 0.348)):
        w.stem(
            "Map pin",
            (u, v, surface(u)),
            (u, v, surface(u) + 0.021),
            0.017,
            0.013,
            "canopy",
            7,
        )


def split_token(w):
    # The cut faces are a pair: trace the zigzag with a finger and the halves match.
    left = [
        (-0.012, 0.013),
        (-0.115, 0.013),
        (-0.233, 0.114),
        (-0.259, 0.229),
        (-0.220, 0.343),
        (-0.149, 0.429),
        (-0.063, 0.475),
        (-0.072, 0.397),
        (-0.022, 0.346),
        (-0.062, 0.284),
        (-0.025, 0.228),
        (-0.059, 0.161),
    ]
    right = [
        (0.052, 0.043),
        (0.131, 0.048),
        (0.219, 0.143),
        (0.267, 0.269),
        (0.247, 0.364),
        (0.194, 0.422),
        (0.115, 0.461),
        (0.104, 0.399),
        (0.151, 0.351),
        (0.112, 0.287),
        (0.149, 0.234),
        (0.111, 0.173),
    ]
    for outline, center, ink in [
        (left, (-0.146, 0.225), "bark"),
        (right, (0.176, 0.242), "track"),
    ]:
        cx, cy = center
        # The lower edge bears the weight; the ridged outside bows away from the cut.
        low = min(y for x, y in outline)
        ring = [(x, y - low, 0.025) for x, y in outline]
        back = (cx, cy - low, -0.098)
        crown = (cx, cy - low, 0.073)
        for i, p in enumerate(ring):
            q = ring[(i + 1) % len(ring)]
            w.face([p, q, back], ink, (p[0] - cx, p[1] - (cy - low), -0.05))
            w.face([p, q, crown], ink, (0, 0, 1))
    kernel = [
        (0.119, 0.105),
        (0.170, 0.127),
        (0.220, 0.234),
        (0.212, 0.319),
        (0.173, 0.330),
        (0.145, 0.292),
        (0.158, 0.245),
        (0.134, 0.198),
    ]
    polygon(w, kernel, 0.070, 0.082, "bloom")
    line(
        w,
        "Nut groove",
        [(0.161, 0.128, 0.084), (0.180, 0.191, 0.084), (0.165, 0.262, 0.084)],
        0.006,
        "metal",
    )


def witness_seal(w):
    clipped_slab(w, 0.493, 0.295, 0, 0.028, 0.043, "door")
    clipped_slab(w, 0.508, 0.305, 0.028, 0.093, 0.046, "trim")
    clipped_slab(w, 0.474, 0.277, 0.093, 0.113, 0.042, "canopy")
    for x, z, h, r, ink in [
        (-0.085, 0.023, 0.458, 0.044, "bark"),
        (0.003, -0.034, 0.518, 0.050, "bark"),
        (0.076, 0.029, 0.471, 0.037, "reed"),
    ]:
        top = (x + 0.056, h, z + 0.009)
        w.stem("Joined handle", (x, 0.106, z), top, r + 0.013, r, ink, 7)
        w.stem(
            "Cut reed",
            top,
            (top[0] + 0.003, h + 0.008, top[2]),
            r,
            r * 0.88,
            "register",
            7,
        )
        if ink == "reed":
            w.stem(
                "Reed hollow",
                (top[0] + 0.003, h + 0.0081, top[2]),
                (top[0] + 0.003, h + 0.011, top[2]),
                r * 0.52,
                r * 0.52,
                "earth",
                7,
            )
    for y, r, ink in [
        (0.262, 0.125, "fabric"),
        (0.285, 0.124, "reed"),
        (0.304, 0.123, "fabric"),
    ]:
        w.stem("Willow binding", (0.014, y, 0), (0.016, y + 0.019, 0), r, r, ink, 8)
    for x in (-0.048, 0, 0.048):
        line(
            w,
            "Three witness cuts",
            [(x - 0.010, 0.041, 0.154), (x + 0.006, 0.079, 0.154)],
            0.006,
            "register",
        )


MODELS = (
    ferry_stamp,
    pearwood_wedge,
    sounding_spoon,
    brass_counterseal,
    moon_lantern,
    salt_ticket,
    sailmakers_thimble,
    feather_tally,
    honeycomb_tile,
    tally_wheel,
    alder_peg,
    birch_playbill,
    moth_fan,
    birch_map,
    split_token,
    witness_seal,
)


def sculpt(w, index):
    if not 0 <= index < len(MODELS):
        raise ValueError(f"No western relic at index {index}")
    # The cool steel swatches keep the lead spoon and silver thimble distinct from brass.
    original_region = w.region
    if index in (2, 6):
        w.region = "snow"
    try:
        MODELS[index](w)
    finally:
        w.region = original_region
