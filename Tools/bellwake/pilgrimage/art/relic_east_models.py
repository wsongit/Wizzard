"""Tabletop relics from the glass uplands and snow pass. Coordinates are metres, Y up."""

import math
from itertools import pairwise

from atlas import coordinates
from mathutils import Vector


def ellipse(x, y, z, rx, rz, sides=12):
    return [
        (
            x + rx * math.cos(i * math.tau / sides),
            y,
            z + rz * math.sin(i * math.tau / sides),
        )
        for i in range(sides)
    ]


def skin(w, rows, inks, bottom=None, top=None):
    """Join horizontal rings in profile order. An inward profile forms a real vessel."""
    for low, high, ink in zip(rows, rows[1:], inks):
        for i in range(len(low)):
            j = (i + 1) % len(low)
            w.face([low[i], high[i], high[j], low[j]], ink)
    if bottom:
        w.face(rows[0], bottom, (0, -1, 0))
    if top:
        w.face(rows[-1], top, (0, 1, 0))


def thread(w, points, radius, ink, sides=5):
    # One swept skin per stitch or cord. The same ring serves both sides of a bend.
    path = [Vector(p) for p in points]
    directions = [(b - a).normalized() for a, b in pairwise(path)]
    tangent = directions[0]
    axis = Vector((1, 0, 0)) if abs(tangent.x) < 0.8 else Vector((0, 1, 0))
    normal = axis - tangent * tangent.dot(axis)
    previous = None
    for i, point in enumerate(path):
        if i == len(path) - 1:
            tangent = directions[-1]
        elif i:
            tangent = (directions[i - 1] + directions[i]).normalized()
        normal = (normal - tangent * tangent.dot(normal)).normalized()
        binormal = tangent.cross(normal)
        ring = [
            point
            + radius
            * (
                normal * math.cos(j * math.tau / sides)
                + binormal * math.sin(j * math.tau / sides)
            )
            for j in range(sides)
        ]
        if previous is None:
            w.face(ring, ink, -tangent)
        else:
            for j in range(sides):
                k = (j + 1) % sides
                w.face(
                    [previous[j], previous[k], ring[k], ring[j]], ink, ring[j] - point
                )
        previous = ring
    w.face(previous, ink, tangent)


def face_coin(w, x, y, back, front, radius, ink, sides=16):
    w.stem("Stamped face", (x, y, back), (x, y, front), radius, radius, ink, sides)


def spring_cup(w):
    x = -0.065
    rows = [
        ellipse(x, y, 0, r, r, 14)
        for y, r in (
            (0, 0.120),
            (0.035, 0.135),
            (0.065, 0.130),
            (0.115, 0.174),
            (0.325, 0.210),
            (0.355, 0.217),
            (0.357, 0.192),
            (0.320, 0.184),
            (0.100, 0.139),
        )
    ]
    # A triangular bite in the actual lip can be seen through both sides of the glaze.
    for ring in rows[4:7]:
        px, py, pz = ring[3]
        ring[3] = (px, py - 0.046, pz)
    skin(
        w,
        rows,
        ("trim", "metal", "trim", "signal", "trim", "crest", "trim", "signal"),
        "trim",
        "trim",
    )
    thread(
        w,
        [
            (0.122, 0.295, 0),
            (0.202, 0.303, 0),
            (0.263, 0.268, 0),
            (0.270, 0.211, 0),
            (0.232, 0.151, 0),
            (0.154, 0.128, 0),
            (0.103, 0.159, 0),
        ],
        0.024,
        "metal",
        7,
    )


def amber_pip(w):
    # The facet carrying the pip is a deep polished window into the rough amber.
    outline = [
        (-0.196, 0.076),
        (-0.236, 0.224),
        (-0.180, 0.421),
        (-0.043, 0.525),
        (0.095, 0.499),
        (0.218, 0.388),
        (0.237, 0.185),
        (0.144, 0.033),
        (-0.059, 0),
    ]
    ring = [(x, y, 0) for x, y in outline]
    for side in (-1, 1):
        polished = [
            (x * 0.75, 0.253 + (y - 0.253) * 0.74, side * 0.121) for x, y in outline
        ]
        for i, a in enumerate(ring):
            j = (i + 1) % len(ring)
            normal = ((a[0] + ring[j][0]) / 2, (a[1] + ring[j][1]) / 2 - 0.255, side)
            w.face(
                [a, ring[j], polished[j], polished[i]],
                ("flag", "metal", "light", "metal")[i % 4],
                normal,
            )
        w.face(polished, "light", (0, 0, side))
    seed = [
        (-0.086, 0.188),
        (-0.087, 0.227),
        (-0.045, 0.280),
        (0.052, 0.332),
        (0.099, 0.349),
        (0.079, 0.286),
        (0.026, 0.224),
        (-0.037, 0.185),
    ]
    w.prism(seed, (0.122, 0.134), "bark")
    thread(
        w,
        [(-0.053, 0.206, 0.138), (0.003, 0.254, 0.138), (0.059, 0.306, 0.138)],
        0.007,
        "register",
    )
    w.face(
        [
            (-0.142, 0.295, 0.123),
            (-0.088, 0.383, 0.123),
            (-0.028, 0.413, 0.123),
            (-0.093, 0.347, 0.123),
        ],
        "register",
        (0, 0, 1),
    )


def kettle_weight(w):
    rows = [
        ellipse(0, y, 0, rx, rz, 8)
        for y, rx, rz in (
            (0, 0.195, 0.154),
            (0.031, 0.233, 0.179),
            (0.176, 0.223, 0.176),
            (0.248, 0.164, 0.121),
            (0.273, 0.118, 0.085),
        )
    ]
    skin(w, rows, ("metal", "metal", "flag", "metal"), "door", "metal")
    for x in (-0.102, 0.102):
        w.disk("Cast lug", x, 0.263, 0, 0.049, 0.070, "metal", 8)
    points = [
        (-0.102, 0.274, 0),
        (-0.126, 0.345, 0),
        (-0.114, 0.435, 0),
        (-0.068, 0.491, 0),
        (0, 0.510, 0),
        (0.075, 0.483, 0),
        (0.119, 0.418, 0),
        (0.126, 0.346, 0),
        (0.102, 0.273, 0),
    ]
    thread(w, points, 0.030, "metal", 7)
    # Twin chisel stamps distinguish the bridge keeper's weight from a scale pan.
    for x in (-0.060, 0.031):
        thread(
            w,
            [(x - 0.020, 0.094, 0.181), (x, 0.126, 0.181), (x + 0.018, 0.094, 0.181)],
            0.008,
            "register",
        )


def open_window(w):
    w.box("Slide carrier", (0, 0.190, 0), (0.585, 0.380, 0.050), "metal", False)
    w.box("Blue glass", (0, 0.194, 0.029), (0.493, 0.294, 0.018), "trim", False)
    house = [
        (-0.176, 0.082),
        (0.131, 0.082),
        (0.131, 0.240),
        (-0.023, 0.312),
        (-0.176, 0.243),
    ]
    w.prism(house, (0.041, 0.052), "register")
    thread(
        w,
        [(-0.199, 0.235, 0.056), (-0.023, 0.321, 0.056), (0.156, 0.238, 0.056)],
        0.013,
        "door",
    )
    w.box("Dark sill", (-0.007, 0.164, 0.057), (0.113, 0.155, 0.019), "earth", False)
    w.box("Lit figure", (-0.030, 0.144, 0.069), (0.026, 0.064, 0.012), "light", False)
    face_coin(w, -0.030, 0.187, 0.067, 0.075, 0.018, "bloom", 8)
    # The miniature shutter is physically open on its hinge.
    shutter = [
        (0.054, 0.090, 0.071),
        (0.151, 0.105, 0.126),
        (0.151, 0.238, 0.126),
        (0.054, 0.244, 0.071),
    ]
    w.face(shutter, "signal", (0, 0, 1))
    thread(w, shutter + [shutter[0]], 0.008, "door")
    for x in (-0.262, 0.262):
        for y in (0.029, 0.352):
            face_coin(w, x, y, 0.026, 0.034, 0.010, "light", 6)
    w.box("Carrier spine", (0, 0.190, -0.032), (0.095, 0.323, 0.016), "door", False)


def toy_boat(w):
    # Three horizontal hull sections give both ends a rise and a pointed bow.
    contour = [
        (-0.338, 0),
        (-0.246, -0.113),
        (0.166, -0.116),
        (0.339, -0.015),
        (0.355, 0),
        (0.189, 0.095),
        (-0.215, 0.126),
    ]
    rows = []
    for height, scale, rake in (
        (0.012, 0.64, 0.016),
        (0.065, 0.85, 0.025),
        (0.143, 1, 0.055),
        (0.146, 0.83, 0.051),
    ):
        rows.append(
            [
                (x * scale, height + abs(x / 0.355) ** 3 * rake, z * scale)
                for x, z in contour
            ]
        )
    skin(w, rows, ("bark", "door", "metal"), "bark", "door")
    w.box("Flat keel", (-0.012, 0.012, 0), (0.355, 0.024, 0.038), "bark", False)
    for x in (-0.146, 0.137):
        w.box("Thwart", (x, 0.167, 0), (0.037, 0.029, 0.177), "register", False)
    w.stem(
        "Mast", (0.030, 0.148, -0.009), (0.014, 0.536, -0.020), 0.017, 0.011, "bark", 7
    )
    # A towel sags over its yard and billows away from the centreline.
    crown = (0.011, 0.497, -0.015)
    foot = (0.013, 0.215, -0.016)
    clew = (-0.242, 0.213, 0.022)
    belly = (-0.081, 0.309, 0.065)
    for tri in ((crown, foot, belly), (belly, foot, clew), (clew, crown, belly)):
        w.face(tri, "crest", (0, 0, 1))
        w.face([(x, y, z - 0.004) for x, y, z in tri], "register", (0, 0, -1))
    thread(w, [crown, clew, foot], 0.006, "register")
    w.stem(
        "Gaff", (-0.249, 0.209, 0.021), (0.027, 0.214, -0.018), 0.009, 0.009, "bark", 5
    )


def quiet_pin(w):
    # The pointed pin lies diagonally across a low clockmaker's rest.
    w.box("Rest", (-0.104, 0.035, -0.012), (0.298, 0.070, 0.157), "bark", False)
    w.prism(
        [(-0.115, 0.067), (0.018, 0.067), (-0.007, 0.299), (-0.055, 0.254)],
        (-0.035, 0.032),
        "door",
    )
    w.prism(
        [
            (-0.291, 0.046),
            (-0.259, 0.104),
            (0.110, 0.440),
            (0.143, 0.403),
            (-0.212, 0.079),
        ],
        (0.031, 0.053),
        "scree",
    )
    thread(w, [(-0.237, 0.092, 0.056), (0.092, 0.403, 0.056)], 0.006, "crest")
    w.stem(
        "Stop collar",
        (0.032, 0.323, 0.040),
        (0.061, 0.350, 0.040),
        0.038,
        0.039,
        "metal",
        8,
    )
    face_coin(w, 0.157, 0.454, -0.015, 0.059, 0.113, "metal", 16)
    face_coin(w, 0.157, 0.454, 0.060, 0.065, 0.086, "slate")
    for j in (0, 1, 2, 4, 5, 6, 8, 10):
        a = j * math.tau / 12
        x, y = 0.157 + 0.068 * math.sin(a), 0.454 + 0.068 * math.cos(a)
        face_coin(w, x, y, 0.066, 0.071, 0.006, "register", 5)
    thread(
        w,
        [(0.157, 0.507, 0.072), (0.157, 0.454, 0.072), (0.204, 0.454, 0.072)],
        0.006,
        "crest",
    )
    face_coin(w, 0.157, 0.454, 0.070, 0.079, 0.012, "metal", 8)


def root_window(w):
    w.box("Window frame", (0, 0.228, 0), (0.497, 0.456, 0.066), "canopy", False)
    w.box("Garden glass", (0, 0.230, 0.036), (0.409, 0.367, 0.014), "signal", False)
    w.box(
        "Garden glass backing", (0, 0.230, -0.037), (0.409, 0.367, 0.014), "trim", False
    )
    for side in (-1, 1):
        zz = 0.048 * side
        roots = [
            [
                (0, 0.411, zz),
                (-0.028, 0.308, zz),
                (-0.006, 0.244, zz),
                (0.069, 0.181, zz),
                (0.153, 0.135, zz),
            ],
            [(-0.026, 0.305, zz), (-0.104, 0.260, zz), (-0.161, 0.172, zz)],
            [(-0.009, 0.246, zz), (-0.042, 0.166, zz), (-0.110, 0.102, zz)],
            [(0.069, 0.182, zz), (0.100, 0.112, zz)],
            [(-0.108, 0.260, zz), (-0.163, 0.243, zz)],
        ]
        for i, branch in enumerate(roots):
            thread(
                w,
                branch,
                0.010 if i == 0 else 0.006,
                "crest" if i in (1, 3) else "reed",
            )
    for x in (-0.223, 0.223):
        for y in (0.027, 0.429):
            face_coin(w, x, y, 0.033, 0.040, 0.010, "metal", 6)
    w.box("Lead channel", (0, 0.029, 0), (0.509, 0.058, 0.076), "metal", False)


def answering_lens(w):
    x, y = -0.084, 0.365
    w.box("Lens rest", (0.011, 0.018, -0.012), (0.402, 0.036, 0.145), "door", False)
    w.prism(
        [(-0.190, 0.035), (-0.074, 0.035), (-0.091, 0.197), (-0.132, 0.197)],
        (-0.051, 0.012),
        "bark",
    )
    w.stem("Handle", (0.042, 0.251, 0), (0.227, 0.065, 0.008), 0.036, 0.049, "bark", 9)
    w.stem(
        "Ferrule", (0.043, 0.251, 0), (0.089, 0.204, 0.002), 0.047, 0.046, "metal", 10
    )
    w.stem(
        "Pommel",
        (0.209, 0.080, 0.006),
        (0.240, 0.052, 0.008),
        0.048,
        0.041,
        "metal",
        10,
    )
    face_coin(w, x, y, -0.040, 0.043, 0.195, "metal", 20)
    for side in (-1, 1):
        # Shallow convex lens, with irregular painted reflections on the front.
        rim = [
            (
                x + 0.169 * math.cos(j * math.tau / 16),
                y + 0.169 * math.sin(j * math.tau / 16),
                side * 0.046,
            )
            for j in range(16)
        ]
        for j, a in enumerate(rim):
            b = rim[(j + 1) % len(rim)]
            w.face(
                [a, b, (x, y, side * 0.072)],
                "signal" if j in (3, 4, 5) else "trim",
                (0, 0, side),
            )
    w.face(
        [
            (-0.210, 0.390, 0.060),
            (-0.163, 0.452, 0.060),
            (-0.108, 0.473, 0.060),
            (-0.147, 0.438, 0.070),
        ],
        "crest",
        (0, 0, 1),
    )
    thread(
        w,
        [(-0.152, 0.320, 0.070), (-0.104, 0.350, 0.072), (-0.055, 0.350, 0.069)],
        0.006,
        "signal",
    )


def latch_mitten(w):
    rows = [
        ellipse(x, y, 0, rx, rz, 12)
        for x, y, rx, rz in (
            (-0.014, 0, 0.113, 0.076),
            (-0.014, 0.075, 0.143, 0.081),
            (-0.015, 0.115, 0.134, 0.077),
            (-0.031, 0.173, 0.147, 0.081),
            (-0.057, 0.337, 0.145, 0.094),
            (-0.080, 0.431, 0.119, 0.078),
            (-0.081, 0.478, 0.071, 0.053),
            (-0.084, 0.494, 0.031, 0.028),
        )
    ]
    skin(
        w,
        rows,
        ("canopy", "reed", "canopy", "reed", "reed", "reed", "canopy"),
        "canopy",
        "reed",
    )
    thumb = [
        ellipse(x, y, 0.009, rx, rz, 8)
        for x, y, rx, rz in (
            (0.061, 0.156, 0.055, 0.051),
            (0.113, 0.207, 0.063, 0.060),
            (0.163, 0.270, 0.057, 0.054),
            (0.194, 0.314, 0.043, 0.044),
            (0.193, 0.343, 0.026, 0.033),
        )
    ]
    skin(w, thumb, ("reed", "reed", "reed", "canopy"), "reed", "reed")
    # Knit Vs, a lighter turned hem, and the thumb gusset follow the convex surface.
    for yy, cx, radius in (
        (0.230, -0.044, 0.147),
        (0.279, -0.049, 0.149),
        (0.329, -0.055, 0.146),
    ):
        for dx in (-0.065, 0, 0.065):
            x = cx + dx
            z = 0.093 * math.sqrt(1 - (dx / radius) ** 2) + 0.003
            thread(
                w,
                [
                    (x - 0.015, yy + 0.012, z),
                    (x, yy - 0.011, z + 0.004),
                    (x + 0.015, yy + 0.012, z),
                ],
                0.007,
                "register",
            )
    skin(
        w,
        [
            ellipse(-0.014, 0.065, 0, 0.143, 0.082),
            ellipse(-0.014, 0.085, 0, 0.144, 0.084),
        ],
        ("register",),
    )
    thread(
        w,
        [(0.084, 0.173, 0.061), (0.123, 0.214, 0.072), (0.157, 0.250, 0.064)],
        0.006,
        "bark",
    )


def blue_dispatch(w):
    outline = [
        (-0.275, 0.022),
        (-0.247, 0),
        (0.249, 0),
        (0.280, 0.044),
        (0.280, 0.310),
        (0.255, 0.337),
        (-0.258, 0.337),
        (-0.278, 0.304),
    ]
    w.prism(outline, (-0.026, 0.027), "fabric")
    # Envelope cut edges and score lines, with a thick puck of red sealing wax.
    w.prism(
        [
            (-0.273, 0.308),
            (-0.253, 0.332),
            (0.253, 0.332),
            (0.274, 0.306),
            (0.020, 0.131),
            (-0.015, 0.127),
        ],
        (0.028, 0.035),
        "signal",
    )
    for sign in (-1, 1):
        thread(
            w,
            [(0.263 * sign, 0.020, 0.031), (0.079 * sign, 0.164, 0.031)],
            0.005,
            "slate",
        )
    face_coin(w, 0.006, 0.147, 0.033, 0.053, 0.055, "flag", 11)
    face_coin(w, 0.006, 0.146, 0.054, 0.057, 0.038, "clay", 10)
    thread(
        w,
        [(-0.020, 0.146, 0.060), (0.006, 0.148, 0.060), (0.031, 0.160, 0.060)],
        0.005,
        "crest",
    )
    thread(w, [(0.006, 0.124, 0.060), (0.006, 0.170, 0.060)], 0.004, "crest")
    # Rook's slipping leg cord lies at the unmarked rear of the dispatch.
    thread(
        w,
        [
            (0.186, 0.010, -0.031),
            (0.179, 0.125, -0.043),
            (0.179, 0.263, -0.037),
            (0.186, 0.330, -0.021),
        ],
        0.008,
        "register",
    )
    w.ring(0.182, 0.197, -0.060, 0.046, 0.061, 0.007, "register", 10)


def counting_line(w):
    # Two small peg feet keep the recovered wool in its original stair-shaped loops.
    for x, h in ((-0.160, 0.313), (0.196, 0.247)):
        w.disk("Peg foot", x, 0.015, 0, 0.052, 0.030, "bark", 8)
        w.stem("Peg", (x, 0.027, 0), (x, h, 0), 0.016, 0.011, "door", 7)
        w.disk("Peg cap", x, h, 0, 0.023, 0.025, "metal", 7)
    cord = [
        (-0.306, 0.031, 0.073),
        (-0.258, 0.018, 0.088),
        (-0.204, 0.048, 0.103),
        (-0.117, 0.142, 0.076),
        (-0.041, 0.172, 0.054),
        (0.037, 0.145, 0.070),
        (0.111, 0.087, 0.083),
        (0.182, 0.086, 0.103),
        (0.204, 0.128, 0.084),
        (0.177, 0.184, 0.079),
        (0.091, 0.213, 0.068),
        (-0.030, 0.214, 0.061),
        (-0.140, 0.249, 0.048),
        (-0.187, 0.291, 0.017),
        (-0.179, 0.323, -0.011),
        (-0.145, 0.330, -0.019),
        (-0.119, 0.295, -0.004),
        (-0.103, 0.228, 0.015),
        (-0.056, 0.144, 0.022),
        (0.017, 0.117, 0.023),
        (0.102, 0.153, 0.021),
        (0.160, 0.221, 0.015),
        (0.201, 0.257, 0.004),
        (0.239, 0.237, -0.008),
        (0.254, 0.181, 0.002),
        (0.273, 0.120, 0.035),
        (0.308, 0.099, 0.043),
    ]
    thread(w, cord, 0.012, "flag", 7)
    # Segmented knots keep their volume and alternate pale lashings with red wool.
    for i in (2, 5, 8, 12, 18, 21):
        x, y, z = cord[i]
        a = (x - 0.016, y + 0.017, z - 0.004)
        b = (x + 0.014, y - 0.013, z + 0.011)
        w.stem("Counting knot", a, b, 0.023, 0.022, "register", 7)
        w.stem(
            "Knotted wool",
            (x - 0.008, y + 0.010, z),
            (x + 0.005, y - 0.004, z + 0.008),
            0.025,
            0.024,
            "flag",
            7,
        )


def homeward_cuff(w):
    sides = 12
    rows = [
        ellipse(0, y, 0, rx, rz, sides)
        for y, rx, rz in (
            (0, 0.164, 0.124),
            (0.028, 0.179, 0.136),
            (0.146, 0.201, 0.155),
            (0.157, 0.206, 0.159),
            (0.250, 0.214, 0.168),
            (0.275, 0.225, 0.177),
            (0.343, 0.219, 0.171),
            (0.357, 0.213, 0.165),
            (0.354, 0.183, 0.140),
            (0.283, 0.179, 0.136),
            (0.053, 0.140, 0.105),
        )
    ]
    skin(
        w,
        rows,
        (
            "slate",
            "fabric",
            "metal",
            "signal",
            "fabric",
            "signal",
            "slate",
            "fabric",
            "slate",
            "slate",
        ),
    )
    # Hem a ring of raised homeward stars around the folded-back sleeve.
    for j in (1, 3, 5, 7, 9, 11):
        a = (j + 0.5) * math.tau / sides
        x, z = 0.213 * math.cos(a), 0.161 * math.sin(a)
        normal = (math.cos(a), 0, math.sin(a))
        tangent = (-math.sin(a), 0, math.cos(a))
        p = (x + normal[0] * 0.004, 0.201, z + normal[2] * 0.004)
        left = (p[0] + 0.025 * tangent[0], p[1], p[2] + 0.025 * tangent[2])
        right = (p[0] - 0.025 * tangent[0], p[1], p[2] - 0.025 * tangent[2])
        thread(w, [left, right], 0.004, "crest")
        thread(
            w,
            [(p[0], p[1] - 0.024, p[2]), (p[0], p[1] + 0.024, p[2])],
            0.005,
            "register",
        )
    face_coin(w, -0.045, 0.115, 0.141, 0.163, 0.032, "bark", 9)
    for x in (-0.053, -0.037):
        face_coin(w, x, 0.115, 0.163, 0.168, 0.0045, "register", 6)


def two_notch_ladle(w):
    # Inside and outside of the turned bowl meet at a paler raised lip.
    rows = [
        ellipse(-0.171, y, 0, rx, rz, 14)
        for y, rx, rz in (
            (0, 0.054, 0.049),
            (0.012, 0.086, 0.075),
            (0.042, 0.123, 0.110),
            (0.097, 0.149, 0.137),
            (0.121, 0.155, 0.140),
            (0.126, 0.138, 0.122),
            (0.082, 0.097, 0.085),
            (0.042, 0.052, 0.048),
        )
    ]
    skin(
        w,
        rows,
        ("bark", "bark", "door", "door", "bark", "door", "bark"),
        "bark",
        "bark",
    )
    p = [
        (-0.038, 0.101, 0),
        (0.038, 0.154, -0.004),
        (0.152, 0.229, -0.012),
        (0.240, 0.283, -0.006),
        (0.308, 0.314, 0.008),
    ]

    # The two narrow waists are cut into the actual shaft.
    def shaft(t):
        return tuple(p[2][k] + t * (p[3][k] - p[2][k]) for k in range(3))

    h = [
        (p[0], 0.037),
        (p[1], 0.032),
        (p[2], 0.026),
        (shaft(0.18), 0.026),
        (shaft(0.23), 0.018),
        (shaft(0.32), 0.018),
        (shaft(0.37), 0.026),
        (shaft(0.62), 0.027),
        (shaft(0.67), 0.018),
        (shaft(0.76), 0.018),
        (shaft(0.81), 0.027),
        (p[3], 0.028),
        (p[4], 0.037),
    ]
    for (a, r0), (b, r1) in pairwise(h):
        w.stem(
            "Carved handle", a, b, r0, r1, "bark" if r0 == r1 == 0.018 else "door", 8
        )
    w.stem("Thumb rest", p[-1], (0.329, 0.322, 0.013), 0.037, 0.024, "bark", 8)


def twin_dawn(w):
    # Two distinct recording discs pivot behind their common lower rivet.
    for x, y, z, offset in (
        (0.100, 0.267, -0.029, 0.006),
        (-0.103, 0.196, 0.033, -0.016),
    ):
        r = 0.196
        face_coin(w, x, y, z - 0.023, z + 0.023, r, "metal", 20)
        face_coin(w, x, y, z + 0.023, z + 0.028, r * 0.853, "register", 20)
        sun_y = y + 0.035
        face_coin(w, x, sun_y, z + 0.029, z + 0.035, 0.054, "metal", 14)
        for i in range(11):
            a = 0.16 + i * math.tau / 11
            ca, sa = math.cos(a), math.sin(a)
            thread(
                w,
                [
                    (x + ca * 0.069, sun_y + sa * 0.069, z + 0.033),
                    (x + ca * 0.093, sun_y + sa * 0.093, z + 0.033),
                ],
                0.0048,
                "light",
            )
        thread(
            w,
            [
                (x - 0.137, y - 0.059, z + 0.037),
                (x - 0.031, y - 0.024 + offset, z + 0.037),
                (x + 0.040, y - 0.024, z + 0.037),
                (x + 0.127, y - 0.049, z + 0.037),
            ],
            0.009,
            "bark",
        )
    # Both rims rest on a narrow, slotted collector's foot.
    w.box("Slotted foot", (0, 0.015, -0.003), (0.328, 0.030, 0.125), "bark", False)
    face_coin(w, -0.029, 0.070, 0.055, 0.071, 0.023, "metal", 10)


def unprinted_mile(w):
    # An accordion map can stand by its folds. All three faces meet at shared edges.
    hinges = [(-0.303, 0.069), (-0.102, -0.066), (0.109, 0.065), (0.307, -0.061)]

    def sheet_point(panel, u, y, side=1):
        ax, az = hinges[panel]
        bx, bz = hinges[panel + 1]
        return (ax + (bx - ax) * u, y, az + (bz - az) * u + side * 0.004)

    for k in range(3):
        for side in (-1, 1):
            quad = [
                sheet_point(k, u, y, side)
                for u, y in ((0, 0), (1, 0), (1, 0.342), (0, 0.342))
            ]
            w.face(quad, "register" if k != 1 else "crest", (0, 0, side))
        top = [
            sheet_point(k, u, 0.342, side)
            for u, side in ((0, -1), (1, -1), (1, 1), (0, 1))
        ]
        w.face(top, "register", (0, 1, 0))
        for u in (0, 1):
            if (k, u) in ((0, 0), (2, 1)):
                w.face(
                    [
                        sheet_point(k, u, y, s)
                        for y, s in ((0, -1), (0.342, -1), (0.342, 1), (0, 1))
                    ],
                    "register",
                    (u * 2 - 1, 0, 0),
                )
    for k, path in enumerate(
        (
            [(0.19, 0.152), (0.37, 0.169), (0.55, 0.197), (0.72, 0.191), (0.91, 0.181)],
            [(0.09, 0.193), (0.26, 0.213), (0.43, 0.232), (0.65, 0.238), (0.86, 0.233)],
            [(0.11, 0.229), (0.29, 0.249), (0.48, 0.265)],
        )
    ):
        for u, y in path:
            w.face(
                [
                    sheet_point(k, u + a, y + b, 1.6)
                    for a, b in (
                        (-0.023, -0.005),
                        (0.024, -0.004),
                        (0.023, 0.004),
                        (-0.018, 0.006),
                    )
                ],
                "bark",
                (0, 0, 1),
            )
    box = [(0.50, 0.269), (0.67, 0.269), (0.67, 0.301), (0.50, 0.301), (0.50, 0.269)]
    thread(w, [sheet_point(2, u, y, 1.7) for u, y in box], 0.004, "canopy")
    for i in range(2):
        thread(
            w,
            [
                sheet_point(0, u, y - 0.018 * i, 1.8)
                for u, y in ((0.12, 0.088), (0.38, 0.116), (0.56, 0.104), (0.83, 0.122))
            ],
            0.005,
            "canopy",
        )


def six_windows(w):
    # Lean the breakfast saucer on its own foot. A broken outer corner cuts through
    # the rim and both surfaces. Six yellow lights are inlaid into the curved band.
    tilt = math.radians(44)
    c, s = math.cos(tilt), math.sin(tilt)

    def tip(p):
        x, y, z = p
        return (x, 0.212 + y * c - z * s, y * s + z * c)

    def band(radius, y, chip):
        row = []
        for i in range(24):
            a = i * math.tau / 24
            rr = radius - chip if i == 5 else radius
            row.append(
                tip(
                    (
                        rr * math.cos(a),
                        y - 0.011 * (chip > 0 and i == 5),
                        rr * math.sin(a),
                    )
                )
            )
        return row

    rows = [
        band(r, y, chip)
        for r, y, chip in (
            (0.100, -0.045, 0),
            (0.117, -0.035, 0),
            (0.119, -0.008, 0),
            (0.194, 0.009, 0),
            (0.266, 0.049, 0.012),
            (0.303, 0.071, 0.032),
            (0.306, 0.085, 0.033),
            (0.283, 0.085, 0.024),
            (0.246, 0.070, 0.008),
            (0.185, 0.036, 0),
            (0.117, 0.018, 0),
            (0.048, 0.017, 0),
        )
    ]
    skin(
        w,
        rows,
        (
            "fabric",
            "slate",
            "fabric",
            "signal",
            "fabric",
            "signal",
            "crest",
            "signal",
            "fabric",
            "signal",
            "signal",
        ),
        "fabric",
        "signal",
    )
    for i in range(6):
        a = (i + 0.22) * math.tau / 6
        corners = []
        for dr, dt in (
            (-0.025, -0.022),
            (0.025, -0.022),
            (0.025, 0.022),
            (-0.025, 0.022),
        ):
            r = 0.219 + dr
            local = (
                r * math.cos(a) - dt * math.sin(a),
                0.036 + (r - 0.185) * (0.034 / 0.061) + 0.004,
                r * math.sin(a) + dt * math.cos(a),
            )
            corners.append(tip(local))
        w.face(corners, "light", (0, c, s))
        thread(w, corners + [corners[0]], 0.003, "metal", 4)
    w.box("China rest", (0, 0.014, -0.053), (0.270, 0.028, 0.212), "bark", False)
    for x in (-0.084, 0.084):
        w.stem(
            "Rest back", (x, 0.026, -0.121), (x, 0.256, -0.070), 0.012, 0.010, "bark", 6
        )
        w.stem(
            "Rest lip", (x, 0.026, 0.035), (x, 0.074, 0.215), 0.010, 0.010, "bark", 6
        )


MODELS = (
    spring_cup,
    amber_pip,
    kettle_weight,
    open_window,
    toy_boat,
    quiet_pin,
    root_window,
    answering_lens,
    latch_mitten,
    blue_dispatch,
    counting_line,
    homeward_cuff,
    two_notch_ladle,
    twin_dawn,
    unprinted_mile,
    six_windows,
)


# A clay cup needs the enamel grain from the signal tile, not its wayfinding arrow.
# Patches are pixel coordinates inside the original 64px paintings, measured from
# the top left. Warm metal and carved hardwood use the same stock across the pass.
PATCHES = {
    "signal": (None, "signal", (5, 6, 15, 26)),
    "trim": (None, "fabric", (5, 10, 18, 48)),
    "fabric": (None, "fabric", (7, 12, 16, 46)),
    "light": (None, "light", (8, 10, 26, 27)),
    "register": (None, "register", (53, 9, 59, 50)),
    "door": ("wood", "door", (8, 13, 28, 46)),
    "bark": ("wood", "door", (17, 14, 27, 43)),
    "metal": ("wood", "metal", (15, 14, 48, 46)),
    "flag": (None, "flag", (9, 9, 49, 48)),
    "slate": (None, "earth", (11, 10, 43, 42)),
    "canopy": (None, "canopy", (12, 11, 38, 39)),
    "reed": (None, "reed", (15, 13, 42, 45)),
}


AMBER_PATCHES = {
    "light": ("wood", "light", (10, 9, 27, 24)),
    "metal": ("glass", "light", (9, 9, 23, 25)),
    "flag": ("glass", "flag", (14, 16, 46, 43)),
}


def finish_surfaces(w, start, index):
    faces = w.groups[w.group]
    for i in range(start, len(faces)):
        geometry, uv, normal, ink = faces[i]
        if ink not in PATCHES:
            continue
        patch = AMBER_PATCHES.get(ink, PATCHES[ink]) if index == 17 else PATCHES[ink]
        region, swatch, (left, top, right, bottom) = patch
        src_x, src_y = coordinates(w.region, ink)
        dst_x, dst_y = coordinates(region or w.region, swatch)
        mapped = []
        for x, y in uv:
            local_x = (1024 * x - 64 * src_x - 2.5) / 59
            local_y = (1024 * (1 - y) - 64 * src_y - 2.5) / 59
            tx = 64 * dst_x + left + local_x * (right - left)
            ty = 64 * dst_y + top + local_y * (bottom - top)
            mapped.append((tx / 1024, 1 - ty / 1024))
        faces[i] = (geometry, mapped, normal, ink)


def sculpt(w, index):
    """Build the one named keepsake for an absolute chapter index."""
    if not 16 <= index < 32:
        raise ValueError(
            f"Glass and snow relic indices run from 16 to 31, got {index}."
        )
    start = len(w.groups[w.group])
    MODELS[index - 16](w)
    finish_surfaces(w, start, index)
