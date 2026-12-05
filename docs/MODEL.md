# Quarry model

The fixture has four one-square-metre cells with heights of 6, 6, 2 and 6 metres. The support bench is either 6 m or 2 m after excavation. Once it drops below 4 m, the toy model allows the crest to become at most 1 m higher than the road cell. It moves one cubic metre of material at a time until that condition holds. With support present, the difference can be up to 4 m and the road stays clear.

A cut loads the truck and advances one minute. Hauling moves the load into the stockpile and advances four minutes on the direct road or eleven on the detour. Any deposit on the original road height closes the direct route. The trace records terrain, payload, stockpile and clock after every action. Scenario order is the only input that changes.

This synthetic rule illustrates the coupling between material displacement and dispatch. Engineering-grade slope behaviour requires surveyed terrain, calibrated material parameters and an independently validated model.

## Bigger build

- Replace the single slope link with a tiled heightfield and a deterministic slope relaxation pass. Check mass conservation across tile seams and from one to four worker threads.
- Track material classes, destinations, water accumulation and haul road grade. Compare planned tonnes with delivered tonnes in a multi-truck shift.
- Generate terrain meshes for the changed tiles only. Use Blender level of detail and object instances for an overnight replay of a large quarry. Benchmark a 1 km square at 0.5 m spacing and document CPU hours, memory and cache sizes.
- Add a planning search that chooses cut order subject to grade and road access. Check short plans against exhaustive enumeration.
