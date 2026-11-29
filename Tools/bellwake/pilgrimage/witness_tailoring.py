"""Individual working poses and outer garments of the Watershed witnesses."""

import math

# Elbows and hands measured from the sternum in the common carving coordinates.
# Kept on the skeleton, so cuffs, tools and fingers follow the same pose.
GESTURES = {
    "Mett": (
        (-0.29, -0.07, 1.02),
        (-0.08, -0.27, 1.12),
        (0.28, -0.09, 1.02),
        (0.10, -0.28, 1.12),
    ),
    "Aro": (
        (-0.37, -0.04, 0.98),
        (-0.21, -0.15, 0.96),
        (0.39, -0.02, 1.10),
        (0.33, -0.17, 1.37),
    ),
    "Bren": (
        (-0.31, -0.04, 1.08),
        (-0.34, -0.26, 1.01),
        (0.30, -0.08, 1.04),
        (0.19, -0.29, 1.16),
    ),
    "Iri": (
        (-0.33, 0.14, 1.07),
        (-0.44, 0.20, 1.22),
        (0.32, -0.13, 1.08),
        (0.36, -0.19, 1.17),
    ),
    "Lio": (
        (-0.36, -0.12, 1.10),
        (-0.46, -0.20, 1.24),
        (0.36, -0.08, 1.10),
        (0.39, -0.23, 1.23),
    ),
    "Ansel": (
        (-0.27, -0.035, 1.035),
        (-0.08, -0.315, 1.105),
        (0.27, -0.07, 1.01),
        (0.105, -0.32, 1.105),
    ),
    "Yse": (
        (-0.33, -0.04, 1.04),
        (-0.41, -0.18, 1.067),
        (0.348, -0.086, 1.10),
        (0.405, -0.225, 1.21),
    ),
    "Una": (
        (-0.33, -0.06, 1.13),
        (-0.48, -0.13, 1.275),
        (0.32, -0.12, 1.10),
        (0.235, -0.28, 1.245),
    ),
    "Venn": (
        (-0.25, -0.09, 1.10),
        (-0.09, -0.216, 1.15),
        (0.325, -0.06, 1.143),
        (0.417, -0.15, 1.30),
    ),
    "Siv": (
        (-0.275, -0.08, 1.02),
        (-0.16, -0.18, 0.978),
        (0.35, -0.11, 1.175),
        (0.18, -0.21, 1.393),
    ),
    "Lev": (
        (-0.38, 0.009, 1.027),
        (-0.255, -0.196, 1.057),
        (0.36, -0.051, 0.96),
        (0.389, -0.213, 0.916),
    ),
    "Hedd": (
        (-0.38, 0.020, 0.995),
        (-0.23, -0.187, 1.095),
        (0.345, -0.043, 1.15),
        (0.386, -0.16, 1.30),
    ),
    "Runa": (
        (-0.302, 0.052, 1.08),
        (-0.21, -0.118, 1.19),
        (0.326, -0.07, 1.068),
        (0.423, -0.19, 1.121),
    ),
    "Kes": (
        (-0.30, -0.061, 1.01),
        (-0.246, -0.12, 0.852),
        (0.334, -0.170, 1.086),
        (0.334, -0.329, 0.98),
    ),
    "Ora": (
        (-0.31, -0.10, 0.988),
        (-0.327, -0.225, 1.13),
        (0.315, -0.04, 1.042),
        (0.193, -0.248, 1.19),
    ),
}

# Positive turn winds the right shoulder forward. Bow shifts weight towards
# the counter; high waists and short shins break up the shared rest skeleton.
POSTURE = {
    #         stance          hip lean    bow   leg length/tallness, torso mass
    "Mett": (0.20, -0.145, 0.15, 0.72, 1.21),
    "Edrin": (0.105, -0.065, 0.10, 1.18, 0.83),
    "Aro": (0.191, 0.110, 0.04, 0.77, 1.20),
    "Venn": (0.146, 0.082, 0.05, 1.18, 0.84),
    "Iri": (0.235, -0.124, 0.13, 0.94, 0.86),
    "Bren": (0.155, -0.124, 0.155, 0.70, 1.19),
    "Ansel": (0.111, -0.075, 0.204, 0.91, 1.02),
    "Yse": (0.125, -0.083, -0.025, 0.89, 0.88),
    "Una": (0.140, 0.042, -0.035, 1.02, 0.90),
    "Lev": (0.198, -0.089, 0.06, 0.67, 1.33),
    "Hedd": (0.179, -0.078, 0.102, 0.79, 1.23),
    "Edda": (0.116, -0.104, 0.14, 1.12, 0.88),
    "Runa": (0.211, 0.116, 0.075, 1.10, 0.94),
    "Kes": (0.162, 0.174, 0.22, 0.82, 1.05),
}


def outerwear(g):
    w = g.w
    if w.name in ("Bren", "Yse", "Ora", "Una"):
        hem = {"Bren": 0.29, "Yse": 0.23, "Ora": 0.36, "Una": 0.31}[w.name]
        width = {"Bren": 0.326, "Yse": 0.319, "Ora": 0.287, "Una": 0.349}[w.name]
        rows = [
            (hem, 0.97 * width, 0.205, 0, 0.026),
            (hem + 0.08, width, 0.204, 0, 0.018),
            (0.67, 0.289, 0.175, 0, 0.013),
            (0.81, 0.242, 0.153, 0, 0.008),
            (0.973, 0.175, 0.139, 0, 0),
        ]
        g.form("gored skirt", 0, 0.016, rows, "coat", "brocade")
        g.form(
            "skirt facing",
            0,
            0.016,
            [
                (hem + 0.021, width * 0.98, 0.208, 0, 0.025),
                (hem + 0.060, width, 0.210, 0, 0.019),
            ],
            "edge",
        )
        for s in (-1, 1):
            g.plate(
                "long gored pleat",
                [
                    (s * 0.088, -0.153, 0.915),
                    (s * 0.19, -0.124, 0.742),
                    (s * width * 0.83, -0.132, hem + 0.045),
                    (s * width * 0.34, -0.197, hem + 0.028),
                ],
                "lining",
                0.008,
            )
        if w.name in ("Una", "Yse", "Ora"):
            # A wing-shaped yoke follows the insect anatomy; lappets hang forward of the wing.
            for s in (-1, 1):
                g.plate(
                    "silk shoulder stole",
                    [
                        (s * 0.106, -0.099, 1.288),
                        (s * 0.240, -0.058, 1.325),
                        (s * 0.35, -0.011, 1.19),
                        (s * 0.266, -0.098, 1.195),
                        (s * 0.245, -0.091, 0.943),
                        (s * 0.175, -0.132, 1.064),
                    ],
                    "lining",
                    0.027,
                )
                g.oval(
                    "shoulder clasp",
                    (s * 0.211, -0.116, 1.253),
                    (0.033, 0.013, 0.032),
                    "brass",
                )
    if w.name in ("Aro", "Tollin", "Lev", "Hedd"):
        body_width = 0.315 if w.name == "Lev" else 0.272
        bottom = 0.387 if w.name == "Lev" else 0.48
        apron = "linen" if w.name == "Hedd" else "hide"
        g.form(
            "padded canvas bib and skirt",
            0,
            -0.052,
            [
                (bottom, body_width, 0.175, 0, 0),
                (0.69, body_width * 0.99, 0.177, 0, -0.01),
                (0.945, body_width * 0.81, 0.169, 0, -0.02),
                (1.113, body_width * 0.79, 0.173, 0, -0.015),
                (1.238, 0.121, 0.137, 0, 0),
            ],
            apron,
            "brocade",
        )
        g.form(
            "broad work belt",
            0,
            -0.053,
            [
                (0.907, body_width * 0.86, 0.182, 0, -0.025),
                (0.963, body_width * 0.83, 0.188, 0, -0.022),
            ],
            "boots",
        )
        g.box(
            "apron belt buckle", (-0.058, -0.267, 0.939), (0.039, 0.009, 0.026), "brass"
        )
        for si in (-1, 1):
            g.oval(
                "riveted strap",
                (si * 0.099, -0.135, 1.234),
                (0.018, 0.015, 0.019),
                "brass",
            )
        if w.name == "Hedd":
            for j in range(3):
                z = bottom + 0.061 + j * 0.031
                g.plate(
                    "woven kitchen stripe",
                    [
                        (-0.207, -0.177, z),
                        (0.207, -0.177, z),
                        (0.215, -0.174, z + 0.014),
                        (-0.215, -0.174, z + 0.014),
                    ],
                    "lining",
                    0.023,
                )
        else:
            g.plate(
                "sewn leather patch",
                [
                    (-0.198, -0.182, 0.781),
                    (-0.072, -0.232, 0.797),
                    (-0.066, -0.23, 0.675),
                    (-0.157, -0.201, 0.641),
                ],
                "lining",
                0.009,
            )
    if w.name == "Ansel":
        for s in (-1, 1):
            g.loop(
                "wire spectacle rim",
                (s * 0.070, -0.170, 1.506),
                0.051,
                0.047,
                0.0065,
                "brass",
                10,
            )
            g.tube(
                "spectacle arm",
                [(s * 0.12, -0.163, 1.517), (s * 0.17, -0.013, 1.525)],
                [0.005, 0.005],
                "brass",
                5,
            )
        g.tube(
            "spectacle bridge",
            [(-0.024, -0.184, 1.515), (0, -0.191, 1.528), (0.024, -0.184, 1.516)],
            [0.005] * 3,
            "brass",
            5,
        )
    if w.name == "Bren":
        g.tube(
            "burnt-hazel cane",
            [
                (-0.358, -0.22, 0.997),
                (-0.335, -0.258, 0.98),
                (-0.286, -0.225, 0.55),
                (-0.328, -0.259, 0.011),
            ],
            [0.030, 0.034, 0.022, 0.017],
            "wood",
        )
        g.oval("crook of cane", (-0.34, -0.254, 1.006), (0.066, 0.035, 0.033), "wood")
    if w.name == "Hedd":
        g.form(
            "pleated chef cap",
            0,
            0.017,
            [
                (1.612, 0.201, 0.161, 0, 0),
                (1.671, 0.188, 0.152, 0, 0),
                (1.738, 0.236, 0.176, -0.016, 0.018),
                (1.814, 0.214, 0.164, -0.065, 0.038),
                (1.829, 0.088, 0.107, -0.094, 0.032),
            ],
            "linen",
        )
        g.form(
            "chef cap band",
            0,
            0.017,
            [(1.612, 0.202, 0.165, 0, 0), (1.644, 0.194, 0.160, 0, 0)],
            "lining",
        )
    if w.name == "Iri":
        g.plate(
            "wind-caught scarf",
            [
                (-0.08, 0.075, 1.30),
                (-0.218, 0.158, 1.341),
                (-0.404, 0.096, 1.293),
                (-0.523, 0.151, 1.36),
                (-0.474, 0.163, 1.246),
                (-0.396, 0.116, 1.225),
                (-0.227, 0.180, 1.276),
            ],
            "edge",
            0.017,
        )
    if w.name == "Venn":
        for s in (-1, 1):
            g.plate(
                "cliff warden's sweeping cape",
                [
                    (s * 0.1, 0.047, 1.294),
                    (s * 0.289, 0.121, 1.208),
                    (s * 0.421, 0.283, 0.739),
                    (s * 0.264, 0.301, 0.49),
                    (s * 0.127, 0.269, 0.61),
                ],
                "coat",
                0.045,
            )
    if w.name == "Runa":
        for j in range(3):
            g.loop(
                "climbing coil",
                (-0.158 - j * 0.016, -0.116, 1.135),
                0.090,
                0.215,
                0.012,
                "edge",
                11,
            )
    if w.name == "Lev":
        for s in (-1, 1):
            g.plate(
                "long forked beard",
                [
                    (s * 0.008, -0.167, 1.344),
                    (s * 0.095, -0.109, 1.372),
                    (s * 0.099, -0.176, 1.244),
                    (s * 0.041, -0.209, 1.144),
                ],
                "hairLight",
                0.03,
            )
    if w.name == "Kes":
        g.plate(
            "traveller's hood train",
            [
                (0.064, 0.158, 1.73),
                (0.199, 0.205, 1.681),
                (0.341, 0.212, 1.508),
                (0.319, 0.208, 1.396),
                (0.245, 0.224, 1.512),
                (0.114, 0.158, 1.555),
            ],
            "lining",
            0.028,
        )


def finish_pose(g):
    w = g.w
    i = g.index
    lean = (0.047, -0.052, 0.029, -0.043, 0.051, -0.027, 0.038, -0.034)[i % 8]
    _, lean, bow, leg, mass = POSTURE.get(w.name, (0, lean, 0, 1, 1))
    torso_turn = {
        "Mett": 0.29,
        "Venn": 0.42,
        "Iri": -0.27,
        "Ansel": 0.285,
        "Yse": -0.22,
        "Bren": -0.27,
        "Aro": -0.39,
        "Hedd": -0.32,
        "Kes": -0.25,
    }.get(w.name, (0.13, -0.18, 0.11, -0.05)[i % 4])
    for j, (x, y, z) in enumerate(g.pos):
        balance = min(1, max(0, (z - 0.55) / 0.82))
        body = max(0, 1 - abs(z - 0.912) / 0.51)
        # Keep faces and tools intact above the widening leather/canvas aprons.
        x *= 1 + (mass - 1) * body
        y *= 1 + 1.32 * (mass - 1) * body
        angle = torso_turn * balance
        c, s = math.cos(angle), math.sin(angle)
        chest = max(0, (z - 0.83) / 0.86)
        dressed_height = z + (leg - 1) * min(z, 0.73)
        if w.kin == "heron":
            dressed_height += max(0, min(1, (z - 1.21) / 0.18)) * 0.055
        if w.name == "Iri":
            # Right foot lifts behind the body and turns out, left foot planted.
            off = max(0, 1 - z / 0.61)
            if x > 0:
                y += off * 0.26
                x += off * 0.11
                dressed_height += off * 0.125
            else:
                y -= off * 0.154
                x -= off * 0.088
        g.pos[j] = (
            x * c - y * s + lean * balance,
            x * s + y * c - bow * chest,
            dressed_height - max(0, bow) * 0.31 * chest,
        )
