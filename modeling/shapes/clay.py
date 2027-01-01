"""Statues: overlapping volumes are melted into one skin, as if modelled in clay, and then simplified."""
import bmesh
import bpy
from mathutils import noise
from mathutils.bvhtree import BVHTree

from shapes.model import Model


def melt(model, clay, grain, triangles, soften=2, roughness=0.0, rough_size=0.1, scale=1.0):
    """Adds the volumes of `clay` to a model as a single surface. `grain` is the size of the smallest detail, before scaling."""
    parts, colors = _shape(clay)
    nearest = BVHTree.FromBMesh(parts)
    item = _object(parts)
    remesh = item.modifiers.new("melt", "REMESH")
    remesh.mode, remesh.voxel_size = "VOXEL", grain
    smooth = item.modifiers.new("soften", "SMOOTH")
    smooth.factor, smooth.iterations = 0.5, soften
    skin = _evaluated(item)
    if roughness:
        skin.normal_update()
        moves = [(vert, vert.normal * roughness * noise.fractal(vert.co / rough_size, 1.0, 2.0, 3)) for vert in skin.verts]
        for vert, move in moves:
            vert.co += move
    made = _object(skin)
    count = sum(len(face.vertices) - 2 for face in made.data.polygons)
    simplify = made.modifiers.new("simplify", "DECIMATE")
    simplify.ratio = min(1, triangles / count)
    skin = _evaluated(made)
    for face in skin.faces:
        _, _, index, _ = nearest.find_nearest(face.calc_center_median())
        model.face([vert.co * scale for vert in face.verts], colors[index])
    skin.free()


def _shape(clay):
    shape, colors = bmesh.new(), []
    for points, color in clay.faces:
        shape.faces.new([shape.verts.new(point) for point in points])
        colors.append(color)
    shape.faces.ensure_lookup_table()
    return shape, colors


def _object(shape):
    bmesh.ops.remove_doubles(shape, verts=shape.verts, dist=0.00005)
    mesh = bpy.data.meshes.new("clay")
    shape.to_mesh(mesh)
    shape.free()
    made = bpy.data.objects.new("clay", mesh)
    bpy.context.collection.objects.link(made)
    bpy.context.view_layer.update()
    return made


def _evaluated(item):
    evaluated = item.evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh = evaluated.to_mesh()
    shape = bmesh.new()
    shape.from_mesh(mesh)
    evaluated.to_mesh_clear()
    bpy.data.objects.remove(item)
    return shape


def lump():
    """An empty piece of clay."""
    return Model()
