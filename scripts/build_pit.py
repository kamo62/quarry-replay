"""Export the synthetic quarry terrain as a Blender scene and a browser GLB."""

import json
from pathlib import Path
import sys

import bpy

ROOT = Path(__file__).resolve().parents[1]


def main(out):
    terrain = json.loads((ROOT / "map-data/synthetic-pit.json").read_text())
    grid = terrain["height_m"]
    base = min(map(min, grid))
    step = terrain["step_m"] * 2
    samples = [row[::2] for row in grid[::2]]
    rows, cols = len(samples), len(samples[0])
    vertices = [(x * step, -y * step, z - base)
                for y, row in enumerate(samples) for x, z in enumerate(row)]
    faces = []
    for y in range(rows - 1):
        for x in range(cols - 1):
            i = y * cols + x
            faces.extend(((i, i + cols, i + 1), (i + 1, i + cols, i + cols + 1)))

    bpy.ops.wm.read_factory_settings(use_empty=True)
    mesh = bpy.data.meshes.new("Synthetic quarry terrain")
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    obj = bpy.data.objects.new("Synthetic quarry terrain", mesh)
    bpy.context.collection.objects.link(obj)
    obj["vertical_offset_m"] = base
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj

    out.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str((out / "synthetic-pit.blend").resolve()))
    result = bpy.ops.export_scene.gltf(
        filepath=str((out / "synthetic-pit.glb").resolve()), export_format="GLB",
        export_extras=True, export_normals=False, export_materials="NONE",
    )
    if "FINISHED" not in result:
        raise RuntimeError("Terrain export failed")


if __name__ == "__main__":
    main(Path(sys.argv[sys.argv.index("--") + 1]))
