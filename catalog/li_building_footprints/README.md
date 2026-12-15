# Building Footprints

Outlines of buildings and related structures across Philadelphia, captured photogrammetrically from aerial imagery. The layer covers residential, commercial, and industrial buildings, along with isolated garages, mobile homes, sheds, greenhouses, silos, and buildings under construction that have walls.

Each polygon carries an approximate height (`approx_hgt`), a footprint area in square feet, and a feature code. The published FCODE key defines 1810 as Building and 1830 as Tank. Nearly every row is a building, and tanks are rare.

Join a footprint to its parcel in [dor_parcel](../dor_parcel) spatially. `parcel_id_num` rarely matches a parcel identifier. See [AGENTS.md](AGENTS.md) for the join.

Source: [Building Footprints](https://opendataphilly.org/datasets/building-footprints/) on OpenDataPhilly.

![buildings](https://img.shields.io/badge/buildings-blue) ![footprints](https://img.shields.io/badge/footprints-blue) ![planimetric](https://img.shields.io/badge/planimetric-blue) ![structures](https://img.shields.io/badge/structures-blue)

## Versions

- `li_building_footprints.parquet` is the current extract. `collection.json` names its version in `version`.
- Each earlier version stays at `versions/<version>.parquet` and never changes. `collection.json` lists every version with its dates and checksum.

## Schema

| Column | Type | Description |
|--------|------|-------------|
| objectid | int64 | ArcGIS row identifier assigned by the source service. Not stable across extracts; do not join on it. |
| bin | string | Building Identification Number, unique across rows. |
| fcode | int16 | Feature code: 1810 = Building, 1830 = Tank, per the PASDA record. A small share of rows hold 0, which the key does not define. |
| address | string | Street address of the building. |
| building_name | string | Name of the building, populated only for named buildings. |
| base_elevation | double | Ground elevation at the footprint, in feet. |
| approx_hgt | int16 | Approximate height in feet above the base elevation. |
| max_hgt | double | Maximum elevation of non-ground points within the footprint minus the base elevation, in feet. |
| parcel_id_num | string | Parcel identifier from the department named in parcel_id_source. Rarely matches dor_parcel.basereg. |
| parcel_id_source | string | Department that supplied parcel_id_num: PWD (Water Department) or DOR (Department of Records). |
| dor_alternate_addr | string | Alternate address form from the Department of Records. |
| square_ft | int32 | Footprint area in square feet, computed by the publisher. |
| Shape__Area | double | Area the publisher computed in Web Mercator (EPSG:3857) square metres, which overstates ground area by about 1.7x at Philadelphia's latitude. Reproject geometry to EPSG:2272 for true area. |
| Shape__Length | double | Perimeter the publisher computed in Web Mercator (EPSG:3857) metres, which overstates ground length by about 1.3x at Philadelphia's latitude. |
| bbox | struct<xmin: double, ymin: double, xmax: double, ymax: double> | Per-row bounding box (xmin, ymin, xmax, ymax) in CRS84, the GeoParquet 1.1 covering column. Filter on it to skip row groups. |
| geometry | binary | Feature geometry as WKB in CRS84 (OGC:CRS84, longitude then latitude), reprojected from the service's EPSG:3857. |

## Quick Start

```python
import geopandas as gpd

gdf = gpd.read_parquet(
    "https://data.source.coop/nlebovits/phl-housing-demo/li_building_footprints/li_building_footprints.parquet"
)
print(gdf.head())
```

## STAC Metadata

- **root**: `../catalog.json`
- **parent**: `../catalog.json`

## Source

[https://opendataphilly.org/datasets/building-footprints/](https://opendataphilly.org/datasets/building-footprints/)

## Processing Notes

The scheduled refresh extracts each version from the LI_BUILDING_FOOTPRINTS FeatureServer. `collection.json` lists every version and its date. The FCODE key comes from the [PASDA metadata record](https://www.pasda.psu.edu/uci/FullMetadataDisplay.aspx?file=PhiladelphiaBuildings2017.xml), which states "FCODE Key 1810 = Building 1830 = Tank". The same record describes the capture rules, including a 150 square foot minimum structure size.


## Citation

City of Philadelphia (2026). Philadelphia Housing and Land Use. Retrieved from OpenDataPhilly. Mirrored on Source Cooperative at https://source.coop/nlebovits/phl-housing-demo.


## Attribution

City of Philadelphia

## License

[other](https://metadata.phila.gov/#help/help-faqs/what-are-the-terms-of-use/)

## Contact

Nissim Lebovits <nissim.lebovits@radiant.earth>

## Known Issues

A small share of rows carry `fcode` = 0, which the published key does not define. It covers only 1810 and 1830.

A few rows have a null `approx_hgt`. Filter them out before you analyse height.

Tippecanoe dropped features from z10 and z11 tiles to stay under its 200,000-feature limit. The GeoParquet is complete.


---

*Maintained in [nlebovits/phl-housing-demo](https://github.com/nlebovits/phl-housing-demo). `tools/apply_metadata.py` generates the schema table from `collection.json`.*
