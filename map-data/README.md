# Mogalakwena North terrain

The 4.02 km square is historical public elevation data from Copernicus GLO-30 in Limpopo, South Africa. The scene uses the elevation as a backdrop. The bench labels, roads, sump, closure window, rainfall and grades come from an original synthetic shift.

- Input: [public GLO-30 source tile S24_00_E028_00](https://copernicus-dem-30m.s3.eu-central-1.amazonaws.com/Copernicus_DSM_COG_10_S24_00_E028_00_DEM/Copernicus_DSM_COG_10_S24_00_E028_00_DEM.tif). Source SHA-256 `c188bf2037614558bcc192fc2460e4bd01be7c93ecce9d02da47daeab3003367`. See the [official product handbook and source dates](https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM).
- Crop: EPSG:32735, bounds `689850 7348110 693870 7352130` (west, south, east, north); 134 by 134 cell centres at 30 m. Bilinear reprojection; heights in metres relative to EGM2008, rounded to centimetres for storage. Rounding is an encoding choice.
- Mesh: every second sample, for a 67 by 67 point render grid. Local XY origin is the centre of the north-west cell, with east positive X and north positive Y in Blender. Z is height above the crop minimum. GLB follows glTF's Y-up convention. Layout fixture positions are column and row indices of the 30 m grid.
- Rebuild: use `python scripts/import_terrain.py path/to/source.tif` with Rasterio 1.5.2 installed. The crop and Blender GLB are already included for offline use. Use `shasum -a 256 -c map-data/SHA256SUMS` or `sha256sum -c map-data/SHA256SUMS` from the repo root.

## Redistribution permission

The crop and derived GLB are distributed under [the Copernicus GLO-30 public licence](License-COPDEM-30.pdf). Article 4 grants distribution, adaptation and modification rights. Retain the Article 6 notices below when redistributing the crop or its derivatives. The MIT licence covers the original code and synthetic fixtures.

produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.

The organisations in charge of the Copernicus programme by law or by delegation do not incur any liability for any use of the Copernicus WorldDEM-30.
