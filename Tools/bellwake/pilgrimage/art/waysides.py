"""The four places where each district kept its own account of the flood."""

from math import cos, sin, tau
from sites import hull, lantern, wheel

# Front edge of each exhibit, in the same field coordinates as the workshops.
POINTS = ((-17, 52), (11, -106), (-142, 126), (120, -133))
NOTES = {
    "coast": [
        (
            "Keel on the Meadow",
            "The blue cut in this keel sits well above the wildflowers. The sea left this boat here. Nobody dragged it up.",
        ),
        (
            "Floodstaff",
            "The small notch below the red band reads 'Pip standing on Dad’s shoulders'. Someone has since cut a taller one.",
        ),
        (
            "The Dry Sail",
            "In the hem, a sailmaker has stitched seven names in the shape of waves. The last name is stitched in a different hand.",
        ),
        (
            "The Waiting Lamps",
            "One lamp faces inland. When the harbour was dark, its keeper watched for families coming down from the fields.",
        ),
    ],
    "wood": [
        (
            "The Barrow Stage",
            "The wheels still bear two shades of mud. The stage gave one performance on each bank and never charged either audience.",
        ),
        (
            "The Hollow Trunk",
            "Inside the dead tree, a living whip grows around a bent key. Above it someone scratched 'The forest keeps one too'.",
        ),
        (
            "The Moth Screens",
            "A torn square was mended with green wool. Mara left a fingertip-wide gap for the moth that always flew late.",
        ),
        (
            "Wheel Without Water",
            "The axle has a child's height marks cut into it. For one winter the mill stood still long enough to be a home.",
        ),
    ],
    "glass": [
        (
            "The Settling Jars",
            "Each jar holds a different layer from one bucket of floodwater. The top layer is clear enough to catch your reflection.",
        ),
        (
            "The Unstruck Bell",
            "The casting has no clapper. A maker's note reads 'The night crew deserves one thing that stays quiet'.",
        ),
        (
            "Orchard of Shards",
            "Against the light, the green shards carry faint thumbprints. Each belonged to a different lamp maker.",
        ),
        (
            "The Sun Table",
            "A brass line points to where the washhouse used to stand. A second, newer line points to its door today.",
        ),
    ],
    "snow": [
        (
            "The Empty Sledge",
            "Two front runners, three sets of bootprints on the footboard. The last passenger stood all the way home.",
        ),
        (
            "The Measuring Spire",
            "The highest winter mark is far above the writing. A watchkeeper had to stand on the snow itself to cut it.",
        ),
        (
            "The Mitten Line",
            "A red mitten hangs higher than all the rest. The note inside says 'When you reach this hook, take somebody smaller along'.",
        ),
        (
            "Window of Six Stars",
            "Five panes have a star cut into them. The sixth has a small round hole where you can look through and supply your own.",
        ),
    ],
}


def exhibit(s, r, n):
    palette = ("stonework", "bark", "clay", "pillar")
    stone = palette[r]
    if n == 0:
        if r == 0:
            hull(s)
        elif r in (1, 3):
            for side in (-1, 1):
                if r == 1:
                    for x in (-2.6, 2.6):
                        wheel(s, x, 1.05, side * 1.6, 0.96)
                else:
                    s.rod(
                        (-3.65, 0.15, side * 1.55),
                        (3.2, 0.15, side * 1.55),
                        0.17,
                        "door",
                    )
                    s.rod(
                        (3.2, 0.15, side * 1.55),
                        (4.25, 1.09, side * 1.55),
                        0.16,
                        "door",
                    )
            s.block("deck", (0, 1.1, 0), (7, 0.45, 3.2), "door")
            for x in (-3, 3):
                s.rod((x, 1.3, -1.25), (x, 5, -1.25), 0.16, stone)
            s.cloth(
                [(-3, 5, -1.25), (3, 5, -1.25), (2.6, 2.9, -1.65), (-2.8, 3.15, -1.65)],
                "fabric",
            )
        else:
            for j in range(4):
                x = (j - 1.5) * 1.75
                s.hoops(
                    [
                        (0.65, 0, "clay"),
                        (0.83, 0.35, "signal"),
                        (0.68, 1.45 + j * 0.22, "window"),
                        (0.46, 1.65 + j * 0.22, "metal"),
                    ],
                    x,
                    0,
                    8,
                )
    elif n == 1:
        if r == 2:
            for x in (-2.7, 2.7):
                s.pole((x, -0.1, 0), (x, 6.4, 0), 0.37, 0.25, "pillar", 7, True)
            s.rod((-3, 6.25, 0), (3, 6.25, 0), 0.33, "bark")
            s.hoops(
                [
                    (2.2, 1.7, "metal"),
                    (1.78, 2.10, "carving"),
                    (1.35, 4.45, "metal"),
                    (0.38, 5.3, "trim"),
                ],
                0,
                0,
                14,
            )
            s.rod((0, 5.1, 0), (0, 6.2, 0), 0.19, "metal")
        else:
            for j in range(3):
                x = (j - 1) * 1.5
                h = (4.7, 8.2, 5.8)[j]
                s.pole(
                    (x, -0.25, 0),
                    (x + 0.25, h, 0),
                    0.59 if r == 1 else 0.41,
                    0.28,
                    stone,
                    7,
                    True,
                )
                for y in range(1, int(h)):
                    s.block(
                        "tide notch",
                        (x, y, 0.35),
                        (0.9 if y % 2 == 0 else 0.6, 0.11, 0.16),
                        "trim",
                        False,
                    )
            if r == 1:
                s.pole((0.05, 3.8, 0), (1.9, 7.3, 0), 0.33, 0.14, "bark")
                s.pole((1.9, 7.3, 0), (1.6, 8.9, 0), 1.55, 0.18, "canopy")
    elif n == 2:
        for x in (-4, 4):
            s.pole((x, -0.35, 0), (x, 5.4, 0), 0.23, 0.13, "bark", 8, True)
        s.rod((-4.1, 5.05, 0), (4.1, 5.05, 0), 0.10, "reed")
        for j in range(5):
            x = -3.55 + j * 1.43
            low = 2.3 + 0.39 * (j % 3)
            ink = ("fabric", "reed", "signal", "light")[r]
            s.cloth(
                [
                    (x, 5.04, 0),
                    (x + 1.28, 5.04, 0.04),
                    (x + 1.11, low + 0.28, 0.32),
                    (x + 0.15, low, 0.28),
                ],
                ink,
            )
    else:
        s.drum((0, 0.25, 0), 2.35, 0.65, stone, 9, True)
        if r in (0, 3):
            for j in range(6):
                a = tau * j / 6
                x = 1.85 * cos(a)
                z = 1.85 * sin(a)
                h = 2.2 + j * 0.36
                s.pole((x, 0.23, z), (x, h, z), 0.15, 0.11, "metal", 7, True)
                lantern(s, x, h + 0.43, z)
        else:
            s.pole((0, 0.4, 0), (0, 3.35, 0), 0.49, 0.31, stone, 8, True)
            wheel(s, 0, 3.35, 0, 2.55)
            if r == 2:
                s.rod((-1.55, 2.32, 0.15), (1.55, 4.38, 0.15), 0.19, "light")
    # A low lectern gives the optional testimony a visible place in the world.
    s.pole((0, -0.2, 3.6), (0, 1.22, 3.6), 0.18, 0.14, "pillar", 8, True)
    s.block("open register", (0, 1.24, 3.6), (1.38, 0.15, 0.62), "trim", False)
