#!/usr/bin/env python3
"""Build map.svg for The Sunday Ledger, Sunday 6 December 2026.

Reads Natural Earth 110m land GeoJSON (public dataset, fetched fresh from
github.com/nvkelso/natural-earth-vector) and writes an equirectangular
world map as a 368x148 SVG. Projection, shared with the front page pins:
  S = 368 / 360
  x = (lon + 180) * S
  y = 20 * S + (85 - lat) * S
Latitude is clamped to [-60, 85]; Antarctica below the cut-off is dropped.
Run from the repository root: python3 gen_map.py
"""

import json
from pathlib import Path

GEO = Path(__file__).resolve().parent / "ne_110m_land.geojson"
OUT = Path(__file__).resolve().parent / "map.svg"
MAP_W, MAP_H = 368, 148
S = MAP_W / 360.0
Y0 = 20.0 * S


def project(lon, lat):
    lat = max(-60.0, min(85.0, lat))
    x = (lon + 180.0) * S
    y = Y0 + (85.0 - lat) * S
    return round(x, 1), round(y, 1)


def ring_path(ring):
    pts = [project(lon, lat) for lon, lat in ring]
    ded = [pts[0]]
    for p in pts[1:]:
        if p != ded[-1]:
            ded.append(p)
    if len(ded) < 3:
        return ""
    return "M" + " L".join(f"{x},{y}" for x, y in ded) + " Z"


def main():
    data = json.loads(GEO.read_text())
    parts = []
    kept = 0
    for feat in data["features"]:
        bbox = feat.get("bbox") or []
        if bbox and bbox[3] < -58:
            continue
        geom = feat["geometry"]
        if geom["type"] == "Polygon":
            polys = [geom["coordinates"]]
        elif geom["type"] == "MultiPolygon":
            polys = geom["coordinates"]
        else:
            continue
        kept += 1
        for poly in polys:
            for ring in poly:
                d = ring_path(ring)
                if d:
                    parts.append(d)
    path_d = " ".join(parts)
    svg = (
        '<svg viewBox="0 0 368 148" width="368" height="148" '
        'xmlns="http://www.w3.org/2000/svg">'
        '<rect x="0" y="0" width="368" height="148" fill="#dfe7e0"/>'
        f'<path d="{path_d}" fill="#5f7a6e" fill-rule="evenodd" '
        'stroke="#46604f" stroke-width="0.5"/></svg>'
    )
    OUT.write_text(svg)
    print(f"features kept: {kept}")
    print(f"rings: {len(parts)}")
    print(f"svg bytes: {len(svg)}")


if __name__ == "__main__":
    main()
