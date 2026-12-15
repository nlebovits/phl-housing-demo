# Zoning Base Districts

Boundaries of Philadelphia's zoning base districts under the zoning code enacted in December 2011 and effective 22 August 2012. A base district sets what may be built on a parcel and how it may be used.

Each polygon carries a district code in `long_code`, such as RSA-5 or CMX-2, and a broader grouping in `zoninggroup`. Residential and residential mixed-use polygons are the most numerous, followed by commercial, industrial, and special purpose. RSA-5, the row-house district that defines much of the city, is the single most common code.

`long_code` joins to [zoning_descriptions](../zoning_descriptions) on `new_code` to get a readable name for every code. Every row matches. Columns for pending and sunset legislation track districts under active amendment.

Source: [Zoning Base Districts](https://opendataphilly.org/datasets/zoning-base-districts/) on OpenDataPhilly.

![zoning](https://img.shields.io/badge/zoning-blue) ![districts](https://img.shields.io/badge/districts-blue) ![planning](https://img.shields.io/badge/planning-blue) ![land use regulation](https://img.shields.io/badge/land_use_regulation-blue)

## Versions

- `zoning_basedistricts.parquet` is the current extract. `collection.json` names its version in `version`.
- Each earlier version stays at `versions/<version>.parquet` and never changes. `collection.json` lists every version with its dates and checksum.

## Schema

| Column | Type | Description |
|--------|------|-------------|
| code | string | Zoning code without dashes (ArcGIS alias "Code No Dash"), such as RSA5. The styles key on it. |
| citycor | int16 | No published definition; the ArcGIS alias repeats the column name. |
| long_code | string | Zoning code with dashes (ArcGIS alias "Code With Dash"), such as RSA-5. Joins to zoning_descriptions.new_code. |
| zoninggroup | string | General Zoning Group (ArcGIS alias): one of four families of base districts. |
| pending | string | Whether legislation is pending that would change this district. |
| pendingbill | string | Number of the pending bill (ArcGIS alias "Pending Bill"). |
| pendingbillurl | string | Link to the pending bill's legislative record (ArcGIS alias "Pending Bill URL"). |
| sunset_date | timestamp[us] | Date on which the district expires, where one is set. |
| sunsetbillnum | string | Number of the bill that set the sunset date. |
| sunsetbilllink | string | Link to the sunset bill (ArcGIS alias "Sunset Bill Link"). |
| objectid | int64 | ArcGIS row identifier assigned by the source service. Not stable across extracts; do not join on it. |
| globalid | string | ArcGIS global identifier of the feature. |
| Shape__Area | double | Area the publisher computed in Web Mercator (EPSG:3857) square metres, which overstates ground area by about 1.7x at Philadelphia's latitude. Reproject geometry to EPSG:2272 for true area. |
| Shape__Length | double | Perimeter the publisher computed in Web Mercator (EPSG:3857) metres, which overstates ground length by about 1.3x at Philadelphia's latitude. |
| bbox | struct<xmin: double, ymin: double, xmax: double, ymax: double> | Per-row bounding box (xmin, ymin, xmax, ymax) in CRS84, the GeoParquet 1.1 covering column. Filter on it to skip row groups. |
| geometry | binary | Feature geometry as WKB in CRS84 (OGC:CRS84, longitude then latitude), reprojected from the service's EPSG:3857. |

## Quick Start

```python
import geopandas as gpd

gdf = gpd.read_parquet(
    "https://data.source.coop/nlebovits/phl-housing-demo/zoning_basedistricts/zoning_basedistricts.parquet"
)
print(gdf.head())
```

## STAC Metadata

- **root**: `../catalog.json`
- **parent**: `../catalog.json`

## Source

[https://opendataphilly.org/datasets/zoning-base-districts/](https://opendataphilly.org/datasets/zoning-base-districts/)

## Processing Notes

The scheduled refresh extracts each version from the Zoning_BaseDistricts FeatureServer. `collection.json` lists every version and its date. The publisher also offers vintages for 2015, 2016, 2020, 2021, and 2025; this collection carries the current layer only.


## Citation

City of Philadelphia (2026). Philadelphia Housing and Land Use. Retrieved from OpenDataPhilly. Mirrored on Source Cooperative at https://source.coop/nlebovits/phl-housing-demo.


## Attribution

City of Philadelphia

## License

[other](https://metadata.phila.gov/#help/help-faqs/what-are-the-terms-of-use/)

## Contact

Nissim Lebovits <nissim.lebovits@radiant.earth>

## Known Issues

`pendingbillurl` and `sunsetbilllink` point at city legislative records that move independently of this dataset, so some links may go stale.


---

*Maintained in [nlebovits/phl-housing-demo](https://github.com/nlebovits/phl-housing-demo). `tools/apply_metadata.py` generates the schema table from `collection.json`.*
