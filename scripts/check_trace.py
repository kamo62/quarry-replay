"""Compare the Rust trace with the hand-worked quarry fixture."""

import json
from pathlib import Path
import sys

root = Path(__file__).resolve().parents[1]
expected = json.loads((root / "fixtures/expected.json").read_text())
trace = json.loads(Path(sys.argv[1]).read_text())
actual = {}
for scenario in trace["scenarios"]:
    start, first_cut, first_haul, second_cut, second_haul = scenario["events"]
    for event in (start, first_cut, first_haul, second_cut, second_haul):
        if sum(event["terrain"]) + event["truck"] + event["stockpile"] != 20:
            raise RuntimeError(f"material does not balance at {event}")
    actual[scenario["name"]] = {
        "initial_route": first_haul["action"],
        "initial_delivery_minute": first_haul["minute"],
        "end_minute": second_haul["minute"],
        "end_stockpile": second_haul["stockpile"],
    }
if actual != expected:
    raise RuntimeError(f"expected {expected}, got {actual}")
print("PASS: each event balances at 20 cubic metres and both dispatches match the reference.")
