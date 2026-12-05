# Quarry Replay

## What I want to build

I want to build a mine planning simulator where I can load a survey, see the pit in 3D, click a bench and try a different shift plan. The starter uses public terrain from Mogalakwena and an invented shift. What I want to solve is what happens when the mine is halfway through a shift and the road it was counting on goes underwater. If I send trucks to another bench, can I keep the plant fed, what does that do to the amount of metal we recover, and can the crews still get out of where I sent them? I want to see how one change runs through the rest of the shift.

## What I want working at the end

I want to start with one pit and be able to rewind to just before a road closes, change the order of the benches or which route the trucks use, and run the same storm again. I want to see where the two shifts start to differ and why, down to the road that closed or the delivery that didn't arrive. I'll check the water balance at each step, make sure trucks can't use a closed road, check which crew exits are still available, and work out the ore and recovered metal by hand for a small case. The starter already shows why a lower-grade bench can deliver more gold over the shift. I want the app to explain that result when I change the plan myself.

## Stack and desktop

Rust for the simulator, Python for the checks and Blender automation, and plain HTML, CSS and JavaScript for the browser. The starter ships with the terrain crop and Blender export, and runs offline on the CPU with the synthetic site data in the repo. The project code and original fixtures are MIT. The public terrain has its own redistribution permission in the data folder.
