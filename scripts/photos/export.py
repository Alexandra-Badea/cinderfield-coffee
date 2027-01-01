"""
Turns the renders into the files the site serves.

    python scripts/photos/export.py <bag renders dir> <film renders dir> <repo root>

- public/photos/bags/<slug>.jpg      product photos, 1200 × 1500 (4:5); Next's image optimiser makes the smaller sizes
- public/email/bags/<slug>.jpg       small photos for the order emails, 240 × 300
- public/roast-day/land/<frame>.webp the film for landscape screens, 1600 × 900
- public/roast-day/port/<frame>.webp the film for phones held upright, 720 × 1280
- src/data/bag-photos.json           which coffees have a photo (the others keep their drawn bag)
"""

import glob
import json
import os
import sys

from PIL import Image, ImageFilter


def main(bags, film, root):
    out_bags = os.path.join(root, "public/photos/bags")
    out_email = os.path.join(root, "public/email/bags")
    os.makedirs(out_bags, exist_ok=True)
    slugs = []
    for path in sorted(glob.glob(os.path.join(bags, "*.png"))):
        slug = os.path.basename(path)[:-4]
        im = Image.open(path).convert("RGB")
        im.save(os.path.join(out_bags, f"{slug}.jpg"), quality=84, optimize=True, progressive=True)
        # the email shows the bag small: crop in on it so it still reads
        w, h = im.size
        crop = im.crop((int(w * 0.16), int(h * 0.1), int(w * 0.84), int(h * 0.95)))
        crop.resize((240, 300), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.2, 60, 2)).save(os.path.join(out_email, f"{slug}.jpg"), quality=86, optimize=True)
        slugs.append(slug)
        print("bag", slug)
    if slugs:
        with open(os.path.join(root, "src/data/bag-photos.json"), "w") as f:
            f.write(json.dumps(sorted(slugs), indent=2) + "\n")

    for orient in ("land", "port"):
        out = os.path.join(root, "public/roast-day", orient)
        os.makedirs(out, exist_ok=True)
        for path in sorted(glob.glob(os.path.join(film, f"*-{orient}.png"))):
            name = os.path.basename(path)[: -len(f"-{orient}.png")]
            im = Image.open(path).convert("RGB")
            im.save(os.path.join(out, f"{name}.webp"), quality=68, method=6)
        print("film", orient, len(os.listdir(out)), "frames")


if __name__ == "__main__":
    main(*sys.argv[1:4])
