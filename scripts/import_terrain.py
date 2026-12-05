"""Rebuild the committed terrain crop from the pinned source with Rasterio."""

import hashlib
import json
from pathlib import Path
import sys

import numpy as np
import rasterio
from rasterio.transform import from_origin
from rasterio.warp import Resampling, reproject

root = Path(__file__).resolve().parents[1]
source = Path(sys.argv[1])
assert hashlib.sha256(source.read_bytes()).hexdigest() == (
    "c188bf2037614558bcc192fc2460e4bd01be7c93ecce9d02da47daeab3003367"
), "source GeoTIFF changed"

width = 134
step_m = 30
west, north = 689850, 7352130
grid = np.full((width, width), np.nan, dtype=np.float32)
with rasterio.open(source) as tile:
    reproject(
        rasterio.band(tile, 1), grid,
        dst_transform=from_origin(west, north, step_m, step_m),
        dst_crs="EPSG:32735", dst_nodata=np.nan, resampling=Resampling.bilinear,
    )
assert np.isfinite(grid).all(), "crop contains missing heights"
terrain = {
    "source": "Copernicus GLO-30, S24_00_E028_00",
    "crs": "EPSG:32735",
    "northwest_corner_m": [west, north],
    "step_m": step_m,
    "height_m": [[round(float(height), 2) for height in row] for row in grid],
}
(root / "map-data/mogalakwena.json").write_text(json.dumps(terrain, separators=(",", ":")) + "\n")
