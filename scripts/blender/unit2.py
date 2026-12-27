"""Build Unit 2, the sample apartment for the tape walk redesign.

Unit 2 is the second floor of a New England triple-decker. Each room is built
as its own set and photographed like a phone would: the parlor, the hall with
the front door, the kitchen (and a close-up of the lease on its counter), the
bathroom and the second bedroom. See docs/redesign-tape-walk.md, section 8a.

Run headless on the Mac (Metal):

    Blender -b --python scripts/blender/unit2.py -- <out_dir> [light|dark] [room ...]

Writes <out_dir>/<room>-<crop>-<theme>.png for crops 4x5 and 16x9,
<out_dir>/unit2-<room>.blend, and <out_dir>/flaws.json: every flaw (and the
lease) with its position in each crop, 0..1 from the top left.

Style rules (the site's, in 3D):
- only site tokens: wall, concrete, graphite, ink. No pink; tape is added live.
- flat shading: each material has a lit tone and one shadow tone.
- one sharp sun, aimed so shadows fall down and to the right on screen,
  like the UI's hard button shadow.
- ink outlines everywhere except on the flaw marks, which are ink already.

Units are meters, Z up. Interior is on the left of every wall segment.
"""

import json
import math
import sys
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

ARGS = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
OUT = Path(ARGS[0] if ARGS else ".").expanduser()
THEME = ARGS[1] if len(ARGS) > 1 else "light"
ONLY = ARGS[2:]
OUT.mkdir(parents=True, exist_ok=True)
HERE = Path(__file__).resolve().parent

TOKENS = {
    # "shadow" and "void" (cast shadows, holes) stay darker than the walls in
    # both themes. In light mode they are ink, like the UI's button shadow.
    "light": {"wall": "#FFFFFF", "concrete": "#EBEBEB", "graphite": "#5E5E5E", "ink": "#0E0E0E",
              "shadow": "#0E0E0E", "void": "#0E0E0E"},
    "dark": {"wall": "#1E1E1E", "concrete": "#111111", "graphite": "#A8A8A8", "ink": "#F2F2F2",
             "shadow": "#111111", "void": "#111111"},
}[THEME]

H = 2.75  # ceiling, old-house height
WALL_T = 0.14
SILL, HEAD = 0.72, 2.28


def srgb(hex_color):
    h = hex_color.lstrip("#")
    out = []
    for i in (0, 2, 4):
        c = int(h[i : i + 2], 16) / 255
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return (*out, 1.0)


# The sun's travel direction. On a wall facing the camera, anything standing
# off the wall throws its shadow down and to the right at 45 degrees, the same
# direction as the UI's 6 px by 6 px button shadow. The sun is nearly frontal,
# so the offset is short (about 0.44 of the depth), like a button's.
SUN = Vector((0.35, 0.8, -0.35)).normalized()
TO_SUN = -SUN


def toon(name, lit, form, cast="shadow", lines=None):
    """Three flat tones, like the UI: `lit`, `form` where the surface faces away
    from the sun, and `cast` (the button shadow) where something
    blocks the sun. lines=[(axis, spacing, width, {theme: token}), ...] adds
    drawn lines (floor boards, tile joints, radiator columns) in that token."""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    link = nt.links.new

    def math_node(op, a=None, b=None):
        n = nt.nodes.new("ShaderNodeMath")
        n.operation = op
        if b is not None:
            n.inputs[1].default_value = b
        if a is not None:
            link(a, n.inputs[0])
        return n

    def mix(fac, a, b):
        n = nt.nodes.new("ShaderNodeMix")
        n.data_type = "RGBA"
        link(fac, n.inputs["Factor"])
        for sock, val in (("A", a), ("B", b)):
            if isinstance(val, tuple):
                n.inputs[sock].default_value = val
            else:
                link(val, n.inputs[sock])
        return n.outputs["Result"]

    # Cast-shadow mask: a diffuse surface whose normal always faces the sun,
    # so its brightness only drops where something is in the way.
    sun_n = nt.nodes.new("ShaderNodeCombineXYZ")
    sun_n.inputs[0].default_value, sun_n.inputs[1].default_value, sun_n.inputs[2].default_value = TO_SUN
    diff = nt.nodes.new("ShaderNodeBsdfDiffuse")
    diff.inputs["Color"].default_value = (1, 1, 1, 1)
    link(sun_n.outputs["Vector"], diff.inputs["Normal"])
    s2r = nt.nodes.new("ShaderNodeShaderToRGB")
    link(diff.outputs["BSDF"], s2r.inputs["Shader"])
    sunlit = math_node("GREATER_THAN", s2r.outputs["Color"], 0.12)

    # Form mask: does the surface face the sun at all?
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    dot = nt.nodes.new("ShaderNodeVectorMath")
    dot.operation = "DOT_PRODUCT"
    link(geo.outputs["Normal"], dot.inputs[0])
    link(sun_n.outputs["Vector"], dot.inputs[1])
    facing = math_node("GREATER_THAN", dot.outputs["Value"], 0.1)

    # Like the UI, shadows fall on upright surfaces that face the viewer.
    # Floors, counters and tabletops never take a cast shadow; with a sun this
    # frontal their shadows would run long across the room.
    up = nt.nodes.new("ShaderNodeSeparateXYZ")
    link(geo.outputs["Normal"], up.inputs["Vector"])
    flat = math_node("GREATER_THAN", math_node("ABSOLUTE", up.outputs["Z"]).outputs[0], 0.7)
    takes_light = math_node("MAXIMUM", sunlit.outputs[0])
    link(flat.outputs[0], takes_light.inputs[1])
    color = mix(takes_light.outputs[0], srgb(TOKENS[cast]), srgb(TOKENS[lit]))
    color = mix(facing.outputs[0], srgb(TOKENS[form]), color)
    for axis, spacing, width, tone in lines or ():
        coord = nt.nodes.new("ShaderNodeTexCoord")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        link(coord.outputs["Object"], sep.inputs["Vector"])
        frac = math_node("FRACT", math_node("DIVIDE", sep.outputs[axis], spacing).outputs[0])
        on_line = math_node("LESS_THAN", frac.outputs[0], width / spacing)
        color = mix(on_line.outputs[0], color, srgb(TOKENS[tone[THEME]]))
    emit = nt.nodes.new("ShaderNodeEmission")
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    link(color, emit.inputs["Color"])
    link(emit.outputs["Emission"], out.inputs["Surface"])
    return m


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def collection(name):
    c = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(c)
    return c


def put(obj, coll):
    for c in obj.users_collection:
        c.objects.unlink(obj)
    coll.objects.link(obj)
    return obj


def box(name, x0, y0, z0, x1, y1, z1, mat, shadow=True):
    bpy.ops.mesh.primitive_cube_add(size=1)
    o = bpy.context.active_object
    o.name = name
    o.location = ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
    o.scale = (abs(x1 - x0), abs(y1 - y0), abs(z1 - z0))
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(MATS[mat])
    o.visible_shadow = shadow
    return put(o, BUILD)


def seg_box(name, p0, p1, s0, s1, z0, z1, depth, off, mat, shadow=True):
    """Box along wall segment p0->p1 from s0 to s1 (m along it), depth across it,
    centered `off` meters toward the interior (left) of the wall line."""
    p0, p1 = Vector((*p0, 0)), Vector((*p1, 0))
    d = (p1 - p0).normalized()
    n = Vector((-d.y, d.x, 0))
    mid = p0 + d * ((s0 + s1) / 2) + n * off
    bpy.ops.mesh.primitive_cube_add(size=1)
    o = bpy.context.active_object
    o.name = name
    o.location = (mid.x, mid.y, (z0 + z1) / 2)
    o.rotation_euler = (0, 0, math.atan2(d.y, d.x))
    o.scale = (s1 - s0, depth, z1 - z0)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    o.data.materials.append(MATS[mat])
    o.visible_shadow = shadow
    return put(o, BUILD)


def cyl(name, loc, r, depth, mat, rot=(0, 0, 0), verts=24):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    o.data.materials.append(MATS[mat])
    return put(o, BUILD)


def wall(name, p0, p1, openings=()):
    """A wall segment with openings (s0, s1, z0, z1), trimmed like an old house:
    tall baseboard, picture rail, and cased openings."""
    length = (Vector(p1) - Vector(p0)).length
    ops = sorted(openings)
    cur = 0.0
    for i, (s0, s1, z0, z1) in enumerate(ops):
        if s0 - cur > 0.001:
            seg_box(f"{name}_pier{i}", p0, p1, cur, s0, 0, H, WALL_T, 0, "wall", shadow=False)
        if z0 > 0:
            seg_box(f"{name}_below{i}", p0, p1, s0, s1, 0, z0, WALL_T, 0, "wall", shadow=False)
        seg_box(f"{name}_above{i}", p0, p1, s0, s1, z1, H, WALL_T, 0, "wall", shadow=False)
        cur = s1
    if length - cur > 0.001:
        seg_box(f"{name}_pier_end", p0, p1, cur, length, 0, H, WALL_T, 0, "wall", shadow=False)

    face = WALL_T / 2
    # Baseboard, broken by openings that reach the floor.
    cur = 0.0
    for i, (s0, s1, z0, _z1) in enumerate(ops + [(length, length, 0, 0)]):
        if z0 == 0 and s0 - cur > 0.02:
            seg_box(f"{name}_base{i}", p0, p1, cur, s0, 0, 0.2, 0.025, face + 0.0125, "trim")
        if z0 == 0:
            cur = s1
    # Casings: a wide flat frame around door openings; windows get a deep stool.
    for i, (s0, s1, z0, z1) in enumerate(ops):
        w = 0.11
        if z0 == 0:
            seg_box(f"{name}_case{i}_l", p0, p1, s0 - w, s0, 0, z1 + w, 0.03, face + 0.015, "trim", shadow=False)
            seg_box(f"{name}_case{i}_r", p0, p1, s1, s1 + w, 0, z1 + w, 0.03, face + 0.015, "trim", shadow=False)
            seg_box(f"{name}_case{i}_head", p0, p1, s0 - w, s1 + w, z1, z1 + w, 0.03, face + 0.015, "trim", shadow=False)
        else:
            seg_box(f"{name}_stool{i}", p0, p1, s0 - 0.04, s1 + 0.04, z0 - 0.04, z0, 0.16, face + 0.05, "trim", shadow=True)


def window(name, p0, p1, s0, s1, z0=SILL, z1=HEAD):
    """Double-hung one-over-one sash window set in the wall line."""
    mid = (z0 + z1) / 2
    seg_box(f"{name}_glass", p0, p1, s0, s1, z0, z1, 0.01, -0.02, "glass", shadow=False)
    seg_box(f"{name}_rail", p0, p1, s0, s1, mid - 0.025, mid + 0.025, 0.05, 0.0, "trim", shadow=False)


def radiator(name, cx, cy, width=0.96, height=0.66, depth=0.2):
    """Cast-iron column radiator: one block, its columns drawn as ink grooves."""
    box(f"{name}_body", cx - width / 2, cy - depth / 2, 0.1, cx + width / 2, cy + depth / 2, height, "radiator")
    for i, fx in enumerate((cx - width / 2 + 0.06, cx + width / 2 - 0.06)):
        box(f"{name}_foot{i}", fx - 0.035, cy - 0.07, 0, fx + 0.035, cy + 0.07, 0.1, "iron")
    cyl(f"{name}_valve", (cx - width / 2 - 0.07, cy, 0.2), 0.04, 0.14, "iron", verts=16)
    cyl(f"{name}_pipe", (cx - width / 2 - 0.07, cy, 0.07), 0.022, 0.14, "iron", verts=12)


def mantel(cx, wall_y, width=1.5):
    """Decorative parlor mantel: pilasters, frieze and shelf standing off the
    wall, a slate surround with a boarded-up firebox, and a hearth."""
    y = wall_y
    box("mantel_surround", cx - 0.55, y - 0.03, 0, cx + 0.55, y, 1.02, "iron", shadow=False)
    box("mantel_firebox", cx - 0.32, y - 0.035, 0.02, cx + 0.32, y, 0.72, "outlet_hole", shadow=False)
    for i, sx in enumerate((cx - width / 2 + 0.05, cx + width / 2 - 0.25)):
        box(f"mantel_pilaster{i}", sx, y - 0.2, 0, sx + 0.2, y, 1.08, "trim")
    box("mantel_frieze", cx - width / 2 + 0.05, y - 0.16, 1.02, cx + width / 2 - 0.05, y, 1.3, "trim")
    box("mantel_shelf", cx - width / 2, y - 0.3, 1.3, cx + width / 2, y, 1.36, "trim")
    box("mantel_hearth", cx - width / 2 + 0.05, y - 0.5, 0, cx + width / 2 - 0.05, y, 0.025, "iron", shadow=False)


def mark(svg, flaw_id, center, width, normal, label, room):
    """Import a Glaxnimate SVG mark, flatten it onto a surface, and record a flaw."""
    before = set(bpy.data.objects)
    bpy.ops.import_curve.svg(filepath=str(HERE / "marks" / svg))
    parts = [o for o in bpy.data.objects if o not in before and o.type == "CURVE"]
    for o in parts:
        tone = "graphite" if any(k in o.name for k in ("smudge", "main", "drop")) else "ink"
        o.data.materials.clear()
        o.data.materials.append(MATS[f"mark_{tone}"])
        o.data.fill_mode = "BOTH"
        o.visible_shadow = False
    bpy.ops.object.select_all(action="DESELECT")
    for o in parts:
        o.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.convert(target="MESH")
    bpy.ops.object.join()
    o = bpy.context.active_object
    o.name = f"mark_{flaw_id}"
    bpy.ops.object.origin_set(type="ORIGIN_GEOMETRY", center="BOUNDS")
    o.location = (0, 0, 0)
    s = width / o.dimensions.x
    o.scale = (s, s, s)
    if normal == "up":
        o.rotation_euler = (0, 0, 0)
        o.location = (center[0], center[1], center[2] + 0.003 if len(center) > 2 else 0.003)
    elif normal == "down":
        o.rotation_euler = (math.pi, 0, 0)
        o.location = (center[0], center[1], H - 0.003)
    else:
        nx, ny = normal
        o.rotation_euler = (math.pi / 2, 0, math.atan2(ny, nx) - math.pi / 2 + math.pi)
        o.location = (center[0] + nx * 0.004, center[1] + ny * 0.004, center[2])
    put(o, MARKS)
    a = bpy.data.objects.new(f"flaw_{flaw_id}", None)
    a.location = o.location
    a["label"], a["room"] = label, room
    MARKS.objects.link(a)
    return a


def build_parlor():
    # Floor plan of the parlor (counterclockwise, interior on the left).
    p = {
        "sw": (0.0, 0.0), "se": (5.0, 0.0), "ne": (5.0, 4.8), "bay_d": (4.4, 4.8),
        "bay_c": (3.8, 5.4), "bay_b": (2.8, 5.4), "bay_a": (2.2, 4.8), "nw": (0.0, 4.8),
    }
    box("floor", -2.4, -0.6, -0.05, 5.2, 5.6, 0.0, "floor", shadow=False)
    box("ceiling", -2.4, -0.6, H, 5.2, 5.6, H + 0.05, "ceiling", shadow=False)

    wall("wall_back", p["sw"], p["se"])
    wall("wall_right", p["se"], p["ne"])
    wall("wall_front_r", p["ne"], p["bay_d"])
    bay = [("bay_r", p["bay_d"], p["bay_c"]), ("bay_mid", p["bay_c"], p["bay_b"]), ("bay_l", p["bay_b"], p["bay_a"])]
    for name, a, b in bay:
        length = (Vector(b) - Vector(a)).length
        s0, s1 = 0.1, length - 0.1
        wall(name, a, b, [(s0, s1, SILL, HEAD)])
        window(f"{name}_win", a, b, s0, s1)
    wall("wall_front_l", p["bay_a"], p["nw"])
    # Wide cased opening to the dining room, as in most triple-decker parlors.
    wall("wall_left", p["nw"], p["sw"], [(0.7, 2.1, 0.0, 2.25)])
    # The dining room beyond: just enough to read as another room.
    wall("dining_far", (-2.4, 4.8), (-2.4, 0.0))
    wall("dining_front", (0.0, 4.8), (-2.4, 4.8))

    radiator("radiator", 3.3, 5.16)
    mantel(0.95, 4.8 - WALL_T / 2, width=1.3)

    # Missing outlet cover on the front wall, right of the bay.
    nx = 4.62
    box("outlet_box", nx - 0.055, 4.8 - WALL_T / 2 - 0.002, 0.26, nx + 0.055, 4.8 - WALL_T / 2 + 0.01, 0.44, "outlet_hole", shadow=False)
    box("outlet", nx - 0.03, 4.8 - WALL_T / 2 - 0.016, 0.29, nx + 0.03, 4.8 - WALL_T / 2, 0.41, "trim")

    flaws = [
        mark("scuff.svg", "parlor-scuff", (2.0, 4.8 - WALL_T / 2, 0.92), 0.3, (0, -1), "scuff between the mantel and the bay", "parlor"),
        mark("stain.svg", "parlor-stain", (2.7, 2.6), 0.75, "up", "stain on the floor", "parlor"),
    ]
    outlet = bpy.data.objects.new("flaw_parlor-outlet", None)
    outlet.location = (nx, 4.8 - WALL_T / 2, 0.34)
    outlet["label"], outlet["room"] = "missing outlet cover", "parlor"
    MARKS.objects.link(outlet)
    flaws.append(outlet)
    return flaws


def anchor(flaw_id, loc, label, room, kind="flaw"):
    """An empty marking something the page points at (a flaw, or the lease)."""
    a = bpy.data.objects.new(f"flaw_{flaw_id}", None)
    a.location = loc
    a["label"], a["room"], a["kind"] = label, room, kind
    MARKS.objects.link(a)
    return a


def ball(name, loc, r, mat):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=16, ring_count=8)
    o = bpy.context.active_object
    o.name = name
    o.data.materials.append(MATS[mat])
    return put(o, BUILD)


def shell(x1, y1, floor="floor"):
    """Floor and ceiling for a room from (0, 0) to (x1, y1)."""
    box("floor", -0.3, -0.6, -0.05, x1 + 0.3, y1 + 0.3, 0.0, floor, shadow=False)
    box("ceiling", -0.3, -0.6, H, x1 + 0.3, y1 + 0.3, H + 0.05, "ceiling", shadow=False)


def door_leaf(name, p0, p1, s0, s1, z1=2.05, knob="right", glass=False, front=False, panels=True):
    """A closed four-panel door in a wall opening, seen from the room side.
    knob="right" puts the knob on the viewer's right (the low-s side)."""
    seg_box(f"{name}_leaf", p0, p1, s0, s1, 0, z1, 0.045, 0, "trim", shadow=False)
    face = 0.0225 + 0.008
    st, w = 0.12, s1 - s0
    pw = (w - 3 * st) / 2
    rows = [] if not panels else [(0.22, 0.95)] if glass else [(0.22, 0.95), (1.1, z1 - 0.15)]
    for r, (za, zb) in enumerate(rows):
        for c in range(2):
            a = s0 + st + c * (pw + st)
            seg_box(f"{name}_panel{r}{c}", p0, p1, a, a + pw, za, zb, 0.016, face, "trim")
    if glass:
        seg_box(f"{name}_glass", p0, p1, s0 + st, s1 - st, 1.1, z1 - 0.15, 0.05, 0, "glass", shadow=False)
    ks = s0 + 0.09 if knob == "right" else s1 - 0.09
    pa, pb = Vector((*p0, 0)), Vector((*p1, 0))
    d = (pb - pa).normalized()
    n = Vector((-d.y, d.x, 0))
    at = lambda s_, off, z: (pa + d * s_ + n * off) + Vector((0, 0, z))
    ball(f"{name}_knob", at(ks, 0.075, 0.95), 0.032, "iron")
    seg_box(f"{name}_rose", p0, p1, ks - 0.035, ks + 0.035, 0.915, 0.985, 0.03, 0.035, "iron")
    if front:
        seg_box(f"{name}_deadbolt", p0, p1, ks - 0.03, ks + 0.03, 1.13, 1.2, 0.045, 0.045, "iron")
        seg_box(f"{name}_chain", p0, p1, ks - 0.02, ks + 0.2, 1.36, 1.38, 0.02, 0.04, "iron", shadow=False)
        ball(f"{name}_peephole", at((s0 + s1) / 2, 0.035, 1.52), 0.014, "iron")


def table(name, x0, y0, x1, y1, h, mat="furniture"):
    box(f"{name}_top", x0, y0, h - 0.035, x1, y1, h, mat)
    leg = 0.045
    for i, (lx, ly) in enumerate([(x0, y0), (x1 - leg, y0), (x0, y1 - leg), (x1 - leg, y1 - leg)]):
        box(f"{name}_leg{i}", lx, ly, 0, lx + leg, ly + leg, h - 0.035, mat)


def chair(name, x0, y0, facing="+y"):
    box(f"{name}_seat", x0, y0, 0.43, x0 + 0.42, y0 + 0.42, 0.47, "furniture")
    for i, (lx, ly) in enumerate([(0, 0), (0.38, 0), (0, 0.38), (0.38, 0.38)]):
        box(f"{name}_leg{i}", x0 + lx, y0 + ly, 0, x0 + lx + 0.04, y0 + ly + 0.04, 0.43, "furniture")
    by = y0 if facing == "+y" else y0 + 0.38
    box(f"{name}_back", x0, by, 0.47, x0 + 0.42, by + 0.04, 0.9, "furniture")


def build_hall():
    """The unit's hall, looking down it at the front door."""
    W, L = 1.3, 6.0
    p = {"sw": (0, 0), "se": (W, 0), "ne": (W, L), "nw": (0, L)}
    shell(W, L)
    wall("hall_back", p["sw"], p["se"])
    wall("hall_right", p["se"], p["ne"], [(2.5, 3.35, 0, 2.05), (4.3, 5.1, 0, 2.05)])
    door_leaf("door_bed2", p["se"], p["ne"], 2.5, 3.35, knob="left", panels=False)
    door_leaf("door_bath", p["se"], p["ne"], 4.3, 5.1, knob="left", panels=False)
    wall("hall_front", p["ne"], p["nw"], [(0.2, 1.1, 0, 2.05)])
    door_leaf("front_door", p["ne"], p["nw"], 0.2, 1.1, knob="right", front=True)
    wall("hall_left", p["nw"], p["sw"], [(0.9, 1.75, 0, 2.05)])
    door_leaf("door_parlor", p["nw"], p["sw"], 0.9, 1.75, knob="right", panels=False)
    face = WALL_T / 2
    # A round thermostat and a light switch on the left wall.
    cyl("thermostat", (face + 0.02, 4.9, 1.5), 0.06, 0.04, "trim", rot=(0, math.pi / 2, 0), verts=32)
    box("switch", face, L - 0.45, 1.15, face + 0.012, L - 0.37, 1.27, "trim")
    return [
        mark("scuff.svg", "hall-scuff", (face, 3.1, 0.85), 0.6, (1, 0), "scuff along the hall wall", "hall"),
        mark("dent.svg", "hall-dent", (W - 0.155, L - face - 0.035, 0.98), 0.09, (0, -1), "dent in the front door frame", "hall"),
    ]


def build_kitchen():
    """Kitchen at the back of the unit: fridge, counter under the window, an
    old gas range, and the lease left on the counter."""
    W, L = 3.6, 3.6
    p = {"sw": (0, 0), "se": (W, 0), "ne": (W, L), "nw": (0, L)}
    shell(W, L, floor="linoleum")
    wall("kit_back", p["sw"], p["se"])
    wall("kit_right", p["se"], p["ne"], [(1.0, 1.85, 0, 2.05)])
    door_leaf("back_door", p["se"], p["ne"], 1.0, 1.85, knob="right", glass=True)
    wall("kit_front", p["ne"], p["nw"], [(1.43, 2.33, 1.05, 2.2)])
    window("kit_win", p["ne"], p["nw"], 1.43, 2.33, 1.05, 2.2)
    wall("kit_left", p["nw"], p["sw"])
    face = L - WALL_T / 2
    # Fridge.
    box("fridge", 0.07, face - 0.7, 0, 0.82, face, 1.72, "trim", shadow=False)
    box("fridge_split", 0.07, face - 0.705, 1.24, 0.82, face - 0.69, 1.26, "void", shadow=False)
    box("fridge_handle_top", 0.74, face - 0.75, 1.3, 0.77, face - 0.7, 1.6, "iron")
    box("fridge_handle", 0.74, face - 0.75, 0.75, 0.77, face - 0.7, 1.15, "iron")
    # Base cabinets and the laminate counter.
    cab0, cab1, depth = 0.82, 2.62, 0.62
    box("base", cab0, face - depth, 0, cab1, face, 0.88, "trim")
    box("toe", cab0, face - depth - 0.001, 0, cab1, face - depth + 0.06, 0.1, "void", shadow=False)
    for i in range(4):
        a = cab0 + 0.03 + i * 0.45
        box(f"cab_door{i}", a, face - depth - 0.014, 0.14, a + 0.4, face - depth, 0.66, "trim")
        box(f"cab_drawer{i}", a, face - depth - 0.014, 0.7, a + 0.4, face - depth, 0.82, "trim")
        ball(f"cab_knob{i}", (a + 0.2, face - depth - 0.03, 0.76), 0.014, "iron")
    box("counter", cab0, face - depth - 0.03, 0.88, cab1, face, 0.92, "laminate")
    box("backsplash", cab0, face - 0.02, 0.92, cab1, face, 1.02, "laminate")
    box("sink", 1.5, face - 0.5, 0.88, 2.26, face - 0.1, 0.921, "laminate", shadow=False)
    box("sink_drain", 1.86, face - 0.32, 0.921, 1.9, face - 0.28, 0.922, "void", shadow=False)
    cyl("faucet", (1.88, face - 0.06, 1.05), 0.016, 0.26, "iron", verts=12)
    box("faucet_spout", 1.865, face - 0.22, 1.16, 1.895, face - 0.06, 1.185, "iron")
    # Upper cabinets either side of the window; the right one's door hangs off a hinge.
    box("upper_l", cab0, face - 0.33, 1.45, 1.33, face, 2.2, "trim")
    box("upper_r", 2.43, face - 0.33, 1.45, cab1, face, 2.2, "trim")
    box("upper_l_door", cab0 + 0.03, face - 0.345, 1.48, 1.3, face - 0.33, 2.17, "trim")
    hanging = box("upper_r_door", 2.46, face - 0.345, 1.48, cab1 - 0.03, face - 0.33, 2.17, "trim")
    bpy.context.scene.cursor.location = (cab1 - 0.03, face - 0.345, 1.48)
    bpy.ops.object.select_all(action="DESELECT")
    hanging.select_set(True)
    bpy.context.view_layer.objects.active = hanging
    bpy.ops.object.origin_set(type="ORIGIN_CURSOR")
    hanging.rotation_euler = (0.0, -0.2, math.radians(-62))
    # Old gas range with a back guard, four grates and a row of knobs.
    r0, r1 = 2.66, 3.4
    box("range", r0, face - 0.66, 0, r1, face, 0.9, "trim")
    box("range_top", r0, face - 0.66, 0.9, r1, face, 0.93, "iron")
    box("range_guard", r0, face - 0.08, 0.93, r1, face, 1.22, "trim")
    for i, (bx, by) in enumerate([(r0 + 0.19, face - 0.47), (r1 - 0.19, face - 0.47), (r0 + 0.19, face - 0.22), (r1 - 0.19, face - 0.22)]):
        box(f"grate{i}a", bx - 0.11, by - 0.012, 0.93, bx + 0.11, by + 0.012, 0.95, "iron")
        box(f"grate{i}b", bx - 0.012, by - 0.11, 0.93, bx + 0.012, by + 0.11, 0.95, "iron")
    for i in range(4):
        ball(f"range_knob{i}", (r0 + 0.14 + i * 0.155, face - 0.69, 0.82), 0.024, "iron")
    box("oven_door", r0 + 0.05, face - 0.675, 0.14, r1 - 0.05, face - 0.66, 0.7, "trim")
    box("oven_window", r0 + 0.17, face - 0.68, 0.3, r1 - 0.17, face - 0.674, 0.56, "void", shadow=False)
    cyl("oven_handle", ((r0 + r1) / 2, face - 0.71, 0.72), 0.014, r1 - r0 - 0.2, "iron", rot=(0, math.pi / 2, 0), verts=12)
    # The lease, stapled, left on the counter: title, body text, signature line.
    holder = bpy.data.objects.new("lease", None)
    BUILD.objects.link(holder)
    parts = [
        box("lease_paper", -0.108, -0.1395, 0, 0.108, 0.1395, 0.008, "paper"),
        box("lease_title", -0.07, 0.104, 0.008, 0.07, 0.118, 0.0095, "mark_ink", shadow=False),
        box("lease_sign", -0.09, -0.118, 0.008, -0.01, -0.116, 0.0092, "mark_ink", shadow=False),
        box("lease_staple", -0.1, 0.12, 0.008, -0.075, 0.126, 0.0105, "iron"),
    ]
    for o in parts:
        o.parent = holder
    holder.location = (1.08, face - 0.33, 0.92)
    holder.rotation_euler = (0, 0, math.radians(-9))
    return [
        mark("chip.svg", "kitchen-chip", (2.4, face - depth - 0.031, 0.905), 0.12, (0, -1), "chipped counter edge", "kitchen"),
        anchor("kitchen-cabinet", (2.55, face - 0.5, 1.8), "cabinet door hanging off its hinge", "kitchen"),
        anchor("kitchen-lease", (1.08, face - 0.33, 0.93), "the lease", "kitchen", kind="lease"),
    ]


def build_bathroom():
    """Bathroom: built-in tub with a tiled surround, pedestal sink, toilet."""
    W, L = 2.4, 2.7
    p = {"sw": (0, 0), "se": (W, 0), "ne": (W, L), "nw": (0, L)}
    shell(W, L, floor="tile_floor")
    wall("bath_right", p["se"], p["ne"])
    wall("bath_front", p["ne"], p["nw"], [(1.75, 2.25, 1.35, 2.1)])
    window("bath_win", p["ne"], p["nw"], 1.75, 2.25, 1.35, 2.1)
    wall("bath_left", p["nw"], p["sw"])
    f = WALL_T / 2
    # Subway tile: wainscot on the open walls, full height around the tub.
    box("tile_back", 0.07, L - f - 0.012, 0.2, W - f, L - f, 1.2, "tile_x", shadow=False)
    box("tile_back_tub", 0.07, L - f - 0.012, 1.2, 0.82, L - f, 1.85, "tile_x", shadow=False)
    box("tile_left", f, 0.95, 0.5, f + 0.012, L - f, 1.85, "tile_y", shadow=False)
    box("tile_right", W - f - 0.012, 0.07, 0.2, W - f, L - f, 1.2, "tile_y", shadow=False)
    box("tile_cap", 0.82, L - f - 0.03, 1.2, W - f, L - f, 1.24, "trim")
    # Tub.
    box("tub", f, 0.95, 0, 0.84, L - f, 0.52, "trim")
    box("tub_inside", f + 0.08, 1.03, 0.2, 0.76, L - f - 0.08, 0.521, "laminate", shadow=False)
    cyl("tub_spout", (0.42, L - f - 0.06, 0.72), 0.02, 0.12, "iron", rot=(math.pi / 2, 0, 0), verts=12)
    cyl("curtain_rod", (0.84, (0.95 + L - f) / 2, 1.95), 0.012, L - f - 0.95, "iron", rot=(math.pi / 2, 0, 0), verts=12)
    # Pedestal sink and medicine cabinet.
    cyl("pedestal", (1.25, L - f - 0.2, 0.34), 0.08, 0.68, "trim", verts=24)
    box("basin", 0.98, L - f - 0.44, 0.68, 1.52, L - f, 0.86, "trim")
    box("basin_bowl", 1.06, L - f - 0.37, 0.8, 1.44, L - f - 0.08, 0.861, "laminate", shadow=False)
    cyl("sink_faucet", (1.25, L - f - 0.05, 0.92), 0.014, 0.12, "iron", verts=12)
    box("cabinet", 1.03, L - f - 0.1, 1.36, 1.47, L - f, 1.88, "trim")
    box("mirror", 1.07, L - f - 0.105, 1.4, 1.43, L - f - 0.095, 1.84, "glass", shadow=False)
    # Toilet.
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.19, depth=0.38, location=(1.98, L - f - 0.4, 0.19))
    bowl = bpy.context.active_object
    bowl.name = "toilet_bowl"
    bowl.scale = (1, 1.25, 1)
    bowl.data.materials.append(MATS["trim"])
    put(bowl, BUILD)
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.2, depth=0.03, location=(1.98, L - f - 0.4, 0.395))
    seat = bpy.context.active_object
    seat.name = "toilet_seat"
    seat.scale = (1, 1.25, 1)
    seat.data.materials.append(MATS["trim"])
    put(seat, BUILD)
    box("toilet_tank", 1.76, L - f - 0.2, 0.4, 2.2, L - f, 0.8, "trim")
    box("toilet_lid", 1.74, L - f - 0.22, 0.8, 2.22, L - f, 0.83, "trim")
    return [
        mark("crack.svg", "bath-grout", (f + 0.013, 1.9, 0.95), 0.42, (1, 0), "cracked grout above the tub", "bathroom"),
        mark("water.svg", "bath-ceiling", (0.95, 2.15), 0.55, "down", "water stain on the ceiling", "bathroom"),
    ]


def build_bedroom():
    """Second bedroom, furnished by the landlord: bed, dresser, desk."""
    W, L = 3.4, 3.6
    p = {"sw": (0, 0), "se": (W, 0), "ne": (W, L), "nw": (0, L)}
    shell(W, L)
    wall("bed_back", p["sw"], p["se"])
    wall("bed_right", p["se"], p["ne"])
    wall("bed_front", p["ne"], p["nw"], [(1.1, 2.0, SILL, HEAD)])
    window("bed_win", p["ne"], p["nw"], 1.1, 2.0)
    wall("bed_left", p["nw"], p["sw"])
    face = L - WALL_T / 2
    radiator("bed_radiator", 1.85, face - 0.17, width=0.8)
    # Metal bed frame on the right wall, head at the window wall, bare mattress.
    bx0, bx1, by0 = W - WALL_T / 2 - 1.0, W - WALL_T / 2 - 0.02, face - 2.05
    box("bed_rail_l", bx0, by0, 0.22, bx0 + 0.04, face - 0.06, 0.3, "iron")
    box("bed_rail_r", bx1 - 0.04, by0, 0.22, bx1, face - 0.06, 0.3, "iron")
    for i, (lx, ly) in enumerate([(bx0, by0), (bx1 - 0.04, by0)]):
        box(f"bed_leg{i}", lx, ly, 0, lx + 0.04, ly + 0.04, 0.3, "iron")
    box("mattress", bx0 + 0.01, by0 + 0.02, 0.3, bx1 - 0.01, face - 0.08, 0.52, "mattress")
    for i, x in enumerate((bx0, bx1 - 0.04)):
        box(f"head_post{i}", x, face - 0.06, 0, x + 0.04, face - 0.02, 1.05, "iron")
    box("head_rail_top", bx0, face - 0.06, 1.0, bx1, face - 0.02, 1.05, "iron")
    box("head_rail_mid", bx0, face - 0.06, 0.6, bx1, face - 0.02, 0.64, "iron")
    for i in range(1, 6):
        x = bx0 + i * (bx1 - bx0) / 6
        box(f"head_bar{i}", x - 0.01, face - 0.05, 0.64, x + 0.01, face - 0.03, 1.0, "iron")
    # Desk against the back wall under the old poster nail holes; the right
    # drawer has lost its pull.
    table("desk", 0.12, face - 0.6, 1.12, face, 0.75)
    for i, (a, b) in enumerate([(0.16, 0.6), (0.64, 1.08)]):
        box(f"desk_drawer{i}", a, face - 0.615, 0.6, b, face - 0.6, 0.71, "furniture")
    ball("desk_pull0", (0.38, face - 0.63, 0.655), 0.016, "iron")
    # Dresser on the left wall, nearer the door.
    box("dresser", 0.07, 0.7, 0, 0.52, 1.6, 0.86, "furniture")
    for i, (za, zb) in enumerate([(0.62, 0.8), (0.36, 0.58), (0.1, 0.32)]):
        box(f"drawer{i}", 0.52, 0.74, za, 0.535, 1.56, zb, "furniture")
        for j, ky in enumerate((0.92, 1.38)):
            ball(f"pull{i}{j}", (0.55, ky, (za + zb) / 2), 0.018, "iron")
    return [
        mark("holes.svg", "bed-holes", (0.62, face - 0.002, 1.5), 0.3, (0, -1), "nail holes above the desk", "bedroom"),
        anchor("bed-pull", (0.86, face - 0.62, 0.655), "missing drawer pull on the desk", "bedroom"),
    ]


def lwall(name, x0, y0, x1, y1, gaps=(), h=1.0):
    """Low cutaway wall along X or Y with door gaps (start, end) in meters."""
    horizontal = abs(y1 - y0) < abs(x1 - x0)
    a, b = (x0, x1) if horizontal else (y0, y1)
    cur, spans = a, []
    for g0, g1 in sorted(gaps):
        spans.append((cur, g0))
        cur = g1
    spans.append((cur, b))
    t = WALL_T / 2
    for i, (u, v) in enumerate(spans):
        if v - u < 0.01:
            continue
        if horizontal:
            box(f"{name}_{i}", u, y0 - t, 0, v, y0 + t, h, "wall")
            box(f"{name}_{i}_cap", u, y0 - t, h, v, y0 + t, h + 0.03, "mark_ink", shadow=False)
        else:
            box(f"{name}_{i}", x0 - t, u, 0, x0 + t, v, h, "wall")
            box(f"{name}_{i}_cap", x0 - t, u, h, x0 + t, v, h + 0.03, "mark_ink", shadow=False)


def build_floor():
    """Cutaway plan of the whole unit, seen from above at an angle. Rooms are
    floors in their own material; walls are cut low so every room reads."""
    rooms = {  # name: (x0, y0, x1, y1, floor material)
        "parlor": (0.0, 2.0, 5.0, 6.8, "floor"),
        "kitchen": (0.0, -1.6, 5.0, 2.0, "linoleum"),
        "hall": (5.0, -1.6, 6.3, 6.8, "floor"),
        "bedroom": (6.3, 2.4, 9.7, 6.8, "floor"),
        "bathroom": (6.3, -1.6, 8.7, 2.4, "tile_floor"),
        "closet": (8.7, -1.6, 9.7, 2.4, "floor"),
    }
    anchors = []
    for name, (x0, y0, x1, y1, m) in rooms.items():
        box(f"floor_{name}", x0, y0, -0.05, x1, y1, 0.0, m, shadow=False)
        if name != "closet":
            anchors.append(anchor(f"room-{name}", ((x0 + x1) / 2, (y0 + y1) / 2, 0.02), name, name, kind="room"))
    lwall("outer_back", -0.07, -1.6, 9.77, -1.6, h=0.25)
    lwall("outer_front", -0.07, 6.8, 9.77, 6.8, gaps=[(5.2, 6.1)])
    lwall("outer_left", 0.0, -1.6, 0.0, 6.8, h=0.25)
    lwall("outer_right", 9.7, -1.6, 9.7, 6.8)
    lwall("w_parlor_kitchen", 0.0, 2.0, 5.0, 2.0, gaps=[(3.4, 4.3)])
    lwall("w_hall_left", 5.0, -1.6, 5.0, 6.8, gaps=[(-1.2, -0.3), (3.5, 4.4)])
    lwall("w_hall_right", 6.3, -1.6, 6.3, 6.8, gaps=[(0.4, 1.3), (3.4, 4.3)])
    lwall("w_bath_bed", 6.3, 2.4, 9.7, 2.4)
    lwall("w_closet", 8.7, -1.6, 8.7, 2.4)
    # Landmarks that make each room readable at a glance.
    box("mantel", 0.9, 6.45, 0, 2.1, 6.8, 1.3, "trim")
    box("bay", 2.2, 6.8, 0, 3.8, 7.4, 0.02, "iron", shadow=False)
    box("counter", 0.2, 1.4, 0, 2.7, 2.0, 0.9, "laminate")
    box("fridge", 0.2, -1.4, 0, 0.95, -0.7, 1.7, "trim")
    box("range", 3.9, 1.4, 0, 4.7, 2.0, 0.9, "trim")
    box("tub", 6.4, -1.4, 0, 8.6, -0.6, 0.55, "trim")
    box("pedestal", 6.6, 1.6, 0, 7.1, 2.2, 0.8, "trim")
    box("toilet", 7.9, 1.8, 0, 8.3, 2.3, 0.7, "trim")
    box("bed", 8.5, 3.2, 0, 9.6, 5.3, 0.5, "mattress")
    box("desk", 6.4, 6.2, 0, 7.5, 6.8, 0.75, "furniture")
    box("front_door", 5.2, 6.78, 0, 6.1, 6.82, 2.0, "iron", shadow=False)
    return anchors


CROPS = {"4x5": (1080, 1350), "16x9": (1920, 1080)}

# Each shot: the set to build, the phone position, yaw (degrees, left is
# positive), vertical shift per crop, and optionally pitch (degrees down) and
# lens angles (portrait vertical, landscape horizontal) for close-ups.
ROOMS = {
    "floor": dict(build=build_floor, loc=(4.85, 2.6, 0.5), yaw=-45, pitch=-30, ortho={"4x5": 17, "16x9": 20}, shift={"4x5": 0, "16x9": 0}),
    "parlor": dict(build=build_parlor, loc=(4.75, 0.25, 1.5), yaw=24, shift={"4x5": -0.14, "16x9": -0.1}),
    "hall": dict(build=build_hall, loc=(0.65, 0.3, 1.5), yaw=0, shift={"4x5": -0.1, "16x9": -0.08}),
    "kitchen": dict(build=build_kitchen, loc=(1.85, 0.2, 1.55), yaw=0, shift={"4x5": -0.12, "16x9": -0.1}),
    "lease": dict(build=build_kitchen, loc=(1.08, 2.42, 1.5), yaw=0, pitch=40, lens=(42, 52), shift={"4x5": 0.0, "16x9": 0.0}),
    "bathroom": dict(build=build_bathroom, loc=(1.6, -0.35, 1.5), yaw=15, shift={"4x5": 0.02, "16x9": 0.08}),
    "bedroom": dict(build=build_bedroom, loc=(1.75, 0.15, 1.5), yaw=4, shift={"4x5": -0.12, "16x9": -0.1}),
}


def stage():
    """Render settings, the sun, ink outlines and a phone camera."""
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.film_transparent = False
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
    scene.eevee.taa_render_samples = 32

    world = bpy.data.worlds.new("world")
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0, 0, 0, 1)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.0
    scene.world = world

    # One sharp sun (see SUN): shadows fall down and to the right on screen.
    sun = bpy.data.lights.new("sun", "SUN")
    sun.energy = 1.0
    sun.angle = 0.0
    sun_obj = bpy.data.objects.new("sun", sun)
    scene.collection.objects.link(sun_obj)
    sun_obj.rotation_euler = SUN.to_track_quat("-Z", "Y").to_euler()

    cam = bpy.data.cameras.new("phone")
    cam_obj = bpy.data.objects.new("phone", cam)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    # Ink outlines on everything but the flaw marks.
    scene.render.use_freestyle = True
    scene.render.line_thickness_mode = "ABSOLUTE"
    fs = bpy.context.view_layer.freestyle_settings
    fs.crease_angle = math.radians(140)
    ls = fs.linesets[0] if fs.linesets else fs.linesets.new("ink")
    ls.select_by_collection = True
    ls.collection = MARKS
    ls.collection_negation = "EXCLUSIVE"
    ls.select_silhouette = ls.select_border = ls.select_crease = True
    if ls.linestyle is None:
        ls.linestyle = bpy.data.linestyles.new("ink")
    ls.linestyle.color = srgb(TOKENS["ink"])[:3]
    return scene, cam_obj


def frame_crop(scene, cam_obj, room, crop):
    """Point the phone for one crop. Portrait holds the phone upright (62 deg
    vertical); landscape turns it sideways (72 deg horizontal). Verticals stay
    straight; the shift slides the frame instead of tilting the phone."""
    shot = ROOMS[room]
    cam = cam_obj.data
    w, h = CROPS[crop]
    scene.render.resolution_x, scene.render.resolution_y = w, h
    portrait, landscape = shot.get("lens", (62, 80))
    if crop == "4x5":
        cam.sensor_fit, cam.angle = "VERTICAL", math.radians(portrait)
    else:
        cam.sensor_fit, cam.angle = "HORIZONTAL", math.radians(landscape)
    cam.shift_y = shot["shift"][crop]
    cam.clip_end = 200
    scene.render.film_transparent = "ortho" in shot
    scene.render.image_settings.color_mode = "RGBA" if "ortho" in shot else "RGB"
    if "ortho" in shot:
        # Isometric-style cutaway: looking down 60 degrees, turned 45.
        cam.type, cam.sensor_fit, cam.ortho_scale = "ORTHO", "AUTO", shot["ortho"][crop]
        rot = (math.radians(60), 0, math.radians(shot["yaw"]))
        cam_obj.rotation_euler = rot
        forward = cam_obj.rotation_euler.to_matrix() @ Vector((0, 0, -1))
        cam_obj.location = Vector(shot["loc"]) - forward * 60
        return
    cam.type = "PERSP"
    cam_obj.location = shot["loc"]
    cam_obj.rotation_euler = (math.radians(90 - shot.get("pitch", 0)), 0, math.radians(shot["yaw"]))
    # Pixels in the finished picture. The page shows a 1080 px portrait at 400 to
    # 600 px, so 6 px there reads as the UI's 3 px border. Blender multiplies the
    # scene thickness by the line style's, so only one of them carries the weight.
    scene.render.line_thickness = 1.0
    weight = 6.0 if crop == "4x5" else 5.0
    bpy.context.view_layer.freestyle_settings.linesets[0].linestyle.thickness = weight


def make_mats():
    glass = "wall" if THEME == "light" else "concrete"  # daylight by day, dark at night
    ink_or = lambda dark: {"light": "ink", "dark": dark}
    return {
        "wall": toon("wall", "wall", "concrete"),
        "trim": toon("trim", "wall", "concrete"),
        "ceiling": toon("ceiling", "wall", "concrete"),
        "floor": toon("floor", "concrete", "graphite", lines=[("X", 0.13, 0.008, ink_or("graphite"))]),
        "linoleum": toon("linoleum", "concrete", "graphite", lines=[("X", 0.3, 0.008, ink_or("graphite")), ("Y", 0.3, 0.008, ink_or("graphite"))]),
        "tile_floor": toon("tile_floor", "wall", "concrete", lines=[("X", 0.1, 0.005, ink_or("graphite")), ("Y", 0.1, 0.005, ink_or("graphite"))]),
        "tile_x": toon("tile_x", "wall", "concrete", lines=[("Z", 0.076, 0.004, ink_or("graphite")), ("X", 0.152, 0.004, ink_or("graphite"))]),
        "tile_y": toon("tile_y", "wall", "concrete", lines=[("Z", 0.076, 0.004, ink_or("graphite")), ("Y", 0.152, 0.004, ink_or("graphite"))]),
        "laminate": toon("laminate", "concrete", "graphite"),
        "furniture": toon("furniture", "concrete", "graphite"),
        "mattress": toon("mattress", "wall", "concrete", lines=[("X", 0.07, 0.006, {"light": "graphite", "dark": "graphite"})]),
        "curtain": toon("curtain", "wall", "concrete", lines=[("Y", 0.05, 0.006, ink_or("graphite"))]),
        "paper": toon("paper", "wall", "concrete", lines=[("Y", 0.011, 0.003, {"light": "graphite", "dark": "graphite"})]),
        "glass": toon("glass", glass, glass, glass),
        "iron": toon("iron", "graphite", "ink"),
        "radiator": toon("radiator", "graphite", "ink", lines=[("X", 0.074, 0.012, {"light": "ink", "dark": "concrete"})]),
        "void": toon("void", "void", "void", "void"),
        "outlet_hole": toon("outlet_hole", "void", "void", "void"),
        "mark_ink": toon("mark_ink", "ink", "ink", "ink"),
        "mark_graphite": toon("mark_graphite", "graphite", "graphite", "graphite"),
    }


flaws_path = OUT / "flaws.json"
FLAWS = json.loads(flaws_path.read_text()) if flaws_path.exists() else {}
for room, shot in ROOMS.items():
    if ONLY and room not in ONLY:
        continue
    reset()
    MATS = make_mats()
    BUILD = collection("unit2")
    MARKS = collection("marks")
    points = shot["build"]()
    scene, cam = stage()
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT / f"unit2-{room}.blend"))
    FLAWS[room] = {}
    for crop in CROPS:
        frame_crop(scene, cam, room, crop)
        scene.render.filepath = str(OUT / f"{room}-{crop}-{THEME}.png")
        bpy.ops.render.render(write_still=True)
        bpy.context.view_layer.update()
        FLAWS[room][crop] = []
        for a in points:
            v = world_to_camera_view(scene, cam, a.matrix_world.translation)
            FLAWS[room][crop].append({
                "id": a.name.removeprefix("flaw_"), "kind": a.get("kind", "flaw"), "label": a["label"],
                "x": round(v.x, 4), "y": round(1 - v.y, 4),
                "visible": bool(0 <= v.x <= 1 and 0 <= v.y <= 1 and v.z > 0),
            })
    print("ROOM_OK", room, json.dumps(FLAWS[room]))
flaws_path.write_text(json.dumps(FLAWS, indent=2))
