# Affordable Housing Production

Affordable housing projects funded by the Division of Housing and Community Development and completed since 1994. DHCD funds developers to build and maintain affordable units across the city.

Each row is one project with its fiscal year of completion. Project types are rental, special needs, homeownership, and mixed use; the AGENTS.md queries count each. Each row records total units alongside accessible, sensory, and visitable unit counts, so accessibility can be measured directly.

`development_type` separates new construction from rehabilitation of vacant buildings and preservation of occupied ones. Read this against [vacant_indicators_bldg](../vacant_indicators_bldg) to see where rehabilitation has returned vacant structures to use.

Source: [Affordable Housing Production](https://opendataphilly.org/datasets/affordable-housing-production/) on OpenDataPhilly.

![affordable housing](https://img.shields.io/badge/affordable_housing-blue) ![development](https://img.shields.io/badge/development-blue) ![DHCD](https://img.shields.io/badge/DHCD-blue) ![housing production](https://img.shields.io/badge/housing_production-blue)

## Versions

- `affordable_housing.parquet` is the current extract. `collection.json` names its version in `version`.
- Each earlier version stays at `versions/<version>.parquet` and never changes. `collection.json` lists every version with its dates and checksum.

## Schema

| Column | Type | Description |
|--------|------|-------------|
| objectid | int64 | ArcGIS row identifier assigned by the source service. Not stable across extracts; do not join on it. |
| fiscal_year_complete | int32 | City fiscal year in which the project was completed. |
| project_name | string | Name of the housing project. |
| developer_name | string | Developer that DHCD funded to build or rehabilitate the project. |
| address | string | Street address of the project. |
| project_type | string | Rental, Special Needs, Homeownership, or Mixed Use, or several of these joined by semicolons. Also holds the literal strings 'null' and 'NULL'. |
| total_units | int32 | Housing units the project delivered. |
| accessible_units | int32 | Units within total_units built as accessible for people with mobility impairments. |
| sensory_units | int32 | Units within total_units adapted for people with hearing or vision impairments. |
| visitable_units | int32 | Units within total_units built to visitability standards. |
| development_type | string | New Construction, Rehab (unoccupied or vacant), or Preservation (occupied), sometimes several joined by semicolons. |
| status | string | Project status as the publisher records it, such as Complete. |
| bbox | struct<xmin: double, ymin: double, xmax: double, ymax: double> | Per-row bounding box (xmin, ymin, xmax, ymax) in CRS84, the GeoParquet 1.1 covering column. Filter on it to skip row groups. |
| geometry | binary | Feature geometry as WKB in CRS84 (OGC:CRS84, longitude then latitude), reprojected from the service's EPSG:3857. |

## Quick Start

```python
import geopandas as gpd

gdf = gpd.read_parquet(
    "https://data.source.coop/nlebovits/phl-housing-demo/affordable_housing/affordable_housing.parquet"
)
print(gdf.head())
```

## STAC Metadata

- **root**: `../catalog.json`
- **parent**: `../catalog.json`

## Source

[https://opendataphilly.org/datasets/affordable-housing-production/](https://opendataphilly.org/datasets/affordable-housing-production/)

## Processing Notes

The scheduled refresh extracts each version from the AffordableHousingProduction FeatureServer. `collection.json` lists every version and its date. The service names the layer "Affordable_Housing" and covers 1994 through September 2024, though the data includes projects completed in later fiscal years.


## Citation

City of Philadelphia (2026). Philadelphia Housing and Land Use. Retrieved from OpenDataPhilly. Mirrored on Source Cooperative at https://source.coop/nlebovits/phl-housing-demo.


## Attribution

City of Philadelphia

## License

[other](https://metadata.phila.gov/#help/help-faqs/what-are-the-terms-of-use/)

## Contact

Nissim Lebovits <nissim.lebovits@radiant.earth>

## Known Issues

A few projects have no geometry and sort to the end of the file. They hold attributes but cannot be mapped.

`project_type` and `development_type` hold multiple values separated by semicolons, such as "Rental;Special Needs;Mixed Use". Grouping on the raw column treats each combination as its own category. Split on ";" to count by individual type.

Both columns also mix a real null with the literal strings "null" and "NULL". Filter all three.

The dataset covers DHCD-funded projects only. Affordable housing built without DHCD funding does not appear.


---

*Maintained in [nlebovits/phl-housing-demo](https://github.com/nlebovits/phl-housing-demo). `tools/apply_metadata.py` generates the schema table from `collection.json`.*
