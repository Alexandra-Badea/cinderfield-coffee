"""
"Roasted Friday": the frames for the scroll film on the home page, one scene at a time.

    python scripts/photos/roast_day.py <scene> <land|port> <labels dir> <out dir> [--preview]

Scenes, in order:
  sack   green beans in a jute sack on the roastery floor, a scoop in them (1 frame)
  drum   inside the roaster's drum as it turns, the beans going from green to brown (8 frames)
  tray   the cooling tray, its arms sweeping the beans, chaff on top (10 frames)
  bench  the packing bench: a bag filling on the scale, then the sealed, stamped bag (2 frames, a focus pull)
  cup    Monday: a cup on the kitchen table beside the bag, the light warming up (2 frames)

The page draws these on a canvas and scrubs through them as you scroll. Steam is added there,
so it can drift on its own.
"""

import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Euler, Vector  # noqa: E402

import common as C  # noqa: E402

SIZE = {"land": (1600, 900), "port": (720, 1280)}

# roast colour, from green beans to a medium roast
STAGES = ["#8d966a", "#a9a46f", "#c2a467", "#b17c45", "#8e5631", "#6b3c22", "#51301c", "#3e2517"]


def mix_hex(a, b, t):
    pa, pb = C.srgb(a), C.srgb(b)
    return tuple(x + (y - x) * t for x, y in zip(pa, pb))


def set_bean_colour(mat, lin, roughness=None):
    ramp = next(n for n in mat.node_tree.nodes if n.type == "VALTORGB")
    ramp.color_ramp.elements[0].color = (*[v * 0.72 for v in lin], 1)
    ramp.color_ramp.elements[1].color = (*[min(1, v * 1.3) for v in lin], 1)
    if roughness is not None:
        next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Roughness"].default_value = roughness


def frame_camera(orient, land, port):
    """land/port: (location, target, lens, fstop, focus)"""
    loc, target, lens, fstop, focus = land if orient == "land" else port
    return C.camera(loc, target, lens=lens, fstop=fstop, focus=focus)


# ---------- 1. the sack ----------


def sack_print():
    """Stencilled lettering on the sack, as green coffee arrives: origin, lot and weight"""
    from PIL import Image, ImageDraw, ImageFilter, ImageFont

    w, h = 2048, 1024
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    font = ImageFont.truetype(FONTS["display"], 120)
    font.set_variation_by_axes([96, 760, 80])
    small = ImageFont.truetype(FONTS["sans"], 64)
    small.set_variation_by_axes([700])
    ink = (52, 40, 30, 215)
    # the front of the sack is u 0.5–1 (θ from π to 2π); centre the print on u 0.75
    cx = int(w * 0.79)
    # the sack's body is v 0–0.72 of the texture (the rest is the rolled rim), so keep the print low
    dy = 230
    d.text((cx, 330 + dy), "HUILA · COLOMBIA", font=font, fill=ink, anchor="mm")
    d.text((cx, 470 + dy), "LA PLATA  ·  LOT 27", font=small, fill=ink, anchor="mm")
    d.text((cx, 580 + dy), "NET 70 KG", font=small, fill=ink, anchor="mm")
    d.rectangle([cx - 520, 230 + dy, cx + 520, 640 + dy], outline=ink, width=14)
    # stencil ink soaks unevenly into the weave
    noise = Image.effect_noise((w // 4, h // 4), 70).resize((w, h), Image.BICUBIC)
    a = img.getchannel("A")
    a = Image.composite(a, Image.new("L", a.size, 0), Image.eval(noise, lambda v: 255 if v > 95 else int(v * 1.6)))
    img.putalpha(a.filter(ImageFilter.GaussianBlur(1.5)))
    path = os.path.join(OUT, "_sack_print.png")
    img.save(path)
    return path


def sack(orient):
    s = C.reset(samples=128)
    C.world_hdri("depot.hdr", strength=0.35, rotation=math.radians(200), tint=(1.0, 0.92, 0.82))
    C.plane("Floor", 6, mat=C.pbr("Concrete", "concrete", scale=1.2, tint=(0.75, 0.68, 0.6), normal=0.8))

    hessian = C.pbr("Hessian", "hessian", scale=7.0, tint=(0.8, 0.66, 0.5), rough_mul=1.0, normal=1.0)
    # the printed lettering goes over the weave
    nt = hessian.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    base_link = bsdf.inputs["Base Color"].links[0]
    uv = nt.nodes.new("ShaderNodeUVMap")
    pr = C.image_node(nt, sack_print(), extension="CLIP")
    nt.links.new(uv.outputs["UV"], pr.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    nt.links.new(pr.outputs["Alpha"], C.sock(mix, "Factor_Float"))
    nt.links.new(base_link.from_socket, C.sock(mix, "A_Color"))
    nt.links.new(pr.outputs["Color"], C.sock(mix, "B_Color"))
    nt.links.new(C.out_sock(mix, "Result_Color"), bsdf.inputs["Base Color"])

    rng = random.Random(3)

    def sack_body(name, height, radius, rolled, location, open_top=True):
        # profile: (radius, height), from the floor up, then the rolled-down rim
        prof = []
        for i in range(40):
            t = i / 39
            z = t * height
            r = radius * (0.82 + 0.18 * math.sin(min(1, t * 1.6) * math.pi / 2)) * (1 - 0.06 * t * t)
            if i == 0:
                r *= 0.9
            prof.append((r, z))
        if rolled:
            top_r, top_z = prof[-1]
            for i in range(1, 13):
                a = math.pi * i / 12
                prof.append((top_r + 0.028 * (1 - math.cos(a)) + 0.006, top_z + 0.03 * math.sin(a)))
            prof.append((top_r + 0.07, top_z - 0.01))
            prof.append((top_r + 0.075, top_z - 0.07))
        else:
            # tied off: gathered to a neck
            top_r, top_z = prof[-1]
            for i in range(1, 9):
                t = i / 8
                prof.append((top_r * (1 - 0.82 * t), top_z + 0.06 * math.sin(t * math.pi / 2)))
            prof.append((0.03, top_z + 0.14))
        o = C.lathe(name, prof, segments=128, mat=hessian, location=location)
        # sacks slump: wobble the surface
        for v in o.data.vertices:
            a = math.atan2(v.co.y, v.co.x)
            k = 0.012 * math.sin(3 * a + rng.random()) + 0.006 * math.sin(7 * a + v.co.z * 20) + 0.004 * math.sin(v.co.z * 30 + a * 2)
            v.co.x += math.cos(a) * k
            v.co.y += math.sin(a) * k
        C.add_subsurf(o, 1)
        return o

    sack_body("Sack", 0.5, 0.24, True, (0, 0, 0))
    sack_body("SackBehind", 0.62, 0.25, False, (0.55, 0.62, 0)).rotation_euler.z = 1.2
    sack_body("SackBehind2", 0.6, 0.25, False, (-0.38, 0.85, 0)).rotation_euler.z = 2.4

    # the beans: a heap filling the open sack
    green = C.bean_material("Green", color="#7f8b5f", roughness=0.7)
    beans = C.bean_set("G", green, count=8)
    inner = 0.215
    top = 0.5
    pts = C.pile_points(rng, 2600, inner, 0.05, center=(0, 0, top - 0.005), spacing=0.0072, falloff=1.6)
    C.scatter(beans, pts, rng, flat=False)
    # under the top layer, so no gaps show through
    C.lathe("Under", [(0.0, top - 0.004), (inner + 0.01, top - 0.012), (inner + 0.01, top - 0.03), (0.0, top - 0.03)], segments=96, mat=C.plain("GreenUnder", C.srgb("#5d664a"), 0.8))
    # a scoop in the beans, half full
    steel = C.brushed_steel("Scoop", roughness=0.22)
    cup = C.lathe("ScoopCup", [(0.0, 0.0), (0.045, 0.002), (0.05, 0.01), (0.052, 0.07), (0.054, 0.072), (0.05, 0.072), (0.048, 0.012), (0.0, 0.006)], mat=steel)
    handle = C.lathe("ScoopHandle", [(0.0, 0.0), (0.009, 0.0), (0.01, 0.12), (0.0, 0.122)], segments=24, mat=steel)
    handle.parent = cup
    handle.location = (0.0, 0.0, 0.036)
    handle.rotation_euler = Euler((0, math.radians(90), 0))
    handle.location.x = 0.05
    cup.location = (-0.06, -0.06, top + 0.02)
    cup.rotation_euler = Euler((math.radians(-28), math.radians(12), math.radians(-35)))
    inside = C.pile_points(rng, 60, 0.042, 0.02, center=(0, 0, 0.03), spacing=0.0072)
    for b in C.scatter(beans, inside, rng, flat=False):
        b.parent = cup
    # a few beans spilled on the floor
    spill = [(0.2 + rng.uniform(-0.12, 0.2), -0.3 + rng.uniform(-0.12, 0.1), 0.0) for _ in range(26)]
    C.scatter(beans, spill, rng)

    # low morning sun through the roller door, from the left
    C.sun((0.85, 0.25, -0.42), strength=5.5, kelvin=4100, angle=2.5)
    C.area_light((0.6, -1.2, 0.8), (0, 0, 0.4), size=(1.2, 1.2), energy=60, kelvin=5200)
    frame_camera(
        orient,
        ((0.42, -1.22, 0.86), (0.0, 0.0, 0.36), 50, 3.2, (-0.06, -0.06, 0.52)),
        ((0.34, -1.25, 0.95), (0.0, 0.02, 0.33), 40, 3.2, (-0.06, -0.06, 0.52)),
    )
    return [("sack", None)]


# ---------- 2. the drum ----------


def drum(orient):
    s = C.reset(samples=110)
    s.render.use_persistent_data = True
    C.world_hdri("foundry.hdr", strength=0.08, tint=(1.0, 0.8, 0.6))
    R, DEPTH = 0.2, 0.42
    steel = C.brushed_steel("DrumSteel", color=(0.045, 0.04, 0.035), roughness=0.6)
    # the drum turns about the Y axis (the camera looks along +Y into it)
    pivot = bpy.data.objects.new("Pivot", None)
    C.link(pivot)
    pivot.location = (0, 0, 0)
    shell = C.lathe("Shell", [(R, 0.0), (R, DEPTH), (0.0, DEPTH)], segments=160, mat=steel)
    shell.rotation_euler.x = math.radians(-90)
    shell.parent = pivot
    # mixing vanes on the inside wall, angled so they push the beans along
    import bmesh

    for i in range(4):
        me = bpy.data.meshes.new("Vane")
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1)
        for v in bm.verts:
            v.co.x *= 0.004
            v.co.y *= DEPTH * 0.9
            v.co.z *= 0.045
        bm.to_mesh(me)
        bm.free()
        vane = bpy.data.objects.new("Vane", me)
        C.link(vane)
        a = i * math.pi / 2
        vane.location = ((R - 0.022) * math.cos(a), DEPTH / 2, (R - 0.022) * math.sin(a))
        vane.rotation_euler = Euler((0, -a + math.pi / 2, math.radians(8)))
        vane.data.materials.append(steel)
        vane.parent = pivot
    # the faceplate with its round opening: the roaster's front, seen from inside the door
    plate = C.lathe("Faceplate", [(0.17, -0.005), (0.6, -0.005), (0.6, -0.02), (0.17, -0.02)], segments=160, mat=C.brushed_steel("Face", color=(0.12, 0.11, 0.1), roughness=0.45))
    plate.rotation_euler.x = math.radians(-90)
    ring = C.lathe("Ring", [(0.168, 0.0), (0.18, 0.0), (0.182, -0.012), (0.166, -0.012)], segments=160, mat=C.brushed_steel("Brass", color=(0.75, 0.55, 0.32), roughness=0.3))
    ring.rotation_euler.x = math.radians(-90)
    ring.location.y = -0.02

    # beans: a heap carried up the rising side, and some tumbling through the air
    roast = C.bean_material("Roast", color=STAGES[0], roughness=0.6)
    beans = C.bean_set("D", roast, count=8)
    rng = random.Random(5)
    pts = []
    for _ in range(3800):
        a = math.radians(rng.uniform(-150, -40))
        # deeper heap at the middle of its arc
        mid = 1 - abs((math.degrees(a) + 95) / 55)
        r = R - 0.006 - rng.uniform(0, 1) ** 1.4 * 0.07 * max(0.15, mid)
        y = rng.uniform(0.02, DEPTH - 0.02)
        pts.append((r * math.cos(a), y, r * math.sin(a)))
    C.scatter(beans, pts, rng, flat=False)
    air = []
    for _ in range(70):
        a = math.radians(rng.uniform(-40, 30))
        r = rng.uniform(0.05, 0.17)
        air.append((r * math.cos(a) - 0.04, rng.uniform(0.05, 0.3), r * math.sin(a) - 0.02))
    flying = C.scatter(beans, air, rng, flat=False)

    # light: the burner's glow from behind and below, a lamp in the door
    glow = C.area_light((0, DEPTH - 0.05, -0.15), (0, 0.05, -0.12), size=(0.25, 0.08), energy=4.5, kelvin=2400)
    C.point_light((0.08, -0.06, 0.12), energy=2.6, kelvin=3600, radius=0.03)
    C.point_light((-0.12, 0.12, 0.02), energy=1.2, kelvin=2300, radius=0.05)
    frame_camera(
        orient,
        ((0.02, -0.33, 0.07), (-0.01, 0.2, -0.07), 30, 3.5, (-0.06, 0.12, -0.14)),
        ((0.01, -0.38, 0.06), (-0.01, 0.2, -0.06), 24, 3.5, (-0.06, 0.12, -0.14)),
    )

    frames = []
    n = len(STAGES)
    for i in range(n):
        def setup(i=i):
            pivot.rotation_euler.y = math.radians(-5 * i)
            set_bean_colour(roast, C.srgb(STAGES[i]), roughness=0.6 - 0.25 * i / (n - 1))
            for k, b in enumerate(flying):
                b.rotation_euler.x += 0.35
                b.location.z -= 0.003
        frames.append((f"drum-{i + 1}", setup))
    return frames


# ---------- 3. the cooling tray ----------


def tray(orient):
    s = C.reset(samples=110)
    s.render.use_persistent_data = True
    C.world_hdri("depot.hdr", strength=0.3, rotation=math.radians(60), tint=(1.0, 0.9, 0.8))
    C.plane("Floor", 6, location=(0, 0, -0.75), mat=C.pbr("Concrete2", "concrete", scale=1.0, tint=(0.6, 0.55, 0.5)))
    # the roastery behind, out of focus: a brick wall and the roaster's dark bulk
    back_m, bnt, bb = C.material("BackWall")
    bb.inputs["Base Color"].default_value = (*C.srgb("#4a382c"), 1)
    bb.inputs["Roughness"].default_value = 0.9
    C.noise_bump(bnt, bb, scale=12, strength=0.5, distance=0.01)
    back = C.plane("Back", (5, 3), location=(0, 1.6, 0.6), mat=back_m)
    back.rotation_euler.x = math.radians(90)
    R = 0.45
    steel = C.brushed_steel("TraySteel", color=(0.6, 0.58, 0.55), roughness=0.3)
    C.lathe("Tray", [(0.0, 0.0), (R, 0.0), (R, 0.09), (R + 0.012, 0.095), (R + 0.012, -0.05), (0.0, -0.05)], segments=200, mat=steel)
    # the stand under it
    C.lathe("Stand", [(0.12, -0.75), (0.14, -0.05), (0.0, -0.05)], segments=64, mat=C.plain("Black", (0.02, 0.02, 0.02), 0.5))

    roast = C.bean_material("Cooling", color=STAGES[-1], roughness=0.38, oil=0.1)
    beans = C.bean_set("T", roast, count=8)
    rng = random.Random(11)
    # a dark bed under the top layer, then the beans you see
    C.lathe("Bed", [(0.0, 0.03), (R - 0.004, 0.026), (R - 0.004, 0.0), (0.0, 0.0)], segments=128, mat=C.plain("BedBrown", C.srgb("#2a190f"), 0.6))
    pts = []
    for _ in range(14000):
        r = math.sqrt(rng.uniform(0.004, 1)) * (R - 0.008)
        a = rng.uniform(0, 2 * math.pi)
        # the arms leave shallow furrows behind them
        z = 0.03 + rng.uniform(0, 0.008) + 0.006 * math.sin(a * 3) ** 2
        pts.append((r * math.cos(a), r * math.sin(a), z))
    C.scatter(beans, pts, rng, flat=False)
    # chaff: papery flakes the beans shed
    chaff_m, nt, bsdf = C.material("Chaff")
    bsdf.inputs["Base Color"].default_value = (*C.srgb("#c9a77b"), 1)
    bsdf.inputs["Roughness"].default_value = 0.8
    bsdf.inputs["Transmission Weight"].default_value = 0.3
    flake = C.plane("Flake", (0.006, 0.0035), mat=chaff_m, subdiv=2)
    flake.data.vertices[4].co.z = 0.0008
    col = bpy.data.collections.new("ChaffSrc")
    bpy.context.scene.collection.children.link(col)
    bpy.context.scene.collection.objects.unlink(flake)
    col.objects.link(flake)
    col.hide_render = True
    for i in range(420):
        r = math.sqrt(rng.random()) * (R - 0.02)
        a = rng.uniform(0, 2 * math.pi)
        f = bpy.data.objects.new(f"Chaff{i}", flake.data)
        C.link(f)
        f.location = (r * math.cos(a), r * math.sin(a), 0.043 + rng.uniform(0, 0.006))
        f.rotation_euler = Euler((rng.uniform(-0.6, 0.6), rng.uniform(-0.6, 0.6), rng.uniform(0, 6.3)))
        f.scale = (rng.uniform(0.6, 1.4),) * 3

    # the stirring arms turn round a central hub
    pivot = bpy.data.objects.new("Arms", None)
    C.link(pivot)
    steel = C.brushed_steel("ArmSteel", color=(0.35, 0.33, 0.31), roughness=0.4)
    C.lathe("Hub", [(0.0, 0.28), (0.035, 0.28), (0.04, 0.02), (0.0, 0.02)], segments=64, mat=steel).parent = pivot
    import bmesh

    for i in range(3):
        for part, (sx, sy, sz, x, z) in {"arm": (R * 0.92, 0.014, 0.01, R * 0.46, 0.12), "paddle": (0.07, 0.003, 0.08, R * 0.72, 0.06), "paddle2": (0.07, 0.003, 0.08, R * 0.38, 0.06)}.items():
            me = bpy.data.meshes.new(part)
            bm = bmesh.new()
            bmesh.ops.create_cube(bm, size=1)
            for v in bm.verts:
                v.co.x *= sx
                v.co.y *= sy
                v.co.z *= sz
            bmesh.ops.bevel(bm, geom=list(bm.edges), offset=0.0015, segments=2, affect="EDGES")
            bm.to_mesh(me)
            bm.free()
            o = bpy.data.objects.new(part, me)
            C.link(o)
            o.data.materials.append(steel)
            holder = bpy.data.objects.new("ArmHolder", None)
            C.link(holder)
            holder.parent = pivot
            holder.rotation_euler.z = i * 2 * math.pi / 3
            o.parent = holder
            o.location = (x, 0, z)
            if part.startswith("paddle"):
                o.rotation_euler.z = math.radians(35)

    C.area_light((-1.1, -0.6, 1.1), (0, 0, 0), size=(1.4, 1.4), energy=230, kelvin=4800)
    C.area_light((1.0, 0.8, 0.9), (0, 0, 0), size=(0.8, 0.8), energy=45, kelvin=3200)
    C.point_light((0.1, 0.1, 0.9), energy=30, kelvin=2700, radius=0.1)
    frame_camera(
        orient,
        ((0.22, -0.95, 0.36), (0.0, -0.05, 0.02), 40, 3.2, (0.05, -0.34, 0.04)),
        ((0.18, -0.92, 0.44), (0.0, -0.1, 0.0), 30, 3.2, (0.05, -0.34, 0.04)),
    )
    frames = []
    for i in range(10):
        def setup(i=i):
            pivot.rotation_euler.z = math.radians(-6 * i)
        frames.append((f"tray-{i + 1}", setup))
    return frames


# ---------- 4. the packing bench ----------


def scale_display():
    from PIL import Image, ImageDraw, ImageFont

    img = Image.new("RGB", (512, 160), (10, 14, 12))
    d = ImageDraw.Draw(img)
    f = ImageFont.truetype(FONTS["sans"], 104)
    f.set_variation_by_axes([600])
    d.text((470, 84), "250 g", font=f, fill=(160, 230, 190), anchor="rm")
    path = os.path.join(OUT, "_scale.png")
    img.save(path)
    return path


def bench(orient, labels):
    import json

    s = C.reset(samples=128)
    s.render.use_persistent_data = True
    C.world_hdri("depot.hdr", strength=0.25, rotation=math.radians(120), tint=(1.0, 0.9, 0.8))
    C.plane("Bench", (2.4, 1.6), mat=C.pbr("Bench", "bench", scale=0.8, tint=(0.82, 0.72, 0.62), normal=0.8))
    wall_m, nt, bsdf = C.material("Brick")
    bsdf.inputs["Base Color"].default_value = (*C.srgb("#6b5546"), 1)
    bsdf.inputs["Roughness"].default_value = 0.95
    C.noise_bump(nt, bsdf, scale=30, strength=0.4, distance=0.004)
    wall = C.plane("Wall", (2.4, 1.4), location=(0, 0.75, 0.7), mat=wall_m)
    wall.rotation_euler.x = math.radians(90)
    products = {p["slug"]: p for p in json.load(open(PRODUCTS))}
    mf = products["morning-field"]

    # the scale, with the open bag being filled
    body = C.plain("ScaleBody", C.srgb("#d9d4cc"), 0.45)
    import bmesh

    def box(name, size, loc, mat, bevel=0.004):
        me = bpy.data.meshes.new(name)
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1)
        for v in bm.verts:
            v.co.x *= size[0]
            v.co.y *= size[1]
            v.co.z *= size[2]
        if bevel:
            bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=3, affect="EDGES")
        bm.to_mesh(me)
        bm.free()
        o = bpy.data.objects.new(name, me)
        C.link(o)
        o.location = loc
        o.data.materials.append(mat)
        return o

    sx, sy = -0.2, 0.05
    box("Scale", (0.24, 0.26, 0.04), (sx, sy, 0.02), body)
    box("Platter", (0.2, 0.2, 0.006), (sx, sy + 0.01, 0.043), C.brushed_steel("Platter", roughness=0.25))
    disp_m, nt, bsdf = C.material("Display")
    t = C.image_node(nt, scale_display())
    nt.links.new(t.outputs["Color"], bsdf.inputs["Emission Color"])
    bsdf.inputs["Emission Strength"].default_value = 1.4
    bsdf.inputs["Base Color"].default_value = (0.01, 0.01, 0.01, 1)
    bsdf.inputs["Roughness"].default_value = 0.15
    disp = C.plane("Disp", (0.07, 0.022), mat=disp_m)
    disp.rotation_euler.x = math.radians(70)
    disp.location = (sx + 0.05, sy - 0.128, 0.025)

    open_bag = C.bag_mesh("OpenBag", seed=4, open_top=True)
    open_bag.data.materials.append(C.bag_material("OpenBagPaper", mf["art"], os.path.join(labels, "morning-field.png")))
    open_bag.location = (sx, sy + 0.01, 0.047)
    open_bag.rotation_euler.z = math.radians(-12)
    roast = C.bean_material("Packed", roughness=0.4)
    beans = C.bean_set("B", roast, count=8)
    rng = random.Random(9)
    # beans heaped in the bag's open mouth
    fill = C.pile_points(rng, 320, 0.056, 0.03, center=(0, 0, 0.206), spacing=0.0072)
    fill = [(x, y * 0.42, z) for x, y, z in fill]
    for b in C.scatter(beans, fill, rng, flat=False):
        b.parent = open_bag
    # the scoop, put down after filling
    steel = C.brushed_steel("Scoop", roughness=0.22)
    cup = C.lathe("ScoopCup", [(0.0, 0.0), (0.045, 0.002), (0.05, 0.01), (0.052, 0.07), (0.054, 0.072), (0.05, 0.072), (0.048, 0.012), (0.0, 0.006)], mat=steel)
    cup.rotation_euler = Euler((math.radians(90), 0, math.radians(30)))
    cup.location = (-0.03, -0.15, 0.054)
    C.scatter(beans, [(-0.06 + rng.uniform(-0.05, 0.05), -0.16 + rng.uniform(-0.03, 0.04), 0) for _ in range(14)], rng)

    # the heat sealer at the back, and the finished bag in front of it
    box("SealerBase", (0.36, 0.09, 0.06), (0.16, 0.2, 0.03), C.plain("SealerBlue", C.srgb("#3b4a5c"), 0.4))
    box("SealerArm", (0.34, 0.05, 0.018), (0.16, 0.2, 0.075), C.plain("SealerGrey", C.srgb("#c8c6c2"), 0.35))
    box("SealerStrip", (0.3, 0.012, 0.004), (0.16, 0.176, 0.062), C.plain("PTFE", C.srgb("#7a4a2a"), 0.5), bevel=0)
    sealed = C.bag_mesh("Sealed", seed=2)
    sealed.data.materials.append(C.bag_material("SealedPaper", mf["art"], os.path.join(labels, "morning-field-friday.png")))
    sealed.location = (0.14, -0.04, 0.0007)
    sealed.rotation_euler.z = math.radians(12)
    C.tin_tie(mf["art"], sealed)
    # the stamp and its ink pad
    wood = C.pbr("StampWood", "bench", scale=3, tint=(0.9, 0.7, 0.5))
    C.lathe("StampHandle", [(0.0, 0.0), (0.016, 0.0), (0.012, 0.05), (0.02, 0.07), (0.016, 0.09), (0.0, 0.092)], segments=48, mat=wood, location=(0.31, -0.08, 0.018))
    box("StampBase", (0.075, 0.03, 0.018), (0.31, -0.08, 0.009), wood)
    box("InkPad", (0.1, 0.065, 0.014), (0.33, 0.03, 0.007), C.brushed_steel("Tin", color=(0.4, 0.38, 0.36), roughness=0.4))
    box("Ink", (0.088, 0.053, 0.002), (0.33, 0.03, 0.0145), C.plain("InkRed", C.srgb("#6b1a14"), 0.6), bevel=0)

    C.area_light((-0.9, -0.3, 0.75), (0, 0, 0.1), size=(0.9, 1.2), energy=75, kelvin=4900)
    C.area_light((0.8, -0.6, 0.4), (0, 0, 0.1), size=(0.6, 0.6), energy=6, kelvin=3800)
    C.point_light((0.4, 0.5, 0.6), energy=8, kelvin=2600, radius=0.1)
    cam_l = ((0.06, -0.98, 0.5), (-0.02, 0.03, 0.12), 50, 2.4, None)
    cam_p = ((0.04, -1.05, 0.58), (-0.03, 0.02, 0.12), 40, 2.4, None)
    cam = frame_camera(orient, cam_l, cam_p)
    a, b = Vector((sx, sy, 0.16)), Vector((0.14, -0.07, 0.11))
    return [
        ("bench-1", lambda: setattr(cam.data.dof, "focus_distance", (a - cam.location).length)),
        ("bench-2", lambda: setattr(cam.data.dof, "focus_distance", (b - cam.location).length)),
    ]


# ---------- 5. Monday ----------


def cup(orient, labels):
    import json

    s = C.reset(samples=128)
    s.render.use_persistent_data = True
    world = C.world_hdri("kitchen.hdr", strength=0.5, rotation=math.radians(30))
    C.plane("Table", (2.4, 1.8), mat=C.pbr("Kitchen", "kitchen", scale=0.9, tint=(1.15, 1.02, 0.88), normal=0.7))
    # the window frame between the sun and the table, so its shadow falls across
    frame_m = C.plain("Frame", (0.9, 0.9, 0.88), 0.6)
    import bmesh

    def bar(size, loc):
        me = bpy.data.meshes.new("Bar")
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1)
        for v in bm.verts:
            v.co.x *= size[0]
            v.co.y *= size[1]
            v.co.z *= size[2]
        bm.to_mesh(me)
        bm.free()
        o = bpy.data.objects.new("Bar", me)
        C.link(o)
        o.location = loc
        o.data.materials.append(frame_m)
        o.visible_camera = False
        return o

    for z in (0.0, 0.42, 0.84):
        bar((0.035, 1.6, 0.035), (-0.9, 0.2, 0.16 + z))
    for y in (-0.62, -0.05, 0.52):
        bar((0.035, 0.035, 1.1), (-0.9, y, 0.6))

    # the mug: cream glaze, coffee in it
    glaze, gnt, gb = C.material("Glaze")
    gcoord = gnt.nodes.new("ShaderNodeTexCoord")
    speck = gnt.nodes.new("ShaderNodeTexNoise")
    gnt.links.new(gcoord.outputs["Object"], speck.inputs["Vector"])
    speck.inputs["Scale"].default_value = 260
    speck.inputs["Detail"].default_value = 2
    sramp = gnt.nodes.new("ShaderNodeValToRGB")
    sramp.color_ramp.elements[0].position = 0.7
    sramp.color_ramp.elements[0].color = (*C.srgb("#e2d6c4"), 1)
    sramp.color_ramp.elements[1].position = 0.715
    sramp.color_ramp.elements[1].color = (*C.srgb("#8a7258"), 1)
    gnt.links.new(speck.outputs["Fac"], sramp.inputs["Fac"])
    gnt.links.new(sramp.outputs["Color"], gb.inputs["Base Color"])
    gb.inputs["Roughness"].default_value = 0.2
    gb.inputs["Coat Weight"].default_value = 0.5
    gb.inputs["Coat Roughness"].default_value = 0.06
    prof = [(0.0, 0.0), (0.032, 0.0), (0.036, 0.004), (0.041, 0.04), (0.043, 0.085), (0.044, 0.092), (0.04, 0.093), (0.038, 0.088), (0.036, 0.04), (0.032, 0.012), (0.0, 0.012)]
    mug = C.lathe("Mug", prof, segments=128, mat=glaze, location=(-0.04, -0.06, 0))
    coffee_m = C.plain("Coffee", C.srgb("#2a160c"), 0.02, **{"Coat Weight": 1.0, "Coat Roughness": 0.0})
    C.lathe("Coffee", [(0.0, 0.074), (0.0388, 0.074), (0.0388, 0.07), (0.0, 0.07)], segments=96, mat=coffee_m, location=mug.location)
    crema = C.plain("Crema", C.srgb("#8a5a33"), 0.25)
    C.lathe("CremaRing", [(0.034, 0.0742), (0.0386, 0.0744), (0.0386, 0.0738), (0.034, 0.0738)], segments=96, mat=crema, location=mug.location)
    # handle: a bent tube on the right
    pts = []
    for i in range(25):
        a = -math.pi / 2 + math.pi * i / 24
        pts.append((0.041 + 0.026 * math.cos(a), 0.0, 0.048 + 0.026 * math.sin(a)))
    curve = bpy.data.curves.new("Handle", "CURVE")
    curve.dimensions = "3D"
    sp = curve.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for p, c in zip(sp.points, pts):
        p.co = (*c, 1)
    curve.bevel_depth = 0.0065
    curve.bevel_resolution = 6
    h = bpy.data.objects.new("Handle", curve)
    C.link(h)
    h.data.materials.append(glaze)
    h.location = mug.location
    h.rotation_euler.z = math.radians(-35)

    products = {p["slug"]: p for p in json.load(open(PRODUCTS))}
    mf = products["morning-field"]
    bag = C.bag_mesh("Bag", seed=6)
    bag.data.materials.append(C.bag_material("KitchenBag", mf["art"], os.path.join(labels, "morning-field-friday.png")))
    bag.location = (0.15, 0.13, 0.0007)
    bag.rotation_euler.z = math.radians(-14)
    C.tin_tie(mf["art"], bag)
    rng = random.Random(2)
    beans = C.bean_set("K", C.bean_material("KBean", roughness=0.38), count=6)
    C.scatter(beans, [(0.06 + rng.uniform(-0.03, 0.06), -0.12 + rng.uniform(-0.03, 0.03), 0) for _ in range(6)], rng)
    # a teaspoon beside the mug
    spoon = C.lathe("Spoon", [(0.0, 0.0), (0.004, 0.0), (0.004, 0.12), (0.0, 0.121)], segments=16, mat=C.brushed_steel("Spoon", roughness=0.15))
    spoon.rotation_euler = Euler((0, math.radians(90), math.radians(-20)))
    spoon.location = (-0.12, -0.17, 0.004)

    sunlight = C.sun((0.9, 0.22, -0.36), strength=3.0, kelvin=6500, angle=0.8)
    fill = C.area_light((0.6, -0.9, 0.6), (0, 0, 0.05), size=(1.0, 1.0), energy=10, kelvin=6500)
    frame_camera(
        orient,
        ((0.13, -0.48, 0.3), (0.03, 0.02, 0.06), 50, 2.8, (-0.04, -0.06, 0.07)),
        ((0.1, -0.54, 0.34), (0.04, 0.04, 0.08), 40, 2.8, (-0.04, -0.06, 0.07)),
    )
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    mixn = next(n for n in world.node_tree.nodes if n.type == "MIX")

    def early():
        sunlight.data.energy = 1.6
        sunlight.data.color = C.kelvin_rgb(8500)
        fill.data.color = C.kelvin_rgb(8000)
        bg.inputs["Strength"].default_value = 0.35
        C.sock(mixn, "B_Color").default_value = (0.82, 0.9, 1.0, 1)

    def warm():
        sunlight.data.energy = 4.2
        sunlight.data.color = C.kelvin_rgb(4300)
        fill.data.color = C.kelvin_rgb(5200)
        bg.inputs["Strength"].default_value = 0.5
        C.sock(mixn, "B_Color").default_value = (1.0, 0.94, 0.86, 1)

    return [("cup-1", early), ("cup-2", warm)]


def main():
    global OUT, PRODUCTS, FONTS
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    scene, orient, labels, OUT = args[:4]
    only = set(args[4:])
    preview = "--preview" in sys.argv
    PRODUCTS = os.path.join(labels, "..", "products.json") if not os.environ.get("CINDERFIELD_PRODUCTS") else os.environ["CINDERFIELD_PRODUCTS"]
    FONTS = {"display": os.environ["CINDERFIELD_FONT_DISPLAY"], "sans": os.environ["CINDERFIELD_FONT_SANS"]}
    os.makedirs(OUT, exist_ok=True)
    build = {"sack": sack, "drum": drum, "tray": tray, "bench": lambda o: bench(o, labels), "cup": lambda o: cup(o, labels)}[scene]
    frames = build(orient)
    w, h = SIZE[orient]
    k = 0.35 if preview else 1
    for name, setup in frames:
        if only and name not in only:
            continue
        if setup:
            setup()
        C.render(os.path.join(OUT, f"{name}-{orient}.png"), int(w * k), int(h * k), samples=40 if preview else 56)
        print("frame", name, orient, flush=True)


if __name__ == "__main__":
    main()
