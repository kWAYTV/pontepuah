"""Turns a Mural into a Blender object that carries its picture."""
import bpy


def mural_object(name, mural):
    points = [point for corners, _ in mural.faces for point in corners]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(points, [], [list(range(i, i + 4)) for i in range(0, len(points), 4)])
    layer = mesh.uv_layers.new(name="picture")
    for loop, place in zip(layer.data, (place for _, places in mural.faces for place in places)):
        loop.uv = place
    mesh.materials.append(_material(name, mural.picture))
    made = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(made)
    return made


def _material(name, picture):
    material = bpy.data.materials.new(name)
    material.use_nodes = True
    nodes, links = material.node_tree.nodes, material.node_tree.links
    surface = next(node for node in nodes if node.type == "BSDF_PRINCIPLED")
    image = nodes.new("ShaderNodeTexImage")
    image.image = bpy.data.images.load(str(picture))
    links.new(image.outputs["Color"], surface.inputs["Base Color"])
    return material
