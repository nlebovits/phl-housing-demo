# City Council Districts (2024)

The ten Philadelphia City Council districts as redrawn after the 2020 census. Each district elects one council member, and the city also seats seven at-large members who represent no district.

Use these boundaries to aggregate any other collection in this catalog by council district. The vacancy collections already carry a `councildistrict` column, so they need no spatial join. See [AGENTS.md](AGENTS.md) for both approaches.

Source: [City Council Districts](https://opendataphilly.org/datasets/city-council-districts/) on OpenDataPhilly.

![council districts](https://img.shields.io/badge/council_districts-blue) ![boundaries](https://img.shields.io/badge/boundaries-blue) ![political](https://img.shields.io/badge/political-blue) ![redistricting](https://img.shields.io/badge/redistricting-blue)

## Versions

- `council_districts_2024.parquet` is the current extract. `collection.json` names its version in `version`.
- Each earlier version stays at `versions/<version>.parquet` and never changes. `collection.json` lists every version with its dates and checksum.

## Schema

| Column | Type | Description |
|--------|------|-------------|
| objectid | int64 | ArcGIS row identifier assigned by the source service. Not stable across extracts; do not join on it. |
| district | string | Council district number as a string, "1" through "10". |
| shape_leng | double | Perimeter carried from the publisher's earlier State Plane source, in US survey feet. |
| district_num | int16 | Council district number as an integer, for numeric sorting. |
| Shape__Area | double | Area the publisher computed in Web Mercator (EPSG:3857) square metres, which overstates ground area by about 1.7x at Philadelphia's latitude. Reproject geometry to EPSG:2272 for true area. |
| Shape__Length | double | Perimeter the publisher computed in Web Mercator (EPSG:3857) metres, which overstates ground length by about 1.3x at Philadelphia's latitude. |
| bbox | struct<xmin: double, ymin: double, xmax: double, ymax: double> | Per-row bounding box (xmin, ymin, xmax, ymax) in CRS84, the GeoParquet 1.1 covering column. Filter on it to skip row groups. |
| geometry | binary | Feature geometry as WKB in CRS84 (OGC:CRS84, longitude then latitude), reprojected from the service's EPSG:3857. |

## Quick Start

```python
import geopandas as gpd

gdf = gpd.read_parquet(
    "https://data.source.coop/nlebovits/phl-housing-demo/council_districts_2024/council_districts_2024.parquet"
)
print(gdf.head())
```

## STAC Metadata

- **root**: `../catalog.json`
- **parent**: `../catalog.json`

## Source

[https://opendataphilly.org/datasets/city-council-districts/](https://opendataphilly.org/datasets/city-council-districts/)

## Processing Notes

The scheduled refresh extracts each version from the Council_Districts_2024 FeatureServer. `collection.json` lists every version and its date. The publisher also offers 1990, 2000, and 2016 boundaries; this collection carries the current districts only.


## Citation

City of Philadelphia (2026). Philadelphia Housing and Land Use. Retrieved from OpenDataPhilly. Mirrored on Source Cooperative at https://source.coop/nlebovits/phl-housing-demo.


## Attribution

City of Philadelphia

## License

[other](https://metadata.phila.gov/#help/help-faqs/what-are-the-terms-of-use/)

## Contact

Nissim Lebovits <nissim.lebovits@radiant.earth>

## Known Issues

These boundaries took effect for the 2024 election. Analysis of earlier years needs the matching vintage from the publisher.


---

*Maintained in [nlebovits/phl-housing-demo](https://github.com/nlebovits/phl-housing-demo). `tools/apply_metadata.py` generates the schema table from `collection.json`.*
