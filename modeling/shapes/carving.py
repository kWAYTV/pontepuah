"""A solid whose surface is cut along outlines, so that glass, lights and gaps are part of it and never float."""
from math import cos, pi, sin

import bmesh
import bpy
from mathutils import Vector

from shapes.model import Model
from shapes.outlines import edges

SIDE, FRONT, REAR, TOP = "side", "front", "rear", "top"
FACING = 0.2
SMOOTHED = 0.06
_VIEWS = {
    SIDE: (lambda p: (p.x, p.z), lambda u, v: (u, 0, v), lambda n: abs(n.y)),
    FRONT: (lambda p: (p.y, p.z), lambda u, v: (0, u, v), lambda n: n.x),
    REAR: (lambda p: (p.y, p.z), lambda u, v: (0, u, v), lambda n: -n.x),
    TOP: (lambda p: (p.x, p.y), lambda u, v: (u, v, 0), lambda n: n.z),
}


class Carving:
    """`skin` is a (mesh name, colour) pair, and so is every other surface drawn on it."""

    def __init__(self, model, skin):
        self.skins = [skin]
        self.shape = bmesh.new()
        for points, _ in model.faces:
            self.shape.faces.new([self.shape.verts.new(point) for point in points])
        self._weld()
        bmesh.ops.recalc_face_normals(self.shape, faces=self.shape.faces)

    def _weld(self):
        bmesh.ops.remove_doubles(self.shape, verts=self.shape.verts, dist=0.0004)
        bmesh.ops.dissolve_degenerate(self.shape, edges=self.shape.edges, dist=0.0004)
        self.shape.normal_update()

    def _index(self, skin):
        if skin not in self.skins:
            self.skins.append(skin)
        return self.skins.index(skin)

    def draw(self, view, outline, skin, mirrored=False, over=None, reach=None):
        """Gives the skin to what an outline covers when seen from a side.

        `over` limits it to one existing skin, and `reach` to points of the solid that satisfy a condition.
        """
        flat, solid, facing = _VIEWS[view]
        look = Vector(solid(1, 1)).cross(Vector(solid(1, -1))).normalized()
        low = [min(p[i] for p in outline) - 0.001 for i in (0, 1)]
        high = [max(p[i] for p in outline) + 0.001 for i in (0, 1)]
        layer = self.shape.faces.layers.int.get("drawing") or self.shape.faces.layers.int.new("drawing")

        def overlaps(face, low, high):
            points = [flat(v.co) for v in face.verts]
            return all(min(p[i] for p in points) < high[i] and max(p[i] for p in points) > low[i] for i in (0, 1))

        wanted = None if over is None else self._index(over)
        for face in self.shape.faces:
            open_to_change = (wanted is None or face.material_index == wanted) and (
                reach is None or reach(face.calc_center_median())
            )
            face[layer] = int(open_to_change and facing(face.normal) > FACING and overlaps(face, low, high))

        for a, b in edges(outline):
            start, along = Vector(solid(*a)), Vector(solid(b[0] - a[0], b[1] - a[1]))
            if along.length < 1e-6:
                continue
            box_low = [min(a[i], b[i]) - 1e-4 for i in (0, 1)]
            box_high = [max(a[i], b[i]) + 1e-4 for i in (0, 1)]
            faces = [f for f in self.shape.faces if f[layer] and overlaps(f, box_low, box_high)]
            geometry = {item for f in faces for item in (f, *f.edges, *f.verts)}
            bmesh.ops.bisect_plane(
                self.shape, geom=list(geometry), dist=1e-5, plane_co=start, plane_no=along.cross(look).normalized()
            )
        index = self._index(skin)
        for face in self.shape.faces:
            if face[layer] and _contains(outline, flat(face.calc_center_median())):
                face.material_index = index
        self.shape.normal_update()
        if mirrored:
            across = (lambda p: (p[0], -p[1])) if view == TOP else (lambda p: (-p[0], p[1]))
            self.draw(view, [across(p) for p in reversed(outline)], skin, over=over, reach=reach)

    def line(self, view, points, skin, width=0.008, **options):
        """A thin gap along a path."""
        for a, b in zip(points, points[1:]):
            along = Vector((b[0] - a[0], b[1] - a[1])).normalized() * width / 2
            across = Vector((-along.y, along.x))
            ends = [Vector(a) - along - across, Vector(b) + along - across, Vector(b) + along + across, Vector(a) - along + across]
            self.draw(view, [tuple(p) for p in ends], skin, **options)

    def sink(self, skin, depth, edge=None):
        """Pushes a surface inwards, leaving a step around it."""
        index, wall = self._index(skin), self._index(edge or skin)
        faces = [face for face in self.shape.faces if face.material_index == index]
        if not faces:
            return
        rim = {edge for face in faces for edge in face.edges if sum(f.material_index == index for f in edge.link_faces) == 1}
        made = bmesh.ops.extrude_face_region(self.shape, geom=faces, use_keep_orig=False)["geom"]
        moved = [face for face in made if isinstance(face, bmesh.types.BMFace)]
        slopes = {}
        for face in moved:
            for vert in face.verts:
                slopes[vert] = slopes.get(vert, Vector()) + face.normal * face.calc_area()
        for vert, slope in slopes.items():
            vert.co -= slope.normalized() * depth
        for edge in rim:
            for face in edge.link_faces if edge.is_valid else ():
                if any(vert in slopes for vert in face.verts) and face not in moved:
                    face.material_index = wall
        bmesh.ops.delete(self.shape, geom=[face for face in faces if face.is_valid and face not in moved], context="FACES")
        self.shape.normal_update()

    def bend(self, move):
        """Moves every point to `move(point)`."""
        for vert in self.shape.verts:
            vert.co = move(vert.co)
        self.shape.normal_update()

    def subtract(self, cutter, skin):
        """Removes a closed Model from the solid; the cut takes the skin."""
        index = self._index(skin)
        other = Carving(cutter, skin)
        for face in other.shape.faces:
            face.material_index = index
        for shape in (self.shape, other.shape):
            bmesh.ops.triangulate(shape, faces=shape.faces)
        solid, tool = _object("solid", self.shape), _object("tool", other.shape)
        for slot in range(len(self.skins)):
            material = bpy.data.materials.get(f"skin {slot}") or bpy.data.materials.new(f"skin {slot}")
            solid.data.materials.append(material)
            tool.data.materials.append(material)
        cut = solid.modifiers.new("cut", "BOOLEAN")
        cut.object, cut.operation, cut.solver = tool, "DIFFERENCE", "EXACT"
        self._read(solid)
        for used in (solid, tool):
            bpy.data.objects.remove(used)
        self._weld()

    def _read(self, item):
        evaluated = item.evaluated_get(bpy.context.evaluated_depsgraph_get())
        mesh = evaluated.to_mesh()
        self.shape = bmesh.new()
        self.shape.from_mesh(mesh)
        evaluated.to_mesh_clear()

    def pour(self, meshes):
        """Adds the surfaces to the models they belong to."""
        torn = sum(len(edge.link_faces) != 2 for edge in self.shape.edges)
        if torn:
            print("TORN", torn, "edges in a carving that should be closed")
        bmesh.ops.dissolve_limit(
            self.shape, angle_limit=SMOOTHED, verts=self.shape.verts, edges=self.shape.edges, delimit={"MATERIAL"}
        )
        for face in self.shape.faces:
            name, color = self.skins[face.material_index]
            meshes.setdefault(name, Model()).face([vert.co.copy() for vert in face.verts], color)
        self.shape.free()


def _object(name, shape):
    mesh = bpy.data.meshes.new(name)
    shape.to_mesh(mesh)
    shape.free()
    made = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(made)
    bpy.context.view_layer.update()
    return made


def _contains(outline, point):
    u, v = point
    inside = False
    for a, b in edges(outline):
        if (a[1] > v) != (b[1] > v) and u < (b[0] - a[0]) * (v - a[1]) / (b[1] - a[1]) + a[0]:
            inside = not inside
    return inside


def rounded(outline, radius, steps=2):
    """The outline with its corners cut round."""
    made = []
    for before, corner, after in zip([outline[-1], *outline[:-1]], outline, [*outline[1:], outline[0]]):
        corner = Vector(corner)
        back, on = Vector(before) - corner, Vector(after) - corner
        reach = min(radius, back.length * 0.45, on.length * 0.45)
        start, end = corner + back.normalized() * reach, corner + on.normalized() * reach
        for i in range(steps + 1):
            t = i / steps
            made.append(tuple((1 - t) ** 2 * start + 2 * t * (1 - t) * corner + t * t * end))
    return made


def rod(model, middle, radius, half, sides=20, color=(0, 0, 0)):
    """A closed cylinder lying across the vehicle, for cutting wheel arches."""
    x, y, z = middle
    ring = [(x + radius * cos(2 * pi * i / sides), z + radius * sin(2 * pi * i / sides)) for i in range(sides)]
    near, far = [(u, y - half, v) for u, v in ring], [(u, y + half, v) for u, v in ring]
    for (a, b), (c, d) in zip(edges(near), edges(far)):
        model.face([a, b, d, c], color)
    model.face(near, color)
    model.face(far[::-1], color)
