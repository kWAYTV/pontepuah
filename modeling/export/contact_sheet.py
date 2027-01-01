"""Renders exported models from two sides: blender -b -P modeling/export/contact_sheet.py -- <folder> <model id> ..."""
import json
import sys
from math import cos, radians, sin
from pathlib import Path

import bpy
from mathutils import Vector

MODELS = Path(__file__).resolve().parents[2] / "public" / "models"
SIZE = 640
VIEWS = {"a": (-35, 14), "b": (145, 28)}


def main():
    folder, *models = sys.argv[sys.argv.index("--") + 1 :]
    for entry in models:
        name, _, turn = entry.partition("@")
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.gltf(filepath=str(MODELS / f"{name}.glb"))
        _show_vertex_colors()
        _place_wheels(name)
        _light()
        for view, (angle, height) in VIEWS.items():
            _shoot(angle + float(turn or 0), height, Path(folder) / f"{name}-{view}.png")


def _show_vertex_colors():
    for material in bpy.data.materials:
        nodes = material.node_tree.nodes
        surface = next(node for node in nodes if node.type == "BSDF_PRINCIPLED")
        material.node_tree.links.new(nodes.new("ShaderNodeVertexColor").outputs["Color"], surface.inputs["Base Color"])


def _place_wheels(name):
    """Shows the single wheel mesh at every axle."""
    specs = json.loads((MODELS.parents[1] / "modeling" / "catalog" / "vehicles.json").read_text())
    wheel = bpy.data.objects.get("wheel")
    if not wheel:
        return
    for x, up, side in specs[name]["wheels"]:
        copy = wheel.copy()
        copy.location = (x, -side, up)
        bpy.context.collection.objects.link(copy)
    bpy.data.objects.remove(wheel)


def _light():
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = scene.render.resolution_y = SIZE
    scene.render.film_transparent = True
    scene.view_settings.view_transform = "Standard"
    scene.world = bpy.data.worlds.new("sky")
    scene.world.use_nodes = True
    background = next(node for node in scene.world.node_tree.nodes if node.type == "BACKGROUND")
    background.inputs["Color"].default_value = (0.45, 0.6, 0.8, 1)
    background.inputs["Strength"].default_value = 0.55
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy = 3
    sun.rotation_euler = (radians(48), radians(12), radians(-60))
    scene.collection.objects.link(sun)


def _shoot(angle, height, path):
    corners = [item.matrix_world @ Vector(c) for item in bpy.data.objects if item.type == "MESH" for c in item.bound_box]
    low, high = (Vector([pick(c[axis] for c in corners) for axis in range(3)]) for pick in (min, max))
    middle, radius = (low + high) / 2, (high - low).length / 2
    direction = Vector((cos(radians(angle)) * cos(radians(height)), sin(radians(angle)) * cos(radians(height)), sin(radians(height))))
    camera = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
    camera.data.lens = 60
    camera.data.clip_end = 5000
    camera.location = middle + direction * radius * 3.1
    camera.rotation_euler = (-direction).to_track_quat("-Z", "Y").to_euler()
    scene = bpy.context.scene
    scene.collection.objects.link(camera)
    scene.camera = camera
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


main()
