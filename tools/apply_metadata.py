#!/usr/bin/env python3
"""Apply the metadata that extraction cannot derive, as an idempotent last pass.

``tools/stac_versions.py`` rewrites ``table:columns`` from the parquet schema
on every new version, which drops any description written by hand. This pass
puts the descriptions back from ``tools/metadata.json`` and keeps the rest of
each collection in step with them:

- a description on every ``table:columns`` entry (fails on a column that
  ``metadata.json`` does not describe, so a new upstream column is seen)
- a title and description on every asset, version archives included
- every ``styles/*.json`` registered as a style asset, titled with its name
  and described both in the asset and in the style's ``metadata.description``
- the README schema table, regenerated from ``table:columns``
- ``file:size`` and ``file:checksum`` of every asset inside the tree, last,
  because the README and styles can change above
- the root's absolute ``self`` link (PORTO-CORE-081) and its ``icon`` link

It never touches ``updated``, version fields, or extents: a metadata pass is
not a sync from source (PORTO-CORE-057).

    python3 tools/apply_metadata.py          # write
    python3 tools/apply_metadata.py --check  # exit 1 if anything would change
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import stac_versions as stac  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "catalog"
META = json.loads((ROOT / "tools" / "metadata.json").read_text())
PUBLIC_BASE = "https://data.source.coop/nlebovits/phl-housing-demo"
STYLE = "application/vnd.mapbox.style+json"
# A second rel:license link once pointed every collection at the council
# districts dataset page. The terms of use are the license.
STRAY_LICENSE = "https://opendataphilly.org/datasets/city-council-districts/"
class MetadataError(Exception):
    """A collection lacks metadata this pass needs. The refresh rolls it back."""


ICON = {"rel": "icon", "href": "./_assets/logo.png", "type": "image/png",
        "title": "Philadelphia Housing and Land Use logo"}


def column_description(collection: str, name: str) -> str:
    own = META["collections"][collection]["columns"]
    if name in own:
        return own[name]
    if name in META["common_columns"]:
        return META["common_columns"][name]
    raise MetadataError(f"{collection}: column {name!r} has no description in "
                     "tools/metadata.json. Describe it from a cited source, "
                     "or state that the publisher defines none.")


def asset_text(catalog: Path, collection: str, key: str, asset: dict,
               doc: dict) -> tuple[str, str]:
    """The title and description an asset should carry."""
    meta = META["collections"][collection]
    title = doc["title"]
    if key == collection:
        return (asset.get("title") or f"{title} (GeoParquet)",
                "The current version, as GeoParquet in CRS84. Its URL never "
                "changes; `version` names the extract it holds."
                if "geometry" in [c["name"] for c in doc["table:columns"]] else
                "The current version, as Parquet with no geometry. Its URL "
                "never changes; `version` names the extract it holds.")
    if key.startswith(stac.ARCHIVE_PREFIX):
        version = key[len(stac.ARCHIVE_PREFIX):]
        return (asset.get("title") or f"{collection} as extracted on {version}",
                f"The version extracted on {version}, archived unchanged when a "
                "later extract replaced it.")
    if key == f"{collection}-tiles":
        return (f"{title} (PMTiles)",
                "Vector tiles of the current version for map rendering, layer "
                f"`{collection}`.")
    if key == "thumbnail":
        return (f"{title} thumbnail",
                "Preview rendered from the default style over a keyless "
                "basemap.")
    if key == "documentation":
        return (f"{title} README", "Human-readable description, schema, quick "
                "start, and known issues.")
    if key.startswith("styles/"):
        style = json.loads((catalog / collection / asset["href"]).read_text())
        return style["name"], meta["styles"][key]
    raise MetadataError(f"{collection}: asset {key!r} has no rule in apply_metadata.py")


def register_styles(catalog: Path, collection: str, assets: dict) -> None:
    for path in sorted((catalog / collection / "styles").glob("*.json")):
        key = f"styles/{path.stem}"
        if key not in assets:
            assets[key] = {"href": f"./styles/{path.name}", "type": STYLE,
                           "roles": ["style"]}


def describe_style_files(catalog: Path, collection: str) -> None:
    """Write each style's description into its own ``metadata.description``,
    so a browser that reads only the style file shows it too."""
    for key, text in META["collections"][collection].get("styles", {}).items():
        path = catalog / collection / f"{key}.json"
        style = json.loads(path.read_text())
        if (style.get("metadata") or {}).get("description") == text:
            continue
        style.setdefault("metadata", {})["description"] = text
        path.write_text(json.dumps(style, indent=2, ensure_ascii=False) + "\n")


def schema_table(doc: dict) -> str:
    rows = ["| Column | Type | Description |", "|--------|------|-------------|"]
    for c in doc["table:columns"]:
        text = c["description"].replace("|", "\\|")
        rows.append(f"| {c['name']} | {c['type']} | {text} |")
    return "\n".join(rows) + "\n"


def write_readme(catalog: Path, collection: str, doc: dict) -> None:
    path = catalog / collection / "README.md"
    text = path.read_text()
    new = re.sub(r"(## Schema\n\n).*?(\n## )",
                 lambda m: m.group(1) + schema_table(doc) + m.group(2),
                 text, count=1, flags=re.S)
    if new == text and "## Schema" not in text:
        raise MetadataError(f"{collection}: README.md has no '## Schema' section")
    path.write_text(new)


def refresh_files(base: Path, doc: dict) -> None:
    for asset in doc["assets"].values():
        href = asset["href"]
        if "://" in href:
            continue
        asset.update(stac.file_fields(base / href))


def apply_collection(collection: str, catalog: Path = CATALOG) -> None:
    """Apply tools/metadata.json to one collection. Idempotent."""
    root_title = json.loads((catalog / "catalog.json").read_text())["title"]
    path = catalog / collection / "collection.json"
    doc = json.loads(path.read_text())
    meta = META["collections"][collection]
    if "description" in meta:
        doc["description"] = meta["description"]
    for c in doc["table:columns"]:
        c["description"] = column_description(collection, c["name"])
    describe_style_files(catalog, collection)
    register_styles(catalog, collection, doc["assets"])
    for key, asset in doc["assets"].items():
        asset["title"], asset["description"] = asset_text(
            catalog, collection, key, asset, doc)
    doc["links"] = [link for link in doc["links"]
                    if not (link["rel"] == "license" and link["href"] == STRAY_LICENSE)]
    for link in doc["links"]:
        if link["rel"] in ("parent", "root"):
            link["title"] = root_title
    write_readme(catalog, collection, doc)
    refresh_files(path.parent, doc)
    stac.write_json(path, doc)


def apply_root(catalog: Path = CATALOG) -> None:
    path = catalog / "catalog.json"
    doc = json.loads(path.read_text())
    links = [link for link in doc["links"] if link["rel"] not in ("self", "icon")]
    links.insert(1, {"rel": "self", "href": f"{PUBLIC_BASE}/catalog.json",
                     "type": "application/json"})
    if (catalog / ICON["href"]).exists():
        links.append(dict(ICON))
    doc["links"] = links
    stac.write_json(path, doc)


def snapshot() -> dict[str, bytes]:
    return {str(p): p.read_bytes() for p in CATALOG.rglob("*")
            if p.is_file() and p.suffix in (".json", ".md")}


def main() -> int:
    check = "--check" in sys.argv[1:]
    before = snapshot() if check else {}
    apply_root()
    for collection in sorted(META["collections"]):
        apply_collection(collection)
    if check:
        after = snapshot()
        changed = sorted(k for k in after if before.get(k) != after[k])
        for k, v in before.items():
            Path(k).write_bytes(v)
        if changed:
            print("apply_metadata: these files are out of date; run "
                  "tools/apply_metadata.py and commit:")
            for k in changed:
                print(f"  {Path(k).relative_to(ROOT)}")
            return 1
        print("apply_metadata: catalog matches tools/metadata.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
