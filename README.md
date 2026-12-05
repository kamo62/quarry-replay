# Quarry Replay

Quarry Replay compares two excavation orders in the same synthetic quarry. Take four cubic metres from the support bench first and material spills onto the haul road. Take the same cut from a remote bench first and the first load can still take the direct route. Both plans end with eight cubic metres in the stockpile. The haul route decision changes the finish time.

## Run locally

```sh
cargo test --offline --locked
mkdir -p out
cargo run --quiet --offline --locked > out/trace.json
python3 scripts/check_trace.py out/trace.json
```

The first delivery arrives at minute 12 with the support cut first and minute 5 with the remote cut first. The independent fixture checks both timelines and accounts for 20 cubic metres on every event.

## Rebuild the Blender scene

```sh
blender --background --factory-startup --python-exit-code 1 --python scripts/build_scene.py -- out/trace.json out/quarry.blend --preview
```

Open `out/quarry.blend` and scrub the timeline to compare the cuts, road obstruction and truck decisions side by side. The scene is generated from the Rust trace. `--preview` also renders a CPU PNG at the first cut. The code and procedural fixture are MIT-licensed.

See [model, checks and scale-up plan](docs/MODEL.md).
