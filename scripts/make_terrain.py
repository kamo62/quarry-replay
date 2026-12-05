"""Generate the original synthetic quarry grid using only the Python standard library."""

import json
from math import isqrt
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SIZE = 134
STEP_M = 30


def elevation(x, y):
    # The concentric benches rise from the basin near the sump.
    radius = isqrt(((x - 76) * 4) ** 2 + ((y - 77) * 5) ** 2)
    band, offset = divmod(radius, 28)
    bench = min(180, band * 18 + max(0, offset - 18) * 2)
    upper_ridge = max(0, 66 - 2 * isqrt((x - 99) ** 2 + (y - 24) ** 2))
    west_ridge = max(0, 49 - isqrt((x - 23) ** 2 + (y - 91) ** 2))
    return bench + upper_ridge + west_ridge


if __name__ == "__main__":
    terrain = {
        "step_m": STEP_M,
        "height_m": [[elevation(x, y) for x in range(SIZE)] for y in range(SIZE)],
    }
    output = ROOT / "map-data" / "synthetic-pit.json"
    output.write_text(json.dumps(terrain, separators=(",", ":")) + "\n", encoding="utf-8")
