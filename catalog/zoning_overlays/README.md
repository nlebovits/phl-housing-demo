# Zoning Overlays

Boundaries of Philadelphia's zoning overlay districts, enacted 15 December 2011 and effective 22 August 2012. An overlay adds rules on top of the base district beneath it, so a parcel can sit under several at once.

The polygons split into three kinds: Overlay Districts, Supplemental Controls, and Wissahickon Watershed Impervious Coverage Restrictions. Overlay Districts are by far the most numerous. Each row names the overlay and cites the section of the zoning code that created it, with `code_section_link` pointing at the text.

Read overlays together with [zoning_basedistricts](../zoning_basedistricts). See [AGENTS.md](AGENTS.md) for a spatial join that finds every rule applying to a point.

Source: [Zoning Overlays](https://opendataphilly.org/datasets/zoning-overlays/) on OpenDataPhilly.

![zoning](https://img.shields.io/badge/zoning-blue) ![overlay districts](https://img.shields.io/badge/overlay_districts-blue) ![planning](https://img.shields.io/badge/planning-blue)

## Versions

- `zoning_overlays.parquet` is the current extract. `collection.json` names its version in `version`.
- Each earlier version stays at `versions/<version>.parquet` and never changes. `collection.json` lists every version with its dates and checksum.

## Schema

| Column | Type | Description |
|--------|------|-------------|
| overlay_name | string | Full name of the overlay. |
| overlay_symbol | string | Short symbol of the overlay, such as /CTR or /NCA. Some rows hold the literal string [N/A]. |
| type | string | Overlay District, Supplemental Control, or Wissahickon Watershed Impervious Coverage Restriction. |
| code_section | string | Section of the zoning code that created the overlay. |
| code_section_link | string | Link to that section of the code (ArcGIS alias "Code Link"). |
| sunset_date | timestamp[us] | Date on which the overlay expires, where one is set. |
| pending | string | Whether legislation is pending that would change this overlay. |
| pendingbill | string | Number of the pending bill (ArcGIS alias "Pending Bill"). |
| pendingbillurl | string | Link to the pending bill (ArcGIS alias "Pending Bill URL"). |
| sunsetbillnum | string | Number of the bill that set the sunset date (ArcGIS alias "Sunset Bill Number"). |
| sunsetbilllink | string | Link to the sunset bill (ArcGIS alias "Sunset Bill Link"). |
| objectid | int64 | ArcGIS row identifier assigned by the source service. Not stable across extracts; do not join on it. |
| Shape__Area | double | Area the publisher computed in Web Mercator (EPSG:3857) square metres, which overstates ground area by about 1.7x at Philadelphia's latitude. Reproject geometry to EPSG:2272 for true area. |
| Shape__Length | double | Perimeter the publisher computed in Web Mercator (EPSG:3857) metres, which overstates ground length by about 1.3x at Philadelphia's latitude. |
| bbox | struct<xmin: double, ymin: double, xmax: double, ymax: double> | Per-row bounding box (xmin, ymin, xmax, ymax) in CRS84, the GeoParquet 1.1 covering column. Filter on it to skip row groups. |
| geometry | binary | Feature geometry as WKB in CRS84 (OGC:CRS84, longitude then latitude), reprojected from the service's EPSG:3857. |

## Quick Start

```python
import geopandas as gpd

gdf = gpd.read_parquet(
    "https://data.source.coop/nlebovits/phl-housing-demo/zoning_overlays/zoning_overlays.parquet"
)
print(gdf.head())
```

## STAC Metadata

- **root**: `../catalog.json`
- **parent**: `../catalog.json`

## Source

[https://opendataphilly.org/datasets/zoning-overlays/](https://opendataphilly.org/datasets/zoning-overlays/)

## Processing Notes

The scheduled refresh extracts each version from the Zoning_Overlays FeatureServer. `collection.json` lists every version and its date. Each extract repairs invalid geometries.


## Citation

City of Philadelphia (2026). Philadelphia Housing and Land Use. Retrieved from OpenDataPhilly. Mirrored on Source Cooperative at https://source.coop/nlebovits/phl-housing-demo.


## Attribution

City of Philadelphia

## License

[other](https://metadata.phila.gov/#help/help-faqs/what-are-the-terms-of-use/)

## Contact

Nissim Lebovits <nissim.lebovits@radiant.earth>

## Known Issues

Overlays intersect one another by design, so the polygons are not a partition of the city. Counting overlay area without dissolving will double-count.


---

*Maintained in [nlebovits/phl-housing-demo](https://github.com/nlebovits/phl-housing-demo). `tools/apply_metadata.py` generates the schema table from `collection.json`.*
