# AGENTS.md — Land Use

Guidance for AI agents and LLMs working with this collection.

## Overview

Land use assigned to each parcel by the City Planning Commission. One polygon per parcel, recording the activity on the ground, which is distinct from what zoning permits.

Use this to ask what a place *is*. Use [zoning_basedistricts](../zoning_basedistricts) to ask what it *may become*.

## Accessing the data

```sql
INSTALL spatial; LOAD spatial;
INSTALL httpfs; LOAD httpfs;

SELECT * FROM read_parquet(
  'https://data.source.coop/nlebovits/phl-housing-demo/land_use/land_use.parquet'
) LIMIT 5;
```

Coordinates are longitude and latitude in CRS84 (WGS 84). DuckDB reads
`geometry` natively, so do not wrap it in `ST_GeomFromWKB`.

## Schema & field notes

The classification is hierarchical, one digit deeper at each level:

- `c_dig1` — major class, 1 through 9.
- `c_dig2` — sub-class, two digits, e.g. `11` under major class 1.
- `c_dig3` — finest class, three digits.

Major classes, which the first example query below counts:

| Code | Meaning |
|---|---|
| 1 | Residential |
| 2 | Commercial |
| 3 | Industrial |
| 4 | Civic / Institution |
| 5 | Transportation |
| 6 | Culture / Recreation |
| 7 | Park / Open Space |
| 8 | Water |
| 9 | Vacant |

The publisher defines every code in the [Land_Use layer description](https://services.arcgis.com/fLeGjb7u4uXqeF9q/arcgis/rest/services/Land_Use/FeatureServer/0), section "Land Use Codes and Descriptions", which also lists the 3-digit sub-classes. The 2-digit classes: 11 Residential Low Density, 12 Residential Medium Density, 13 Residential High Density, 21 Commercial Consumer, 22 Commercial Business/Professional, 23 Commercial Mixed Residential, 31 Industrial, 41 Civic/Institution, 51 Transportation, 52 Greened ROW, 61 Culture/Amusement, 62 Active Recreation, 71 Park/Open Space, 72 Cemetery, 81 Water, 91 Vacant, 92 Other/Unknown.

- `year` — survey year. A new survey adds a new year; list the years present with `SELECT DISTINCT year`.
- `vacbldg` — the publisher defines it as `V` for a vacant structure and `P` for a partially vacant one. Few rows carry either, so use the [vacancy collections](../vacant_indicators_bldg) for building vacancy.

## Data quality & usage notes

**The description columns are mostly unusable.** Most rows store a bare digit in `c_dig1desc` rather than a label, so a query returns `"1"` where you expect `"1 Residential"`. `c_dig2desc` and `c_dig3desc` behave the same way.

The numeric code columns are clean and fully populated. Read those and map them yourself, as the first query below does.

Each extract repairs invalid geometries. The file is Hilbert-sorted, so row groups carry spatial locality and a bbox filter can skip most of the file.

## Example queries

Label the major classes without touching the broken description columns:

```sql
SET VARIABLE base = 'https://data.source.coop/nlebovits/phl-housing-demo';

SELECT CASE c_dig1
         WHEN 1 THEN 'Residential'   WHEN 2 THEN 'Commercial'
         WHEN 3 THEN 'Industrial'    WHEN 4 THEN 'Civic/Institution'
         WHEN 5 THEN 'Transportation' WHEN 6 THEN 'Culture/Recreation'
         WHEN 7 THEN 'Park/Open Space' WHEN 8 THEN 'Water'
         WHEN 9 THEN 'Vacant'
       END AS land_use,
       count(*) AS parcels
FROM read_parquet(getvariable('base') || '/land_use/land_use.parquet')
GROUP BY 1 ORDER BY 2 DESC;
```

Where is vacant land zoned for housing? Residential zoning groups hold most of the result:

```sql
SET VARIABLE base = 'https://data.source.coop/nlebovits/phl-housing-demo';

SELECT z.zoninggroup, count(*) AS vacant_parcels
FROM read_parquet(getvariable('base') || '/land_use/land_use.parquet') l
JOIN read_parquet(getvariable('base') || '/zoning_basedistricts/zoning_basedistricts.parquet') z
  ON ST_Intersects(z.geometry, ST_Centroid(l.geometry))
WHERE l.c_dig1 = 9
GROUP BY 1 ORDER BY 2 DESC;
```

Residential density mix:

```sql
SET VARIABLE base = 'https://data.source.coop/nlebovits/phl-housing-demo';

SELECT c_dig2, count(*) AS parcels
FROM read_parquet(getvariable('base') || '/land_use/land_use.parquet')
WHERE c_dig2 IN (11, 12, 13)
GROUP BY 1 ORDER BY 1;
```

## Versions

`land_use.parquet` is always the current extract. Each earlier extract stays at
`versions/<version>.parquet` and never changes. `collection.json` lists every
version, with its checksum and the date the city last edited the rows.
`2026-08-26` is the first version. The publisher states no update cadence
([source](https://opendataphilly.org/datasets/land-use/)). The catalog checks the source daily and
records a new version at most every 7 days, and only when the rows changed.
See "Versions" in the [catalog guide](../AGENTS.md) for a query that
compares two versions.

## Related collections

- [zoning_basedistricts](../zoning_basedistricts) — permitted use, against actual use here.
- [dor_parcel](../dor_parcel) — the underlying property boundaries.
- [vacant_indicators_land](../vacant_indicators_land) — a model-based view of vacancy, narrower than land use class 9.
