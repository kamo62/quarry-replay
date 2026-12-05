# Quarry model

The fixture has four one-square-metre cells with heights of 6, 6, 2 and 6 metres. The support bench is either 6 m or 2 m after excavation. Once it drops below 4 m, the toy model allows the crest to become at most 1 m higher than the road cell. It moves one cubic metre of material at a time until that condition holds. With support present, the difference can be up to 4 m and the road stays clear.

A cut loads the truck and advances one minute. Hauling moves the load into the stockpile and advances four minutes on the direct road or eleven on the detour. Any deposit on the original road height closes the direct route. The trace records terrain, payload, stockpile and clock after every action. Scenario order is the only input that changes.

This synthetic rule illustrates the coupling between material displacement and dispatch. Engineering-grade slope behaviour requires surveyed terrain, calibrated material parameters and an independently validated model.

## Mine shift starter

The web replay compares two 60-minute plans on the same weather and restrictions. The truck is available at minutes 0 and 20; each loaded trip takes 15 minutes in this fixture, and the second booking assumes the truck can return in the five-minute gap. A trip is allowed only if its route is open throughout its booked interval. The upper ramp is already restricted at minute 15. Surface runoff adds 30,000 L per minute at minutes 11 through 30 and the pump removes up to 10,000 L per minute. The lower ramp is marked flooded at 200,000 L. This lumped sump model supplies the demo, with a single modelled access flag for the active bench.

| Independent checkpoint | Expected |
| --- | --- |
| First lower-ramp closure | Minute 20 at 200,000 L |
| Peak storage | 400,000 L at minute 30 |
| Lower ramp reopens | Minute 51 at 190,000 L |
| Water balance at minute 60 | 600,000 L in, 500,000 L pumped, 100,000 L stored |
| Lower bench | One delivery at minute 15. 100 t at 3 g/t and 80% recovery gives 240 g estimated recovered. Second dispatch is blocked. |
| West bench | Deliveries at minutes 15 and 35. 200 t at 2 g/t and 80% recovery gives 320 g estimated recovered. |

`check_shift.py` checks the points above and reads the trace to check every minute's water balance. Contained metal is tonnes times grade. Recovered metal is the estimate after applying the synthetic recovery percentage. The terrain and event trace are separate inputs to the browser.

The build sequence and planned checks are in the [roadmap](../Roadmap.md).
