"""Export the offline Mogalakwena terrain as a Blender scene and a browser GLB."""

import json
from pathlib import Path
import sys

import bpy

ROOT = Path(__file__).resolve().parents[1]
CREDIT = (
    "produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence "
    "and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved."
)


def main(out):
    terrain = json.loads((ROOT / "map-data/mogalakwena.json").read_text())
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
    mesh = bpy.data.meshes.new("Mogalakwena terrain")
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    obj = bpy.data.objects.new("Mogalakwena terrain", mesh)
    bpy.context.collection.objects.link(obj)
    obj["terrain_attribution"] = CREDIT
    obj["vertical_offset_m"] = base
    obj["crs"] = terrain["crs"]
    obj["origin_m"] = [terrain["northwest_corner_m"][0] + terrain["step_m"] / 2,
                       terrain["northwest_corner_m"][1] - terrain["step_m"] / 2]
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj

    out.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str((out / "mogalakwena.blend").resolve()))
    result = bpy.ops.export_scene.gltf(
        filepath=str((out / "mogalakwena.glb").resolve()), export_format="GLB",
        export_extras=True, export_normals=False, export_materials="NONE",
    )
    if "FINISHED" not in result:
        raise RuntimeError("Terrain export failed")


if __name__ == "__main__":
    main(Path(sys.argv[sys.argv.index("--") + 1]))
