"""Builds the models: blender -b --factory-startup -P modeling/export/build.py -- [module ...]"""
import sys
from importlib import import_module
from pathlib import Path

import bpy

MODELING = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(MODELING))
sys.dont_write_bytecode = True

from export.catalog import GROUPS, model_id
from export.game_data import write_venues, write_monuments, write_placements, write_vehicles
from export.mesh_object import COLOR_LAYER, mesh_object
from export.mural_object import mural_object

OUTPUT = MODELING.parent / "public" / "models"


def build(group, name):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    meshes = import_module(f"{group}.{name}").build()
    if group == "venues":
        inside = [mesh_object("inside", meshes.pop("inside"), weathered=False)]
        if "painting" in meshes:
            inside.append(mural_object("painting", meshes.pop("painting")))
        _export(f"{model_id(name)}-inside", inside, normals=False)
        bpy.ops.wm.read_factory_settings(use_empty=True)
    mural = meshes.pop("mural", None)
    objects = [mesh_object(mesh_name, model, weathered=group in ("landmarks", "venues")) for mesh_name, model in meshes.items()]
    _export(model_id(name), [*objects, mural_object("mural", mural)] if mural else objects)


def _export(file_name, objects, normals=True):
    OUTPUT.mkdir(parents=True, exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=str(OUTPUT / f"{file_name}.glb"),
        export_format="GLB",
        export_yup=True,
        export_vertex_color="NAME",
        export_vertex_color_name=COLOR_LAYER,
        export_all_vertex_colors=False,
        export_normals=normals,
        export_texcoords=any(made.data.uv_layers for made in objects),
        export_image_format="JPEG",
        export_image_quality=86,
        export_animations=False,
    )
    print("BUILT", file_name, {made.name: len(made.data.polygons) for made in objects})


def main():
    wanted = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    for group, names in GROUPS.items():
        for name in names:
            if not wanted or name in wanted:
                build(group, name)
    write_vehicles()
    write_placements()
    write_monuments()
    if not wanted or set(wanted) & set(GROUPS["venues"]):
        write_venues()


main()
