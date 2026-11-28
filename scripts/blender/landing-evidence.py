"""Render the landing-page evidence kit.

Run with Blender in background mode. The output path is the first argument
after ``--`` so the render can stay outside the repository until approved.
"""

import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector


PINK = (1.0, 0.029, 0.369, 1.0)
INK = (0.004, 0.004, 0.004, 1.0)
PAPER = (0.95, 0.95, 0.95, 1.0)
GREY = (0.34, 0.34, 0.34, 1.0)
GROUND = (0.77, 0.78, 0.80, 1.0)


def material(name: str, color: tuple[float, float, float, float]) -> bpy.types.Material:
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = color
    mat.use_nodes = True
    mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = color
    mat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.72
    return mat


def box(
    name: str,
    location: tuple[float, float, float],
    scale: tuple[float, float, float],
    mat: bpy.types.Material,
    rotation: float = 0,
) -> bpy.types.Object:
    bpy.ops.mesh.primitive_cube_add(location=location, rotation=(0, 0, rotation))
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(mat)
    bevel = obj.modifiers.new("Paper edge", "BEVEL")
    bevel.width = 0.025
    bevel.segments = 2
    return obj


def text(
    name: str,
    value: str,
    location: tuple[float, float, float],
    size: float,
    mat: bpy.types.Material,
    rotation: float = 0,
) -> bpy.types.Object:
    bpy.ops.object.text_add(location=location, rotation=(0, 0, rotation))
    obj = bpy.context.object
    obj.name = name
    obj.data.body = value
    obj.data.align_x = "CENTER"
    obj.data.align_y = "CENTER"
    obj.data.size = size
    obj.data.extrude = 0.005
    obj.data.materials.append(mat)
    return obj


def line(
    name: str,
    start: tuple[float, float, float],
    end: tuple[float, float, float],
    width: float,
    mat: bpy.types.Material,
) -> bpy.types.Object:
    midpoint = (Vector(start) + Vector(end)) / 2
    direction = Vector(end) - Vector(start)
    obj = box(name, tuple(midpoint), (direction.length / 2, width, 0.018), mat)
    obj.rotation_euler[2] = math.atan2(direction.y, direction.x)
    return obj


def build(output_path: Path) -> None:
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)

    ink = material("Ink", INK)
    paper = material("Paper", PAPER)
    pink = material("Lookout Pink", PINK)
    grey = material("Graphite", GREY)
    ground = material("Ground", GROUND)

    box("Ground", (0, 0, -0.22), (6.8, 5.0, 0.12), ground)

    # Lease sheet.
    box("Lease paper", (-2.3, 0.45, 0.05), (1.65, 2.25, 0.07), paper, -0.06)
    box("Lease tab", (-2.3, 2.42, 0.14), (1.65, 0.28, 0.07), ink, -0.06)
    text("Lease title", "LEASE", (-2.3, 2.44, 0.23), 0.34, paper, -0.06)
    for index, width in enumerate((1.25, 1.1, 1.35, 0.95, 1.3, 1.15)):
        y = 1.65 - index * 0.48
        line(f"Lease line {index}", (-3.35, y, 0.17), (-3.35 + width * 1.65, y, 0.17), 0.045, grey)
    line("Lease highlight", (-3.35, -0.23, 0.19), (-1.15, -0.23, 0.19), 0.09, pink)

    # Move-in photo card.
    box("Photo card", (0.15, -0.05, 0.2), (1.8, 1.55, 0.09), paper, 0.05)
    box("Photo image", (0.15, 0.2, 0.31), (1.42, 0.88, 0.025), ground, 0.05)
    # A simple room outline inside the photo, kept abstract so it does not imply tenant data.
    line("Room floor", (-0.95, -0.25, 0.36), (1.25, -0.25, 0.36), 0.035, ink)
    line("Room left wall", (-0.95, -0.25, 0.36), (-0.95, 0.75, 0.36), 0.035, ink)
    line("Room back wall", (-0.95, 0.75, 0.36), (1.25, 0.75, 0.36), 0.035, ink)
    text("Photo label", "MOVE-IN RECORD", (0.15, -1.03, 0.35), 0.25, ink, 0.05)
    text("Photo date", "DATED + SAVED", (0.15, -1.36, 0.35), 0.17, grey, 0.05)

    # Deduction card.
    box("Deduction paper", (2.95, 0.35, 0.08), (1.55, 1.95, 0.07), paper, 0.08)
    box("Deduction tab", (2.95, 2.03, 0.18), (1.55, 0.27, 0.07), ink, 0.08)
    text("Deduction title", "DEDUCTION", (2.95, 2.07, 0.27), 0.28, paper, 0.08)
    for index, width in enumerate((1.15, 1.0, 1.25)):
        y = 1.3 - index * 0.48
        line(f"Deduction line {index}", (1.9, y, 0.21), (1.9 + width * 1.65, y, 0.21), 0.045, grey)
    box("Compare stamp", (2.95, -0.88, 0.23), (1.08, 0.28, 0.04), pink, -0.02)
    text("Compare label", "CHECK THE RECORD", (2.95, -0.86, 0.31), 0.22, ink, -0.02)

    # One physical thread connects the three pieces.
    line("Evidence thread one", (-0.85, -0.15, 0.43), (-0.25, -0.15, 0.43), 0.055, pink)
    line("Evidence thread two", (1.45, -0.15, 0.43), (2.05, -0.15, 0.43), 0.055, pink)
    for x in (-0.85, -0.25, 1.45, 2.05):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=0.12, location=(x, -0.15, 0.48))
        bpy.context.object.data.materials.append(pink)

    bpy.ops.object.camera_add(location=(8.2, -10.5, 9.6))
    camera = bpy.context.object
    camera.name = "Landing camera"
    direction = Vector((0, 0.2, 0.2)) - camera.location
    camera.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = 10.7
    bpy.context.scene.camera = camera

    bpy.ops.object.light_add(type="AREA", location=(-3.5, -4.0, 8.0))
    key = bpy.context.object
    key.name = "Key light"
    key.data.energy = 1100
    key.data.shape = "DISK"
    key.data.size = 6
    bpy.ops.object.light_add(type="AREA", location=(5.0, 2.0, 5.5))
    fill = bpy.context.object
    fill.name = "Fill light"
    fill.data.energy = 650
    fill.data.size = 5

    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = 1400
    scene.render.resolution_y = 1050
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.film_transparent = False
    scene.render.filepath = str(output_path)
    scene.render.image_settings.color_depth = "8"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.world.color = GROUND[:3]

    output_path.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(output_path.with_suffix(".blend")))
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    if len(args) != 1:
        raise SystemExit("usage: blender -b --python landing-evidence.py -- OUTPUT.png")
    build(Path(args[0]).expanduser().resolve())
