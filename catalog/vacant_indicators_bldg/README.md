# Vacant Property Indicators — Buildings

Parcels across Philadelphia that the city's Vacant Property Indicators model flags as holding a likely vacant building. It is the structural counterpart to [vacant_indicators_land](../vacant_indicators_land), built by the same inter-agency model.

Each parcel carries a `build_rank` between 0.5 and 1.0, measuring how many administrative signals agree the building is empty. Most parcels score 0.5 and few reach 1.0, so full agreement is rarer here than for vacant land.

`bldg_desc` describes the structure, and `councildistrict` and `zoningbasedistrict` are carried through for aggregation without a spatial join.

Source: [Vacant Property Indicators](https://opendataphilly.org/datasets/vacant-property-indicators/) on OpenDataPhilly.

![vacancy](https://img.shields.io/badge/vacancy-blue) ![vacant buildings](https://img.shields.io/badge/vacant_buildings-blue) ![blight](https://img.shields.io/badge/blight-blue) ![property](https://img.shields.io/badge/property-blue)

## Versions

- `vacant_indicators_bldg.parquet` is the current extract. `collection.json` names its version in `version`.
- Each earlier version stays at `versions/<version>.parquet` and never changes. `collection.json` lists every version with its dates and checksum.

## Schema

| Column | Type | Description |
|--------|------|-------------|
| objectid | int64 | ArcGIS row identifier assigned by the source service. Not stable across extracts; do not join on it. |
| address | string | Street address. Join to dor_parcel on upper(trim(address)) = upper(trim(addr_std)). |
| owner1 | string | First recorded owner. |
| owner2 | string | Second recorded owner. |
| bldg_desc | string | Description of the structure on the parcel. |
| opa_id | string | Office of Property Assessment account number. Does not join to dor_parcel.pin. |
| lniaddresskey | string | Licenses and Inspections address key (ArcGIS alias "L+I Address Key"). |
| councildistrict | string | City Council District (ArcGIS alias), as a string. |
| zoningbasedistrict | string | Zoning Base District code (ArcGIS alias). |
| zipcode | string | Zip Code (ArcGIS alias). |
| build_rank | double | Buildings: Vacancy Rank (ArcGIS alias). The parcel's composite vacancy-indicator score divided by the highest possible score of six, so it takes 0.5, 0.667, 0.833, or 1.0; only parcels at 0.5 or above are published. |
| date_update | timestamp[us] | When the model last scored this parcel. |
| Shape__Area | double | Area the publisher computed in Web Mercator (EPSG:3857) square metres, which overstates ground area by about 1.7x at Philadelphia's latitude. Reproject geometry to EPSG:2272 for true area. |
| Shape__Length | double | Perimeter the publisher computed in Web Mercator (EPSG:3857) metres, which overstates ground length by about 1.3x at Philadelphia's latitude. |
| bbox | struct<xmin: double, ymin: double, xmax: double, ymax: double> | Per-row bounding box (xmin, ymin, xmax, ymax) in CRS84, the GeoParquet 1.1 covering column. Filter on it to skip row groups. |
| geometry | binary | Feature geometry as WKB in CRS84 (OGC:CRS84, longitude then latitude), reprojected from the service's EPSG:3857. |

## Quick Start

```python
import geopandas as gpd

gdf = gpd.read_parquet(
    "https://data.source.coop/nlebovits/phl-housing-demo/vacant_indicators_bldg/vacant_indicators_bldg.parquet"
)
print(gdf.head())
```

## STAC Metadata

- **root**: `../catalog.json`
- **parent**: `../catalog.json`

## Source

[https://opendataphilly.org/datasets/vacant-property-indicators/](https://opendataphilly.org/datasets/vacant-property-indicators/)

## Processing Notes

The scheduled refresh extracts each version from the Vacant_Indicators_Bldg FeatureServer. `collection.json` lists every version and its date. Rank semantics come from the city data team's [post on the OpenDataPhilly forum](https://groups.google.com/g/opendataphilly/c/anMKnNH3pqc), which states that a BUILD_RANK of 0.50 or higher marks a property as a likely vacant building.


## Citation

City of Philadelphia (2026). Philadelphia Housing and Land Use. Retrieved from OpenDataPhilly. Mirrored on Source Cooperative at https://source.coop/nlebovits/phl-housing-demo.


## Attribution

City of Philadelphia

## License

[other](https://metadata.phila.gov/#help/help-faqs/what-are-the-terms-of-use/)

## Contact

Nissim Lebovits <nissim.lebovits@radiant.earth>

## Known Issues

Every parcel here scores at least 0.5, the threshold for inclusion, so the collection is not a census of vacant buildings.

`build_rank` takes only four values: 0.5, 0.667, 0.833, and 1.0. They are stored as floating point, so compare with a range rather than equality.

A building can appear sound from the street and still be flagged, because the model reads administrative signals rather than condition.


---

*Maintained in [nlebovits/phl-housing-demo](https://github.com/nlebovits/phl-housing-demo). `tools/apply_metadata.py` generates the schema table from `collection.json`.*
