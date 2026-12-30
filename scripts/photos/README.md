# Product photos and the roast-day film

Everything photographic on the site is rendered in Blender from these scripts: one product photo per coffee, and the frames of "Roasted Friday", the film on the home page. They are CGI, the way most packaging shots are made. A real roastery can swap in its own photos and footage with the same file names (see [Swapping in real photos](#swapping-in-real-photos)).

| Script | Makes |
|---|---|
| `labels.py` | The printed front of each bag: wordmark, label with the coffee's pattern, name, origin, roast dots, 250g, and a red "Roasted: ____" rubber stamp with the date left blank. The film's bag gets "Friday" written in. |
| `bags.py` | The product photos: each bag on an oak table, brown paper under one corner, a few beans, soft window light from the left. Same set, light and camera for every coffee. |
| `roast_day.py` | The film's frames, in five scenes: the sack of green beans, the drum (beans turning from green to brown), the cooling tray (arms sweeping), the packing bench (a focus pull from the filling bag to the sealed, stamped one), and Monday's cup (the light warming). Each in landscape (1600 × 900) and upright phone (720 × 1280) framing. |
| `export.py` | Web files: `public/photos/bags/*.jpg`, `public/email/bags/*.jpg`, `public/roast-day/{land,port}/*.webp`, and `src/data/bag-photos.json` (which coffees have a photo). |
| `fetch_assets.py` | Downloads the textures and HDRIs (all CC0, from [Poly Haven](https://polyhaven.com)). |
| `common.py` | Shared pieces: materials, coffee beans, the bag model, lights and camera. |

## Running it

You need Node, and Python 3.13 with Blender as a module:

```bash
python3.13 -m venv .venv-photos
.venv-photos/bin/pip install bpy==5.3.1 pillow numpy "fonttools[woff]"
PYTHON=.venv-photos/bin/python sh scripts/photos/run.sh        # or: run.sh bags / run.sh film
```

On a bare Linux server, `bpy` also wants `libGL`, `libSM` and `libICE` (`mesa-libGL libSM libICE` on Fedora and Amazon Linux, `libgl1 libsm6 libice6` on Debian and Ubuntu). Rendering is CPU-only: the nine bags take about 25 minutes on 8 cores, the film about 45. Downloads, fonts and renders go in `scripts/photos/.cache/` (ignored by git).

After a new render of the film, raise `FILM_VERSION` in `src/lib/roast-film.ts` so browsers fetch the new frames.

## Swapping in real photos

- **Product photos**: a 4:5 photo per coffee, at least 1200 × 1500, saved as `public/photos/bags/<slug>.jpg`, with the slug listed in `src/data/bag-photos.json`. Keep the bag in the middle of the frame: small thumbnails crop in on it. A coffee missing from the list shows its drawn bag instead.
- **The film**: frames for each scene as `public/roast-day/land/<scene>-<n>.webp` (1600 × 900) and `public/roast-day/port/<scene>-<n>.webp` (720 × 1280), with the frame counts in `src/lib/roast-film.ts`. Frames exported from a video clip work well: 8 to 30 per scene is plenty, since the page blends between them. The steam is drawn by the page; set `steam` to `undefined` for a scene whose footage already has its own.

## Credits

Textures and HDRIs: Poly Haven (CC0): oak_veneer_01, wood_table_worn, kitchen_wood, hessian_230, concrete_floor_02, brown_photostudio_02, old_depot, industrial_workshop_foundry, kiara_interior. The handwritten "Friday" on the stamp is set in Caveat (SIL Open Font License).
