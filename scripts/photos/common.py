"""
Shared pieces for the Blender renders: an empty scene, materials, coffee beans and the bag.

Runs inside Blender's Python (the `bpy` module from PyPI works, see README.md). Units are metres.
"""

import math
import os
import random

import bpy
import numpy as np
from mathutils import Euler, Vector

ASSETS = os.environ.get("CINDERFIELD_ASSETS", os.path.join(os.path.dirname(__file__), ".cache", "assets"))


def asset(name):
    return os.path.join(ASSETS, name)


# ---------- scene ----------


def reset(samples=128):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.device = "CPU"
    s.cycles.samples = samples
    s.cycles.use_adaptive_sampling = True
    s.cycles.adaptive_threshold = 0.02
    s.cycles.use_denoising = True
    s.cycles.denoiser = "OPENIMAGEDENOISE"
    s.cycles.max_bounces = 8
    s.cycles.diffuse_bounces = 3
    s.cycles.glossy_bounces = 3
    s.cycles.transmission_bounces = 6
    s.cycles.volume_bounces = 1
    s.cycles.caustics_reflective = False
    s.cycles.caustics_refractive = False
    s.cycles.blur_glossy = 1.0
    s.render.film_transparent = False
    s.view_settings.view_transform = "AgX"
    for want in ("AgX - Medium High Contrast", "Medium High Contrast"):
        try:
            s.view_settings.look = want
            break
        except TypeError:
            pass
    s.render.image_settings.file_format = "PNG"
    s.render.image_settings.color_depth = "8"
    return s


def world_hdri(name, strength=1.0, rotation=0.0, tint=(1, 1, 1)):
    w = bpy.data.worlds.new("World")
    bpy.context.scene.world = w
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    env = nt.nodes.new("ShaderNodeTexEnvironment")
    env.image = bpy.data.images.load(asset(name))
    mapping = nt.nodes.new("ShaderNodeMapping")
    coord = nt.nodes.new("ShaderNodeTexCoord")
    mapping.inputs["Rotation"].default_value = (0, 0, rotation)
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    sock(mix, "Factor_Float").default_value = 1.0
    sock(mix, "B_Color").default_value = (*tint, 1)
    nt.links.new(coord.outputs["Generated"], mapping.inputs["Vector"])
    nt.links.new(mapping.outputs["Vector"], env.inputs["Vector"])
    nt.links.new(env.outputs["Color"], sock(mix, "A_Color"))
    nt.links.new(out_sock(mix, "Result_Color"), bg.inputs["Color"])
    bg.inputs["Strength"].default_value = strength
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    return w


def camera(location, target, lens=70, fstop=5.6, focus=None, sensor=36):
    cam = bpy.data.cameras.new("Camera")
    cam.lens = lens
    cam.sensor_width = sensor
    cam.sensor_fit = "AUTO"
    obj = bpy.data.objects.new("Camera", cam)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = location
    look_at(obj, target)
    cam.dof.use_dof = True
    cam.dof.aperture_fstop = fstop
    cam.dof.focus_distance = (Vector(focus or target) - Vector(location)).length
    cam.clip_start = 0.01
    bpy.context.scene.camera = obj
    return obj


def look_at(obj, target):
    d = Vector(target) - obj.location
    obj.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def area_light(location, target, size=(1.0, 1.0), energy=200, kelvin=5200, spread=180):
    l = bpy.data.lights.new("Area", "AREA")
    l.shape = "RECTANGLE"
    l.size, l.size_y = size
    l.energy = energy
    l.color = kelvin_rgb(kelvin)
    l.spread = math.radians(spread)
    obj = bpy.data.objects.new("Area", l)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = location
    look_at(obj, target)
    return obj


def point_light(location, energy=10, kelvin=2400, radius=0.02):
    l = bpy.data.lights.new("Point", "POINT")
    l.energy = energy
    l.color = kelvin_rgb(kelvin)
    l.shadow_soft_size = radius
    obj = bpy.data.objects.new("Point", l)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = location
    return obj


def sun(direction, strength=3, kelvin=4800, angle=1.5):
    l = bpy.data.lights.new("Sun", "SUN")
    l.energy = strength
    l.color = kelvin_rgb(kelvin)
    l.angle = math.radians(angle)
    obj = bpy.data.objects.new("Sun", l)
    bpy.context.scene.collection.objects.link(obj)
    obj.rotation_euler = Vector(direction).to_track_quat("-Z", "Y").to_euler()
    return obj


def kelvin_rgb(k):
    """Approximate colour of a black body, normalised so the brightest channel is 1"""
    t = k / 100
    r = 255 if t <= 66 else 329.698727446 * ((t - 60) ** -0.1332047592)
    g = 99.4708025861 * math.log(t) - 161.1195681661 if t <= 66 else 288.1221695283 * ((t - 60) ** -0.0755148492)
    b = 255 if t >= 66 else (0 if t <= 19 else 138.5177312231 * math.log(t - 10) - 305.0447927307)
    c = [max(0, min(255, v)) / 255 for v in (r, g, b)]
    m = max(c)
    return tuple(v / m for v in c)


def render(path, width, height, samples=None):
    s = bpy.context.scene
    s.render.resolution_x = width
    s.render.resolution_y = height
    s.render.resolution_percentage = 100
    if samples:
        s.cycles.samples = samples
    s.render.filepath = path
    bpy.ops.render.render(write_still=True)


def link(obj):
    bpy.context.scene.collection.objects.link(obj)
    return obj


# ---------- node helpers ----------


def sock(node, identifier):
    for s in node.inputs:
        if s.identifier == identifier:
            return s
    raise KeyError(identifier)


def out_sock(node, identifier):
    for s in node.outputs:
        if s.identifier == identifier:
            return s
    raise KeyError(identifier)


def srgb(h):
    """'#rrggbb' to linear RGB, for colours typed into shader nodes"""
    h = h.lstrip("#")
    c = [int(h[i : i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c)


def material(name):
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    if bsdf is None:
        nt.nodes.clear()
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m, nt, bsdf


def image_node(nt, path, non_color=False, extension="REPEAT"):
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(path, check_existing=True)
    t.extension = extension
    if non_color:
        t.image.colorspace_settings.name = "Non-Color"
    return t


def pbr(name, prefix, scale=1.0, tint=None, rough_mul=1.0, normal=1.0, rotate=0.0, offset=(0, 0)):
    """A material from a Poly Haven texture set (diffuse, OpenGL normal, roughness)"""
    m, nt, bsdf = material(name)
    coord = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale, scale, scale)
    mp.inputs["Rotation"].default_value = (0, 0, rotate)
    mp.inputs["Location"].default_value = (offset[0], offset[1], 0)
    nt.links.new(coord.outputs["UV"], mp.inputs["Vector"])
    diff = image_node(nt, asset(f"{prefix}_diff.jpg"))
    rough = image_node(nt, asset(f"{prefix}_rough.jpg"), non_color=True)
    nor = image_node(nt, asset(f"{prefix}_nor.jpg"), non_color=True)
    for t in (diff, rough, nor):
        nt.links.new(mp.outputs["Vector"], t.inputs["Vector"])
    col = diff.outputs["Color"]
    if tint:
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.blend_type = "MULTIPLY"
        sock(mix, "Factor_Float").default_value = 1.0
        nt.links.new(col, sock(mix, "A_Color"))
        sock(mix, "B_Color").default_value = (*tint, 1)
        col = out_sock(mix, "Result_Color")
    nt.links.new(col, bsdf.inputs["Base Color"])
    rm = nt.nodes.new("ShaderNodeMath")
    rm.operation = "MULTIPLY"
    rm.inputs[1].default_value = rough_mul
    nt.links.new(rough.outputs["Color"], rm.inputs[0])
    nt.links.new(rm.outputs["Value"], bsdf.inputs["Roughness"])
    nm = nt.nodes.new("ShaderNodeNormalMap")
    nm.inputs["Strength"].default_value = normal
    nt.links.new(nor.outputs["Color"], nm.inputs["Color"])
    nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def plain(name, color, roughness=0.5, metallic=0.0, **extra):
    m, nt, bsdf = material(name)
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    for k, v in extra.items():
        bsdf.inputs[k].default_value = v
    return m


def noise_bump(nt, bsdf, scale=400, strength=0.08, distance=0.0004, detail=8):
    """Fine grain on a surface, e.g. paper fibres"""
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = scale
    n.inputs["Detail"].default_value = detail
    b = nt.nodes.new("ShaderNodeBump")
    b.inputs["Strength"].default_value = strength
    b.inputs["Distance"].default_value = distance
    nt.links.new(n.outputs["Fac"], b.inputs["Height"])
    nt.links.new(b.outputs["Normal"], bsdf.inputs["Normal"])
    return b


def brushed_steel(name="Steel", color=(0.62, 0.6, 0.57), roughness=0.32):
    m, nt, bsdf = material(name)
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Metallic"].default_value = 1.0
    bsdf.inputs["Anisotropic"].default_value = 0.6
    # streaks: noise stretched along one axis drives the roughness a little
    coord = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (3, 300, 3)
    nt.links.new(coord.outputs["Object"], mp.inputs["Vector"])
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 6
    n.inputs["Detail"].default_value = 6
    nt.links.new(mp.outputs["Vector"], n.inputs["Vector"])
    r = nt.nodes.new("ShaderNodeMapRange")
    r.inputs["To Min"].default_value = roughness * 0.75
    r.inputs["To Max"].default_value = roughness * 1.3
    nt.links.new(n.outputs["Fac"], r.inputs["Value"])
    nt.links.new(r.outputs["Result"], bsdf.inputs["Roughness"])
    return m


def kraft_paper(name="Kraft", color="#b4895c"):
    m, nt, bsdf = material(name)
    base = srgb(color)
    # fibres: noise stretched one way, low contrast
    coord = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1, 6, 1)
    nt.links.new(coord.outputs["Object"], mp.inputs["Vector"])
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 160
    n.inputs["Detail"].default_value = 12
    nt.links.new(mp.outputs["Vector"], n.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.3
    ramp.color_ramp.elements[1].position = 0.7
    ramp.color_ramp.elements[0].color = (*[v * 0.93 for v in base], 1)
    ramp.color_ramp.elements[1].color = (*[min(1, v * 1.05) for v in base], 1)
    nt.links.new(n.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.86
    noise_bump(nt, bsdf, scale=900, strength=0.12)
    return m


# ---------- meshes ----------


def mesh_object(name, verts, faces, uvs=None, smooth=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], [tuple(f) for f in faces])
    me.validate()
    if uvs is not None:
        layer = me.uv_layers.new(name="UVMap")
        loops = np.zeros(len(me.loops), dtype=np.int64)
        me.loops.foreach_get("vertex_index", loops)
        layer.data.foreach_set("uv", np.asarray(uvs, dtype=np.float32)[loops].ravel())
    if smooth:
        me.shade_smooth()
    obj = bpy.data.objects.new(name, me)
    link(obj)
    return obj


def grid_faces(rows, cols, wrap=False):
    """Quads for a rows × cols grid of vertices, optionally wrapping round in the column direction"""
    faces = []
    cc = cols if wrap else cols - 1
    for i in range(rows - 1):
        for j in range(cc):
            a = i * cols + j
            b = i * cols + (j + 1) % cols
            faces.append((a, b, b + cols, a + cols))
    return faces


def plane(name, size, location=(0, 0, 0), mat=None, uv_scale=1.0, subdiv=1):
    sx, sy = size if isinstance(size, (tuple, list)) else (size, size)
    n = subdiv + 1
    xs, ys = np.linspace(-sx / 2, sx / 2, n), np.linspace(-sy / 2, sy / 2, n)
    verts = [(x, y, 0) for y in ys for x in xs]
    uvs = [((x + sx / 2) * uv_scale, (y + sy / 2) * uv_scale) for y in ys for x in xs]
    obj = mesh_object(name, verts, grid_faces(n, n), uvs, smooth=False)
    obj.location = location
    if mat:
        obj.data.materials.append(mat)
    return obj


def lathe(name, profile, segments=96, mat=None, location=(0, 0, 0)):
    """Spins a (radius, height) profile round the Z axis"""
    verts, uvs = [], []
    for i, (r, z) in enumerate(profile):
        for j in range(segments):
            a = 2 * math.pi * j / segments
            verts.append((r * math.cos(a), r * math.sin(a), z))
            uvs.append((j / segments, i / max(1, len(profile) - 1)))
    obj = mesh_object(name, verts, grid_faces(len(profile), segments, wrap=True), uvs)
    obj.location = location
    if mat:
        obj.data.materials.append(mat)
    return obj


def add_subsurf(obj, levels=1):
    m = obj.modifiers.new("Subsurf", "SUBSURF")
    m.levels = levels
    m.render_levels = levels
    return m


# ---------- coffee beans ----------

ROASTED = "#3a2416"


def bean_mesh(name, seed=0, length=0.0105, width=0.0078, thickness=0.0052):
    """One coffee bean: an egg, flat on one side, with the S-shaped crease down the middle of the flat side"""
    rng = random.Random(seed)
    nu, nv = 28, 18
    verts = []
    sl, sw, st = length * rng.uniform(0.9, 1.08), width * rng.uniform(0.9, 1.08), thickness * rng.uniform(0.9, 1.1)
    bend = rng.uniform(-0.25, 0.25)
    for i in range(nv + 1):
        th = math.pi * i / nv  # 0 = one end, pi = the other
        for j in range(nu):
            ph = 2 * math.pi * j / nu
            x = math.cos(th) * sl / 2
            y = math.sin(th) * math.cos(ph) * sw / 2
            z = math.sin(th) * math.sin(ph) * st / 2
            if z < 0:
                z *= 0.42  # the flat side
                # the crease, wavy along the bean
                c = y - math.sin(x / sl * math.pi * 2) * sw * 0.06
                z += math.exp(-((c / (sw * 0.06)) ** 2)) * st * 0.2 * math.sin(th)
            # beans are a little banana-shaped and egg-like
            z += bend * (x / sl) ** 2 * st
            x *= 1 + 0.06 * (y / sw)
            verts.append((x, y, z + st * 0.21))
    faces = grid_faces(nv + 1, nu, wrap=True)
    obj = mesh_object(name, verts, faces)
    return obj


def bean_material(name, color=ROASTED, roughness=0.42, oil=0.0):
    m, nt, bsdf = material(name)
    base = srgb(color) if isinstance(color, str) else color
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 700
    n.inputs["Detail"].default_value = 4
    # a random shade per bean, so a pile isn't one flat colour
    info = nt.nodes.new("ShaderNodeObjectInfo")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*[v * 0.72 for v in base], 1)
    ramp.color_ramp.elements[1].color = (*[min(1, v * 1.3) for v in base], 1)
    mixf = nt.nodes.new("ShaderNodeMath")
    mixf.operation = "MULTIPLY_ADD"
    mixf.inputs[1].default_value = 0.6
    nt.links.new(info.outputs["Random"], mixf.inputs[0])
    nt.links.new(n.outputs["Fac"], mixf.inputs[2])
    nt.links.new(mixf.outputs["Value"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = roughness
    if oil:
        bsdf.inputs["Coat Weight"].default_value = oil
        bsdf.inputs["Coat Roughness"].default_value = 0.25
    noise_bump(nt, bsdf, scale=1800, strength=0.15, distance=0.0002)
    return m


def bean_set(prefix, mat, count=6, collection=None):
    """A few bean shapes to instance from, hidden from the render"""
    col = bpy.data.collections.new(prefix)
    bpy.context.scene.collection.children.link(col)
    beans = []
    for i in range(count):
        b = bean_mesh(f"{prefix}{i}", seed=i * 13 + len(prefix))
        b.data.materials.append(mat)
        bpy.context.scene.collection.objects.unlink(b)
        col.objects.link(b)
        beans.append(b)
    col.hide_render = True
    col.hide_viewport = True
    return beans


def scatter(beans, points, rng, flat=True, lie=0.35):
    """Linked copies of the beans at the given points. `flat`: lying on a table, most on their flat side."""
    out = []
    for i, p in enumerate(points):
        src = beans[rng.randrange(len(beans))]
        o = bpy.data.objects.new(f"{src.name}.{i}", src.data)
        link(o)
        o.location = p
        if flat:
            # most beans fall flat side down; some land on their back or their edge
            r = rng.random()
            tilt = 0 if r < 1 - lie else (math.pi if r < 1 - lie / 2 else math.pi / 2 * rng.choice((-1, 1)))
            o.rotation_euler = Euler((tilt + rng.uniform(-0.12, 0.12), rng.uniform(-0.12, 0.12), rng.uniform(0, 2 * math.pi)))
            if tilt == math.pi:
                o.location.z += 0.0042
            elif tilt:
                o.location.z += 0.0012
        else:
            o.rotation_euler = Euler((rng.uniform(0, 2 * math.pi), rng.uniform(0, 2 * math.pi), rng.uniform(0, 2 * math.pi)))
        out.append(o)
    return out


def pile_points(rng, count, radius, height, center=(0, 0, 0), spacing=0.0068, falloff=2.0):
    """Points for a heap of beans: a mound, densest in the middle"""
    pts = []
    cx, cy, cz = center
    tries = 0
    while len(pts) < count and tries < count * 40:
        tries += 1
        r = radius * math.sqrt(rng.random())
        a = rng.uniform(0, 2 * math.pi)
        x, y = cx + r * math.cos(a), cy + r * math.sin(a)
        top = height * max(0, 1 - (r / radius) ** falloff)
        z = cz + rng.uniform(0, 1) ** 0.5 * top
        if all((x - p[0]) ** 2 + (y - p[1]) ** 2 + ((z - p[2]) * 1.6) ** 2 > spacing**2 for p in pts[-400:]):
            pts.append((x, y, z))
    return pts


# ---------- the bag ----------

# The photographed bag (metres). Its front is laid out like the drawn bag, 216 × 324 SVG units.
BAG_W, BAG_H, BAG_D = 0.15, 0.225, 0.066


def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def bag_mesh(name="Bag", seed=1, open_top=False, fill=1.0):
    """
    A block-bottom paper pouch: a rounded box at the bottom whose sides fold in to a flat,
    crimped seal at the top. The front is UV-mapped 0–1 for the printed artwork; the rest of the
    bag maps outside that square, so the print only lands on the front.
    """
    rng = np.random.default_rng(seed)
    N, M = 360, 200  # round, up
    W, H, D = BAG_W, BAG_H, BAG_D
    v = np.linspace(0, 1, M)[:, None]
    th = np.linspace(0, 2 * np.pi, N, endpoint=False)[None, :]
    # the gussets fold flat towards the top; an open bag keeps them out
    seal_from = 0.935
    gather = smoothstep(0.52, seal_from, v) * (0.15 if open_top else 1.0)
    depth = D * (1 - gather * 0.97) * (0.9 + 0.1 * fill)
    width = W * (1 + 0.025 * np.sin(np.pi * np.clip(v / seal_from, 0, 1)) * fill)
    n = 5.0 - 2.0 * smoothstep(0.1, 0.6, v)  # boxy at the bottom, softer above
    c, s = np.cos(th), np.sin(th)
    x = width / 2 * np.sign(c) * np.abs(c) ** (2 / n)
    y = depth / 2 * np.sign(s) * np.abs(s) ** (2 / n)
    z = v * H + 0 * th

    # paper creases: soft ridges and a few sharp folds, more where the sides gather
    def ridges(freq, amp, phase):
        return amp * np.sin(freq[0] * x / W * 2 * np.pi + freq[1] * v * 2 * np.pi + phase)

    wob = np.zeros_like(x)
    for _ in range(9):
        fx, fz = rng.uniform(2.0, 6.0), rng.uniform(3, 9)
        wob += ridges((fx, fz), rng.uniform(0.00008, 0.00022), rng.uniform(0, 6.28))
    wob *= 0.3 + 2.2 * gather
    # diagonal folds running down from the shoulders, the way a filled pouch creases
    for side in (-1, 1):
        d = (x / W * side - 0.5 + (1 - v) * 0.55) * 14
        wob -= 0.0011 * np.exp(-(d**2)) * smoothstep(0.45, 0.8, v) * (1 - smoothstep(0.9, 0.95, v))
    nx, ny = np.cos(th) * np.ones_like(v), np.sin(th) * np.ones_like(v)
    x = x + wob * nx
    y = y + wob * ny
    # crimped seal: the top edge is cut in a zigzag and pressed flat
    tooth = 0.0042
    zig = np.abs(((x + W) / tooth) % 1 * 2 - 1)
    top = v[-1, 0] * H
    z = np.where(v >= 0.999, top - 0.0022 * zig, z)
    y = np.where(v >= seal_from, y * 0.3, y)

    verts = np.stack([x, y, z], axis=-1).reshape(-1, 3)
    # front UVs: from the bag's straight width and height, so the print isn't stretched by the bulge
    u = 0.5 + x / W
    front = (np.sin(th) < 0) * np.ones_like(v)
    uv_u = np.where(front > 0, u, u + 3)
    uv_v = (v * np.ones_like(th))
    uvs = np.stack([uv_u, uv_v], axis=-1).reshape(-1, 2)
    faces = grid_faces(M, N, wrap=True)
    # a flat bottom
    base = len(verts)
    verts = np.vstack([verts, [[0, 0, 0]]])
    uvs = np.vstack([uvs, [[3, 3]]])
    faces += [(base, (j + 1) % N, j) for j in range(N)]
    # the top edge stays open: front and back are two layers of paper pressed together
    obj = mesh_object(name, verts, faces, uvs)
    solid = obj.modifiers.new("Paper", "SOLIDIFY")
    solid.thickness = 0.0004
    solid.offset = -1
    return obj


def bag_material(name, art, print_png):
    """Matte paper in the coffee's colour, with the printed front laid over it"""
    m, nt, bsdf = material(name)
    base = srgb(art["bag"])
    dark = sum(base) / 3 < 0.05
    uv = nt.nodes.new("ShaderNodeUVMap")
    tex = image_node(nt, print_png, extension="CLIP")
    nt.links.new(uv.outputs["UV"], tex.inputs["Vector"])
    # paper: faint mottling in the colour
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 90
    n.inputs["Detail"].default_value = 8
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*[v * 0.93 for v in base], 1)
    ramp.color_ramp.elements[1].color = (*[min(1, v * 1.05) for v in base], 1)
    nt.links.new(n.outputs["Fac"], ramp.inputs["Fac"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    nt.links.new(tex.outputs["Alpha"], sock(mix, "Factor_Float"))
    nt.links.new(ramp.outputs["Color"], sock(mix, "A_Color"))
    nt.links.new(tex.outputs["Color"], sock(mix, "B_Color"))
    nt.links.new(out_sock(mix, "Result_Color"), bsdf.inputs["Base Color"])
    # the label is smoother, coated paper; the bag is uncoated
    rough = nt.nodes.new("ShaderNodeMapRange")
    rough.inputs["To Min"].default_value = 0.72 if not dark else 0.6
    rough.inputs["To Max"].default_value = 0.5
    nt.links.new(tex.outputs["Alpha"], rough.inputs["Value"])
    nt.links.new(rough.outputs["Result"], bsdf.inputs["Roughness"])
    bsdf.inputs["Sheen Weight"].default_value = 0.15
    # fibres in the paper, and the crimp lines pressed into the seal at the top
    grain = nt.nodes.new("ShaderNodeTexNoise")
    grain.inputs["Scale"].default_value = 1400
    grain.inputs["Detail"].default_value = 6
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(uv.outputs["UV"], sep.inputs["Vector"])
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.bands_direction = "Y"
    wave.inputs["Scale"].default_value = 200
    wave.inputs["Distortion"].default_value = 0
    nt.links.new(uv.outputs["UV"], wave.inputs["Vector"])
    inseal = nt.nodes.new("ShaderNodeMapRange")
    inseal.inputs["From Min"].default_value = 0.935
    inseal.inputs["From Max"].default_value = 0.94
    nt.links.new(sep.outputs["Y"], inseal.inputs["Value"])
    crimp = nt.nodes.new("ShaderNodeMath")
    crimp.operation = "MULTIPLY"
    nt.links.new(wave.outputs["Fac"], crimp.inputs[0])
    nt.links.new(inseal.outputs["Result"], crimp.inputs[1])
    h = nt.nodes.new("ShaderNodeMath")
    h.operation = "MULTIPLY_ADD"
    h.inputs[1].default_value = 0.25
    nt.links.new(grain.outputs["Fac"], h.inputs[0])
    nt.links.new(crimp.outputs["Value"], h.inputs[2])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.35
    bump.inputs["Distance"].default_value = 0.0003
    nt.links.new(h.outputs["Value"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def tin_tie(art, bag):
    """The paper-covered wire strip across the folded top, sticking out a little each side"""
    v = 1 - (70.5 - 36) / 324  # the SVG band sits at y 66–75
    z = v * BAG_H
    w, h, t = BAG_W + 0.007, 0.0062, 0.0013
    verts, faces = [], []
    import bmesh

    me = bpy.data.meshes.new("TinTie")
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    for vert in bm.verts:
        vert.co.x *= w
        vert.co.y *= t
        vert.co.z *= h
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=0.0006, segments=3, affect="EDGES")
    bm.to_mesh(me)
    bm.free()
    me.shade_smooth()
    obj = bpy.data.objects.new("TinTie", me)
    link(obj)
    # it sits on the front face, which at that height is pressed nearly flat
    obj.location = (0, -BAG_D * 0.5 * (1 - 0.97 * float(smoothstep(0.52, 0.935, v))) - t / 2 - 0.0004, z)
    obj.parent = bag
    obj.data.materials.append(plain("TinTie", srgb(art["ink"]), roughness=0.55, **{"Sheen Weight": 0.1}))
    return obj
