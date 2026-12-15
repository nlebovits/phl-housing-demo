# Vacant Property Indicators — Land

Parcels across Philadelphia that the city's Vacant Property Indicators model flags as likely vacant land. The model was built by the Office of Innovation and Technology with Licenses and Inspections, the Office of Property Assessment, the Philadelphia Land Bank, and the Philadelphia Water Department.

Each parcel carries a `land_rank` between 0.5 and 1.0. The score measures how many independent administrative signals agree that a parcel is vacant, so a higher value means more agreement. A score of 1.0 means every indicator agrees.

The model reads administrative traces rather than observing the ground. A recently disconnected gas supply is one such signal, which is why a property that looks occupied from the street can still appear here.

`opa_id` joins to [dor_parcel](../dor_parcel). See [vacant_indicators_bldg](../vacant_indicators_bldg) for vacant structures.

Source: [Vacant Property Indicators](https://opendataphilly.org/datasets/vacant-property-indicators/) on OpenDataPhilly.

![vacancy](https://img.shields.io/badge/vacancy-blue) ![vacant land](https://img.shields.io/badge/vacant_land-blue) ![blight](https://img.shields.io/badge/blight-blue) ![property](https://img.shields.io/badge/property-blue)

## Versions

- `vacant_indicators_land.parquet` is the current extract. `collection.json` names its version in `version`.
- Each earlier version stays at `versions/<version>.parquet` and never changes. `collection.json` lists every version with its dates and checksum.

## Schema

| Column | Type | Description |
|--------|------|-------------|
| objectid | int64 | ArcGIS row identifier assigned by the source service. Not stable across extracts; do not join on it. |
| address | string | Street address. Join to dor_parcel on upper(trim(address)) = upper(trim(addr_std)). |
| owner1 | string | First recorded owner. |
| owner2 | string | Second recorded owner. |
| bldg_desc | string | Description of any structure on the parcel. |
| opa_id | string | Office of Property Assessment account number. Does not join to dor_parcel.pin. |
| lniaddresskey | string | Licenses and Inspections address key. |
| councildistrict | string | City Council District, as a string. |
| zoningbasedistrict | string | Zoning Base District code. |
| zipcode | string | Zip Code. |
| land_rank | double | The parcel's composite vacant-land indicator score divided by the highest possible score of six, so it takes 0.5, 0.667, 0.833, or 1.0; only parcels at 0.5 or above are published. |
| date_update | timestamp[us] | When the model last scored this parcel. |
| Shape__Area | double | Area the publisher computed in Web Mercator (EPSG:3857) square metres, which overstates ground area by about 1.7x at Philadelphia's latitude. Reproject geometry to EPSG:2272 for true area. |
| Shape__Length | double | Perimeter the publisher computed in Web Mercator (EPSG:3857) metres, which overstates ground length by about 1.3x at Philadelphia's latitude. |
| bbox | struct<xmin: double, ymin: double, xmax: double, ymax: double> | Per-row bounding box (xmin, ymin, xmax, ymax) in CRS84, the GeoParquet 1.1 covering column. Filter on it to skip row groups. |
| geometry | binary | Feature geometry as WKB in CRS84 (OGC:CRS84, longitude then latitude), reprojected from the service's EPSG:3857. |

## Quick Start

```python
import geopandas as gpd

gdf = gpd.read_parquet(
    "https://data.source.coop/nlebovits/phl-housing-demo/vacant_indicators_land/vacant_indicators_land.parquet"
)
print(gdf.head())
```

## STAC Metadata

- **root**: `../catalog.json`
- **parent**: `../catalog.json`

## Source

[https://opendataphilly.org/datasets/vacant-property-indicators/](https://opendataphilly.org/datasets/vacant-property-indicators/)

## Processing Notes

The scheduled refresh extracts each version from the Vacant_Indicators_Land FeatureServer. `collection.json` lists every version and its date. Rank semantics come from the city data team's [post on the OpenDataPhilly forum](https://groups.google.com/g/opendataphilly/c/anMKnNH3pqc), which states that a LAND_RANK of 0.50 or higher marks a property as likely vacant land and that "the greater the percentage value of either indicator, the more likely the property is vacant".


## Citation

City of Philadelphia (2026). Philadelphia Housing and Land Use. Retrieved from OpenDataPhilly. Mirrored on Source Cooperative at https://source.coop/nlebovits/phl-housing-demo.


## Attribution

City of Philadelphia

## License

[other](https://metadata.phila.gov/#help/help-faqs/what-are-the-terms-of-use/)

## Contact

Nissim Lebovits <nissim.lebovits@radiant.earth>

## Known Issues

Every parcel here scores at least 0.5, because that threshold is the condition for inclusion. The collection is not a census of vacant land, and it holds no record of parcels the model judged occupied.

`land_rank` takes only four values: 0.5, 0.667, 0.833, and 1.0. They are stored as floating point, so compare with a range rather than equality.

A flag is a model output, not a legal finding of vacancy.


---

*Maintained in [nlebovits/phl-housing-demo](https://github.com/nlebovits/phl-housing-demo). `tools/apply_metadata.py` generates the schema table from `collection.json`.*
