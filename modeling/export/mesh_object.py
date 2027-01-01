"""Turns a Model into a Blender object with vertex colours and sharp corners."""
from math import radians

import bmesh
import bpy
from mathutils import noise

SHARPEST_SMOOTH_ANGLE = radians(38)
COLOR_LAYER = "Color"


def mesh_object(name, model, weathered):
    mesh = bpy.data.meshes.new(name)
    shape = bmesh.new()
    layer = shape.loops.layers.float_color.new(COLOR_LAYER)
    for points, color in model.faces:
        face = shape.faces.new([shape.verts.new(point) for point in points])
        face.smooth = True
        tints = [color] * len(points) if isinstance(color[0], (int, float)) else color
        for loop, tint in zip(face.loops, tints):
            loop[layer] = (*tint, 1)

    bmesh.ops.remove_doubles(shape, verts=shape.verts, dist=0.0005)
    bmesh.ops.triangulate(shape, faces=shape.faces)
    shape.normal_update()
    for edge in shape.edges:
        edge.smooth = len(edge.link_faces) == 2 and edge.calc_face_angle(0) < SHARPEST_SMOOTH_ANGLE
    if weathered:
        _weather(shape, layer)

    shape.to_mesh(mesh)
    shape.free()
    mesh.color_attributes.active_color = mesh.color_attributes[COLOR_LAYER]
    mesh.materials.append(_material())
    made = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(made)
    return made


def _weather(shape, layer):
    """Darkens the foot of walls and undersides, and breaks up flat colour."""
    for face in shape.faces:
        shelter = 0.72 if face.normal.z < -0.3 else 1
        for loop in face.loops:
            position = loop.vert.co
            grounded = min(1, max(0, (position.z + 0.5) / 3))
            patch = 1 + 0.09 * noise.noise(position * 0.21) + 0.05 * noise.noise(position * 1.3)
            light = (0.7 + 0.3 * grounded) * patch * shelter
            loop[layer] = (*(min(1, channel * light) for channel in loop[layer][:3]), 1)


def _material():
    name = "surface"
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    material = bpy.data.materials.new(name)
    material.use_nodes = True
    material.use_backface_culling = True
    nodes, links = material.node_tree.nodes, material.node_tree.links
    surface = next(node for node in nodes if node.type == "BSDF_PRINCIPLED")
    surface.inputs["Roughness"].default_value = 0.85
    surface.inputs["Metallic"].default_value = 0
    colors = nodes.new("ShaderNodeVertexColor")
    colors.layer_name = COLOR_LAYER
    links.new(colors.outputs["Color"], surface.inputs["Base Color"])
    return material
