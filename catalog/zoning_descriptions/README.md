# Zoning Code Descriptions

The city's own decoder for Philadelphia zoning district codes. Each row pairs a code such as `RSA-5` with its written name, "Residential Single-Family Attached-5".

This is a lookup table with no geometry. Join `new_code` here to `long_code` in [zoning_basedistricts](../zoning_basedistricts) to label a zoning map. Every district polygon matches a row in this table.

The codes divide into residential (RSD, RSA, RTA, RM, RMX), commercial (CA, CMX), industrial (I, ICMX, IRMX), and special purpose (SP) families. See [AGENTS.md](AGENTS.md) for the join.

Source: [Zoning Descriptions](https://opendataphilly.org/datasets/zoning-descriptions/) on OpenDataPhilly.

![zoning](https://img.shields.io/badge/zoning-blue) ![lookup table](https://img.shields.io/badge/lookup_table-blue) ![codes](https://img.shields.io/badge/codes-blue) ![reference](https://img.shields.io/badge/reference-blue)

## Versions

- `zoning_descriptions.parquet` is the current extract. `collection.json` names its version in `version`.
- Each earlier version stays at `versions/<version>.parquet` and never changes. `collection.json` lists every version with its dates and checksum.

## Schema

| Column | Type | Description |
|--------|------|-------------|
| objectid | int32 | ArcGIS row identifier assigned by the source service. Not stable across extracts; do not join on it. |
| new_code | string | Zoning code with dashes, such as CMX-2.5. Joins to zoning_basedistricts.long_code. |
| code_description | string | Written name of the zoning code. |

## Quick Start

```python
import pandas as pd

df = pd.read_parquet(
    "https://data.source.coop/nlebovits/phl-housing-demo/zoning_descriptions/zoning_descriptions.parquet"
)
print(df.head())
```

## STAC Metadata

- **root**: `../catalog.json`
- **parent**: `../catalog.json`

## Source

[https://opendataphilly.org/datasets/zoning-descriptions/](https://opendataphilly.org/datasets/zoning-descriptions/)

## Processing Notes

The scheduled refresh fetches each version from the zoning_descriptions FeatureServer query endpoint with a paged query. `portolan extract arcgis` reports "0/0 layers" for services that advertise a table rather than a layer, so the CLI cannot carry it; see [portolan-cli#812](https://github.com/portolan-sdi/portolan-cli/issues/812). Each extract checks its row count against the service's count. `collection.json` lists every version and its date. The first version was written with DuckDB.


## Citation

City of Philadelphia (2026). Philadelphia Housing and Land Use. Retrieved from OpenDataPhilly. Mirrored on Source Cooperative at https://source.coop/nlebovits/phl-housing-demo.


## Attribution

City of Philadelphia

## License

[other](https://metadata.phila.gov/#help/help-faqs/what-are-the-terms-of-use/)

## Contact

Nissim Lebovits <nissim.lebovits@radiant.earth>

## Known Issues

The table has no geometry, so it renders no map and ships no styles. It is a join partner for the zoning layers.

The table covers base district codes only. Overlay symbols live in [zoning_overlays](../zoning_overlays).


---

*Maintained in [nlebovits/phl-housing-demo](https://github.com/nlebovits/phl-housing-demo). `tools/apply_metadata.py` generates the schema table from `collection.json`.*
