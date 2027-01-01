"""
One product photo per coffee: the bag on an oak table, a sheet of brown paper under one corner,
a few beans in front, soft window light from the left. Same set, light and camera for every bag,
only the bag's colour and print change.

    python scripts/photos/bags.py <products.json> <labels dir> <out dir> [slug ...] [--preview]
"""

import json
import math
import random
import sys

sys.path.insert(0, __import__("os").path.dirname(__file__))
import common as C  # noqa: E402

W, H = 1200, 1500  # 4:5; the square crop is the middle 1200 × 1200


def build(product, label_png):
    s = C.reset(samples=96)
    C.world_hdri("studio.hdr", strength=0.05, rotation=math.radians(140), tint=(1.0, 0.96, 0.9))

    # table and wall
    table = C.plane("Table", (2.4, 2.4), mat=C.pbr("Oak", "oak", scale=0.9, rough_mul=0.9, normal=0.6, tint=(0.8, 0.68, 0.56)))
    table.rotation_euler.z = math.radians(4)
    wall_m, nt, bsdf = C.material("Wall")
    bsdf.inputs["Base Color"].default_value = (*C.srgb("#b3a08b"), 1)
    bsdf.inputs["Roughness"].default_value = 0.95
    C.noise_bump(nt, bsdf, scale=60, strength=0.25, distance=0.002)
    wall = C.plane("Wall", (2.4, 1.2), location=(0, 1.1, 0.6), mat=wall_m)
    wall.rotation_euler.x = math.radians(90)

    # brown paper under the bag's front-left corner, its corners lifting a little
    paper = C.plane("Paper", (0.36, 0.27), mat=C.kraft_paper(), subdiv=60)
    for v in paper.data.vertices:
        d = max(0.0, max(abs(v.co.x) / 0.18, abs(v.co.y) / 0.135) - 0.72)
        v.co.z = 0.0006 + 0.018 * d * d
    paper.location = (-0.07, -0.05, 0)
    paper.rotation_euler.z = math.radians(-14)
    C.add_subsurf(paper, 1)

    # the bag
    bag = C.bag_mesh("Bag", seed=len(product["slug"]))
    bag.data.materials.append(C.bag_material("BagPaper", product["art"], label_png))
    bag.rotation_euler.z = math.radians(7)
    bag.location = (0, 0, 0.0007)
    C.tin_tie(product["art"], bag)

    # beans in front of it, the same scatter for every bag
    rng = random.Random(7)
    beans = C.bean_set("Bean", C.bean_material("Roasted", roughness=0.38, oil=0.25 if product["roastLevel"] >= 4 else 0.08))
    pts = []
    spots = [(0.07, -0.072), (0.083, -0.084), (0.094, -0.07), (0.079, -0.099), (0.101, -0.091), (0.112, -0.078), (0.092, -0.112),
             (0.118, -0.104), (0.131, -0.088), (0.06, -0.118), (0.138, -0.121), (0.156, -0.096), (-0.105, -0.098), (-0.088, -0.121), (-0.122, -0.132)]
    for x, y in spots:
        pts.append((x + rng.uniform(-0.003, 0.003), y + rng.uniform(-0.003, 0.003), 0.0))
    C.scatter(beans, pts, rng)

    # window light from the left, a soft bounce from the right, a touch of warmth from behind
    C.area_light((-0.85, 0.02, 0.42), (0, 0, 0.1), size=(0.6, 0.9), energy=44, kelvin=5300)
    C.area_light((0.75, -0.55, 0.3), (0, 0, 0.1), size=(0.8, 0.8), energy=2.2, kelvin=4300)
    C.area_light((0.3, 0.55, 0.55), (0, 0, 0.15), size=(0.5, 0.5), energy=4, kelvin=3400)

    target = (0.0, -0.01, 0.108)
    dist, az, el = 0.7, math.radians(17), math.radians(11)
    loc = (target[0] + dist * math.sin(az) * math.cos(el), target[1] - dist * math.cos(az) * math.cos(el), target[2] + dist * math.sin(el))
    # focus on the label
    C.camera(loc, target, lens=70, fstop=7.1, focus=(0.0, -0.035, 0.11))
    return s


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    preview = "--preview" in sys.argv
    products, labels, out = json.load(open(args[0])), args[1], args[2]
    only = set(args[3:])
    for p in products:
        if only and p["slug"] not in only:
            continue
        build(p, f"{labels}/{p['slug']}.png")
        scale = 0.3 if preview else 1
        C.render(f"{out}/{p['slug']}.png", int(W * scale), int(H * scale), samples=48 if preview else None)
        print("bag", p["slug"], flush=True)


if __name__ == "__main__":
    main()
