# Quarry Replay

Quarry Replay is an offline starter for a mine planning simulator. Pick a bench on a 3D view of Mogalakwena North and replay the same synthetic storm. The Rust engine tracks water in the sump, access to the benches, ore delivered and the amount of gold we estimate the plant would recover.

## Run the starter

From the repository root, with Rust and Python 3 installed:

```sh
cargo test --offline --locked
mkdir -p out
cargo run --quiet --offline --locked -- shift > out/shift.json
python3 scripts/check_shift.py out/shift.json
python3 -m http.server 4173 --bind 127.0.0.1
```

Open http://127.0.0.1:4173/web/. Compare both benches at minute 20, when access changes, and at minute 60 for the final totals. Select the bench on the terrain or via the radio buttons. The map uses the committed GLB and draws it in Canvas 2D on the CPU.

## Rebuild the Blender scene

The starter includes the terrain crop and the exported GLB. To build the editable scene and a fresh GLB on a machine with Blender:

```sh
blender --background --factory-startup --python-exit-code 1 --python scripts/build_pit.py -- out/pit
```

The current synthetic inputs are [the bench CSV](fixtures/shift.csv) and [the layout JSON](fixtures/layout.json). [Terrain provenance, permissions and rebuild instructions](map-data/README.md) are included alongside the data. The project's code and original fixtures are MIT-licensed. The public crop is historical illustration and the fixture uses invented grades, roads and rainfall.

The earlier four-cell replay is still available with `cargo run --quiet --offline --locked > out/trace.json`. Validate it with `python3 scripts/check_trace.py out/trace.json` or animate it with `blender --background --factory-startup --python-exit-code 1 --python scripts/build_scene.py -- out/trace.json out/quarry.blend --preview`.

See [the model, hand-worked checks and the next build](docs/MODEL.md), and [the Meridian brief](docs/MERIDIAN.md).
