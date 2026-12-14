"""Download the NUST H-12 campus from OpenStreetMap once and save a fixed raw snapshot.

    python -m campus.fetch_osm            # writes data/campus/raw/osm_snapshot.json

The request contains only the campus boundary (OSM way 407719491); no personal or project data is sent.
Everything else (graphs, places) is built offline from the saved snapshot by ``campus.build``, so results
never change when OpenStreetMap is edited later.

Map data © OpenStreetMap contributors, available under the Open Database License (ODbL).
"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import UTC, datetime
from pathlib import Path

CAMPUS_WAY_ID = 407719491  # amenity=university, "National University of Sciences and Technology (NUST)"
SNAPSHOT = Path(__file__).resolve().parent.parent / "data" / "campus" / "raw" / "osm_snapshot.json"
ENDPOINTS = (
    "https://overpass-api.de/api/interpreter",
    "https://maps.mail.ru/osm/tools/overpass/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
)
WALKABLE = (
    "footway|path|pedestrian|steps|service|unclassified|residential|tertiary|secondary|track|living_street"
)

# Bounding box of the campus boundary (south, west, north, east). Items are trimmed to the exact boundary
# polygon offline in campus.build; a bounding-box query is much lighter for the public servers than an area
# query.
BBOX = "33.6330,72.9790,33.6553,73.0055"

QUERY = f"""
[out:json][timeout:120][bbox:{BBOX}];
way({CAMPUS_WAY_ID});
out geom;
(
  way["highway"~"^({WALKABLE})$"];
  nwr["name"];
  node["barrier"~"^(gate|lift_gate|swing_gate|entrance)$"];
  node["entrance"];
);
out body geom;
"""


def fetch(query: str = QUERY, endpoints=ENDPOINTS, timeout: int = 180) -> dict:
    data = urllib.parse.urlencode({"data": query}).encode()
    errors = []
    for url in endpoints:
        request = urllib.request.Request(url, data=data, headers={"User-Agent": "campus-graph-builder/1.0"})
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:  # noqa: S310 (fixed https URLs)
                payload = json.loads(response.read().decode("utf-8"))
            if not payload.get("elements"):
                raise ValueError("response contained no elements")
            payload["_source"] = url
            return payload
        except (urllib.error.URLError, TimeoutError, ValueError, json.JSONDecodeError) as exc:
            errors.append(f"{url}: {exc}")
    raise RuntimeError("all Overpass endpoints failed:\n  " + "\n  ".join(errors))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m campus.fetch_osm", description="Download the campus snapshot."
    )
    parser.add_argument("--output", type=Path, default=SNAPSHOT)
    args = parser.parse_args(argv)

    payload = fetch()
    snapshot = {
        "fetched_utc": datetime.now(UTC).isoformat(timespec="seconds"),
        "source": payload.pop("_source"),
        "osm_base": payload.get("osm3s", {}).get("timestamp_osm_base"),
        "campus_way_id": CAMPUS_WAY_ID,
        "license": "Map data © OpenStreetMap contributors, Open Database License (ODbL)",
        "query": QUERY.strip(),
        "elements": payload["elements"],
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(snapshot, ensure_ascii=False, indent=1), encoding="utf-8")
    kinds = {}
    for el in snapshot["elements"]:
        kinds[el["type"]] = kinds.get(el["type"], 0) + 1
    print(
        f"Saved {args.output} ({len(snapshot['elements'])} elements: {kinds}; "
        f"OSM data as of {snapshot['osm_base']})"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
