# Property Parcels

Boundaries of every real estate property parcel in Philadelphia, drawn from legally recorded deed documents. The Department of Records maintains the layer and republishes it weekly.

Polygons cover the whole city, and `table:row_count` in `collection.json` gives the current count. Each row carries a registry identifier (`basereg`, `mapreg`), a parsed street address, and flags for condominium units and stacked parcels. `geoid` is the Geographic Unique ID, and `pin` the parcel identification number.

Parcels are the join key for most Philadelphia property data. The vacancy collections and building footprints join to it by address or spatially, not by identifier. See [AGENTS.md](AGENTS.md) for queries that run.

Source: [Department of Records Property Parcels](https://opendataphilly.org/datasets/department-of-records-property-parcels/) on OpenDataPhilly.

![parcels](https://img.shields.io/badge/parcels-blue) ![cadastral](https://img.shields.io/badge/cadastral-blue) ![property](https://img.shields.io/badge/property-blue) ![deeds](https://img.shields.io/badge/deeds-blue) ![land records](https://img.shields.io/badge/land_records-blue)

## Versions

- `dor_parcel.parquet` is the current extract. `collection.json` names its version in `version`.
- Each earlier version stays at `versions/<version>.parquet` and never changes. `collection.json` lists every version with its dates and checksum.

## Schema

| Column | Type | Description |
|--------|------|-------------|
| recsub | string | Registry Sub Map (ArcGIS alias "Sub Map"), one component of basereg. |
| basereg | string | Base Registry Number, the Department of Records' parcel identifier, such as 037S100005. |
| mapreg | string | Map Registry Number. |
| parcel | string | Parcel Number within the registry map, one component of basereg. |
| recmap | string | Registry Map number, one component of basereg. |
| stcod | int32 | Street Code, the city's numeric code for the street name. |
| house | int32 | House number. |
| suf | string | House number suffix (ArcGIS alias "Suffix"). |
| unit | string | Unit number. No further definition is published. |
| stex | int16 | Street Extension: the upper house number of a range, the 29 of 27-29. |
| stdir | string | Street Direction, such as N or S. |
| stnam | string | Street Name. |
| stdessuf | string | Street Designation Suffix. |
| elev_flag | int16 | Elevation flag (ArcGIS alias "Elev"); 1 marks a stacked parcel that occupies a vertical range bounded by topelev and botelev. |
| topelev | double | Top elevation of a stacked parcel. No unit is published. |
| botelev | double | Bottom elevation of a stacked parcel. No unit is published. |
| condoflag | int16 | 1 for a condominium parcel, 0 otherwise; null on some rows. |
| matchflag | int16 | No published definition; the ArcGIS alias repeats the column name. |
| inactdate | timestamp[us] | Date the parcel record was inactivated. |
| orig_date | timestamp[us] | Date the parcel record was created. |
| status | int32 | Integer status code with values 1, 2, 3, 4, 5, and 9. The publisher has released no meaning for the codes. |
| geoid | string | Geographic Unique ID (ArcGIS alias). Null on every row of the current extract. |
| stdes | string | Street Designation, such as ST or AVE. |
| addr_source | string | Source of the standardized address. |
| addr_std | string | Standardized single-string address. Join vacancy collections on upper(trim(addr_std)). |
| comments | string | Free-text comments from the Department of Records. |
| pin | int32 | Parcel Identification Number, an integer. Does not join to opa_id in the vacancy collections. |
| frac | string | Fractional house number. No further definition is published. |
| unit_type | string | Unit type. No further definition is published. |
| stex_frac | string | Fractional part of the street extension. No further definition is published. |
| stex_suf | string | Suffix of the street extension. No further definition is published. |
| separated_rights | string | No published definition; the ArcGIS alias repeats the column name. |
| muniment_type | string | No published definition; the ArcGIS alias repeats the column name. |
| muniment_id | string | No published definition; the ArcGIS alias repeats the column name. |
| dor_review | string | No published definition; the ArcGIS alias repeats the column name. |
| opa_review | string | No published definition; the ArcGIS alias repeats the column name. |
| pwd_review | string | No published definition; the ArcGIS alias repeats the column name. |
| objectid | int64 | ArcGIS row identifier assigned by the source service. Not stable across extracts; do not join on it. |
| Shape__Area | double | Area the publisher computed in Web Mercator (EPSG:3857) square metres, which overstates ground area by about 1.7x at Philadelphia's latitude. Reproject geometry to EPSG:2272 for true area. |
| Shape__Length | double | Perimeter the publisher computed in Web Mercator (EPSG:3857) metres, which overstates ground length by about 1.3x at Philadelphia's latitude. |
| bbox | struct<xmin: double, ymin: double, xmax: double, ymax: double> | Per-row bounding box (xmin, ymin, xmax, ymax) in CRS84, the GeoParquet 1.1 covering column. Filter on it to skip row groups. |
| geometry | binary | Feature geometry as WKB in CRS84 (OGC:CRS84, longitude then latitude), reprojected from the service's EPSG:3857. |

## Quick Start

```python
import geopandas as gpd

gdf = gpd.read_parquet(
    "https://data.source.coop/nlebovits/phl-housing-demo/dor_parcel/dor_parcel.parquet"
)
print(gdf.head())
```

## STAC Metadata

- **root**: `../catalog.json`
- **parent**: `../catalog.json`

## Source

[https://opendataphilly.org/datasets/department-of-records-property-parcels/](https://opendataphilly.org/datasets/department-of-records-property-parcels/)

## Processing Notes

The scheduled refresh extracts each version from the DOR_Parcel FeatureServer. `collection.json` lists every version and its date. Each extract repairs invalid geometries. Some rows carry null geometry and sort to the end of the file. Column meanings come from the service's own field aliases.


## Citation

City of Philadelphia (2026). Philadelphia Housing and Land Use. Retrieved from OpenDataPhilly. Mirrored on Source Cooperative at https://source.coop/nlebovits/phl-housing-demo.


## Attribution

City of Philadelphia

## License

[other](https://metadata.phila.gov/#help/help-faqs/what-are-the-terms-of-use/)

## Contact

Nissim Lebovits <nissim.lebovits@radiant.earth>

## Known Issues

Some rows have no geometry.

`muniment_type`, `muniment_id`, `separated_rights`, `dor_review`, `opa_review`, `pwd_review`, `matchflag`, and the integer `status` are undocumented. Their field aliases repeat the column name and the city metadata portal returns no reachable data dictionary. They are carried as published rather than guessed.

`status` holds the codes 1, 2, 3, 4, 5, and 9, and is null on some rows. Code 1 is by far the most common. The meaning of each code is not published.


---

*Maintained in [nlebovits/phl-housing-demo](https://github.com/nlebovits/phl-housing-demo). `tools/apply_metadata.py` generates the schema table from `collection.json`.*
