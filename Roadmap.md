# Quarry Replay roadmap

## Working today

The starter has an original synthetic pit, a browser replay and two hand-checked plans for a 60-minute shift. The Rust fixture has one truck, two benches and a lumped sump. The browser plays generated traces. [Current model and fixtures](docs/MODEL.md)

## Whole-mine 3D model

The browser should show the full synthetic open-pit mine in one scene. Include the pit and all six benches, haul roads and ramps, the crusher and its buffer, ore stockpiles, a waste dump, sumps and pump infrastructure, and the site access and crew exits. Start with a whole-site view and let the user zoom into a bench, route or plant area. Place each feature on the same terrain grid the Rust simulation uses so trucks, water, closures and crew access changes appear in the right places.

## First 8–12 hour session

Build one complete storm and one plan comparison on the whole-mine model. Use the existing synthetic terrain and browser, with simple geometry for the structures and earthworks around the pit. Keep the storm, pump schedule and site layout fixed between branches, and change one bench order or haul route. One flood-driven closure is enough to prove the replay while the full site is visible.

1. **Clock, events and snapshots (1.5–2 hours).** Give the clock a fixed tick, define integer units and a stable event order, and save enough state to resume the simulation.
2. **Water grid (2.5–3.5 hours).** Resample the synthetic height grid to roughly 512 × 512. Run a 12-hour storm using fixed-point transfers between neighbouring cells, one sump and one pump. Start dry and check at every tick that cumulative rain equals water on the grid and in the sump plus water pumped out. Check a small basin by hand.
3. **Flooding and haulage (1.5–2.5 hours).** Let the depth on the road grid cells drive one closure. Use fixed travel and loading times, single-lane occupancy and a simple crusher buffer. Check blocked dispatches and crew exits plus the ore and estimated metal totals on a hand-worked shift. Try 40 trucks and six benches on the same dispatch rules once the small fixture passes.
4. **Rewind and compare (1.5–2 hours).** Resume just before the closure. Compare the resumed trace byte for byte with the corresponding portion of a full run of the same plan. Change one plan input and show the first differing event and what caused it.
5. **Whole-mine browser replay (1–2 hours).** Build the overview from the existing terrain and simple site geometry. Show water depth, road status and haulage on the whole site. Zoom into the flooded road, scrub between two Rust-generated traces and show the event that changed. Start by changing the plan in a fixture, then move the edit-and-rerun flow into the browser.

## After the first session

- Extend the site pack to include a surface, block model, route graph, shift schedule and approved timed restrictions. Validate IDs, units, grades and terrain alignment. Keep geotechnical zones as planner-supplied inputs.
- Track loaded and empty-return cycles, material classes and destinations, and compare planned and delivered tonnes. Test larger fleets, detour queues and multiple closures.
- Rerun only the events a change affects. Compare the output with a full rerun. Search for plans that keep the crusher fed and crew exits available, and compare the result with exhaustive search on small cases.
- Explore tiled terrain, deterministic slope relaxation and changing-tile meshes as separate extensions. Check conservation across seams and thread counts, and measure time, memory and cache use before scaling up visual detail.

A site pilot would need a current survey and haul road network, a site block model, measured recovery, operating restrictions and historical shift and water records. Use a historical shift to check travel times, water levels and deliveries.
