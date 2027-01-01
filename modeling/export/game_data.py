"""Writes what the game must know about the models besides their shape."""
import json
from dataclasses import asdict
from importlib import import_module
from pathlib import Path

from export.catalog import VENUES, LANDMARKS, MONUMENTS, VEHICLES, model_id

CATALOG = Path(__file__).resolve().parents[1] / "catalog"
MODELS = CATALOG.parents[1] / "public" / "models"


def write_placements():
    placements = [import_module(f"landmarks.{name}").SITE.placement(model_id(name)) for name in LANDMARKS]
    _write("placements.json", placements)


def write_venues():
    """Building a venue also works out where people can walk in it, so all of them are built first."""
    modules = {name: import_module(f"venues.{name}") for name in VENUES}
    for module in modules.values():
        if not module.VENUE.floors:
            module.build()
    _write("venues.json", [module.VENUE.placement(model_id(name)) for name, module in modules.items()])


def write_vehicles():
    specs = {model_id(name): import_module(f"vehicles.{name}").SPEC for name in VEHICLES}
    _write("vehicles.json", specs)


def write_monuments():
    """Only those already exported, so the game never asks for a missing model."""
    ready = [name for name in MONUMENTS if (MODELS / f"{model_id(name)}.glb").exists()]
    _write("monuments.json", [{"id": model_id(name)} | asdict(import_module(f"monuments.{name}").SPOT) for name in ready])


def _write(name, content):
    text = json.dumps(content, separators=(", ", ": "))
    (CATALOG / name).write_text(text.replace("}, ", "},\n ") + "\n", encoding="utf-8")
