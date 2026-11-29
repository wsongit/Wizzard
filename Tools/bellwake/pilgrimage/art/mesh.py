"""Small Blender mesh builder for metric Bellwake chambers. Public coordinates are X, up Y, Z."""

import math
from collections import defaultdict

import bpy
from atlas import texel
from mathutils import Vector


def xyz(v):
    return Vector((v[0], -v[2], v[1]))


def game(v):
    return (v.x, v.z, -v.y)


class Workshop:
    def __init__(self, scene, region):
        self.scene = scene
        self.region = region
        self.frame = 0
        self.groups = defaultdict(list)
        self.group = "Architecture"
        self.solid = []

    def turn(self, p):
        x, y, z = p
        ang = self.frame * math.pi / 2
        c, s = round(math.cos(ang)), round(math.sin(ang))
        return (c * x + s * z, y, -s * x + c * z)

    def face(self, points, ink, normal=None):
        vv = [Vector(p) for p in points]
        cross = (vv[1] - vv[0]).cross(vv[2] - vv[0])
        if cross.length < 1e-7:
            return
        if normal is not None and cross.dot(Vector(normal)) < 0:
            vv.reverse()
            cross.negate()
        # Face-local UVs keep long timbers, risers and murals upright in every orientation.
        axis = max(range(3), key=lambda i: abs(cross[i]))
        if axis == 1:
            coords = [(p.x, -p.z if cross.y > 0 else p.z) for p in vv]
        elif axis == 2:
            coords = [(p.x if cross.z > 0 else -p.x, p.y) for p in vv]
        else:
            coords = [(-p.z if cross.x > 0 else p.z, p.y) for p in vv]
        amin, bmin = map(min, zip(*coords))
        amax, bmax = map(max, zip(*coords))
        tex = [
            texel(
                self.region,
                ink,
                (u - amin) / max(amax - amin, 0.0001),
                (v - bmin) / max(bmax - bmin, 0.0001),
            )
            for u, v in coords
        ]
        verts = [self.turn(v) for v in vv]
        norm = Vector(self.turn(cross.normalized()))
        self.groups[self.group].append((verts, tex, norm, ink))

    def box(self, name, p, size, ink, solid=True):
        x, y, z = p
        w, h, d = [a / 2 for a in size]
        if solid:
            self.block(p, size)
        v = [
            (x + a * w, y + b * h, z + c * d)
            for a, b, c in [
                (-1, -1, -1),
                (1, -1, -1),
                (1, 1, -1),
                (-1, 1, -1),
                (-1, -1, 1),
                (1, -1, 1),
                (1, 1, 1),
                (-1, 1, 1),
            ]
        ]
        for ids, n in [
            ((0, 1, 2, 3), (0, 0, -1)),
            ((4, 5, 6, 7), (0, 0, 1)),
            ((1, 5, 6, 2), (1, 0, 0)),
            ((4, 0, 3, 7), (-1, 0, 0)),
            ((3, 2, 6, 7), (0, 1, 0)),
            ((4, 5, 1, 0), (0, -1, 0)),
        ]:
            self.face([v[i] for i in ids], ink, n)

    def block(self, p, size):
        x, y, z = p
        w, h, d = [a / 2 for a in size]
        vs = [
            self.turn((x + a * w, y + b * h, z + c * d))
            for a, b, c in [
                (-1, -1, -1),
                (1, -1, -1),
                (1, 1, -1),
                (-1, 1, -1),
                (-1, -1, 1),
                (1, -1, 1),
                (1, 1, 1),
                (-1, 1, 1),
            ]
        ]
        for ids in [
            (3, 2, 1, 0),
            (4, 5, 6, 7),
            (2, 6, 5, 1),
            (0, 4, 7, 3),
            (7, 6, 2, 3),
            (0, 1, 5, 4),
        ]:
            # Convert to outward triangles using centre; order is independent of axis rotation.
            pts = [Vector(vs[i]) for i in ids]
            if (pts[1] - pts[0]).cross(pts[2] - pts[0]).dot(
                pts[0] - Vector(self.turn(p))
            ) < 0:
                pts.reverse()
            self.solid.append(tuple(map(tuple, pts)))

    def stem(self, name, start, end, r0, r1, ink, sides=8, solid=False):
        a, b = Vector(start), Vector(end)
        axis = (b - a).normalized()
        if (b - a).length < 0.001:
            return
        u = axis.cross(
            Vector((0, 0, 1)) if abs(axis.z) < 0.8 else Vector((1, 0, 0))
        ).normalized()
        v = axis.cross(u)
        rings = [
            [
                p
                + radius
                * (
                    u * math.cos(j * math.tau / sides)
                    + v * math.sin(j * math.tau / sides)
                )
                for j in range(sides)
            ]
            for p, radius in [(a, r0), (b, r1)]
        ]
        for j in range(sides):
            k = (j + 1) % sides
            pts = [rings[0][j], rings[0][k], rings[1][k], rings[1][j]]
            self.face(pts, ink, pts[0] - a)
            if solid:
                self.solid.append(tuple(self.turn(q) for q in pts))
        self.face(rings[0], ink, -axis)
        self.face(rings[1], ink, axis)
        if solid:
            self.solid.extend(
                [
                    tuple(self.turn(q) for q in reversed(rings[0])),
                    tuple(self.turn(q) for q in rings[1]),
                ]
            )

    def disk(self, name, x, y, z, r, h, ink, n=12, solid=False):
        self.stem(name, (x, y - h / 2, z), (x, y + h / 2, z), r, r, ink, n, solid)

    def prism(self, outline, depth, ink):
        # Extrude an XY profile into the wall. The last cap faces the room.
        front = depth[1]
        back = depth[0]
        a = [(x, y, back) for x, y in outline]
        b = [(x, y, front) for x, y in outline]
        self.face(a, ink, (0, 0, -1))
        self.face(b, ink, (0, 0, 1))
        for i in range(len(a)):
            j = (i + 1) % len(a)
            self.face([a[i], a[j], b[j], b[i]], ink)

    def ring(self, x, y, z, rx, ry, thick, ink, n=14):
        last = None
        for j in range(n + 1):
            a = j * math.tau / n
            now = (x + rx * math.cos(a), y + ry * math.sin(a), z)
            if last is not None:
                self.stem("Forged hoop", last, now, thick, thick, ink, 5)
            last = now

    def arch(self, x, z, r, y, thick, depth, ink, n=9):
        for i in range(n):
            a = math.pi * i / n
            b = math.pi * (i + 1) / n
            q = [
                (x + t * math.cos(ang), y + t * math.sin(ang))
                for ang, t in [(a, r), (a, r + thick), (b, r + thick), (b, r)]
            ]
            self.prism(q, (z - depth * 0.5, z + depth * 0.5), ink)

    def bake(self, material):
        for label, faces in self.groups.items():
            m = bpy.data.meshes.new(label)
            verts = []
            polys = []
            uvs = []
            colors = []
            for pts, uv, n, ink in faces:
                i = len(verts)
                verts.extend(xyz(p) for p in pts)
                polys.append(tuple(range(i, i + len(pts))))
                uvs.extend(uv)
                illum = min(0.99, 0.77 + 0.125 * n.y + 0.065 * n.x + 0.042 * n.z)
                for x, y, z in pts:
                    ao = min(
                        1.0,
                        0.86
                        + 0.015 * min(5, y)
                        + 0.05 * max(0, 1 - (abs(x) + abs(z)) / 20),
                    )
                    if label == "Single walkable ground":
                        # Handheld-era games bake contact and directional shadows into the
                        # surface. The field can render its entire ground in one material.
                        shade = 0.0
                        for sx, sz, radius, length in self.field_shadows:
                            dx = x - sx
                            dz = z - sz
                            if (
                                abs(dx) > radius * 3 + length
                                or abs(dz) > radius * 3 + length
                            ):
                                continue
                            # Sun is southwest, leaving an elliptical shadow to the northeast.
                            along = (dx - dz) * 0.7071 - length * 0.48
                            across = (dx + dz) * 0.7071
                            f = (along / (radius + length * 0.50)) ** 2 + (
                                across / max(0.48, radius)
                            ) ** 2
                            shade = max(shade, max(0, 1 - f) * 0.53)
                        ao = (1 - shade) * (
                            0.935
                            + 0.042 * math.sin(x * 0.18 + z * 0.09)
                            + 0.021 * math.cos(z * 0.21 - x * 0.07)
                        )
                    colors.append(
                        max(0.52, illum * ao)
                        if ink not in ("light", "window", "sky")
                        else 0.99
                    )
            m.from_pydata(verts, [], polys)
            m.materials.append(material)
            layer = m.uv_layers.new(name="Painting")
            paint = m.color_attributes.new(
                name="Candlelight", type="FLOAT_COLOR", domain="CORNER"
            )
            # Allocating another CustomData layer may relocate the existing UV layer.
            layer = m.uv_layers["Painting"]
            for loop in m.loops:
                idx = loop.vertex_index
                layer.data[loop.index].uv = uvs[idx]
                light = colors[idx]
                paint.data[loop.index].color = (light, light, light, 1)
            obj = bpy.data.objects.new(label, m)
            self.scene.collection.objects.link(obj)

    def export(self, name, out, *, include_collision=True):
        import json

        verts = {}
        pos = []
        uv = []
        light = []
        indices = []
        for obj in self.scene.objects:
            if obj.type != "MESH":
                continue
            m = obj.data
            m.calc_loop_triangles()
            colors = m.color_attributes["Candlelight"].data
            uvs = m.uv_layers["Painting"].data
            for tri in m.loop_triangles:
                for i in tri.loops:
                    v = (
                        *game(m.vertices[m.loops[i].vertex_index].co),
                        *uvs[i].uv,
                        colors[i].color[0],
                    )
                    key = tuple(round(k, 5) for k in v)
                    if key not in verts:
                        verts[key] = len(verts)
                        pos.extend(key[:3])
                        uv.extend(key[3:5])
                        light.append(key[5])
                    indices.append(verts[key])
        payload = {"pos": pos, "uv": uv, "light": light, "indices": indices}
        if include_collision:
            cv = {}
            cp = []
            ci = []
            for poly in self.solid:
                ids = []
                for p in poly:
                    key = tuple(round(k, 5) for k in p)
                    if key not in cv:
                        cv[key] = len(cv)
                        cp.extend(key)
                    ids.append(cv[key])
                for j in range(1, len(ids) - 1):
                    ci.extend((ids[0], ids[j], ids[j + 1]))
            payload["collision"] = {"pos": cp, "indices": ci}
        (out / (name + ".json")).write_text(
            json.dumps(payload, separators=(",", ":")) + "\n"
        )
        print(
            name,
            len(indices) // 3,
            "rendered triangles,",
            len(ci) // 3 if include_collision else 0,
            "collision triangles",
            flush=True,
        )
