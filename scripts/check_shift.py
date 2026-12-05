"""Check both plans against hand-worked checkpoints and their water/ore balances."""

import json
from pathlib import Path
import sys

plans = json.loads(Path(sys.argv[1]).read_text())["plans"]
assert [plan["bench"] for plan in plans] == ["lower", "west"]
for plan, grade, arrival_minutes, final_grams in zip(plans, [3, 2], [[15], [15, 35]], [240, 320]):
    frames = plan["frames"]
    assert [frame["minute"] for frame in frames] == list(range(61))
    assert [f["minute"] for f in frames if f["event"] == "delivered"] == arrival_minutes
    assert [f["minute"] for f in frames if f["lower_flooded"]] == list(range(20, 51))
    assert [f["minute"] for f in frames if f["upper_restricted"]] == list(range(15, 61))
    assert [frames[t]["stored_l"] for t in [10, 19, 20, 30, 50, 51, 60]] == [
        0, 180000, 200000, 400000, 200000, 190000, 100000,
    ]
    lower = plan["bench"] == "lower"
    assert frames[20]["event"] == ("dispatch_blocked" if lower else "dispatched")
    assert [f["minute"] for f in frames if f["access_lost"]] == (list(range(20, 51)) if lower else [])
    water = tonnes = 0
    entered = left = 0
    for frame in frames:
        entered += frame["rain_l"]
        left += frame["pumped_l"]
        water += frame["rain_l"] - frame["pumped_l"]
        assert frame["stored_l"] == water >= 0, frame
        if frame["event"] == "dispatched":
            assert frame["route"] == ("lower" if lower else "west")
            if lower:
                assert all(not f["lower_flooded"] for f in frames[frame["minute"]:frame["minute"] + 15])
        truck = frame["truck"]
        if truck:
            assert truck["route"] == ("lower" if lower else "west")
            assert 0 <= truck["elapsed"] < truck["duration"] == 15
            if lower:
                assert not frame["lower_flooded"]
        if frame["event"] == "delivered":
            tonnes += 100
        assert frame["tonnes"] == tonnes, frame
        assert frame["contained_g"] == tonnes * grade, frame
    assert [f["minute"] for f in frames if f["truck"]] == (
        list(range(15)) if lower else [*range(15), *range(20, 35)]
    )
    assert (entered, left, water) == (600000, 500000, 100000)
    assert frames[-1]["recovered_mg"] == final_grams * 1000
print("PASS: shift timing, access, water balance, ore deliveries and recovery match the fixture.")
