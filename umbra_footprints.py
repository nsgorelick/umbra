import json
from datetime import datetime
from typing import Any, Dict, List

import pystac

ROOT = "https://s3.us-west-2.amazonaws.com/umbra-open-data-catalog/stac/catalog.json"
OUT = "umbra_footprints.geojson"

# Optional: keep properties light (recommended)
KEEP_PROPS = {
    "datetime",
    "start_datetime",
    "end_datetime",
    "platform",
    "instruments",
    "sat:orbit_state",
    "sat:absolute_orbit",
    "collection",
    "gsd",
    "proj:epsg",
    "umbra:open-data-catalog",  # seen in Umbra docs
    "title",
}

def slim_properties(props: Dict[str, Any]) -> Dict[str, Any]:
    out = {}
    for k in KEEP_PROPS:
        if k in props:
            out[k] = props[k]
    # keep STAC basics if present
    for k in ("datetime", "start_datetime", "end_datetime"):
        if k in props:
            out[k] = props[k]
    return out

def main():
    cat = pystac.Catalog.from_file(ROOT)

    features: List[Dict[str, Any]] = []
    n_no_geom = 0

    for item in cat.get_all_items():
        geom = item.geometry  # GeoJSON geometry
        if not geom:
            n_no_geom += 1
            continue

        props = item.to_dict().get("properties", {}) or {}
        props_out = slim_properties(props)

        # Always include ID + href for traceability
        props_out["stac_id"] = item.id
        props_out["stac_self_href"] = item.get_self_href()

        features.append({
            "type": "Feature",
            "id": item.id,
            "geometry": geom,
            "properties": props_out,
        })

    fc = {"type": "FeatureCollection", "features": features}

    with open(OUT, "w") as f:
        json.dump(fc, f)

    print(f"Wrote {len(features)} features to {OUT}")
    print(f"Items missing geometry: {n_no_geom}")

if __name__ == "__main__":
    main()
