"""Metric modeling primitives, local +Z up and the front toward -Y."""

from math import cos, sin, tau

import bpy
from mathutils import Vector
from studio import link, rgb


class Model:
    def __init__(self, group):
        self.group = group

    def finish(self, obj, color):
        if color:
            name = "Clay " + color
            mat = bpy.data.materials.get(name)
            if mat is None:
                mat = bpy.data.materials.new(name)
                mat.use_nodes = True
                mat.diffuse_color = (*rgb("#" + color), 1)
                shader = mat.node_tree.nodes["Principled BSDF"]
                shader.inputs["Base Color"].default_value = mat.diffuse_color
                shader.inputs["Roughness"].default_value = 0.58
                shader.inputs["Specular IOR Level"].default_value = 0.32
                if color in ("C4D2D3", "769092"):
                    shader.inputs["Metallic"].default_value = 0.72
                    shader.inputs["Roughness"].default_value = 0.27
            obj.data.materials.append(mat)
        return obj

    def mesh(self, name, verts, faces, at, color, smooth=True):
        data = bpy.data.meshes.new(name)
        data.from_pydata(verts, [], faces)
        data.update()
        if smooth:
            for f in data.polygons:
                f.use_smooth = True
        return self.finish(link(self.group, name, data, at), color)

    def box(self, name, at, size, color, bevel=0.012):
        x, y, z = (v / 2 for v in size)
        verts = [
            (a, b, c) for c in (-z, z) for a, b in [(-x, -y), (x, -y), (x, y), (-x, y)]
        ]
        faces = [(3, 2, 1, 0), (4, 5, 6, 7)] + [
            (i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)
        ]
        obj = self.mesh(name, verts, faces, at, color, False)
        if bevel:
            mod = obj.modifiers.new("Radius", "BEVEL")
            mod.width = min(bevel, min(x, y, z) * 0.97)
            mod.segments = 4
            mod.harden_normals = True
            obj.modifiers.new("Normals", "WEIGHTED_NORMAL")
        return obj

    def lathe(self, name, at, rings, color, n=32):
        # Rings are height, x radius, optional y radius and local y shift.
        verts = []
        for z, x, *rest in rings:
            y = rest[0] if rest else x
            dy = rest[1] if len(rest) > 1 else 0
            verts += [
                (x * cos(tau * i / n), dy + y * sin(tau * i / n), z) for i in range(n)
            ]
        faces = []
        for j in range(len(rings) - 1):
            for i in range(n):
                a, b = j * n + i, j * n + (i + 1) % n
                faces.append((a, b, b + n, a + n))
        end = len(verts)
        faces.extend([tuple(reversed(range(n))), tuple(range(end - n, end))])
        obj = self.mesh(name, verts, faces, at, color)
        for poly in list(obj.data.polygons)[-2:]:
            poly.use_smooth = False
        return obj

    def ball(self, name, at, radii, color, n=20):
        x, y, z = radii
        rings = []
        for j in range(13):
            t = (j / 12 - 0.5) * 3.138
            rings.append((z * sin(t), x * cos(t), y * cos(t)))
        return self.lathe(name, at, rings, color, n)

    def cyl(self, name, at, r, h, color, edge=0.004, n=32):
        e = min(edge, r * 0.4, h * 0.4)
        z = h * 0.5
        return self.lathe(
            name,
            at,
            [
                (-z, r - e),
                (-z + 0.3 * e, r - 0.3 * e),
                (-z + e, r),
                (z - e, r),
                (z - 0.3 * e, r - 0.3 * e),
                (z, r - e),
            ],
            color,
            n,
        )

    def rod(self, name, a, b, r, color):
        start, end = Vector(a), Vector(b)
        d = end - start
        obj = self.cyl(name, (start + end) * 0.5, r, d.length, color, n=16)
        obj.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
        return obj

    def curve(self, name, points, r, color, weights=None):
        data = bpy.data.curves.new(name, "CURVE")
        data.dimensions = "3D"
        data.resolution_u = 6
        data.bevel_depth = r
        data.bevel_resolution = 3
        data.use_fill_caps = True
        path = data.splines.new("BEZIER")
        path.bezier_points.add(len(points) - 1)
        for i, (p, v) in enumerate(zip(path.bezier_points, points)):
            p.co = v
            p.handle_left_type = p.handle_right_type = "AUTO"
            p.radius = weights[i] if weights else 1
        return self.finish(link(self.group, name, data, (0, 0, 0)), color)

    def ring(self, name, at, r, t, color):
        x, y, z = at
        obj = self.curve(
            name,
            [
                (x + r * cos(tau * i / 12), y + r * sin(tau * i / 12), z)
                for i in range(12)
            ],
            t,
            color,
        )
        obj.data.splines[0].use_cyclic_u = True
        return obj

    def instance(self, source, name, at, scale=1, yaw=0):
        obj = link(self.group, name, None, at)
        obj.instance_type = "COLLECTION"
        obj.instance_collection = source
        obj.rotation_euler.z = yaw
        obj.scale = (scale,) * 3
        return obj
