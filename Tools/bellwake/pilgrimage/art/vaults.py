"""Sixteen traversable multi-level expedition vaults with authored ramps and separate collision."""

import json
import sys
from math import ceil, hypot
from pathlib import Path

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from atlas import DEST, REGIONS, ROOT
from fields import material
from mesh import Workshop
from sites import Site, lantern, wheel


class Vault:
    def __init__(self, w, r, v):
        self.w = w
        self.region = r
        self.plan = v
        self.platforms = []

    def heights(self, x, z):
        ys = [0.0]
        for x0, x1, z0, z1, h in self.platforms:
            if x0 - 0.001 <= x <= x1 + 0.001 and z0 - 0.001 <= z <= z1 + 0.001:
                ys.append(h(x, z))
        return max(ys)

    def block(self, x0, x1, z0, z1, y0, y1, ink):
        self.w.box(
            "Masonry",
            (0.5 * (x0 + x1), 0.5 * (y0 + y1), 0.5 * (z0 + z1)),
            (x1 - x0, y1 - y0, z1 - z0),
            ink,
            True,
        )

    def walk(
        self,
        x0,
        x1,
        z0,
        z1,
        h,
        thickness=0.46,
        tiles="floor",
        edge="stonework",
        filled=False,
    ):
        """A closed deck/ramp. The same four corners define authored and collision walk planes."""
        w = self.w
        if isinstance(h, (float, int)):
            base = h
            h = lambda x, z: base
        self.platforms.append((x0, x1, z0, z1, h))
        up = [(x, h(x, z), z) for x, z in [(x0, z0), (x0, z1), (x1, z1), (x1, z0)]]
        down = [(x, (-0.17 if filled else y - thickness), z) for x, y, z in up]
        w.solid.extend((up, list(reversed(down))))
        w.face(down, "roof", (0, -1, 0))
        for j in range(4):
            k = (j + 1) % 4
            out = (
                (up[j][0] + up[k][0]) / 2 - (x0 + x1) / 2,
                0,
                (up[j][2] + up[k][2]) / 2 - (z0 + z1) / 2,
            )
            side = [up[j], down[j], down[k], up[k]]
            normal = (Vector(side[1]) - Vector(side[0])).cross(
                Vector(side[2]) - Vector(side[0])
            )
            if normal.dot(Vector(out)) < 0:
                side.reverse()
            w.solid.append(side)
            long = max(1, ceil(hypot(up[j][0] - up[k][0], up[j][2] - up[k][2]) / 3.0))
            for p in range(long):
                q = []
                for t, aa, bb in [
                    (p / long, up[j], up[k]),
                    (p / long, down[j], down[k]),
                    ((p + 1) / long, down[j], down[k]),
                    ((p + 1) / long, up[j], up[k]),
                ]:
                    q.append(tuple(a + (b - a) * t for a, b in zip(aa, bb)))
                w.face(q, edge, out)
        nx = max(1, ceil((x1 - x0) / 3.3))
        nz = max(1, ceil((z1 - z0) / 3.3))
        for j in range(nz):
            for i in range(nx):
                coords = [
                    (x0 + (i + a) * (x1 - x0) / nx, z0 + (j + b) * (z1 - z0) / nz)
                    for a, b in ((0, 0), (0, 1), (1, 1), (1, 0))
                ]
                paint = tiles if not callable(tiles) else tiles(i, j, nx, nz)
                w.face([(x, h(x, z), z) for x, z in coords], paint, (0, 1, 0))

    def pier(self, x, z, h, rad=0.70):
        self.w.stem(
            "Pier", (x, -0.13, z), (x, h, z), rad * 1.13, rad, "pillar", 8, True
        )
        self.w.disk("Capital", x, h - 0.19, z, rad * 1.39, 0.38, "metal", 8, True)

    def handrail(self, x0, z0, x1, z1, y0, y1):
        w = self.w
        steps = max(1, ceil(hypot(x1 - x0, z1 - z0) / 2.75))
        for j in range(steps + 1):
            t = j / steps
            x = x0 + (x1 - x0) * t
            z = z0 + (z1 - z0) * t
            y = y0 + (y1 - y0) * t
            w.box("Gallery post", (x, y + 0.51, z), (0.19, 1.02, 0.19), "pillar", True)
        for h in (0.48, 0.98):
            w.stem(
                "Rail",
                (x0, y0 + h, z0),
                (x1, y1 + h, z1),
                0.077,
                0.077,
                "door",
                6,
                True,
            )

    def notes(self):
        # Four physically different circulation plans; none require a controller jump.
        w = self.w
        v = self.plan
        w.group = "Court underfoot"
        self.walk(
            -20.35,
            20.35,
            -20.35,
            20.35,
            0,
            0.34,
            lambda i, j, nx, nz: (
                "slate" if (abs(i - nx // 2) + abs(j - nz // 2) + v) % 4 else "floor"
            ),
        )
        if v == 0:
            # West and east ramps rise together to a bridge, north-south route passes below.
            h = 3.72
            low, hi = -9.5, -4.1
            w.group = "The sloping aqueduct"
            self.walk(-5.5, 5.5, low, hi, h, 0.48, "floor", "pillar")
            self.walk(
                -16.5, -5.5, low, hi, lambda x, z: h * (x + 16.5) / 11, filled=True
            )
            self.walk(5.5, 16.5, low, hi, lambda x, z: h * (16.5 - x) / 11, filled=True)
            for x in (-4.35, 4.35):
                for z in (low + 0.43, hi - 0.43):
                    self.pier(x, z, h - 0.43, 0.48)
            for z in (low + 0.19, hi - 0.19):
                self.handrail(-16.1, z, -5.5, z, 0.14, h)
                self.handrail(5.5, z, 16.1, z, h, 0.14)
                if z < low + 1 or z > hi - 1:
                    self.handrail(-5.45, z, 5.45, z, h, h)
            station = (0, h, -7.2)
        elif v == 1:
            # A retaining wall divides the lower sluice court from the east arcaded terrace.
            h = 4.28
            w.group = "The upper quay"
            self.walk(7, 20.25, -20.12, 20.12, h, 0.52, "floor", "wall", filled=True)
            for a, b in ((-12.8, -7.9), (8.4, 13.3)):
                self.walk(-6.5, 7, a, b, lambda x, z: h * (x + 6.5) / 13.5, filled=True)
                self.handrail(-6.05, a + 0.2, 7, a + 0.2, 0.14, h)
            for a, b in ((-17.3, -13.15), (-7.57, 8.0), (13.64, 17.1)):
                self.handrail(7.24, a, 7.24, b, h, h)
            for z in (-4, 4):
                self.pier(6.65, z, h + 0.14, 0.30)
            # A covered walk on the low bank with a completely closed horizontal soffit.
            self.walk(-16.3, -11.8, -7.35, 7.1, 3.25, 0.32, "roof", "pillar")
            for x in (-15.86, -12.25):
                for z in (-6.85, -1.70, 6.58):
                    self.pier(x, z, 3.04, 0.29)
            station = (13.3, h, -1.3)
        elif v == 2:
            # The upper cloister passes over a complete lower floor. Only stairs/ramps
            # between levels count as navigation, so two opposing inclined returns are provided.
            h = 3.45
            w.group = "The sunken cloister"
            self.walk(-20.25, 20.25, -20.25, -13, h)
            self.walk(-20.25, 20.25, 13, 20.25, h)
            self.walk(-20.25, -13, -13, 13, h)
            self.walk(13, 20.25, -13, 13, h)
            self.walk(
                -11.5, -6.3, 1.5, 13, lambda x, z: h * (z - 1.5) / 11.5, filled=True
            )
            self.walk(
                6.3, 11.5, -13, -1.5, lambda x, z: h * (-z - 1.5) / 11.5, filled=True
            )
            for x in (-17, 17):
                for z in (-15, -5, 5, 15):
                    self.pier(x, z, h - 0.43, 0.46)
            for z in (-17, 17):
                for x in (-6, 6):
                    self.pier(x, z, h - 0.43, 0.48)
            for z in (-13.22, 13.22):
                for a, b in (
                    [(-12.7, 5.9), (11.85, 12.7)]
                    if z < 0
                    else [(-12.7, -11.85), (-5.94, 12.7)]
                ):
                    self.handrail(a, z, b, z, h, h)
            for x in (-13.22, 13.22):
                self.handrail(x, -11.8, x, 11.8, h, h)
            self.handrail(-11.29, 1.83, -11.29, 12.91, 0.10, h)
            self.handrail(11.29, -12.91, 11.29, -1.83, h, 0.10)
            station = (0, 0, -1.9)
        else:
            # A switchback rising past a middle landing to a high engine loft.
            w.group = "Switchback gantries"
            mid = 2.61
            h = 5.18
            self.walk(
                -14.7,
                -9.1,
                -5.6,
                10.3,
                lambda x, z: mid * (10.3 - z) / 15.9,
                filled=True,
            )
            self.walk(-14.7, -8.3, -11.1, -5.6, mid)
            self.walk(
                -8.3, 5.8, -11.1, -5.6, lambda x, z: mid + (h - mid) * (x + 8.3) / 14.1
            )
            self.walk(5.8, 13.5, -11.1, -5.6, h)
            self.walk(
                8.3, 13.5, -5.6, 12.2, lambda x, z: h * (12.2 - z) / 17.8, filled=True
            )
            for x, z, top in (
                (-13.7, -10.2, mid),
                (-10.1, -6.4, mid),
                (-2.4, -10.3, 3.6),
                (5.3, -6.42, 4.99),
                (12.1, -10.2, h),
                (6.7, -6.46, h),
            ):
                self.pier(x, z, top - 0.44, 0.4)
            self.handrail(-14.44, -5.6, -14.44, 9.7, mid, 0.1)
            self.handrail(-14.4, -10.83, -8.3, -10.83, mid, mid)
            self.handrail(-8.3, -10.83, 5.8, -10.83, mid, h)
            self.handrail(5.8, -10.83, 13.11, -10.83, h, h)
            self.handrail(13.24, -5.6, 13.24, 11.9, h, 0.09)
            station = (9.6, h, -8.9)
        self.architecture()
        self.machine(*station)
        doors = [(0, -18.45), (18.45, 0), (0, 18.45), (-18.45, 0)]
        sx, sy, sz = station
        return {
            "span": 40.8,
            "doors": [[x, round(self.heights(x, z) + 0.055, 4), z] for x, z in doors],
            "station": [sx, round(sy + 1.12, 4), sz + 0.19],
            "stationFeet": [sx, round(sy + 0.055, 4), sz + 1.60],
        }

    def architecture(self):
        w = self.w
        r = self.region
        v = self.plan
        roof = 9.25 + (0.2, 1.25, 0.83, 1.85)[v]
        # Eight retaining walls physically close the chamber. The cut corners make room
        # for buttresses and the very deep clerestory reveals visible above the galleries.
        cut = (5.5, 4.3, 6.8, 5.2)[v]
        corners = [
            (-20 + cut, -20),
            (20 - cut, -20),
            (20, -20 + cut),
            (20, 20 - cut),
            (20 - cut, 20),
            (-20 + cut, 20),
            (-20, 20 - cut),
            (-20, -20 + cut),
        ]
        for j, (x, z) in enumerate(corners):
            xx, zz = corners[(j + 1) % len(corners)]
            dx, dz = xx - x, zz - z
            length = hypot(dx, dz)
            nx, nz = -dz / length, dx / length
            if nx * x + nz * z > 0:
                nx, nz = -nx, -nz
            w.group = "Vault walls"
            quad = [(x, -0.19, z), (xx, -0.19, zz), (xx, roof, zz), (x, roof, z)]
            if (Vector(quad[1]) - Vector(quad[0])).cross(
                Vector(quad[2]) - Vector(quad[0])
            ).dot(Vector((nx, 0, nz))) < 0:
                quad.reverse()
            w.solid.extend([quad, list(reversed(quad))])
            segments = ceil(length / 3.9)
            for k in range(segments):
                x0 = x + dx * k / segments
                x1 = x + dx * (k + 1) / segments
                z0 = z + dz * k / segments
                z1 = z + dz * (k + 1) / segments
                for ly in range(4):
                    y0 = ly * roof / 4
                    y1 = (ly + 1) * roof / 4
                    w.face(
                        [(x0, y0, z0), (x1, y0, z1), (x1, y1, z1), (x0, y1, z0)],
                        "crag" if ly == 0 else "wall",
                        (nx, 0, nz),
                    )
                if k % 2 == 0:
                    px = (x0 + x1) * 0.5
                    pz = (z0 + z1) * 0.5
                    if min(abs(px), abs(pz)) > 3.8:
                        w.stem(
                            "Moulded buttress",
                            (px + nx * 0.43, -0.12, pz + nz * 0.43),
                            (px + nx * 0.43, roof - 0.65, pz + nz * 0.43),
                            0.53,
                            0.36,
                            "pillar",
                            7,
                            True,
                        )
                top = [
                    (x0, roof - 0.89, z0),
                    (x1, roof - 0.89, z1),
                    (x1, roof - 0.51, z1),
                    (x0, roof - 0.51, z0),
                ]
                w.face(
                    [(a + 0.044 * nx, b, c + 0.044 * nz) for a, b, c in top],
                    "trim",
                    (nx, 0, nz),
                )
            # A shallow dome slopes towards a high, painted lantern. Eaves and lantern
            # are continuous even when seen from the mechanism on the upper deck.
            inner = (x * 0.24, roof + 3.35, z * 0.24)
            inner2 = (xx * 0.24, roof + 3.35, zz * 0.24)
            w.face([(x, roof, z), (xx, roof, zz), inner2, inner], "roof", (0, -1, 0))
            slope = [(x, roof, z), inner, inner2, (xx, roof, zz)]
            pane = [
                inner,
                inner2,
                (inner2[0], roof + 4.8, inner2[2]),
                (inner[0], roof + 4.8, inner[2]),
            ]
            w.solid.extend([slope, slope[::-1], pane, pane[::-1]])
            w.face(pane, "window", (nx, 0, nz))
            w.stem(
                "Roof rib",
                (x + nx * 0.20, roof - 0.36, z + nz * 0.20),
                inner,
                0.25,
                0.18,
                "bark" if r == 1 else "metal",
                8,
            )
        cap = [(x * 0.24, roof + 4.8, z * 0.24) for x, z in corners]
        w.face(cap, "carving", (0, -1, 0))
        w.solid.extend([cap, cap[::-1]])
        for i in range(4):
            w.frame = i
            ox, _, oz = w.turn((0, 0, -18.45))
            y = self.heights(ox, oz)
            w.group = "Entry arches"
            for hand in (-1, 1):
                w.box(
                    "Threshold jamb",
                    (hand * 1.55, y + 1.52, -19.72),
                    (0.45, 3.04, 0.52),
                    "pillar",
                )
                w.box(
                    "Impost block",
                    (hand * 1.55, y + 2.94, -19.71),
                    (0.66, 0.31, 0.73),
                    "metal",
                    False,
                )
            w.arch(0, -19.70, 1.35, y + 2.95, 0.42, 0.65, "stonework", 9)
            for hand in (-1, 1):
                w.box(
                    "Shuttered portal",
                    (hand * 0.62, y + 1.54, -19.75),
                    (1.22, 3.05, 0.38),
                    "door",
                )
                lantern(Site(w, 0, y, 0), hand * 2.37, 2.48, -19.45)
            if i == v % 4:
                w.ring(0, y + 5.28, -19.51, 1.35, 0.94, 0.12, "metal", 13)
        w.frame = 0

    def machine(self, x, y, z):
        w = self.w
        r = self.region
        v = self.plan
        w.group = "The operable mechanism"
        s = Site(w, x, y, z)
        s.drum((0, 0.16, 0), 0.85, 0.32, "stonework", 8, True)
        s.pole((0, 0.30, 0), (0, 0.77, 0), 0.57, 0.41, "pillar", 8, True)
        s.block("Mechanism plate", (0, 0.85, 0), (1.25, 0.20, 0.97), "metal")
        # Larger assemblies flank the control. Keep its desk and approach unobstructed.
        for hand in (-1, 1):
            xx = 2.14 * hand
            if r == 0:
                s.block("Winding frame", (xx, 0.54, -0.28), (0.44, 1.08, 0.66), "bark")
                wheel(s, xx, 1.38, -0.46, 0.76 + 0.13 * (v % 2))
            elif r == 1:
                for k in range(3):
                    px = xx - 0.39 + k * 0.35
                    h = 1.47 + 0.38 * ((k + v) % 3)
                    s.pole(
                        (px, 0.03, -0.52),
                        (px + 0.07, h, -0.43),
                        0.16,
                        0.12,
                        "bark",
                        7,
                        True,
                    )
                    s.drum((px + 0.07, h - 0.13, -0.43), 0.139, 0.10, "metal", 7)
            elif r == 2:
                s.drum((xx, 0.24, -0.32), 0.59, 0.47, "slate", 8, True)
                s.pole(
                    (xx, 0.48, -0.32),
                    (xx + 0.16, 1.75, -0.47),
                    0.42,
                    0.28,
                    "trim",
                    6,
                    True,
                )
                s.pole(
                    (xx + 0.16, 1.75, -0.47),
                    (xx + 0.22, 2.34, -0.50),
                    0.28,
                    0.025,
                    "light",
                    6,
                )
            else:
                s.rod((xx, 0.05, -0.42), (xx, 1.29, -0.42), 0.14, "metal", True)
                s.ring((xx, 1.85, -0.42), 0.65, 0.65, 0.08, "metal")
                s.rod((xx - 0.5, 1.51, -0.42), (xx + 0.5, 2.18, -0.42), 0.061, "trim")


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mat = material()
    manifest = {}
    for r, key in enumerate(REGIONS):
        for v in range(4):
            name = key + "Vault" + str(v)
            scene = bpy.context.scene if r == v == 0 else bpy.data.scenes.new(name)
            scene.name = name
            w = Workshop(scene, key)
            layout = Vault(w, r, v)
            manifest[name] = layout.notes()
            w.bake(mat)
            w.export(name, DEST)
    (DEST / "VaultSites.json").write_text(json.dumps(manifest, indent=2) + "\n")
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(
        filepath=str(ROOT / "Blender/PilgrimVaults.blend"), compress=True
    )


if __name__ == "__main__":
    main()
