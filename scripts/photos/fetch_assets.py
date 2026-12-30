"""
Downloads the CC0 textures and HDRIs the renders use, from Poly Haven (polyhaven.com, all CC0),
into the cache folder. Run once; files already there are kept.

    python scripts/photos/fetch_assets.py <cache dir>
"""

import json
import os
import sys
import urllib.request

UA = {"User-Agent": "cinderfield-photos/1.0 (https://github.com/Alexandra-Badea/cinderfield-coffee)"}

TEXTURES = {
    # surface: Poly Haven id
    "oak": "oak_veneer_01",  # the table under the bags
    "bench": "wood_table_worn",  # the packing bench
    "kitchen": "kitchen_wood",  # Monday's kitchen table
    "hessian": "hessian_230",  # the sack
    "concrete": "concrete_floor_02",  # the roastery floor
}
MAPS = {"Diffuse": "diff", "nor_gl": "nor", "Rough": "rough"}

HDRIS = {
    "studio": "brown_photostudio_02",
    "depot": "old_depot",
    "foundry": "industrial_workshop_foundry",
    "kitchen": "kiara_interior",
}


def get(url, path):
    if os.path.exists(path) and os.path.getsize(path) > 0:
        return
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r, open(path + ".part", "wb") as f:
        f.write(r.read())
    os.replace(path + ".part", path)
    print("got", os.path.basename(path))


def files(asset):
    with urllib.request.urlopen(urllib.request.Request(f"https://api.polyhaven.com/files/{asset}", headers=UA), timeout=60) as r:
        return json.load(r)


def main(cache):
    os.makedirs(cache, exist_ok=True)
    for name, asset in TEXTURES.items():
        f = files(asset)
        for key, short in MAPS.items():
            get(f[key]["2k"]["jpg"]["url"], os.path.join(cache, f"{name}_{short}.jpg"))
    for name, asset in HDRIS.items():
        get(files(asset)["hdri"]["2k"]["hdr"]["url"], os.path.join(cache, f"{name}.hdr"))


if __name__ == "__main__":
    main(sys.argv[1])
