# Land Use

Land use assigned to each parcel in Philadelphia, maintained by the City Planning Commission. Land use records the activity on the ground, such as residential, commercial, or industrial, rather than what zoning permits.

Every parcel gets one of nine major classifications in `c_dig1`, and where possible a narrower sub-classification in `c_dig2` and `c_dig3`. Residential parcels dominate, followed by vacant and then commercial. `table:row_count` in `collection.json` gives the current parcel count.

Compare this against [zoning_basedistricts](../zoning_basedistricts) to find parcels used differently from how they are zoned. See [AGENTS.md](AGENTS.md) for the query.

Source: [Land Use](https://opendataphilly.org/datasets/land-use/) on OpenDataPhilly.

![land use](https://img.shields.io/badge/land_use-blue) ![zoning](https://img.shields.io/badge/zoning-blue) ![planning](https://img.shields.io/badge/planning-blue) ![parcels](https://img.shields.io/badge/parcels-blue)

## Versions

- `land_use.parquet` is the current extract. `collection.json` names its version in `version`.
- Each earlier version stays at `versions/<version>.parquet` and never changes. `collection.json` lists every version with its dates and checksum.

## Schema

| Column | Type | Description |
|--------|------|-------------|
| objectid | int64 | ArcGIS row identifier assigned by the source service. Not stable across extracts; do not join on it. |
| c_dig1 | int16 | 1-digit land use major class, 1 Residential through 9 Vacant (publisher field Digit1Short). |
| c_dig1desc | string | 1-digit land use text description (publisher field D1ShDesc). Most rows hold only the bare digit. |
| c_dig2 | int16 | 2-digit land use class, one of seventeen, such as 12 Residential Medium Density (publisher field Digit2Short). |
| c_dig2desc | string | 2-digit land use text description (publisher field D2ShDesc). Most rows hold only the bare code. |
| c_dig3 | int16 | 3-digit land use sub-class, such as 121 Residential Rowhouse (publisher field Digit3Short). The publisher is still adding it as planning districts are studied. |
| c_dig3desc | string | 3-digit land use text description (publisher field D3ShDesc). |
| year | int16 | Year to which the land use codes are current. |
| vacbldg | string | V where the structure is vacant and P where it is partially vacant, per the publisher; null otherwise. |
| address | string | Street address, where applicable. |
| pin | int32 | Parcel Identification Number, where applicable. |
| type | string | Whether the record describes a parcel or an area outside parcel lines, such as a park, surface water, or right-of-way. |
| Shape__Area | double | Area the publisher computed in Web Mercator (EPSG:3857) square metres, which overstates ground area by about 1.7x at Philadelphia's latitude. Reproject geometry to EPSG:2272 for true area. |
| Shape__Length | double | Perimeter the publisher computed in Web Mercator (EPSG:3857) metres, which overstates ground length by about 1.3x at Philadelphia's latitude. |
| bbox | struct<xmin: double, ymin: double, xmax: double, ymax: double> | Per-row bounding box (xmin, ymin, xmax, ymax) in CRS84, the GeoParquet 1.1 covering column. Filter on it to skip row groups. |
| geometry | binary | Feature geometry as WKB in CRS84 (OGC:CRS84, longitude then latitude), reprojected from the service's EPSG:3857. |

## Quick Start

```python
import geopandas as gpd

gdf = gpd.read_parquet(
    "https://data.source.coop/nlebovits/phl-housing-demo/land_use/land_use.parquet"
)
print(gdf.head())
```

## STAC Metadata

- **root**: `../catalog.json`
- **parent**: `../catalog.json`

## Source

[https://opendataphilly.org/datasets/land-use/](https://opendataphilly.org/datasets/land-use/)

## Processing Notes

The scheduled refresh extracts each version from the Land_Use FeatureServer. `collection.json` lists every version and its date. Each extract repairs invalid geometries and reorders the rows with `gpio sort hilbert`, so row groups carry spatial locality. Category labels were derived from the populated rows of `c_dig1desc`; see AGENTS.md for the query.


## Citation

City of Philadelphia (2026). Philadelphia Housing and Land Use. Retrieved from OpenDataPhilly. Mirrored on Source Cooperative at https://source.coop/nlebovits/phl-housing-demo.


## Attribution

City of Philadelphia

## License

[other](https://metadata.phila.gov/#help/help-faqs/what-are-the-terms-of-use/)

## Contact

Nissim Lebovits <nissim.lebovits@radiant.earth>

## Known Issues

The description columns are inconsistent. Most rows store a bare digit in `c_dig1desc` rather than a label, so a reader sees "1" instead of "1 Residential". `c_dig2desc` and `c_dig3desc` behave the same way.

The numeric code columns `c_dig1`, `c_dig2`, and `c_dig3` are clean and fully populated. Every style in this collection keys on the code, and AGENTS.md gives a CASE expression that maps codes to labels.


---

*Maintained in [nlebovits/phl-housing-demo](https://github.com/nlebovits/phl-housing-demo). `tools/apply_metadata.py` generates the schema table from `collection.json`.*
