"""Bakehouse and lamp keeper's rooms. Blender coordinates look into the room along +Y."""

import math


def silhouette(mesh, name, x, y, z, outline, depth, paint):
    """Carve an outline in the XZ plane, with shallow side walls."""
    n = len(outline)
    points = [(x + dx, y + dy, z + dz) for dy in (0, depth) for dx, dz in outline]
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(outline, outline[1:] + outline[:1]))
    if area < 0:
        return silhouette(mesh, name, x, y, z, outline[::-1], depth, paint)
    faces = [tuple(range(n)), tuple(reversed(range(n, 2 * n)))]
    faces += [(i, i + n, n + (i + 1) % n, (i + 1) % n) for i in range(n)]
    return mesh(name, points, faces, paint)


def turn(mesh, name, x, y, z, profile, paint, n=10, aspect=1, top_picture=False):
    pts = [
        (x + r * math.cos(i * math.tau / n), y + r * aspect * math.sin(i * math.tau / n), z + h)
        for r, h in profile
        for i in range(n)
    ]
    faces = [tuple(reversed(range(n))), tuple(range(len(pts) - n, len(pts)))]
    for j in range(len(profile) - 1):
        for i in range(n):
            k = j * n
            a = (i + 1) % n
            faces.append((k + i, k + a, k + n + a, k + n + i))
    return mesh(name, pts, faces, paint, top_picture)


def crock(mesh, x, y, z, s):
    profile = [
        (r * s, h * s)
        for r, h in (
            (0.12, 0),
            (0.15, 0.03),
            (0.283, 0.17),
            (0.29, 0.197),
            (0.258, 0.204),
            (0.23, 0.14),
            (0.122, 0.063),
        )
    ]
    turn(mesh, "Walker's share · glazed bowl", x, y, z, profile, "crockglaze", 12)
    turn(mesh, "Dark barley broth", x, y, z, [(0.224 * s, 0.149 * s), (0.222 * s, 0.152 * s)], "RyeCrust", 12)
    for dx, dy in ((-0.05, 0.03), (0.07, -0.05)):
        turn(
            mesh,
            "Floating bread heel",
            x + dx * s,
            y + dy * s,
            z + 0.153 * s,
            [(0.036 * s, 0), (0.030 * s, 0.013 * s)],
            "MillCanvas",
            6,
        )


def bakehouse(mesh, box, table):
    # The oven and flue stay in the former oven footprint. The new mouth has a
    # solid rear wall directly behind its open arch and a continuous hearth shelf.
    x, y = -2.72, 0.945
    box("Oven foot", x, y + 0.80, 0.32, 2.14, 1.60, 0.64, "Masonry")
    box("Sandstone hearthstone", x, y + 0.78, 0.704, 2.14, 1.56, 0.13, "SpringStone")
    box("Solid insulated back", x, y + 1.029, 1.24, 2.02, 1.10, 0.94, "ovenclay")
    for side in (-1, 1):
        box("Oven shoulder", x + side * 0.778, y + 0.787, 1.28, 0.526, 1.55, 1.06, "ovenclay")
    arch = []
    for i in range(10):
        a = i * math.pi / 9
        arch.append((0.51 * math.cos(a), 0.743 + 0.281 + 0.51 * math.sin(a)))
    inner = [(-0.51, 0.743), (0.51, 0.743), *arch]
    silhouette(mesh, "Glow behind the throat", x, y + 0.255, 0, inner, 0.13, "bankedcoals")
    # Each hand-cut voussoir has a true inner face visible behind the hearthstone.
    for i in range(9):
        a = i * math.pi / 9
        b = (i + 1) * math.pi / 9
        z0 = 1.024
        points = [
            (r * math.cos(t), z0 + r * math.sin(t)) for r, t in ((0.51, a), (0.717, a), (0.717, b), (0.51, b))
        ]
        silhouette(
            mesh,
            "Kiln arch · key" if i == 4 else "Kiln arch · wedge",
            x,
            y + 0.012,
            0,
            points,
            0.58,
            "SpringStone" if i % 3 == 1 else "ovenclay",
        )
    for side in (-1, 1):
        box("Brick springer", x + side * 0.614, y + 0.294, 0.888, 0.204, 0.564, 0.279, "ovenclay")
    box("Black oven sole", x, y + 0.165, 0.756, 1.00, 0.28, 0.025, "TarredOak")
    for i in range(7):
        xx = x + (i - 3) * 0.127
        yy = y + 0.123 + (i % 2) * 0.044
        turn(
            mesh,
            "Peeping ember",
            xx,
            yy,
            0.768,
            [(0.073, 0), (0.079, 0.038), (0.048, 0.065)],
            "Amber" if i in (1, 4) else "bankedcoals",
            6,
            0.70,
        )
    silhouette(
        mesh,
        "Tapering kiln hood",
        x,
        y + 0.323,
        0,
        [(-1.036, 1.76), (1.036, 1.76), (0.82, 1.99), (0.45, 2.20), (-0.45, 2.20), (-0.82, 1.99)],
        1.11,
        "ovenclay",
    )
    box("Flue collar", x, y + 0.862, 2.24, 0.94, 0.80, 0.14, "Masonry")
    box("Smoke-dark chimney", x, y + 0.867, 2.72, 0.72, 0.65, 0.91, "ovenclay")

    # Peel and left-handed mitt hang from a rail on the masonry, off the lane.
    box("Hook rail", x, y + 0.012, 1.81, 1.88, 0.086, 0.092, "TarredOak")
    for dx in (-0.86, 0.82):
        box("Bent hook", x + dx, y - 0.048, 1.80, 0.052, 0.106, 0.08, "Brass")
    outline = [
        (-0.038, 0),
        (-0.038, -0.39),
        (-0.132, -0.50),
        (-0.136, -0.72),
        (-0.1, -0.77),
        (0.105, -0.77),
        (0.132, -0.71),
        (0.13, -0.51),
        (0.036, -0.39),
        (0.036, 0),
    ]
    silhouette(mesh, "Baker's peel", x - 0.86, y - 0.079, 1.81, outline, 0.043, "Wood")
    mitten = [
        (-0.084, 0),
        (0.07, 0),
        (0.074, -0.104),
        (0.137, -0.154),
        (0.133, -0.203),
        (0.092, -0.208),
        (0.055, -0.168),
        (0.061, -0.273),
        (0.021, -0.318),
        (-0.057, -0.318),
        (-0.10, -0.263),
        (-0.101, -0.147),
    ]
    silhouette(mesh, "Patched peel mitt", x + 0.82, y - 0.08, 1.81, mitten, 0.055, "ovenmitt")
    table(2.53, 0.28)
    box("Floured bread board", 2.66, 0.30, 0.963, 1.18, 0.58, 0.046, "Wood")
    for xx, yy, r, length in ((2.35, 0.30, 0.147, 1.83), (2.73, 0.36, 0.174, 1.28), (3.06, 0.21, 0.127, 1.32)):
        turn(
            mesh,
            "Scored overnight loaf",
            xx,
            yy,
            0.988,
            [(r * 0.85, 0), (r, r * 0.22), (r * 0.88, r * 0.54), (r * 0.54, r * 0.73), (r * 0.20, r * 0.80)],
            "nightcrust",
            10,
            length,
            True,
        )
    crock(mesh, 1.96, 0.27, 0.941, 0.89)


def glass_half(obj, mirror):
    # Both pictures have an inset pixel at their shared edge for mip filtering.
    values = obj.data.uv_layers.active.data
    left, right = min(data.uv.x for data in values), max(data.uv.x for data in values)
    start = 0.52 if mirror else 0
    for data in values:
        data.uv.x = left + (right - left) * start + (data.uv.x - left) * 0.48


def watchhouse(mesh, box, table):
    # The three lamp states show how a watch changes shift: empty hook, dark
    # spare, burning lamp. A reflector faces the room's entrance.
    box("Dark lamp press", -2.61, 2.82, 0.666, 2.10, 0.74, 1.32, "TarredOak")
    box("Press top", -2.61, 2.82, 1.33, 2.23, 0.79, 0.13, "Wood")
    for dx in (-0.96, 0.96):
        box("Freestanding lamp rack", -2.61 + dx, 2.96, 1.97, 0.099, 0.13, 1.24, "Wood")
    box("Lamps' lintel", -2.61, 2.96, 2.535, 2.09, 0.13, 0.15, "Wood")
    for i, (x, state) in enumerate([(-3.30, "watchglass"), (-2.65, None), (-1.98, "bottle")]):
        box("Suspension pin", x, 2.86, 2.46, 0.075, 0.17, 0.101, "Brass")
        if state is None:
            continue
        box("Forged chain", x, 2.83, 2.35, 0.023, 0.025, 0.17, "BellMetal")
        turn(
            mesh, "Chased copper top", x, 2.83, 2.153, [(0.174, 0), (0.146, 0.067), (0.043, 0.133)], "Brass", 8
        )
        pane = turn(
            mesh,
            "Bottled lamp flame" if i == 0 else "Spare glass lamp",
            x,
            2.83,
            1.79,
            [(0.09, 0), (0.136, 0.056), (0.145, 0.315), (0.136, 0.363)],
            state,
            8,
        )
        if state == "watchglass":
            glass_half(pane, False)
        turn(
            mesh,
            "Cast oil reservoir",
            x,
            2.83,
            1.73,
            [(0.084, 0), (0.164, 0.04), (0.148, 0.103)],
            "BellMetal",
            8,
        )
        for dx in (-0.116, 0.116):
            box("Wire guard", x + dx, 2.733, 1.981, 0.018, 0.021, 0.33, "Brass")
    # The empty tray sits directly below the absent lamp.
    turn(
        mesh,
        "Collecting tray",
        -2.65,
        2.77,
        1.398,
        [(0.162, 0), (0.234, 0.039), (0.22, 0.055), (0.13, 0.033)],
        "crockglaze",
        10,
    )
    table(2.63, 0.31)
    box("Folded polishing flannel", 2.19, 0.31, 0.967, 0.39, 0.30, 0.045, "ovenmitt")
    x, y = 2.83, 0.34
    turn(
        mesh,
        "Weighted reflector foot",
        x,
        y,
        0.94,
        [(0.26, 0), (0.248, 0.05), (0.12, 0.081), (0.071, 0.14)],
        "BellMetal",
        10,
    )
    turn(
        mesh,
        "Collared brass spindle",
        x,
        y,
        1.07,
        [(0.058, 0), (0.048, 0.28), (0.098, 0.31), (0.072, 0.37)],
        "Brass",
        8,
    )
    ring = [(0.414 * math.cos(t * math.tau / 12), 0.414 * math.sin(t * math.tau / 12)) for t in range(12)]
    silhouette(mesh, "Signal mirror's frame", x, y - 0.12, 1.81, ring, 0.128, "Brass")
    glass = [(0.347 * math.cos(t * math.tau / 12), 0.347 * math.sin(t * math.tau / 12)) for t in range(12)]
    face = silhouette(mesh, "Tin reflector", x, y - 0.128, 1.81, glass, 0.009, "watchglass")
    glass_half(face, True)
