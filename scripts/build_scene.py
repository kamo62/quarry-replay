"""Build two animated quarry models from the checked Rust trace."""

import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy
from scene_helpers import camera, cube, material, render, setup


def label(name, position, size, mat):
    curve = bpy.data.curves.new(name, "FONT")
    curve.body = name
    curve.size = size
    obj = bpy.data.objects.new(name, curve)
    bpy.context.collection.objects.link(obj)
    obj.location = position
    obj.data.materials.append(mat)


def build(trace, scene):
    colours = {
        name: material(name, "ShaderNodeEmission", colour)
        for name, colour in {
            "earth": (0.52, 0.28, 0.16),
            "support": (0.82, 0.47, 0.23),
            "road": (0.14, 0.19, 0.23),
            "blocked": (0.9, 0.12, 0.07),
            "truck": (0.98, 0.78, 0.12),
            "detour": (0.11, 0.38, 0.33),
            "base": (0.055, 0.075, 0.09),
            "text": (0.86, 0.91, 0.94),
        }.items()
    }
    scene.frame_end = 120
    scene.render.fps = 24
    bpy.context.preferences.edit.keyframe_new_interpolation_type = "CONSTANT"
    for panel, scenario in enumerate(trace["scenarios"]):
        left = -9 + 9.5 * panel
        label(scenario["name"], (left, 3.1, 0.07), 0.48, colours["text"])
        cube("Quarry base", (left + 3.8, 0, -0.16), (9, 7, 0.3), colours["base"])
        positions = [
            (left + 1, 2), (left + 2.8, 2), (left + 4.5, 0),
            (left + 6.5, 2), (left + 7, 0),
        ]
        for (x, y), title in zip(positions, ("Crest", "Support", "Road", "Remote", "Stockpile")):
            label(title, (x - 0.65, y + 0.75, 0.05), 0.26, colours["text"])
        cube("Direct haul road", (left + 3.7, 0, 0), (7.6, 0.7, 0.1), colours["road"])
        cube("Detour", (left + 3.7, -1.65, 0), (7.6, 0.7, 0.1), colours["detour"])
        for x in (left + 0.2, left + 7.2):
            cube("Detour connector", (x, -0.8, 0), (0.7, 1.8, 0.1), colours["detour"])
        roles = ("earth", "support", "road", "earth", "earth")
        columns = [
            cube("Material", (x, y, 0), (1.15, 1.15, 1), colours[role])
            for (x, y), role in zip(positions, roles)
        ]
        debris = cube("Road obstruction", (left + 4.5, 0, 0), (1.2, 1.2, 0.1), colours["blocked"])
        truck = cube("Haul truck", (left + 0.3, 0, 0.26), (0.86, 0.5, 0.42), colours["truck"])
        for index, event in enumerate(scenario["events"]):
            frame = 1 + 24 * index
            if panel == 0:
                scene.timeline_markers.new(event["action"], frame=frame)
            for column, amount in zip(columns, [*event["terrain"], event["stockpile"]]):
                height = max(amount * 0.24, 0.025)
                column.scale.z = height
                column.location.z = 0.05 + height / 2
                column.keyframe_insert("scale", frame=frame)
                column.keyframe_insert("location", frame=frame)
            blocked = event["road_blocked"]
            debris.location.z = columns[2].location.z + columns[2].scale.z / 2 + 0.05
            debris.hide_render = not blocked
            debris.hide_viewport = not blocked
            for field in ("location", "hide_render", "hide_viewport"):
                debris.keyframe_insert(field, frame=frame)
            if event["action"].startswith("haul"):
                truck.location.x = left + 6.0
                truck.location.y = -1.65 if event["action"] == "haul detour" else 0
            else:
                truck.location.x = left + 0.3
                truck.location.y = 0
            truck.keyframe_insert("location", frame=frame)
    camera(scene, (0, -14, 20), (0, 0, 0), 20.5)
    scene.frame_set(25)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("trace", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--preview", action="store_true")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    scene = setup(960, 540, 12)
    build(json.loads(args.trace.read_text()), scene)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(args.output.resolve()))
    if args.preview:
        render(scene, args.output.with_suffix(".png"))


if __name__ == "__main__":
    main()
