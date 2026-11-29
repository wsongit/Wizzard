"""Tavi’s night-watch counter. All dimensions are metres, in the market awning’s frame."""

import math

from atelier import batches, block, geometry, lathe, shaft
from mathutils import Matrix


def dress(x, y, floor, heading):
    # Leave the existing counter's square collision core in place. The narrow
    # drum supports the overhanging roof, with the customer side facing the lane.
    start = len(batches["Set"])
    block("Watch counter plinth", (0, 0, 0.10), (0.88, 0.80, 0.20), "Wood")
    block("Solid wax locker", (0, 0, 0.71), (0.86, 0.78, 1.05), "Wood")
    for z in (0.28, 0.96):
        block("Locker hoop", (0, 0, z), (0.88, 0.80, 0.049), "BellMetal")
    block("Thick worktop", (0, 0, 1.27), (1.14, 0.96, 0.14), "Wood")
    block("Drip lip", (0, -0.470, 1.323), (1.10, 0.035, 0.038), "Brass")
    for xx in (-0.385, 0.385):
        block("Roof upright", (xx, 0.30, 1.84), (0.110, 0.12, 1.55), "Wood")
        shaft("Curved canopy brace", (xx, 0.30, 2.10), (xx, -0.39, 2.59), 0.052, 0.041, "Wood", 6)

    # The roof has a dipped ridge, turned-up ends and a hem cut in broad scallops.
    # Reuse the blue-green woven sailcloth and the existing brass binding.
    upper = [(-1.30, 2.91, 3.38), (-0.83, 2.75, 3.23), (0, 2.61, 3.17), (0.83, 2.75, 3.23), (1.30, 2.91, 3.38)]
    for side in (-1, 1):
        course = [
            (u, v, z)
            for u, eave, ridge in upper
            for v, z in ((0, ridge), (side * 0.45, (ridge + eave) * 0.5 - 0.045), (side * 0.85, eave))
        ]
        faces = [(3 * i + j, 3 * i + 3 + j, 3 * i + 4 + j, 3 * i + 1 + j) for i in range(4) for j in range(2)]
        geometry("Waxed canopy slope", course, faces if side == 1 else [a[::-1] for a in faces], "SeaCloth")
        for i in range(4):
            a, e, _ = upper[i]
            b, f, _ = upper[i + 1]
            v = side * 0.85
            corners = [
                (a, v, e),
                (b, v, f),
                (b, v, f - 0.09),
                ((a + b) * 0.5, v, (e + f) * 0.5 - 0.19),
                (a, v, e - 0.09),
            ]
            geometry("Copper scalloped hem", corners, [tuple(range(5))], "Brass")
            shaft("Canopy eave braid", (a, v, e), (b, v, f), 0.025, 0.025, "Brass", 5)
    for a, b in zip(upper, upper[1:]):
        shaft("Bent roof ridge", (a[0], 0, a[2]), (b[0], 0, b[2]), 0.058, 0.052, "Wood", 6)
    for side in (-1, 1):
        shaft(
            "Raised copper roof horn", (side * 1.22, 0, 3.32), (side * 1.34, 0, 3.55), 0.06, 0.012, "Brass", 6
        )
    # A lantern cut from horn hangs from one iron loop. Its narrow mullions
    # frame an existing emissive material that reads from the street.
    lx, ly = -0.83, -0.62
    shaft("Lamp chain", (lx, ly, 2.20), (lx, ly, 2.77), 0.016, 0.015, "BellMetal", 5)
    lathe("Cut horn lantern", lx, ly, 2.0, [(0.07, 0), (0.16, 0.05), (0.16, 0.32), (0.09, 0.37)], "Amber", 6)
    lathe("Repousse lantern hood", lx, ly, 2.32, [(0.19, 0), (0.16, 0.055), (0.053, 0.13)], "BellMetal", 6)
    lathe("Blackened lantern pan", lx, ly, 1.96, [(0.06, 0), (0.175, 0.057), (0.173, 0.10)], "BellMetal", 6)
    for n in range(6):
        a = n * math.tau / 6
        xx = lx + 0.16 * math.cos(a)
        yy = ly + 0.16 * math.sin(a)
        shaft("Horn lantern leading", (xx, yy, 2.03), (xx, yy, 2.36), 0.011, 0.011, "BellMetal", 4)

    # One of the four watch shifts has already claimed its token.
    block("Register backboard", (0, 0.295, 1.87), (0.82, 0.065, 0.70), "Wood")
    block("Register brass cap", (0, 0.254, 2.21), (0.88, 0.045, 0.044), "Brass")
    for i in range(4):
        xx = (i - 1.5) * 0.18
        shaft("Tally hook", (xx, 0.261, 2.06), (xx, 0.224, 2.10), 0.016, 0.013, "Brass", 5)
        if i == 2:
            continue
        shaft("Shift tally cord", (xx, 0.227, 2.075), (xx, 0.216, 1.972), 0.011, 0.011, "FlaxCord", 5)
        texture = ("SeaGlass", "Brass", "Wood", "Amber")[i]
        points = [
            (xx + u, 0.196, v + 1.892)
            for u, v in [
                (-0.062, 0.029),
                (-0.04, 0.087),
                (0.024, 0.089),
                (0.065, 0.029),
                (0.045, -0.059),
                (0, -0.086),
                (-0.047, -0.052),
            ]
        ]
        geometry("Stamped watch token", points, [tuple(reversed(range(7)))], texture)
    # A crescent and a wick on the locker mark the night shift at footpath distance.
    crescent = [
        (-0.22, 0.82),
        (-0.15, 0.89),
        (-0.04, 0.91),
        (-0.105, 0.85),
        (-0.13, 0.77),
        (-0.09, 0.68),
        (0.00, 0.63),
        (0.105, 0.64),
        (0.18, 0.69),
        (0.152, 0.605),
        (0.045, 0.54),
        (-0.083, 0.548),
        (-0.194, 0.623),
        (-0.237, 0.729),
    ]
    geometry(
        "Hammered crescent",
        [(u, -0.398, v) for u, v in crescent],
        [tuple(reversed(range(len(crescent))))],
        "Brass",
    )
    geometry(
        "Locker taper flame",
        [
            (0.035, -0.4, 0.684),
            (0.075, -0.4, 0.733),
            (0.068, -0.4, 0.801),
            (0.04, -0.4, 0.856),
            (0.037, -0.4, 0.804),
            (0.008, -0.4, 0.763),
            (0.006, -0.4, 0.717),
        ],
        [tuple(range(7))],
        "Amber",
    )
    # A glazed reservoir catches drips from a cluster of much-reused candles.
    # Irregular notch heights, wax collars and quiet, offset flames carry the age.
    lathe(
        "Lipped wax crock",
        0.18,
        -0.12,
        1.34,
        [(0.18, 0), (0.208, 0.06), (0.216, 0.16), (0.235, 0.19), (0.225, 0.215), (0.17, 0.21)],
        "VerdigrisSheet",
        10,
    )
    lathe("Settled beeswax", 0.18, -0.12, 1.34, [(0.186, 0.208), (0.17, 0.217)], "HousePlaster", 10)
    for angle, length in [(-1.44, 0.12), (-1.12, 0.06), (-1.86, 0.071)]:
        xx, yy = 0.18 + 0.224 * math.cos(angle), -0.12 + 0.224 * math.sin(angle)
        shaft("Wax over the lip", (xx, yy, 1.55), (xx, yy, 1.55 - length), 0.021, 0.010, "HousePlaster", 5)
    for xx, yy, h, r in [(0.16, -0.12, 0.34, 0.066), (0.25, -0.055, 0.21, 0.043), (0.095, -0.037, 0.11, 0.050)]:
        top = 1.553 + h
        lathe(
            "Pooled candle stub",
            xx,
            yy,
            1.553,
            [(r * 1.14, 0), (r, 0.032), (r * 0.95, h - 0.019), (r * 1.06, h)],
            "HousePlaster",
            8,
        )
        for dx, dy, length in [(0, -0.94, 0.056), (-0.74, -0.57, 0.040)]:
            shaft(
                "Spilled wax bead",
                (xx + r * dx, yy + r * dy, top - 0.008),
                (xx + r * dx, yy + r * dy, top - length),
                0.017,
                0.008,
                "HousePlaster",
                5,
            )
        shaft(
            "Charred candlewick",
            (xx, yy, top - 0.006),
            (xx + 0.004, yy, top + 0.040),
            0.012,
            0.008,
            "BellMetal",
            5,
        )
        if h > 0.13:
            pts = [
                (
                    xx + r * 0.40 * math.cos(t * math.tau / 5),
                    yy + r * 0.40 * math.sin(t * math.tau / 5),
                    top + 0.045,
                )
                for t in range(5)
            ]
            pts += [(xx, yy, top + 0.013), (xx + 0.015, yy + 0.004, top + 0.125)]
            geometry(
                "Small candle flame",
                pts,
                [(5, (t + 1) % 5, t) for t in range(5)] + [(6, t, (t + 1) % 5) for t in range(5)],
                "Amber",
            )

    # A rack at the front holds a notched tally board with four dressed cuts.
    block("Wax tally board", (-0.282, -0.259, 1.393), (0.31, 0.253, 0.065), "Wood")
    for i in range(4):
        xx = -0.384 + 0.061 * i
        shaft("Tally notch", (xx, -0.334, 1.429), (xx + 0.017, -0.214, 1.429), 0.010, 0.009, "Brass", 4)
    turn = Matrix.Translation((x, y, floor)) @ Matrix.Rotation(math.radians(heading), 4, "Z")
    for obj in batches["Set"][start:]:
        obj.data.transform(turn)
