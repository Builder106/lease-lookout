"""Render the home page's sample room as a photo of a real, worn apartment.

One painted wall, a sash window over a radiator, an old oak floor, and three
things a landlord could bill for: a scuff, an outlet with no cover and a water
stain. The page sets its headline on the bare part of the wall, so that part
stays empty and evenly lit.

Run on the Mac (Cycles, Metal):

    Blender -b --python-exit-code 1 --python scripts/blender/room.py -- \
        <assets> <out> <wide|tall|strip> <light|dark> <tape|bare> [samples] [scale%]

<assets> holds the CC0 downloads from polyhaven.com (old_wooden_floor_01,
painted_plaster_wall, suburban_garden.hdr) and ShantellSans.ttf.
Writes <out>/room-<crop>-<theme>-<tape|bare>.png and <out>/room-<crop>.json with each
strip's outline in the picture, 0..1 from the top left.

Meters, Z up. The painted wall is y=0 and the room is on its -y side.
"""

import json
import math
import random
import sys
from pathlib import Path

import bpy
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Matrix, Vector

A = sys.argv[sys.argv.index("--") + 1 :]
ASSETS, OUT = Path(A[0]).expanduser(), Path(A[1]).expanduser()
CROP, THEME, TAPE = A[2], A[3], A[4] == "tape"
SAMPLES = int(A[5]) if len(A) > 5 else 256
SCALE = int(A[6]) if len(A) > 6 else 100
OUT.mkdir(parents=True, exist_ok=True)
random.seed(7)
rng = np.random.default_rng(7)

WALL = (0.36, 0.52, 0.37)  # sage, linear
PINK = (0.90, 0.004, 0.12)
CORNER = 2.62  # right wall
SIDE = (-2.0, -0.95, 0.80, 2.36)  # right-wall window: y0 y1 z0 z1

SHOTS = {
    # size, lens, camera x and y, height of the camera, center of the picture on the wall
    "wide": dict(size=(2880, 1620), width=5.6, cx=-0.32, cz=0.93, dist=4.3, eye=1.4,
                 scuff=(0.36, 1.10), outlet=(0.42, 0.36), stain=(-0.30, -1.08)),
    "tall": dict(size=(1290, 2700), width=1.60, cx=0.29, cz=0.79, dist=3.4, eye=1.4,
                 scuff=(0.12, 0.93), outlet=(0.56, 0.42), stain=(0.16, -0.68)),
    # A blank strip on nothing, for the button and the name.
    "strip": dict(size=(1600, 240), width=1.0, cx=0.0, cz=1.4, dist=4.3, eye=1.4,
                  scuff=(-2, 1.1), outlet=(-2, 0.36), stain=(-2, -1.0)),
}
S = SHOTS[CROP]
# Back window: x0 x1 z0 z1. Low enough to leave bare wall behind the page's top bar.
WIN = (1.02, 1.98, 0.86, 2.00 if CROP == "tall" else 2.10)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


# ---------- materials ----------
def material(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    p = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(p.outputs[0], out.inputs[0])
    return m, nt, p


def plain(name, color, rough=0.5, metal=0.0, bump=0.0, bump_scale=40):
    m, nt, p = material(name)
    p.inputs["Base Color"].default_value = (*color, 1)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    if bump:
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        n = nt.nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = bump_scale
        n.inputs["Detail"].default_value = 4
        b = nt.nodes.new("ShaderNodeBump")
        b.inputs["Strength"].default_value = bump
        b.inputs["Distance"].default_value = 0.002
        nt.links.new(geo.outputs["Position"], n.inputs["Vector"])
        nt.links.new(n.outputs[0], b.inputs["Height"])
        nt.links.new(b.outputs[0], p.inputs["Normal"])
    return m


def image(nt, path, data=False):
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(str(path), check_existing=True)
    if data:
        t.image.colorspace_settings.name = "Non-Color"
    return t


def world_uv(nt, axes, size, rot=0.0):
    """World position on the plane given by `axes`, one texture repeat per `size` m."""
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    com = nt.nodes.new("ShaderNodeCombineXYZ")
    mp = nt.nodes.new("ShaderNodeMapping")
    nt.links.new(geo.outputs["Position"], sep.inputs[0])
    nt.links.new(sep.outputs[axes[0]], com.inputs[0])
    nt.links.new(sep.outputs[axes[1]], com.inputs[1])
    nt.links.new(com.outputs[0], mp.inputs[0])
    mp.inputs["Scale"].default_value = (1 / size,) * 3
    mp.inputs["Rotation"].default_value = (0, 0, rot)
    return mp.outputs[0]


def bump_from(nt, p, sources):
    """Chain (socket, strength, distance) heights into the normal input."""
    prev = None
    for sock, strength, dist in sources:
        b = nt.nodes.new("ShaderNodeBump")
        b.inputs["Strength"].default_value = strength
        b.inputs["Distance"].default_value = dist
        nt.links.new(sock, b.inputs["Height"])
        if prev:
            nt.links.new(prev, b.inputs["Normal"])
        prev = b.outputs[0]
    nt.links.new(prev, p.inputs["Normal"])


def noise(nt, scale, detail=3, stretch=(1, 1, 1)):
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = stretch
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = scale
    n.inputs["Detail"].default_value = detail
    nt.links.new(geo.outputs["Position"], mp.inputs[0])
    nt.links.new(mp.outputs[0], n.inputs["Vector"])
    return n.outputs[0]


def ramp(nt, fac, stops):
    r = nt.nodes.new("ShaderNodeValToRGB")
    e = r.color_ramp.elements
    while len(e) < len(stops):
        e.new(0.5)
    for el, (pos, col) in zip(e, stops):
        el.position, el.color = pos, (*col, 1)
    nt.links.new(fac, r.inputs[0])
    return r.outputs[0]


def wall_paint(name, color, axes):
    """Eggshell paint rolled over old plaster: slow waves, roller stipple."""
    m, nt, p = material(name)
    c = ramp(nt, noise(nt, 0.9, 5), [(0.3, tuple(x * 0.93 for x in color)), (0.7, tuple(x * 1.05 for x in color))])
    nt.links.new(c, p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.6
    plaster = image(nt, ASSETS / "painted_plaster_wall/Diffuse.jpg", True)
    nt.links.new(world_uv(nt, axes, 1.9), plaster.inputs[0])
    bump_from(nt, p, [(noise(nt, 1.6, 2), 0.5, 0.012), (plaster.outputs[0], 0.25, 0.003), (noise(nt, 330, 2), 0.16, 0.0009)])
    return m


def floor_wood():
    m, nt, p = material("oak")
    uv = world_uv(nt, "XY", 1.75, math.pi / 2)
    d = image(nt, ASSETS / "old_wooden_floor_01/Diffuse.jpg")
    r = image(nt, ASSETS / "old_wooden_floor_01/Rough.jpg", True)
    n = image(nt, ASSETS / "old_wooden_floor_01/nor_gl.jpg", True)
    for t in (d, r, n):
        nt.links.new(uv, t.inputs[0])
    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = 0.82
    hsv.inputs["Value"].default_value = 1.12
    nt.links.new(d.outputs[0], hsv.inputs["Color"])
    # Finish worn thin where people walk: paler and duller in patches.
    worn = nt.nodes.new("ShaderNodeMix")
    worn.data_type = "RGBA"
    worn.inputs["B"].default_value = (0.50, 0.36, 0.23, 1)
    nt.links.new(hsv.outputs[0], worn.inputs["A"])
    patch = ramp(nt, noise(nt, 1.7, 6, (1, 0.45, 1)), [(0.48, (0, 0, 0)), (0.75, (0.42,) * 3)])
    nt.links.new(patch, worn.inputs["Factor"])
    nt.links.new(worn.outputs["Result"], p.inputs["Base Color"])
    add = nt.nodes.new("ShaderNodeMath")
    add.inputs[1].default_value = 0.04
    nt.links.new(r.outputs[0], add.inputs[0])
    nt.links.new(add.outputs[0], p.inputs["Roughness"])
    nm = nt.nodes.new("ShaderNodeNormalMap")
    nm.inputs["Strength"].default_value = 0.8
    nt.links.new(n.outputs[0], nm.inputs["Color"])
    nt.links.new(nm.outputs[0], p.inputs["Normal"])
    return m


def decal(name, rgba, rough=0.6):
    """A mark as a picture with transparency, laid just over a surface."""
    h, w, _ = rgba.shape
    img = bpy.data.images.new(name, w, h, alpha=True, float_buffer=True)
    img.colorspace_settings.name = "Non-Color"
    img.alpha_mode = "CHANNEL_PACKED"
    img.pixels.foreach_set(rgba[::-1].astype(np.float32).ravel())
    img.pack()
    m, nt, p = material(name)
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = img
    nt.links.new(t.outputs[0], p.inputs["Base Color"])
    nt.links.new(t.outputs[1], p.inputs["Alpha"])
    p.inputs["Roughness"].default_value = rough
    p.inputs["Specular IOR Level"].default_value = 0.2
    return m


def smooth_noise(h, w, cells):
    """Value noise, several octaves, 0..1."""
    out, amp, total = np.zeros((h, w)), 1.0, 0.0
    for o in range(5):
        cy, cx = max(2, int(cells * h / w * 2**o)) + 2, cells * 2**o + 2
        g = rng.random((cy, cx))
        y, x = np.linspace(0, cy - 1.001, h), np.linspace(0, cx - 1.001, w)
        yi, xi = y.astype(int), x.astype(int)
        fy, fx = (y - yi)[:, None], (x - xi)[None, :]
        fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
        a, b = g[yi][:, xi], g[yi][:, np.minimum(xi + 1, cx - 1)]
        c, d = g[np.minimum(yi + 1, cy - 1)][:, xi], g[np.minimum(yi + 1, cy - 1)][:, np.minimum(xi + 1, cx - 1)]
        out += amp * ((a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy)
        total += amp
        amp *= 0.5
    return out / total


def scuff_picture(w=1600, h=700):
    """A sofa dragged past: a bundle of dark rubbed lines and one gouge to bare plaster."""
    x = np.linspace(0, 1, w)[None, :]
    y = np.linspace(0, 1, h)[:, None]
    grain, coarse = rng.random((h, w)), smooth_noise(h, w, 26)
    a = np.zeros((h, w))
    for _ in range(34):
        x0 = rng.uniform(0.04, 0.5)
        x1 = x0 + rng.uniform(0.15, 0.5)
        yy = rng.normal(0.5, 0.11) + (x - 0.5) * rng.normal(-0.16, 0.03) + 0.05 * np.sin(x * 3 + rng.random())
        width = rng.choice([0.002, 0.004, 0.008, 0.02], p=[0.15, 0.35, 0.3, 0.2])
        ends = np.clip((x - x0) / 0.06, 0, 1) * np.clip((x1 - x) / 0.14, 0, 1)
        a = np.maximum(a, np.exp(-(((y - yy) / width) ** 2)) * ends * rng.uniform(0.5, 1.0))
    a *= np.clip((coarse - 0.25) * 4, 0, 1) * (0.7 + 0.3 * grain)
    haze = np.exp(-(((y - 0.5 + (x - 0.5) * 0.16) / 0.13) ** 2) - ((x - 0.46) / 0.26) ** 2)
    a = np.clip(a + 0.3 * haze * coarse, 0, 0.92)
    rgba = np.zeros((h, w, 4))
    rgba[..., :3] = (0.022, 0.020, 0.019)
    rgba[..., 3] = a
    gy = 0.47 - (x - 0.5) * 0.16 + (smooth_noise(1, w, 40) - 0.5) * 0.03
    gouge = np.exp(-(((y - gy) / 0.016) ** 2)) * np.clip((x - 0.36) / 0.02, 0, 1) * np.clip((0.58 - x) / 0.09, 0, 1)
    gouge = (gouge * (0.6 + coarse) > 0.55)[..., None]
    return np.where(gouge, np.array([0.72, 0.70, 0.66, 0.96]), rgba)


def stain_picture(n=1400):
    """An old plant pot's water stain: black where iron met oak, darkest at the rim."""
    y, x = np.mgrid[-1:1:n * 1j, -1:1:n * 1j]
    wob, fine = smooth_noise(n, n, 5), smooth_noise(n, n, 40)
    grain = smooth_noise(n, n, 90)
    grain = np.repeat(grain[: n // 24 + 1], 24, axis=0)[:n]
    r = np.hypot(x, y * 1.05) + (wob - 0.5) * 0.42
    inside = 1 / (1 + np.exp((r - 0.62) * 45))
    rim = np.exp(-(((r - 0.585) / 0.045) ** 2))
    ring = np.exp(-(((np.hypot(x + 0.05, y - 0.03) + (wob - 0.5) * 0.06 - 0.40) / 0.022) ** 2))
    a = inside * (0.40 + 0.35 * wob) + 0.42 * rim + 0.40 * ring * (fine > 0.42)
    a *= 0.72 + 0.5 * fine * grain * 2
    spill = 1 / (1 + np.exp((np.hypot(x - 0.70, y + 0.52) + (fine - 0.5) * 0.12 - 0.09) * 70))
    a = np.clip(np.maximum(a, spill * 0.5), 0, 0.86)
    rgba = np.zeros((n, n, 4))
    rgba[..., :3] = (0.040, 0.019, 0.009)
    rgba[..., 3] = a
    return rgba


# ---------- geometry ----------
def link(name, mesh, mat, bevel=0.0):
    o = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(o)
    if mat:
        mesh.materials.append(mat)
    if bevel:
        b = o.modifiers.new("bevel", "BEVEL")
        b.width, b.segments = bevel, 3
        b.harden_normals = False
        for p in mesh.polygons:
            p.use_smooth = True
        o.modifiers.new("wn", "WEIGHTED_NORMAL").keep_sharp = True
    return o


def box(name, x0, y0, z0, x1, y1, z1, mat, bevel=0.0):
    x0, x1 = sorted((x0, x1))
    y0, y1 = sorted((y0, y1))
    v = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    return link(name, me, mat, bevel)


def cut(target, *cutters):
    for c in cutters:
        m = target.modifiers.new("cut", "BOOLEAN")
        m.object, m.operation, m.solver = c, "DIFFERENCE", "EXACT"
        c.hide_render = True


def quad(name, matrix, w, h, mat):
    me = bpy.data.meshes.new(name)
    me.from_pydata([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new()
    for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]):
        uv.data[i].uv = c
    o = link(name, me, mat)
    o.matrix_world = matrix
    o.visible_shadow = False
    return o


def tube(name, pts, r, mat, cyclic=False, res=6):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", r, res
    s = cu.splines.new("BEZIER")
    s.bezier_points.add(len(pts) - 1)
    for bp, co in zip(s.bezier_points, pts):
        bp.co = co
        bp.handle_left_type = bp.handle_right_type = "AUTO"
    s.use_cyclic_u, s.resolution_u = cyclic, 10
    cu.materials.append(mat)
    cu.use_fill_caps = True
    o = bpy.data.objects.new(name, cu)
    scene.collection.objects.link(o)
    return o


def on_wall(x, z, off=0.0, angle=0.0):
    """Plane lying on the painted wall, facing the room."""
    return Matrix.Translation((x, -off, z)) @ Matrix.Rotation(math.pi / 2, 4, "X") @ Matrix.Rotation(angle, 4, "Z")


def on_floor(x, y, off=0.0, angle=0.0):
    return Matrix.Translation((x, y, off)) @ Matrix.Rotation(angle, 4, "Z")


def window(name, frame, a0, a1, z0, z1, trim, glass, shade=None):
    """A two-over-two sash window. `frame` maps (along, out, up) to world,
    where out < 0 is the room side of the wall."""
    def b(n, s0, o0, h0, s1, o1, h1, mat=trim, bevel=0.004):
        o = box(f"{name}_{n}", s0, o0, h0, s1, o1, h1, mat, bevel)
        o.matrix_world = frame
        return o
    c = 0.115
    b("case_l", a0 - c, -0.024, z0, a0, 0, z1)
    b("case_r", a1, -0.024, z0, a1 + c, 0, z1)
    b("case_l2", a0 - c, -0.036, z0, a0 - c + 0.022, 0, z1)
    b("case_r2", a1 + c - 0.022, -0.036, z0, a1 + c, 0, z1)
    b("head", a0 - c, -0.026, z1, a1 + c, 0, z1 + 0.13)
    b("cap", a0 - c - 0.03, -0.06, z1 + 0.13, a1 + c + 0.03, 0, z1 + 0.155)
    b("stool", a0 - c - 0.035, -0.075, z0 - 0.032, a1 + c + 0.035, 0.09, z0, bevel=0.008)
    b("apron", a0 - c, -0.022, z0 - 0.13, a1 + c, 0, z0 - 0.032)
    for n, s in (("jl", a0), ("jr", a1 - 0.02)):
        b(n, s, 0, z0, s + 0.02, 0.16, z1)
    b("jt", a0 + 0.02, 0.001, z1 - 0.02, a1 - 0.02, 0.16, z1)
    mid = (z0 + z1) / 2
    for n, h0, h1, o0 in (("lo", z0, mid + 0.02, 0.045), ("up", mid - 0.02, z1 - 0.02, 0.085)):
        s0, s1, o1 = a0 + 0.02, a1 - 0.02, o0 + 0.036
        rail = 0.075 if n == "lo" else 0.04
        b(f"{n}_l", s0, o0, h0, s0 + 0.046, o1, h1)
        b(f"{n}_r", s1 - 0.046, o0, h0, s1, o1, h1)
        b(f"{n}_b", s0 + 0.046, o0 + 0.001, h0 + 0.001, s1 - 0.046, o1 - 0.001, h0 + rail)
        b(f"{n}_t", s0 + 0.046, o0 + 0.001, h1 - 0.04, s1 - 0.046, o1 - 0.001, h1 - 0.001)
        m = (s0 + s1) / 2
        b(f"{n}_m", m - 0.012, o0 + 0.006, h0 + rail, m + 0.012, o1 - 0.006, h1 - 0.04)
        b(f"{n}_g", s0, o0 + 0.016, h0, s1, o0 + 0.019, h1, glass, 0)
    m = (a0 + a1) / 2
    b("lock", m - 0.03, 0.03, mid + 0.02, m + 0.03, 0.075, mid + 0.034, METAL, 0.004)
    if shade:
        b("shade", a0 + 0.025, 0.018, z1 - 0.40, a1 - 0.025, 0.020, z1 - 0.02, shade, 0)
        b("shade_bar", a0 + 0.025, 0.012, z1 - 0.425, a1 - 0.025, 0.026, z1 - 0.40, shade, 0.004)


def radiator(cx, y, sections, mat):
    """Cast-iron radiator: each section is a loop of tube with a middle column."""
    pitch, zb, zt, d = 0.062, 0.12, 0.72, 0.050
    x0 = cx - pitch * (sections - 1) / 2
    for i in range(sections):
        x = x0 + i * pitch
        tube(f"rad_{i}", [(x, y - d, zb + 0.05), (x, y - d, zt - 0.05), (x, y - d * 0.7, zt - 0.010), (x, y, zt), (x, y + d * 0.7, zt - 0.010),
                          (x, y + d, zt - 0.05), (x, y + d, zb + 0.05), (x, y + d * 0.7, zb + 0.010), (x, y, zb), (x, y - d * 0.7, zb + 0.010)], 0.0265, mat, True)
        tube(f"rad_m{i}", [(x, y, zb), (x, y, zt)], 0.021, mat)
        if i in (0, sections - 1):
            for s in (-1, 1):
                tube(f"rad_f{i}{s}", [(x, y + s * d, zb + 0.08), (x, y + s * d * 1.12, 0.05), (x, y + s * d * 1.2, 0.0)], 0.021, mat)
    for z in (zb + 0.035, zt - 0.045):
        tube(f"rad_hub{z}", [(x0, y, z), (x0 + pitch * (sections - 1), y, z)], 0.052, mat)
    xv = x0 - 0.085
    tube("rad_pipe", [(xv, y, 0.0), (xv, y, 0.16)], 0.017, mat)
    tube("rad_valve", [(xv, y, 0.13), (xv, y, 0.19)], 0.029, METAL)
    tube("rad_elbow", [(xv, y, 0.155), (x0, y, 0.155)], 0.019, mat)
    tube("rad_knob", [(xv, y, 0.205), (xv, y, 0.235)], 0.030, plain("knob", (0.02, 0.02, 0.02), 0.4))


def outlet(x, z, paint_old):
    """A duplex outlet with its cover gone: the box, the strap, wires, and the
    rectangle of older paint the cover used to hide."""
    ivory = plain("ivory", (0.70, 0.62, 0.46), 0.32)
    dark = plain("dark", (0.008, 0.008, 0.008), 0.6)
    ghost = np.ones((400, 260, 4))
    ghost[..., :3] = paint_old
    gy, gx = np.mgrid[-1:1:400j, -1:1:260j]
    edge = np.maximum(np.abs(gx), np.abs(gy)) + (smooth_noise(400, 260, 12) - 0.5) * 0.07
    ghost[..., 3] = np.clip((0.955 - edge) * 60, 0, 1)
    quad("ghost", on_wall(x, z, 0.0006), 0.082, 0.128, decal("ghost", ghost, 0.7))
    steel = plain("steel", (0.32, 0.32, 0.33), 0.45, 1.0, 0.3, 90)
    w, h, d = 0.029, 0.050, 0.055
    box("ob_back", x - w, d, z - h, x + w, d + 0.002, z + h, steel)
    for s in (-1, 1):
        box(f"ob_s{s}", x + s * w, -0.0005, z - h, x + s * (w - 0.0018), d, z + h, steel)
        box(f"ob_t{s}", x - w, -0.0005, z + s * h, x + w, d, z + s * (h - 0.0018), steel)
        # strap ears, screws
        box(f"ear{s}", x - 0.0085, -0.004, z + s * 0.034, x + 0.0085, -0.0025, z + s * 0.055, steel, 0.001)
        tube(f"screw{s}", [(x, -0.004, z + s * 0.0425), (x, -0.0065, z + s * 0.0425)], 0.0035, steel)
    box("duplex", x - 0.0165, -0.002, z - 0.034, x + 0.0165, 0.03, z + 0.034, ivory, 0.003)
    for s in (-1, 1):
        cz = z + s * 0.0195
        box(f"face{s}", x - 0.0168, -0.0065, cz - 0.0142, x + 0.0168, 0.0, cz + 0.0142, ivory, 0.006)
        box(f"slot{s}a", x - 0.0075, -0.0069, cz - 0.001, x - 0.0055, -0.004, cz + 0.0075, dark)
        box(f"slot{s}b", x + 0.0055, -0.0069, cz + 0.0005, x + 0.0075, -0.004, cz + 0.0075, dark)
        tube(f"slot{s}g", [(x, -0.0045, cz - 0.0065), (x, -0.0069, cz - 0.0065)], 0.0027, dark)
    for sx, col, k in ((-1, (0.012, 0.012, 0.012), 0), (1, (0.75, 0.75, 0.72), 1), (1, (0.55, 0.22, 0.08), 2)):
        px = x + sx * 0.0225
        tube(f"wire{k}", [(px - sx * 0.006, 0.02, z + 0.012 - k * 0.012), (px, 0.004, z + 0.02 - k * 0.013), (px + sx * 0.002, 0.012, z - 0.006 - k * 0.01),
                          (px - sx * 0.004, 0.045, z - 0.03)], 0.0016, plain(f"w{k}", col, 0.4))


STRIPS = []


def tape(note, matrix, length, seed, mat, marker, font):
    """A torn strip of pink painter's tape with a note in marker on it."""
    if CROP == "wide":  # seen from farther back
        matrix = matrix @ Matrix.Diagonal((1.15, 1.15, 1, 1))
    r = random.Random(seed)
    hw, nx, ny = 0.050, 90, 14
    tl, tr = [[r.uniform(-1, 1) * 0.0032 + (0.0022 if j % 2 else -0.0022) for j in range(ny + 1)] for _ in "ab"]
    bow = r.uniform(-0.002, 0.002)
    ph = [r.uniform(0, 6) for _ in range(4)]
    v = []
    for i in range(nx + 1):
        t = i / nx
        for j in range(ny + 1):
            s = j / ny * 2 - 1
            x0, x1 = -length / 2 + tl[j], length / 2 + tr[j]
            x = x0 + (x1 - x0) * t
            lift = 0.010 * max(0, (t - 0.93) / 0.07) ** 2 * (0.5 + 0.5 * s) + 0.005 * max(0, (0.05 - t) / 0.05) ** 2 * (0.5 - 0.5 * s)
            wav = 0.0005 * math.sin(t * 31 + ph[0] + s * 1.3) + 0.0004 * math.sin(t * 17 + ph[1] - s * 2)
            v.append((x, s * hw + bow * math.sin(t * math.pi), 0.0016 + lift + wav))
    f = [(i * (ny + 1) + j, (i + 1) * (ny + 1) + j, (i + 1) * (ny + 1) + j + 1, i * (ny + 1) + j + 1) for i in range(nx) for j in range(ny)]
    me = bpy.data.meshes.new(f"tape_{note}")
    me.from_pydata(v, [], f)
    for p in me.polygons:
        p.use_smooth = True
    o = link(f"tape_{note}", me, mat)
    o.matrix_world = matrix
    sol = o.modifiers.new("thick", "SOLIDIFY")
    sol.thickness = 0.0003
    cu = bpy.data.curves.new(f"note_{note}", "FONT")
    cu.body, cu.font, cu.size = note, font, 0.098
    cu.align_x, cu.align_y = "CENTER", "CENTER"
    cu.offset = 0.0018  # a fat marker
    t = bpy.data.objects.new(f"note_{note}", cu)
    scene.collection.objects.link(t)
    cu.materials.append(marker)
    t.matrix_world = matrix @ Matrix.Translation((0, 0.001, 0.0031)) @ Matrix.Rotation(r.uniform(-0.02, 0.02), 4, "Z")
    t.visible_shadow = False
    o.hide_render = t.hide_render = not TAPE
    STRIPS.append((note, matrix, length / 2, hw))


def roll(x, y, mat):
    """The roll the tape came off, lying on the floor."""
    core = plain("card", (0.42, 0.29, 0.17), 0.85)
    for n, r0, r1, m in (("roll", 0.041, 0.066, mat), ("core", 0.038, 0.041, core)):
        me = bpy.data.meshes.new(n)
        k = 128
        v = [(math.cos(i / k * math.tau) * rr, math.sin(i / k * math.tau) * rr, z) for rr, z in ((r0, 0), (r1, 0), (r1, 0.072), (r0, 0.072)) for i in range(k)]
        f = [(a * k + i, a * k + (i + 1) % k, ((a + 1) % 4) * k + (i + 1) % k, ((a + 1) % 4) * k + i) for a in range(4) for i in range(k)]
        me.from_pydata(v, [], f)
        o = link(n, me, m, 0.0012)
        o.location = (x, y, 0.0)


# ---------- build ----------
paint_back = wall_paint("paint_back", WALL, "XZ")
paint_side = wall_paint("paint_side", WALL, "YZ")
TRIM = plain("trim", (0.80, 0.81, 0.80), 0.30, bump=0.25, bump_scale=60)
METAL = plain("nickel", (0.55, 0.53, 0.50), 0.32, 1.0)
IRON = plain("radiator", (0.74, 0.75, 0.74), 0.36, bump=0.5, bump_scale=160)
CEIL = plain("ceiling", (0.82, 0.82, 0.81), 0.9)
SHADE = plain("shade", (0.80, 0.79, 0.74), 0.8)
glass, gnt, gp = material("glass")
gp.inputs["Alpha"].default_value = 0.06
gp.inputs["Roughness"].default_value = 0.02
gp.inputs["Base Color"].default_value = (0.9, 1, 0.97, 1)

back = box("wall_back", -4.6, 0, -0.05, CORNER + 0.2, 0.18, 2.8, paint_back)
ox, oz = S["outlet"]
cut(back, box("c1", WIN[0], -0.1, WIN[2], WIN[1], 0.5, WIN[3], None), box("c2", ox - 0.029, -0.1, oz - 0.05, ox + 0.029, 0.057, oz + 0.05, None))
side = box("wall_side", CORNER, -6, -0.05, CORNER + 0.18, 0.0, 2.8, paint_side)
cut(side, box("c3", CORNER - 0.1, SIDE[0], SIDE[2], CORNER + 0.5, SIDE[1], SIDE[3], None))
box("wall_left", -4.8, -6, -0.05, -4.6, 0.2, 2.8, paint_side)
box("wall_rear", -4.8, -6.2, -0.05, CORNER + 0.2, -6, 2.8, CEIL)
box("ceiling", -4.8, -6.2, 2.72, CORNER + 0.2, 0.2, 2.9, CEIL)
box("floor", -4.8, -6.2, -0.05, CORNER, 0.0, 0.0, floor_wood())

box("base", -4.6, -0.017, 0.0, CORNER, 0, 0.155, TRIM, 0.003)
box("base_cap", -4.6, -0.026, 0.155, CORNER, 0, 0.178, TRIM, 0.008)
box("shoe", -4.6, -0.034, 0.0, CORNER, -0.015, 0.02, TRIM, 0.008)
box("sbase", CORNER - 0.017, -6, 0.0, CORNER, 0, 0.155, TRIM, 0.003)
box("sbase_cap", CORNER - 0.026, -6, 0.155, CORNER, 0, 0.178, TRIM, 0.008)
box("sshoe", CORNER - 0.034, -6, 0, CORNER - 0.015, 0, 0.02, TRIM, 0.008)

window("win", Matrix.Identity(4), *WIN, TRIM, glass, SHADE)
turn = Matrix.Translation((CORNER, 0, 0)) @ Matrix.Rotation(-math.pi / 2, 4, "Z")
window("swin", turn, -SIDE[1], -SIDE[0], SIDE[2], SIDE[3], TRIM, glass)
radiator((WIN[0] + WIN[1]) / 2, -0.15, 15, IRON)

sx, sz = S["scuff"]
quad("scuff", on_wall(sx, sz, 0.0007), 0.46, 0.20, decal("scuff", scuff_picture(), 0.55))
stx, sty = S["stain"]
quad("stain", on_floor(stx, sty, 0.0007), 0.46, 0.46, decal("stain", stain_picture(), 0.6))
outlet(ox, oz, (0.60, 0.53, 0.38))

pink, pnt, pp = material("tape")
pp.inputs["Base Color"].default_value = (*PINK, 1)
pp.inputs["Roughness"].default_value = 0.55
if THEME == "dark":  # keeps the writing readable at night
    pp.inputs["Emission Color"].default_value = (*PINK, 1)
    pp.inputs["Emission Strength"].default_value = 0.34
co = pnt.nodes.new("ShaderNodeTexCoord")
for k, (sc, st) in enumerate((((420, 60, 60), 0.35), ((900, 900, 900), 0.12))):
    mp = pnt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = sc
    n = pnt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 1
    b = pnt.nodes.new("ShaderNodeBump")
    b.inputs["Strength"].default_value, b.inputs["Distance"].default_value = st, 0.001
    pnt.links.new(co.outputs["Object"], mp.inputs[0])
    pnt.links.new(mp.outputs[0], n.inputs[0])
    pnt.links.new(n.outputs[0], b.inputs["Height"])
    if k:
        pnt.links.new(prev.outputs[0], b.inputs["Normal"])
    prev = b
pnt.links.new(prev.outputs[0], pp.inputs["Normal"])
marker = plain("marker", (0.006, 0.004, 0.006), 1.0)
marker.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.0
font = bpy.data.fonts.load(str(ASSETS / "ShantellSans.ttf"))
tape("scuff", on_wall(sx - 0.02, sz + (0.175 if CROP == "wide" else 0.165), 0, 0.035), 0.36, 3, pink, marker, font)
tape("no cover", on_wall(ox + 0.02, oz + 0.155, 0, -0.03), 0.52, 5, pink, marker, font)
# The floor is seen at a slant, so its strip is wider to keep the note readable.
tape("stain", on_floor(stx + 0.02, sty + 0.39, 0, 0.05) @ Matrix.Diagonal((1.12, 1.7, 1, 1)), 0.36, 8, pink, marker, font)
if CROP == "wide":
    roll(0.95, -1.12, pink)

# ---------- light ----------
world = bpy.data.worlds.new("sky")
scene.world = world
world.use_nodes = True
wn = world.node_tree
env = wn.nodes.new("ShaderNodeTexEnvironment")
env.image = bpy.data.images.load(str(ASSETS / "suburban_garden.hdr"))
mp = wn.nodes.new("ShaderNodeMapping")
tc = wn.nodes.new("ShaderNodeTexCoord")
mp.inputs["Rotation"].default_value = (0, 0, math.radians(200))
wn.links.new(tc.outputs["Generated"], mp.inputs[0])
wn.links.new(mp.outputs[0], env.inputs[0])
bg = next(n for n in wn.nodes if n.type == "BACKGROUND")
wn.links.new(env.outputs[0], bg.inputs[0])

NIGHT = THEME == "dark"
bg.inputs[1].default_value = 0.05 if NIGHT else 2.4


def light(kind, name, energy, color, matrix, size=None):
    ld = bpy.data.lights.new(name, kind)
    ld.energy, ld.color = energy, color
    if kind == "AREA":
        ld.shape, ld.size, ld.size_y = "RECTANGLE", *size
    o = bpy.data.objects.new(name, ld)
    scene.collection.objects.link(o)
    o.matrix_world = matrix
    o.visible_camera = False
    return o


def aim(loc, direction):
    return Matrix.Translation(loc) @ Vector(direction).to_track_quat("-Z", "Y").to_matrix().to_4x4()


# Late sun through the side window: it lands low on the painted wall and the floor.
sun = light("SUN", "sun", 1.5 if NIGHT else 13.0, (1.0, 0.66, 0.38) if NIGHT else (1.0, 0.80, 0.58), aim((0, 0, 5), (-0.80, 0.42, -0.42)))
sun.data.angle = math.radians(1.6 if NIGHT else 0.7)
# The rest of the apartment behind the camera.
light("AREA", "fill", 30 if NIGHT else 150, (0.50, 0.66, 1.0) if NIGHT else (0.93, 0.97, 1.0), aim((-1.2, -5.7, 1.9), (0.1, 1, -0.12)), (4.5, 1.8)).data.specular_factor = 0.15

# ---------- camera ----------
w, h = S["size"]
cam = bpy.data.cameras.new("cam")
cam.sensor_fit, cam.sensor_width = "HORIZONTAL", 36
cam.lens = 36 * S["dist"] / S["width"]
cam_o = bpy.data.objects.new("cam", cam)
scene.collection.objects.link(cam_o)
cam_o.location = (S["cx"], -S["dist"], S["eye"])
cam_o.rotation_euler = (math.pi / 2, 0, 0)
cam.shift_y = (S["cz"] - S["eye"]) / S["width"]  # level camera, so uprights stay upright
scene.camera = cam_o

r = scene.render
r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, SCALE
r.engine = "CYCLES"
r.image_settings.file_format = "PNG"
cy = scene.cycles
cy.samples, cy.use_denoising, cy.denoiser = SAMPLES, True, "OPENIMAGEDENOISE"
cy.use_adaptive_sampling, cy.adaptive_threshold = True, 0.015
cy.max_bounces, cy.diffuse_bounces = 10, 6
cy.sample_clamp_indirect = 6
cy.caustics_reflective = cy.caustics_refractive = False
prefs = bpy.context.preferences.addons["cycles"].preferences
prefs.compute_device_type = "METAL"
prefs.get_devices()
for d in prefs.devices:
    d.use = d.type == "METAL"
cy.device = "GPU"
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Punchy"
scene.view_settings.exposure = 1.25 if NIGHT else 1.4

if CROP == "strip":
    for o in scene.objects:
        if o.type not in {"LIGHT", "CAMERA"}:
            o.hide_render = True
    tape("", on_wall(0, 1.4), 0.94, 11, pink, marker, font)
    r.film_transparent, r.image_settings.color_mode = True, "RGBA"
    r.image_settings.color_depth = "8"
    wn.links.remove(bg.inputs[0].links[0])
    bg.inputs[0].default_value = (1, 1, 1, 1)
    bg.inputs[1].default_value = 0.8
    sun.matrix_world = aim((0, 0, 5), (0.5, 0.6, -0.6))
    sun.data.energy = 3.0
    scene.view_settings.exposure = -0.3

bpy.context.view_layer.update()
spots = []
for note, m, hl, hw in STRIPS:
    pts = [world_to_camera_view(scene, cam_o, m @ Vector((a * hl, b * hw, 0))) for a, b in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
    spots.append({"note": note, "corners": [[round(p.x, 4), round(1 - p.y, 4)] for p in pts]})
(OUT / f"room-{CROP}.json").write_text(json.dumps(spots, indent=1) + "\n")
r.filepath = str(OUT / f"room-{CROP}-{THEME}-{A[4]}.png")
bpy.ops.render.render(write_still=True)
