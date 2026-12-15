# AGENTS.md — repository guidance

This file is about working on the repository. For working with the data, read
[catalog/AGENTS.md](catalog/AGENTS.md), which publishes.

## What this repository is

The metadata for the [Philadelphia Housing and Land
Use](https://source.coop/nlebovits/phl-housing-demo) catalog: STAC JSON, map
styles, thumbnails, and documentation for ten collections mirrored from the
City of Philadelphia's ArcGIS services.

The data itself lives in the bucket and never in git.

## One publisher: the scheduled refresh

The refresh workflow is the only tool that writes data to the bucket. See
[docs/refresh.md](docs/refresh.md).

- `tools/refresh.py` extracts what changed. It stages the archive of the
  outgoing version and the new current files, then records the new version
  in `catalog/<coll>/collection.json`.
- `tools/upload_data.py` uploads the staged data. Archives under
  `versions/` go first, and it refuses to replace one that is already in the
  bucket.
- `tools/publish.py` uploads everything under `catalog/`, including every
  `AGENTS.md`.
- `.github/workflows/publish.yml` runs `tools/publish.py` when a change to
  `catalog/` lands on `main`. It uploads metadata only.

Never run `portolan push` on this catalog. It rewrites `<coll>/<coll>.parquet`
without archiving the version it replaces, and its `versions.json` state
knows nothing about the versions the Collections record.

Never edit the version assets in `collection.json` by hand. Each names an
archived file and its checksum, and the archive is only correct if the refresh
wrote both.

Run the refresh only from `main`. When a run publishes and then fails to
commit, git falls behind the bucket. The next run detects that and stops.
Commit the run's `refreshed-metadata` artifact first.

## The publish boundary

`catalog/` is the published catalog. Everything in it is published, and nothing
outside it ever is. Do not move a file into `catalog/` to make it publish, and
do not add a path outside `publish_dir` to `tools/publish.py`.

## Data never enters git

Never commit a GeoParquet, COG, PMTiles, Zarr, or COPC file. `.gitignore`
blocks the common suffixes. Thumbnails are the deliberate exception: they are
small, they let the repository render, and they are the artifact most likely to
need review in a pull request.

## Every documented query has to run

`tests/test_queries.py` extracts every SQL block from the `AGENTS.md` files
under `catalog/` and runs it against the published bucket. A recipe that fails
on the first try is worse than no recipe, because it costs the reader the time
to debug someone else's mistake.

Queries read the published URLs through a `SET VARIABLE base` prelude, so they
run as written from anywhere. Do not rewrite them to relative paths; those
resolve only for a reader who has already downloaded the catalog.

Set `QUERY_CHECK_REMOTE=0` to skip the network and run the rest.

## Claims carry their source

Every claim in a `catalog/**/AGENTS.md` is quoted from a source or measured
from the data. An invented join key or column name produces a confident wrong
answer that nothing downstream catches.

Never write a number measured from the data into a README or AGENTS.md:
no row counts, category counts, percentages, or quartiles. The data changes on
every refresh and the number goes stale. Describe what the data holds and give
a query that the reader can run. The current row count is `table:row_count`
in each `collection.json`. Codes, EPSG codes, dates, and thresholds that the
publisher defines are not data numbers.

Never write an extraction date into a README, an AGENTS.md, or a
`description`. Write that the refresh extracts each version, and point to
the version list in `collection.json`. Only a sentence about the first
version names a date. `tests/test_no_data_numbers.py` and
`tests/test_no_stale_dates.py` enforce both rules.

Three findings in this catalog came from outside the service metadata and are
cited where they are used: the building FCODE key from the
[PASDA metadata record](https://www.pasda.psu.edu/uci/FullMetadataDisplay.aspx?file=PhiladelphiaBuildings2017.xml),
the vacancy rank semantics from the city data team's
[forum post](https://groups.google.com/g/opendataphilly/c/anMKnNH3pqc), and
the land use code list from the Land_Use layer description. Column descriptions
live in `tools/metadata.json`; `tools/apply_metadata.py` writes them into
each `collection.json` and README schema table after every refresh.

## Styles are verified against the data

Every `match` branch and `step` boundary in `catalog/**/styles/*.json` was
checked against a query on the published data. A legend listing categories the
data lacks is the most common visible defect in a new catalog, and this one
shipped with three of them before they were caught.

Re-verify after changing a style. A branch that matches nothing paints its
features with the fallback colour while the legend claims otherwise.

`tools/check_styles.py` runs this check on every refresh. A refresh that
empties a branch or a step class, or that brings a value no branch names, is
held back and reported.

Two specific traps in this data:

- Vacancy ranks are repeating decimals (`0.6666666700000001`). A `match` on
  `0.67` matches nothing. Use `step`.
- Land use codes 52, 72, 81, 91, and 92 are easy to omit. Code 91 alone covers
  a large share of parcels.

## The conformance allow-list

`ACCEPTED` in `tests/test_conformance.py` ships empty. Never add an entry
without a matching row in `docs/conformance.md` giving the rule, where it
fires, why it is accepted, and the issue tracking its removal.

## Running the gates

```bash
python3 -m venv .venv
.venv/bin/pip install 'rashid>=0.5.2,<0.6.0' stac-check duckdb pyarrow
.venv/bin/python3 tests/run_all.py
```

Run through the virtualenv interpreter so the gates find the rashid you chose
rather than whatever is on PATH.
