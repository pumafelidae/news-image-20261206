#!/usr/bin/env python3
"""Render + verify The Sunday Ledger (news-image-20261206).

Steps:
  1. Build map.svg from the repo's Natural Earth GeoJSON (gen_map.py).
  2. Screenshot index.html twice (shoot06.mjs) into the scratch dir and
     require the two renders byte-identical (determinism: the harness runs
     the entry twice and requires the same bytes).
  3. Copy the render to repo entry.png and check: PNG signature, exactly
     1024x1024, at most 1 MiB.
  4. Check all 11 map pins against the equirectangular projection the
     page uses (map box 368x148, S = 368/360, y0 = 20*S, lat clamped
     [-60, 85]) within 1.5 px. (Geneva was dropped as a pin: it sits 6 px
     from London on this map and the two 12 px pins would overlap; the
     chess story stays in the grid and the DUE rail.)
Usage: python3 render_news06.py
"""

import hashlib
import re
import shutil
import struct
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SCRATCH = Path("/home/hatch/workspace/makefun/news-image-20261206-repo/scratch")
MAP_W, MAP_H = 368.0, 148.0
S = MAP_W / 360.0
Y0 = 20.0 * S

# (name, lon, lat) in the same order as the pin spans in index.html
PINS = [
    ("Fort Hood", -97.77, 31.13),
    ("Sanaa", 44.21, 15.35),
    ("Reko Diq", 62.10, 29.10),
    ("Bondi", 151.27, -33.89),
    ("Banjul", -16.58, 13.45),
    ("Yas Marina", 54.60, 24.47),
    ("London", -0.13, 51.51),
    ("Kingston Heath", 145.08, -37.98),
    ("Beaver Creek", -106.52, 39.60),
    ("Tirupati", 79.42, 13.63),
    ("Mt Fuji", 138.73, 35.36),
]


def project(lon, lat):
    lat = max(-60.0, min(85.0, lat))
    return (lon + 180.0) * S, Y0 + (85.0 - lat) * S


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def run(cmd, label, cwd=None):
    r = subprocess.run(cmd, cwd=cwd or ROOT, capture_output=True, text=True)
    if r.returncode != 0:
        print(f"FAIL {label}: exit {r.returncode}")
        print(r.stdout[-2000:])
        print(r.stderr[-2000:])
        sys.exit(1)
    return r


def main():
    ok = True
    print("== 1. map ==")
    run(["python3", "gen_map.py"], "gen_map")
    assert (ROOT / "map.svg").exists()
    print("map.svg built")

    print("== 2. renders ==")
    for tag in ("a", "b"):
        run(
            ["node", "shoot06.mjs",
             f"file://{ROOT}/index.html",
             str(SCRATCH / f"entry-{tag}.png")],
            f"shoot {tag}",
        )
    ha, hb = sha256(SCRATCH / "entry-a.png"), sha256(SCRATCH / "entry-b.png")
    print(f"render a: {ha[:16]}")
    print(f"render b: {hb[:16]}")
    if ha != hb:
        print("FAIL determinism: two renders differ")
        ok = False
    else:
        print("determinism: byte-identical")

    shutil.copyfile(SCRATCH / "entry-a.png", ROOT / "entry.png")
    data = (ROOT / "entry.png").read_bytes()
    print(f"== 3. entry.png: {len(data)} bytes ==")
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        print("FAIL PNG signature")
        ok = False
    w, h = struct.unpack(">II", data[16:24])
    print(f"dimensions: {w}x{h}")
    if (w, h) != (1024, 1024):
        print("FAIL dimensions (must be 1024x1024)")
        ok = False
    if len(data) > 1048576:
        print("FAIL size over 1 MiB")
        ok = False
    else:
        print(f"size OK: {len(data)} bytes ({len(data)/1048576:.2%} of 1 MiB)")

    print("== 4. map pins ==")
    html = (ROOT / "index.html").read_text()
    spans = re.findall(
        r'class="pin" style="left:([\d.]+)%;top:([\d.]+)%"', html)
    print(f"pins found in index.html: {len(spans)} (expected {len(PINS)})")
    if len(spans) != len(PINS):
        print("FAIL pin count")
        ok = False
    worst = 0.0
    for (name, lon, lat), (lx, ty) in zip(PINS, spans):
        px, py = project(lon, lat)
        ax, ay = float(lx) / 100 * MAP_W, float(ty) / 100 * MAP_H
        err = max(abs(ax - px), abs(ay - py))
        worst = max(worst, err)
        flag = "OK " if err <= 1.5 else "FAIL"
        print(f"  {flag} {name:14s} expect ({px:6.2f},{py:6.2f}) "
              f"actual ({ax:6.2f},{ay:6.2f}) err {err:.2f}px")
        if err > 1.5:
            ok = False
    print(f"worst pin error: {worst:.2f}px")
    print("== RESULT:", "PASS" if ok else "FAIL", "==")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
