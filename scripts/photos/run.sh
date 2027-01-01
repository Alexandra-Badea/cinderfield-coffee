#!/bin/sh
# Makes every product photo and the roast-day film, from scratch.
#
#   PYTHON=/path/to/python-with-bpy sh scripts/photos/run.sh            everything (about 1 hour on 8 cores)
#   PYTHON=... sh scripts/photos/run.sh bags                              only the product photos
#   PYTHON=... sh scripts/photos/run.sh film                              only the film
#
# PYTHON must be a Python 3.13 with `bpy`, `pillow`, `numpy` and `fonttools[woff]` installed (see README.md).
set -eu
cd "$(dirname "$0")/../.."
here=scripts/photos
cache=${CINDERFIELD_CACHE:-$here/.cache}
mkdir -p "$cache/fonts" "$cache/labels" "$cache/bags" "$cache/film"
export CINDERFIELD_ASSETS="$cache/assets"
export CINDERFIELD_PRODUCTS="$cache/products.json"
export CINDERFIELD_FONT_DISPLAY="$cache/fonts/bricolage.ttf"
export CINDERFIELD_FONT_SANS="$cache/fonts/instrument-sans.ttf"
what=${1:-all}

# the catalogue, the shop's fonts as TTF (Pillow can't read woff2), and the handwriting font for the stamp
node --disable-warning=MODULE_TYPELESS_PACKAGE_JSON -e "import('./src/data/products.ts').then(m=>console.log(JSON.stringify(m.products.map(p=>({slug:p.slug,name:p.name,origin:p.origin,roastLevel:p.roastLevel,decaf:p.decaf,art:p.art})))))" > "$CINDERFIELD_PRODUCTS"
"$PYTHON" -c "
from fontTools.ttLib import TTFont
for src, out in [('src/fonts/bricolage-grotesque-latin-standard-normal.woff2', '$CINDERFIELD_FONT_DISPLAY'), ('src/fonts/instrument-sans-latin-wght-normal.woff2', '$CINDERFIELD_FONT_SANS')]:
    t = TTFont(src); t.flavor = None; t.save(out)
"
[ -f "$cache/fonts/caveat.ttf" ] || curl -sSfL -o "$cache/fonts/caveat.ttf" "https://github.com/google/fonts/raw/main/ofl/caveat/Caveat%5Bwght%5D.ttf"
"$PYTHON" $here/fetch_assets.py "$CINDERFIELD_ASSETS"
"$PYTHON" $here/labels.py "$CINDERFIELD_PRODUCTS" "$CINDERFIELD_FONT_DISPLAY" "$CINDERFIELD_FONT_SANS" "$cache/labels" "$cache/fonts/caveat.ttf"

if [ "$what" = all ] || [ "$what" = bags ]; then
  "$PYTHON" $here/bags.py "$CINDERFIELD_PRODUCTS" "$cache/labels" "$cache/bags"
fi
if [ "$what" = all ] || [ "$what" = film ]; then
  for orient in land port; do
    for scene in sack drum tray bench cup; do
      "$PYTHON" $here/roast_day.py $scene $orient "$cache/labels" "$cache/film"
    done
  done
fi
"$PYTHON" $here/export.py "$cache/bags" "$cache/film" .
