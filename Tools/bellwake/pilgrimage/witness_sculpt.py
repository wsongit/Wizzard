"""Blender carving patterns for the original Watershed witness models, in metres."""

import math

from mathutils import Vector
from witness_paint import SWATCHES
from witness_tailoring import GESTURES, POSTURE, finish_pose, outerwear

# Flat planes across the brow and cheeks provide an unbroken portrait in front view.
SECTION = (
    (-0.98, -0.25),
    (-0.78, -0.77),
    (-0.43, -0.96),
    (0, -1),
    (0.43, -0.96),
    (0.78, -0.77),
    (0.98, -0.25),
    (0.92, 0.54),
    (0.48, 0.94),
    (-0.48, 0.94),
    (-0.92, 0.54),
)


class Carving:
    """One texture page and mesh; sculpted pieces can share vertices at their seams."""

    def __init__(self, design, index):
        self.w = design
        self.index = index
        self.pos = []
        self.polys = []
        self.uv = []

    def tex(self, u, v):
        return ((self.index % 8 * 64 + u) / 512, 1 - (self.index // 8 * 128 + v) / 512)

    def mesh(self, name, vertices, faces, material, paint=None):
        start = len(self.pos)
        self.pos.extend(vertices)
        low = [min(p[k] for p in vertices) for k in range(3)]
        extent = [max(max(p[k] for p in vertices) - low[k], 0.0001) for k in range(3)]
        swatch = SWATCHES.index(material)
        for i, indices in enumerate(faces):
            self.polys.append(tuple(start + k for k in indices))
            if paint and i in paint:
                self.uv.extend(self.tex(*coord) for coord in paint[i])
            else:
                a, b, c = (Vector(vertices[k]) for k in indices[:3])
                n = (b - a).cross(c - a)
                axes = ((1, 2), (0, 2), (0, 1))[max(range(3), key=lambda k: abs(n[k]))]
                for k in indices:
                    u, v = ((vertices[k][q] - low[q]) / extent[q] for q in axes)
                    self.uv.append(
                        self.tex(
                            swatch % 8 * 8 + 1.2 + 5.6 * u,
                            112 + swatch // 8 * 8 + 6.8 - 5.6 * v,
                        )
                    )

    def form(self, name, x, y, rows, ink, painting=None):
        v = [
            (x + ox + rx * a, y + oy + ry * b, z)
            for z, rx, ry, ox, oy in rows
            for a, b in SECTION
        ]
        n = len(SECTION)
        faces = [tuple(reversed(range(n)))]
        brush = {}
        z0, z1 = rows[0][0], rows[-1][0]
        wr = max(r[1] for r in rows)
        for r in range(len(rows) - 1):
            for j in range(n):
                k = (j + 1) % n
                corners = (r * n + j, r * n + k, (r + 1) * n + k, (r + 1) * n + j)
                if painting and j < 6:
                    # Sample the same portrait across adjacent polygons.
                    width, height, top = (
                        (61, 61, 1) if painting == "face" else (29, 45, 65)
                    )
                    brush[len(faces)] = [
                        (
                            (33 if painting == "brocade" else 1)
                            + width * (0.5 + (v[a][0] - x) / (2 * wr)),
                            top + height * (z1 - v[a][2]) / (z1 - z0),
                        )
                        for a in corners
                    ]
                faces.append(corners)
        faces.append(tuple(range(len(v) - n, len(v))))
        self.mesh(name, v, faces, ink, brush)

    def tube(self, name, points, radii, ink, n=7):
        v = []
        for j, (point, radius) in enumerate(zip(points, radii, strict=True)):
            q = Vector(point)
            axis = (
                Vector(points[min(j + 1, len(points) - 1)])
                - Vector(points[max(j - 1, 0)])
            ).normalized()
            a = axis.cross(
                Vector((0, 1, 0)) if abs(axis.y) < 0.87 else Vector((1, 0, 0))
            ).normalized()
            b = axis.cross(a)
            for k in range(n):
                t = math.tau * k / n
                v.append(tuple(q + radius * (a * math.cos(t) + b * math.sin(t))))
        faces = [tuple(reversed(range(n)))]
        for j in range(len(points) - 1):
            for k in range(n):
                h = j * n
                faces.append((h + k, h + (k + 1) % n, h + n + (k + 1) % n, h + n + k))
        faces.append(tuple(range(len(v) - n, len(v))))
        self.mesh(name, v, faces, ink)

    def plate(self, name, outline, ink, bulge=0.025):
        # A closed ridge gives cloth tails, feathers and leaves an angled silhouette.
        center = sum((Vector(v) for v in outline), Vector()) / len(outline)
        front = tuple(center - Vector((0, bulge, 0)))
        back = tuple(center + Vector((0, bulge, 0)))
        vs = [*outline, front, back]
        n = len(outline)
        faces = [(n, i, (i + 1) % n) for i in range(n)] + [
            (n + 1, (i + 1) % n, i) for i in range(n)
        ]
        if (
            sum(
                Vector(vs[a]).dot(Vector(vs[b]).cross(Vector(vs[c])))
                for a, b, c in faces
            )
            < 0
        ):
            faces = [tuple(reversed(f)) for f in faces]
        self.mesh(name, vs, faces, ink)

    def oval(self, name, p, r, ink):
        x, y, z = p
        rx, ry, rz = r
        self.form(
            name,
            x,
            y,
            [
                (z + dz * rz, rx * a, ry * a, 0, 0)
                for dz, a in (
                    (-0.94, 0.36),
                    (-0.48, 0.85),
                    (0.13, 1),
                    (0.66, 0.77),
                    (0.97, 0.26),
                )
            ],
            ink,
        )

    def box(self, name, center, half, ink):
        x, y, z = center
        a, b, c = half
        v = [
            (x + i * a, y + j * b, z + k * c)
            for k in (-1, 1)
            for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))
        ]
        self.mesh(
            name,
            v,
            [
                (3, 2, 1, 0),
                (4, 5, 6, 7),
                (0, 1, 5, 4),
                (1, 2, 6, 5),
                (2, 3, 7, 6),
                (3, 0, 4, 7),
            ],
            ink,
        )

    def loop(self, name, p, rx, rz, thick, ink, n=12):
        x, y, z = p
        ring = [
            (
                x + rx * math.cos(t * math.tau / n),
                y,
                z + rz * math.sin(t * math.tau / n),
            )
            for t in range(n)
        ]
        for i in range(n):
            self.tube(name, [ring[i], ring[(i + 1) % n]], [thick] * 2, ink, 4)


def row(z, rx, ry, ox=0, oy=0):
    return (z, rx, ry, ox, oy)


def costume(g):
    w, i = g.w, g.index
    b = w.breadth
    for sign in (-1, 1):
        stance = (0.137, 0.146, 0.122, 0.16)[i % 4] * (
            1.10 if w.kin == "ibex" else 0.91 if w.kin == "heron" else 1
        )
        if w.name in POSTURE:
            stance = POSTURE[w.name][0]
        x = sign * stance * b
        fore = -0.081 if sign == (-1 if i % 2 else 1) else 0.057
        if w.name == "Iri":
            g.oval(
                "dusty bare foot",
                (x, fore - 0.095, 0.066),
                (0.097, 0.153, 0.064),
                "skin",
            )
            g.tube(
                "calf",
                [(x, fore, 0.09), (x, fore, 0.32), (x + 0.012 * sign, 0.01, 0.58)],
                [0.054, 0.075, 0.08],
                "skin",
            )
        else:
            g.form(
                "patched boot",
                x,
                fore,
                [
                    row(0.012, 0.102, 0.152, oy=-0.056),
                    row(0.055, 0.108, 0.174, oy=-0.066),
                    row(0.117, 0.098, 0.137, oy=-0.044),
                    row(0.169, 0.076, 0.082),
                    row(0.32, 0.080, 0.094),
                ],
                "boots",
            )
            g.form(
                "folded boot welt",
                x,
                fore,
                [
                    row(0.284, 0.083, 0.098),
                    row(0.331, 0.093, 0.101),
                    row(0.344, 0.083, 0.095),
                ],
                "hide",
            )
        calf = 0.065 if w.kin == "heron" else 0.081 if w.kin == "ibex" else 0.072
        g.tube(
            "trousers",
            [
                (x, fore, 0.31),
                (x + 0.015 * sign, fore - 0.024, 0.48),
                (sign * 0.117 * b, 0, 0.87),
            ],
            [calf, 0.108, 0.123],
            "pants",
        )
        if w.name != "Iri":
            g.plate(
                "brushed boot vamp",
                [
                    (x - 0.072, fore - 0.155, 0.09),
                    (x - 0.05, fore - 0.209, 0.074),
                    (x + 0.055, fore - 0.204, 0.071),
                    (x + 0.084, fore - 0.141, 0.091),
                    (x + 0.039, fore - 0.079, 0.119),
                    (x - 0.043, fore - 0.082, 0.121),
                ],
                "hide",
                0.01,
            )
            g.form(
                "boot sole",
                x,
                fore,
                [
                    row(0.010, 0.102, 0.153, oy=-0.056),
                    row(0.032, 0.105, 0.165, oy=-0.06),
                ],
                "pants",
            )
    waist = 0.176 * b
    if w.coat in ("greatcoat", "oilcoat", "smock", "mantle"):
        hem = 0.59 if w.coat == "greatcoat" else 0.70
        flare = 0.276 * b
    else:
        hem = 0.79
        flare = 0.222 * b
    g.form(
        "woven body",
        0,
        0.005,
        [
            row(hem, flare, 0.154),
            row(0.865, 0.236 * b, 0.171),
            row(0.989, waist, 0.136),
            row(1.171, 0.235 * b, 0.159),
            row(1.25, 0.224 * b, 0.149),
            row(1.30, 0.142, 0.128),
        ],
        "coat",
        "cloth",
    )
    g.form(
        "leather waist",
        0,
        -0.001,
        [row(0.95, 0.183 * b, 0.143), row(0.99, 0.183 * b, 0.145)],
        "hide",
    )
    g.box("belt tab", (0.015, -0.151, 0.969), (0.032, 0.008, 0.023), "brass")
    if w.coat == "apron":
        g.plate(
            "full crossback apron",
            [
                (-0.125, -0.165, 1.205),
                (0.136, -0.165, 1.205),
                (0.19 * b, -0.15, 0.69),
                (0.12 * b, -0.175, 0.635),
                (-0.18 * b, -0.162, 0.67),
            ],
            "lining",
            0.014,
        )
        g.plate(
            "pocket sewn on apron",
            [
                (-0.10, -0.19, 0.892),
                (0.076, -0.19, 0.892),
                (0.069, -0.192, 0.823),
                (-0.066, -0.193, 0.806),
            ],
            "coat",
            0.006,
        )
    if w.coat in ("mantle", "oilcoat", "greatcoat"):
        g.form(
            "shoulder cape",
            0,
            0.008,
            [
                row(1.105, 0.318 * b, 0.176),
                row(1.19, 0.301 * b, 0.18),
                row(1.29, 0.173, 0.136),
            ],
            "lining",
        )
        g.form(
            "cape piping",
            0,
            0.008,
            [row(1.099, 0.317 * b, 0.175), row(1.122, 0.317 * b, 0.177)],
            "edge",
        )
    elif w.coat in ("doublet", "jerkin", "vest"):
        g.plate(
            "tailored left lapel",
            [
                (-0.145, -0.105, 1.28),
                (-0.017, -0.169, 1.228),
                (-0.12, -0.158, 1.12),
                (-0.179, -0.12, 1.22),
            ],
            "lining",
        )
        g.plate(
            "tailored right lapel",
            [
                (0.145, -0.105, 1.28),
                (0.017, -0.169, 1.228),
                (0.105, -0.163, 1.14),
                (0.177, -0.12, 1.23),
            ],
            "lining",
        )
    elif w.coat == "tabard":
        g.plate(
            "split surcoat end",
            [
                (-0.166, -0.153, 0.987),
                (0.128, -0.16, 0.979),
                (0.175, -0.17, 0.649),
                (0.027, -0.188, 0.702),
                (-0.15, -0.167, 0.63),
            ],
            "lining",
        )
    if w.coat in ("greatcoat", "oilcoat", "smock"):
        for sign in (-1, 1):
            side = sign * flare
            g.plate(
                "overlapping riding split",
                [
                    (sign * 0.052, -0.158, 0.937),
                    (side * 0.87, -0.091, 0.912),
                    (side, -0.106, hem + 0.015),
                    (side * 0.44, -0.167, hem - 0.062),
                ],
                "coat",
                0.014,
            )
    if w.coat == "apron":
        for j in range(3):
            x = -0.115 + j * 0.087
            g.plate(
                "apron hem embroidery",
                [
                    (x, -0.196, 0.715),
                    (x + 0.03, -0.201, 0.69),
                    (x + 0.062, -0.195, 0.716),
                    (x + 0.034, -0.197, 0.711),
                ],
                "edge",
                0.003,
            )
    if i in (0, 2, 3, 6, 8, 11, 13, 16, 17, 18, 21, 25, 26, 29, 30):
        # Crossbody document case, visible from both profile and the greeting side.
        g.plate(
            "crossbody strap",
            [
                (-0.193 * b, -0.083, 1.271),
                (-0.146 * b, -0.116, 1.286),
                (0.216 * b, -0.151, 0.923),
                (0.164 * b, -0.167, 0.907),
            ],
            "hide",
            0.018,
        )
        g.box(
            "case hung from belt",
            (0.213 * b, -0.035, 0.872),
            (0.076, 0.089, 0.097),
            "hide",
        )
        g.plate(
            "case flap",
            [
                (0.141 * b, -0.126, 0.945),
                (0.285 * b, -0.113, 0.945),
                (0.278 * b, -0.132, 0.881),
                (0.213 * b, -0.151, 0.85),
                (0.146 * b, -0.133, 0.881),
            ],
            "lining",
            0.008,
        )
        g.oval("case stud", (0.213 * b, -0.151, 0.883), (0.013, 0.008, 0.014), "brass")
    if i in (6, 8, 9, 13, 16, 24, 25, 26, 30):
        g.form(
            "canvas pack",
            0,
            0.142,
            [
                row(0.86, 0.124, 0.078),
                row(0.936, 0.155, 0.094),
                row(1.206, 0.151, 0.095),
                row(1.248, 0.126, 0.076),
            ],
            "lining",
        )
        g.tube(
            "rolled blanket",
            [(-0.203, 0.194, 1.236), (0.195, 0.194, 1.236)],
            [0.073, 0.073],
            "linen",
            8,
        )
        for x in (-0.123, 0.126):
            g.tube(
                "blanket lash",
                [(x - 0.016, 0.194, 1.236), (x + 0.012, 0.194, 1.236)],
                [0.076, 0.076],
                "hide",
                8,
            )
    if w.kin == "vole":
        g.tube(
            "velvet tail",
            [
                (-0.085, 0.107, 0.79),
                (-0.171, 0.21, 0.55),
                (-0.269, 0.235, 0.482),
                (-0.334, 0.182, 0.535),
            ],
            [0.051, 0.045, 0.031, 0.007],
            "hairLight",
            7,
        )
    # One supporting arm carries the working tool; the free arm either rests on a hip or hangs.
    grips = (
        (0.313, -0.191, 1.00),
        (0.289, -0.234, 1.06),
        (0.328, -0.171, 0.965),
        (0.291, -0.242, 1.032),
    )
    gx, gy, gz = grips[i % 4]
    grip = (gx * b, gy, gz)
    for s in (-1, 1):
        hip = s < 0 and i % 3 != 1
        shoulder = (s * 0.205 * b, -0.001, 1.225)
        elbow = (s * (0.32 if hip else 0.30) * b, -0.007 if hip else -0.046, 1.033)
        hand = (
            ((-0.193 * b, -0.125, 1.00) if hip else (-0.296 * b, -0.057, 0.832))
            if s < 0
            else grip
        )
        if w.name in GESTURES:
            gesture = GESTURES[w.name]
            elbow, hand = gesture[:2] if s < 0 else gesture[2:]
            if s > 0:
                grip = hand
        g.tube("gathered upper sleeve", [shoulder, elbow], [0.114, 0.087], "coat", 8)
        cuff = tuple(Vector(elbow).lerp(Vector(hand), 0.74))
        if w.kin == "moth":
            flared_cuff = tuple(Vector(elbow).lerp(Vector(hand), 0.84))
            g.tube("bell sleeve", [elbow, flared_cuff], [0.078, 0.125], "lining", 8)
            g.tube("woven bell edge", [cuff, flared_cuff], [0.118, 0.128], "edge", 8)
        else:
            g.tube("sleeve lining", [elbow, cuff], [0.083, 0.068], "lining")
        g.tube(
            "stitched wristband",
            [tuple(Vector(elbow).lerp(Vector(hand), 0.68)), cuff],
            [0.073, 0.072],
            "edge",
        )
        g.oval("palm", hand, (0.066, 0.057, 0.074), "skin")
        g.oval(
            "thumb",
            (hand[0] - 0.043 * s, hand[1] - 0.019, hand[2] + 0.02),
            (0.028, 0.037, 0.043),
            "skinLight",
        )
    # Distinctive scarf knot, crossing both shoulders and leaving room for a readable chin.
    g.form(
        "neck wrap",
        0,
        -0.006,
        [row(1.242, 0.137, 0.136), row(1.31, 0.150, 0.133), row(1.339, 0.114, 0.105)],
        "lining",
    )
    g.plate(
        "folded scarf end",
        [
            (-0.115, -0.104, 1.281),
            (-0.149, -0.133, 1.234),
            (-0.198, -0.133, 1.085),
            (-0.122, -0.152, 1.127),
            (-0.085, -0.148, 1.238),
        ],
        "lining",
    )
    return grip


def head(g):
    w = g.w
    width = {
        "human": 0.177,
        "heron": 0.155,
        "moth": 0.199,
        "ibex": 0.198,
        "vole": 0.197,
    }[w.kin]
    if w.expression in ("stern", "watchful"):
        width *= 0.96
    wide = width * (0.80 if w.expression in ("kind", "steady") else 0.68)
    g.form(
        "painted brow cheeks and chin",
        0,
        -0.013,
        [
            row(1.291, wide * 0.58, 0.076, oy=-0.026),
            row(1.329, wide, 0.122, oy=-0.014),
            row(1.424, width * 0.96, 0.150),
            row(1.528, width, 0.156),
            row(1.613, width * 0.96, 0.157),
            row(1.672, width * 0.75, 0.126),
            row(1.699, width * 0.36, 0.074),
        ],
        "skin",
        "face",
    )

    if w.kin == "human":
        for s in (-1, 1):
            g.oval(
                "ear", (s * width * 0.97, -0.006, 1.49), (0.039, 0.042, 0.065), "skin"
            )
            g.oval(
                "inner ear",
                (s * width * 1.07, -0.035, 1.49),
                (0.015, 0.014, 0.037),
                "skinShade",
            )
        g.plate(
            "bridge of nose",
            [
                (-0.026, -0.151, 1.487),
                (0.023, -0.151, 1.49),
                (0.036, -0.163, 1.423),
                (0.001, -0.188, 1.408),
                (-0.032, -0.162, 1.418),
            ],
            "skin",
            0.042,
        )
    elif w.kin == "vole":
        for s in (-1, 1):
            g.oval(
                "round furred ear",
                (s * 0.145, 0.01, 1.633),
                (0.089, 0.041, 0.105),
                "hair",
            )
            g.oval(
                "warm ear cup",
                (s * 0.154, -0.026, 1.644),
                (0.053, 0.017, 0.066),
                "skinLight",
            )
            for j in range(2):
                g.plate(
                    "cheek ruff",
                    [
                        (s * 0.145, -0.084, 1.493 - j * 0.041),
                        (s * 0.238, -0.031, 1.473 - j * 0.041),
                        (s * 0.176, -0.052, 1.416 - j * 0.041),
                        (s * 0.119, -0.122, 1.433 - j * 0.041),
                    ],
                    "skinLight",
                    0.014,
                )
        for s in (-1, 1):
            g.oval(
                "muzzle", (s * 0.039, -0.157, 1.405), (0.064, 0.046, 0.043), "skinLight"
            )
        g.oval("velvet nose", (0, -0.207, 1.426), (0.032, 0.02, 0.022), "hair")
    elif w.kin == "heron":
        # Long beak projects in profile. Keep full eyes above its root in front view.
        a = [
            (-0.065, -0.14, 1.468),
            (0, -0.164, 1.496),
            (0.065, -0.14, 1.468),
            (0.045, -0.147, 1.417),
            (-0.045, -0.147, 1.417),
            (0.006, -0.430, 1.372),
        ]
        g.mesh(
            "reed-gold bill",
            a,
            [(0, 1, 2, 3, 4), (0, 5, 1), (1, 5, 2), (2, 5, 3), (3, 5, 4), (4, 5, 0)],
            "edge",
        )
        for s in (-1, 1):
            for j in range(2):
                g.plate(
                    "crest plume",
                    [
                        (s * 0.11, 0.044, 1.62 - j * 0.040),
                        (s * 0.165, 0.132, 1.66 - j * 0.04),
                        (s * (0.171 + j * 0.023), 0.235, 1.56 - j * 0.04),
                        (s * 0.118, 0.115, 1.578 - j * 0.04),
                    ],
                    "hairLight",
                    0.015,
                )
    elif w.kin == "ibex":
        for s in (-1, 1):
            g.plate(
                "velvet ear",
                [
                    (s * 0.133, -0.029, 1.564),
                    (s * 0.281, -0.008, 1.576),
                    (s * 0.244, -0.010, 1.487),
                    (s * 0.156, -0.018, 1.51),
                ],
                "skinLight",
                0.028,
            )
            pts = [
                (s * 0.138, 0.030, 1.62),
                (s * 0.205, 0.037, 1.745),
                (s * 0.229, 0.104, 1.80),
                (s * 0.211, 0.199, 1.78),
                (s * 0.158, 0.236, 1.702),
            ]
            g.tube(
                "back-curving horn", pts, [0.061, 0.057, 0.047, 0.035, 0.006], "edge", 8
            )
            for j in (0, 1):
                a, b = Vector(pts[j]), Vector(pts[j + 1])
                g.tube(
                    "horn growth ring",
                    [tuple(a.lerp(b, 0.39)), tuple(a.lerp(b, 0.54))],
                    [0.063 - j * 0.013, 0.062 - j * 0.013],
                    "hide",
                    8,
                )
        g.oval("blunt muzzle", (0, -0.144, 1.401), (0.080, 0.083, 0.064), "skinLight")
        g.oval("dark nostril pad", (0, -0.22, 1.424), (0.044, 0.021, 0.022), "hair")
        g.plate(
            "pointed beard",
            [
                (-0.073, -0.126, 1.353),
                (0.077, -0.126, 1.353),
                (0.039, -0.126, 1.278),
                (0, -0.139, 1.231),
                (-0.048, -0.133, 1.283),
            ],
            "hairLight",
            0.035,
        )
    elif w.kin == "moth":
        for s in (-1, 1):
            pts = [
                (s * 0.071, -0.012, 1.64),
                (s * 0.125, -0.020, 1.763),
                (s * 0.184, -0.042, 1.84),
            ]
            g.tube("silk feeler", pts, [0.018, 0.014, 0.007], "hair", 5)
            for j in range(3):
                xx = s * (0.103 + j * 0.026)
                zz = 1.709 + j * 0.038
                g.plate(
                    "feathered feeler",
                    [
                        (xx, -0.028, zz),
                        (xx + s * 0.057, -0.03, zz + 0.031),
                        (xx + s * 0.075, -0.03, zz + 0.083),
                        (xx + s * 0.019, -0.027, zz + 0.060),
                    ],
                    "edge",
                    0.009,
                )
        for s in (-1, 1):
            g.plate(
                "dusty upper wing",
                [
                    (s * 0.106, 0.104, 1.283),
                    (s * 0.326, 0.128, 1.424),
                    (s * 0.463, 0.146, 1.384),
                    (s * 0.429, 0.185, 1.144),
                    (s * 0.306, 0.195, 0.949),
                    (s * 0.155, 0.151, 1.015),
                ],
                "lining",
                0.035,
            )
            g.plate(
                "dusty lower wing",
                [
                    (s * 0.151, 0.159, 1.063),
                    (s * 0.314, 0.203, 1.119),
                    (s * 0.33, 0.232, 0.952),
                    (s * 0.299, 0.236, 0.818),
                    (s * 0.155, 0.184, 0.922),
                ],
                "coat",
                0.022,
            )
            g.oval(
                "upper wing eyespot",
                (s * 0.349, 0.120, 1.278),
                (0.043, 0.011, 0.053),
                "edge",
            )
            g.oval(
                "eyespot pupil", (s * 0.35, 0.109, 1.282), (0.021, 0.009, 0.023), "coat"
            )
    if w.kin == "human" or w.hat in (
        "foldcap",
        "kerchief",
        "hood",
        "beret",
        "brim",
        "tuft",
        "plume",
        "braid",
        "bun",
    ):
        hair(g, width)


def hair(g, width):
    w = g.w
    style = w.hat
    if w.kin == "human":
        g.form(
            "hair crown",
            0,
            0.021,
            [
                row(1.592, width * 0.95, 0.141),
                row(1.657, width * 1.02, 0.161),
                row(1.705, width * 0.56, 0.104),
            ],
            "hair",
        )
        for s in (-1, 1):
            g.plate(
                "temple lock",
                [
                    (s * width * 0.69, -0.13, 1.647),
                    (s * width * 1.02, -0.069, 1.624),
                    (s * width * 1.03, -0.074, 1.492),
                    (s * width * 0.84, -0.102, 1.534),
                ],
                "hair",
                0.016,
            )
        for j in range(3):
            x = (j - 1) * 0.073
            g.plate(
                "side-parted fringe",
                [
                    (x - 0.047, -0.136, 1.641),
                    (x + 0.064, -0.148, 1.649),
                    (x + 0.030, -0.163, 1.59),
                    (x - 0.056, -0.163, 1.56 + 0.014 * j),
                ],
                "hair",
                0.012,
            )
    if style in ("foldcap", "beret", "brim"):
        wcap = width * 1.14
        if style == "brim":
            g.form(
                "wide felt brim",
                0,
                0.016,
                [
                    row(1.587, 0.275, 0.221),
                    row(1.607, 0.278, 0.222),
                    row(1.632, wcap, 0.165),
                ],
                "coat",
            )
        g.form(
            "peaked cap" if style == "foldcap" else "soft crown",
            0,
            0.018,
            [
                row(1.60, wcap, 0.155),
                row(1.64, wcap * 1.09, 0.175),
                row(1.71, wcap * 0.87, 0.152, ox=-0.045),
                row(1.738, wcap * 0.44, 0.079, ox=-0.064),
            ],
            "coat",
        )
        g.form(
            "contrast hatband",
            0,
            0.012,
            [row(1.601, wcap, 0.164), row(1.635, wcap * 1.045, 0.166)],
            "lining",
        )
        if style == "foldcap":
            g.plate(
                "turned up pointed bill",
                [
                    (-0.160, -0.096, 1.623),
                    (-0.088, -0.206, 1.599),
                    (0.118, -0.215, 1.606),
                    (0.176, -0.096, 1.632),
                ],
                "coat",
                0.012,
            )
        g.oval(
            "brass cap button", (0.10, -0.132, 1.626), (0.023, 0.014, 0.022), "brass"
        )
    elif style == "kerchief":
        g.form(
            "block-printed wrap",
            0,
            0.017,
            [
                row(1.586, width, 0.147),
                row(1.63, width * 1.06, 0.173),
                row(1.692, width * 0.8, 0.149),
                row(1.717, width * 0.34, 0.08),
            ],
            "lining",
        )
        g.plate(
            "wrap ends",
            [
                (0.113, 0.083, 1.638),
                (0.192, 0.127, 1.659),
                (0.236, 0.13, 1.507),
                (0.173, 0.148, 1.555),
                (0.184, 0.144, 1.453),
                (0.123, 0.113, 1.522),
            ],
            "edge",
            0.015,
        )
    elif style == "hood":
        g.form(
            "lined hood",
            0,
            0.053,
            [
                row(1.582, width * 1.14, 0.143),
                row(1.659, width * 1.1, 0.174),
                row(1.731, width * 0.64, 0.134),
                row(1.749, 0.037, 0.062, oy=0.071),
            ],
            "coat",
        )
        for s in (-1, 1):
            g.plate(
                "long hood lappet",
                [
                    (s * 0.137, -0.079, 1.621),
                    (s * (width + 0.028), -0.001, 1.627),
                    (s * (width + 0.055), 0.013, 1.322),
                    (s * 0.153, -0.095, 1.278),
                    (s * 0.145, -0.095, 1.456),
                ],
                "lining",
                0.019,
            )
    elif style in ("tuft", "plume"):
        for j in range(3):
            x = -0.082 + j * 0.066
            g.plate(
                "plume of hair or feathers",
                [
                    (x - 0.044, -0.051, 1.637),
                    (x + 0.041, -0.094, 1.626),
                    (x + 0.09, 0.028, 1.72),
                    (x + 0.137, 0.06, 1.78 - j * 0.028),
                    (x + 0.028, 0.047, 1.717),
                ],
                "hairLight" if j == 2 else "hair",
                0.02,
            )
    elif style in ("bun", "braid"):
        g.oval("tied hair", (-0.082, 0.124, 1.645), (0.131, 0.096, 0.11), "hair")
        if style == "braid":
            for j in range(4):
                g.oval(
                    "plait",
                    (-0.145 - 0.008 * (j % 2), 0.084 - 0.023 * j, 1.574 - j * 0.075),
                    (0.062 - j * 0.005, 0.049, 0.061),
                    "hairLight" if j % 2 else "hair",
                )
            g.oval(
                "plait ribbon", (-0.151, 0.014, 1.341), (0.046, 0.041, 0.029), "edge"
            )


def tool(g, hand):
    x, y, z = hand
    kind = g.w.prop

    def loc(dx, dy, dz):
        return x + dx, y + dy, z + dz

    def shaft(label, points, radii, ink="wood", n=6):
        g.tube(label, [loc(*p) for p in points], radii, ink, n)

    def block(label, pt, half, ink):
        g.box(label, loc(*pt), half, ink)

    def oval(label, pt, rad, ink):
        g.oval(label, loc(*pt), rad, ink)

    def leaf(label, outline, ink):
        g.plate(label, [loc(*p) for p in outline], ink, 0.011)

    if kind in ("ledger", "map", "post", "sail", "slide"):
        width = 0.11 if kind != "map" else 0.149
        t = [
            (-width, -0.023, 0.012),
            (width, -0.023, 0.048),
            (width + 0.014, -0.040, 0.255),
            (-width + 0.015, -0.04, 0.208),
        ]
        leaf("document back", t, "hide" if kind == "ledger" else "lining")
        leaf(
            "painted paper",
            [(a * 0.85, b - 0.017, c * 0.86 + 0.019) for a, b, c in t],
            "glaze" if kind == "slide" else "linen",
        )
        for j in range(3):
            shaft(
                "inked notation",
                [
                    (-width * 0.64, -0.054, 0.072 + j * 0.041),
                    (width * (0.50 - 0.1 * j), -0.060, 0.098 + j * 0.041),
                ],
                [0.006, 0.005],
                "iron",
                4,
            )
        if kind in ("post", "sail"):
            shaft(
                "rolled top hem",
                [(-width, -0.047, 0.21), (width + 0.015, -0.048, 0.254)],
                [0.015, 0.015],
                "linen",
            )
    elif kind in ("graft", "bulb", "feather", "peg"):
        shaft(
            "cut stem",
            [(0, 0, -0.108), (0.009, -0.01, 0.11), (0.108, -0.012, 0.255)],
            [0.019, 0.014, 0.008],
        )
        if kind == "bulb":
            oval(
                "glass seed bulb", (0.053, -0.018, 0.176), (0.07, 0.045, 0.088), "brass"
            )
        elif kind == "peg":
            shaft(
                "fork of the peg",
                [(0.006, -0.01, 0.093), (-0.082, -0.01, 0.204)],
                [0.016, 0.01],
            )
        else:
            for j in range(3):
                s = 1 if j % 2 == 0 else -1
                h = 0.098 + j * 0.049
                leaf(
                    "plume vane" if kind == "feather" else "pear leaf",
                    [
                        (0.015 + j * 0.028, -0.016, h),
                        (0.019 + s * 0.075 + j * 0.025, -0.019, h + 0.016),
                        (0.02 + s * 0.086 + j * 0.024, -0.022, h + 0.084),
                        (0.026 + j * 0.023, -0.024, h + 0.058),
                    ],
                    "linen" if kind == "feather" else ("coat" if j == 1 else "glaze"),
                )
    elif kind in (
        "sounding",
        "hammer",
        "ladle",
        "chisel",
        "staff",
        "spindle",
        "mitten",
    ):
        h = 0.46 if kind == "staff" else 0.17
        shaft(
            "turned handle",
            [(-0.012, 0, -0.15 if kind != "staff" else -0.95), (0.018, -0.014, h)],
            [0.019, 0.022],
        )
        if kind == "hammer":
            block("iron mallet", (0.025, -0.015, h), (0.094, 0.045, 0.046), "iron")
            block("hammer poll", (0.108, -0.015, h), (0.014, 0.05, 0.052), "brass")
        elif kind == "chisel":
            leaf(
                "mason blade",
                [
                    (-0.026, -0.023, h),
                    (0.064, -0.023, h + 0.01),
                    (0.052, -0.023, h + 0.071),
                    (-0.009, -0.023, h + 0.068),
                ],
                "iron",
            )
        elif kind in ("sounding", "ladle"):
            oval(
                "cupped spoon",
                (0.014, -0.015, h + 0.051),
                (0.067, 0.026, 0.076),
                "iron" if kind == "sounding" else "wood",
            )
            oval(
                "spoon hollow",
                (0.014, -0.043, h + 0.054),
                (0.045, 0.006, 0.049),
                "boots",
            )
        elif kind == "mitten":
            oval(
                "knit mitten", (0.026, -0.02, h + 0.04), (0.056, 0.037, 0.082), "lining"
            )
            oval(
                "mitten thumb",
                (0.082, -0.02, h + 0.018),
                (0.027, 0.032, 0.042),
                "lining",
            )
        elif kind == "spindle":
            oval("whorl", (0.018, -0.014, h - 0.025), (0.077, 0.067, 0.027), "lining")
        else:
            g.loop(
                "hiking staff ring",
                loc(0.018, -0.014, h + 0.036),
                0.038,
                0.04,
                0.008,
                "brass",
            )
    elif kind in ("wheel", "lens", "rope", "fan"):
        cx, cy, cz = loc(0.02, -0.027, 0.11)
        if kind == "fan":
            for j in range(5):
                t = (j - 2) * 0.34
                leaf(
                    "wing fan",
                    [
                        (0.0, -0.033, 0.005),
                        (
                            0.16 * math.sin(t - 0.18),
                            -0.045,
                            0.018 + 0.16 * math.cos(t - 0.18),
                        ),
                        (0.182 * math.sin(t), -0.04, 0.018 + 0.182 * math.cos(t)),
                        (
                            0.16 * math.sin(t + 0.18),
                            -0.045,
                            0.018 + 0.16 * math.cos(t + 0.18),
                        ),
                    ],
                    "edge" if j % 2 == 0 else "lining",
                )
        else:
            for j in range(3 if kind == "rope" else 1):
                g.loop(
                    "counting line" if kind == "rope" else "round frame",
                    (cx, cy - j * 0.007, cz - j * 0.01),
                    0.079,
                    0.105 if kind == "rope" else 0.078,
                    0.009 if kind == "rope" else 0.016,
                    "hide" if kind == "rope" else "brass",
                )
            if kind == "wheel":
                for i in range(3):
                    a = i * math.pi / 3
                    g.tube(
                        "wheel spoke",
                        [
                            (cx + 0.068 * math.cos(a), cy, cz + 0.068 * math.sin(a)),
                            (cx - 0.068 * math.cos(a), cy, cz - 0.068 * math.sin(a)),
                        ],
                        [0.008, 0.008],
                        "wood",
                        4,
                    )
            if kind == "lens":
                g.oval("blue lens", (cx, cy, cz), (0.065, 0.016, 0.066), "glaze")
    elif kind in ("lantern", "cup", "kettle", "stamp", "horn"):
        if kind == "horn":
            shaft(
                "listening horn",
                [
                    (0, 0, -0.048),
                    (0.02, 0, 0.082),
                    (0.047, -0.02, 0.162),
                    (0.130, -0.026, 0.199),
                ],
                [0.016, 0.026, 0.041, 0.074],
                "brass",
                8,
            )
        elif kind == "stamp":
            shaft(
                "seal handle",
                [(0.013, -0.019, 0.015), (0.013, -0.019, 0.121)],
                [0.027, 0.022],
                "wood",
                8,
            )
            oval("seal base", (0.013, -0.019, 0.019), (0.082, 0.053, 0.023), "brass")
            oval("seal pommel", (0.013, -0.019, 0.13), (0.033, 0.028, 0.038), "hide")
        else:
            base = -0.125 if kind == "lantern" else 0.025
            g.form(
                "hollow vessel",
                x,
                y - 0.019,
                [
                    row(z + base, 0.045, 0.039),
                    row(z + base + 0.026, 0.067, 0.064),
                    row(z + base + 0.128, 0.067, 0.064),
                    row(z + base + 0.147, 0.052, 0.05),
                ],
                "glaze" if kind == "lantern" else "iron",
            )
            g.form(
                "rim",
                x,
                y - 0.019,
                [
                    row(z + base + 0.127, 0.07, 0.067),
                    row(z + base + 0.145, 0.072, 0.068),
                ],
                "brass",
            )
            g.loop("bail", loc(0, -0.02, base + 0.151), 0.054, 0.06, 0.009, "brass")
            if kind == "lantern":
                for s in (-1, 1):
                    shaft(
                        "lantern rail",
                        [
                            (s * 0.05, -0.05, base + 0.015),
                            (s * 0.05, -0.05, base + 0.137),
                        ],
                        [0.008] * 2,
                        "brass",
                        4,
                    )
    elif kind == "puppet":
        shaft(
            "marionette cross", [(-0.10, 0, 0.102), (0.095, 0, 0.102)], [0.012, 0.012]
        )
        for s in (-1, 1):
            shaft(
                "puppet string",
                [(s * 0.08, 0, 0.105), (s * 0.042, -0.012, -0.062)],
                [0.004] * 2,
                "linen",
                4,
            )
        oval("puppet head", (0, -0.013, -0.047), (0.036, 0.03, 0.038), "wood")
        oval("puppet waistcoat", (0, -0.013, -0.125), (0.045, 0.025, 0.054), "lining")
        for s in (-1, 1):
            shaft(
                "puppet boot",
                [(s * 0.016, 0, -0.147), (s * 0.027, -0.015, -0.203)],
                [0.014, 0.012],
                "wood",
            )
    else:
        raise ValueError(kind)


def sculpt(design, index):
    g = Carving(design, index)
    grip = costume(g)
    head(g)
    tool(g, grip)
    outerwear(g)
    finish_pose(g)
    return g
