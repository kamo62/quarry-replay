# Synthetic quarry terrain

This fixture is generated from scratch by [make_terrain.py](../scripts/make_terrain.py). It uses a mathematical pit basin, concentric benches and two raised areas on a 134 by 134 point grid with 30 m spacing. The grid uses a local coordinate system in metres.

The browser mesh uses every second point in each direction. Layout positions in [layout.json](../fixtures/layout.json) are column and row indices in the full grid. X is east and Y is north in Blender. Z is height above the lowest grid point. The GLB uses glTF's Y-up convention.

Rebuild the grid with `python3 scripts/make_terrain.py`. Run the Blender command in the [project README](../README.md) to rebuild the GLB in `out/pit/`. Verify the included files from the repository root with `shasum -a 256 -c map-data/SHA256SUMS` or `sha256sum -c map-data/SHA256SUMS`.

The synthetic grid, Blender mesh and generator are covered by the [MIT licence](../LICENSE).
