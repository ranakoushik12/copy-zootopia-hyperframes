"""
Copy Zootopia — Headless Blender 4.2 LTS Cel-Shaded + Freestyle 3D Scene
ATM Security Short (59.83s, 1080x1920, 28 Lockopia camera cuts, time-of-day arc)

Key features closing the Lockopia quality gap:
  1. True Freestyle crease + silhouette + contour ink lines (#0e1015)
  2. Sculpted smooth rounded characters with articulated limbs & expressive faces
  3. First-person POV hand shot clipping the fake card skimmer
  4. Lived-in bank corner set (interior lobby, awning, lamp, hydrant, tree, bollards,
     crosswalk, distant skyline, parked car, walking pedestrian extra)
  5. Subsurface concrete + rebar + anchor bolts cutaway
  6. Internal vault cutaway (glass relocker shards, helical coil springs, pins, handle jam)
  7. Live mechanical physics in every shot + Lockopia time-of-day lighting arc
  8. 6-tier Cinematic Priority Stack (3-pt lighting + soft shadows, procedural bump/cel
     materials, camera DoF/focal lengths, AA + AO + Freestyle, haze + dust/sparks, AgX + bloom)

Usage:
  blender --background --python scene_atm.py -- --mode preview --out /path/to/snaps
  blender --background --python scene_atm.py -- --mode full --start-frame 1 --end-frame 450 --out /path/to/frames
"""

import argparse
import json
import math
import os
import random
import sys
import time
from pathlib import Path

import bpy
import bmesh
from mathutils import Euler, Matrix, Vector

SCRIPT_DIR = Path(__file__).resolve().parent
WORDS_PATH = SCRIPT_DIR / "words.json"
WORDS = json.loads(WORDS_PATH.read_text())
TOTAL_DUR = 59.83

sys.path.insert(0, str(SCRIPT_DIR))
import gen_textures  # noqa: E402


def wt(idx: int) -> float:
    return round(WORDS[idx]["startMs"] / 1000.0, 3)


def clamp(x: float, a: float = 0.0, b: float = 1.0) -> float:
    return a if x < a else (b if x > b else x)


def smooth(x: float) -> float:
    x = clamp(x)
    return x * x * (3.0 - 2.0 * x)


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def lerp_v(a, b, t: float) -> Vector:
    return Vector((lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)))


def hex_rgb(h: str):
    h = h.lstrip("#")
    return tuple(pow(int(h[i:i + 2], 16) / 255.0, 2.2) for i in (0, 2, 4))


def hex_rgba(h: str, a: float = 1.0):
    r, g, b = hex_rgb(h)
    return (r, g, b, a)


def lerp_rgb(c1, c2, t: float):
    t = clamp(t)
    return (lerp(c1[0], c2[0], t), lerp(c1[1], c2[1], t), lerp(c1[2], c2[2], t))


# ── Coordinate helper: Three.js (Y-up, Z-toward-viewer) -> Blender (Z-up, -Y-toward-viewer)
# (x, y, z)_three  ==>  (x, -z, y)_blender
def tv(p) -> Vector:
    return Vector((p[0], -p[2], p[1]))


# ── Timeline beats (exact match to 209-word ElevenLabs words.json!)
T = {
    "pryStart": wt(14),
    "pryEnd": wt(28),
    "vaultIn": wt(28),
    "vaultOut": wt(44),
    "truckIn": wt(44),
    "snapAt": wt(61),
    "truckOut": wt(74),
    "subIn": wt(74),
    "subOut": wt(88),
    "torchIn": wt(88),
    "torchOut": wt(103),
    "glassIn": wt(103),
    "glassBreak": wt(114),
    "pinsAt": wt(118),
    "jamAt": wt(124),
    "glassOut": wt(132),
    "vibeIn": wt(132),
    "vibeOut": wt(148),
    "inkIn": wt(148),
    "inkBurst": wt(150),
    "hopelessIn": wt(158),
    "inkOut": wt(162),
    "skimIn": wt(162),
    "rfIn": wt(171),
    "cardIn": wt(178),
    "emiIn": wt(186),
    "skimOut": wt(193),
    "loopIn": wt(193),
}

# 28 crisp Lockopia camera cuts synced EXACTLY to ElevenLabs 209-word timestamps!
SHOTS = [
    (0.0,     wt(7),     [0.95, 1.48, 3.15],   [0.10, 1.24, 0.14],   [0.72, 1.42, 2.75],   [0.10, 1.24, 0.14],  34),
    (wt(7),   wt(14),    [2.75, 2.35, 7.20],   [0.10, 1.85, -0.35],  [2.20, 2.05, 6.10],   [0.05, 1.72, -0.35], 32),
    (wt(14),  wt(21),    [-1.55, 1.56, 3.00],  [0.06, 1.26, 0.16],   [-1.18, 1.48, 2.52],  [0.06, 1.26, 0.12],  40),
    (wt(21),  wt(28),    [2.10, 1.65, 3.35],   [0.02, 1.16, -0.15],  [1.60, 1.52, 2.82],   [0.02, 1.16, -0.20], 40),
    (wt(28),  wt(39),    [4.40, 5.20, 5.60],   [-0.10, 1.05, -0.35], [3.55, 4.45, 4.70],   [-0.10, 1.05, -0.35],35),
    (wt(39),  wt(44),    [-0.95, 1.18, 2.35],  [0.00, 0.96, -0.28],  [0.52, 1.14, 2.08],   [0.00, 0.96, -0.28], 42),
    (wt(44),  wt(53),    [5.30, 2.40, 7.80],   [0.15, 0.98, 2.05],   [4.40, 2.12, 6.85],   [0.15, 0.98, 2.45],  34),
    (wt(53),  wt(59),    [-3.25, 0.88, 5.10],  [0.00, 0.72, 2.35],   [-2.80, 0.94, 5.45],  [0.00, 0.72, 2.55],  38),
    (wt(59),  wt(67),    [2.55, 1.55, 6.05],   [0.00, 0.96, 1.75],   [1.92, 1.44, 5.20],   [0.00, 0.96, 1.30],  36),
    (wt(67),  wt(74),    [3.10, 1.72, 4.30],   [0.62, 1.18, 0.14],   [2.60, 1.62, 3.72],   [0.52, 1.18, 0.10],  38),
    (wt(74),  wt(83),    [-1.95, 0.42, 4.10],  [0.00, -0.42, 0.10],  [-1.25, 0.25, 3.35],  [0.00, -0.45, 0.10], 34),
    (wt(83),  wt(88),    [1.65, 0.22, 3.05],   [0.00, -0.48, 0.15],  [1.05, 0.08, 2.55],   [0.00, -0.48, 0.15], 38),
    (wt(88),  wt(97),    [1.68, 1.45, 3.05],   [0.00, 1.04, 0.05],   [1.20, 1.36, 2.48],   [0.00, 1.04, 0.05],  42),
    (wt(97),  wt(103),   [-1.08, 1.30, 2.28],  [0.04, 1.04, 0.05],   [-0.62, 1.24, 1.92],  [0.08, 1.04, 0.05],  48),
    (wt(103), wt(114),   [0.32, 1.18, 2.35],   [0.00, 1.02, 0.44],   [-0.18, 1.14, 1.95],  [0.00, 1.02, 0.44],  38),
    (wt(114), wt(118),   [-0.25, 1.15, 2.10],  [0.00, 1.02, 0.44],   [0.20, 1.10, 1.85],   [0.00, 1.02, 0.44],  40),
    (wt(118), wt(124),   [0.45, 1.18, 2.25],   [0.00, 1.02, 0.44],   [0.12, 1.14, 1.92],   [0.00, 1.02, 0.44],  38),
    (wt(124), wt(132),   [0.95, 1.22, 2.65],   [0.08, 1.02, 0.42],   [0.58, 1.16, 2.22],   [0.05, 1.02, 0.42],  36),
    (wt(132), wt(141),   [-2.25, 1.95, 3.95],  [0.00, 1.20, 0.02],   [-1.78, 1.74, 3.35],  [0.00, 1.20, 0.02],  38),
    (wt(141), wt(148),   [0.34, 1.60, 1.98],   [0.00, 1.48, 0.42],   [-0.18, 1.56, 1.68],  [0.00, 1.48, 0.42],  52),
    (wt(148), wt(155),   [0.52, 1.12, 2.55],   [0.00, 0.78, 0.36],   [-0.15, 1.05, 2.15],  [0.00, 0.78, 0.36],  38),
    # Hopeless 1-tear Thief close-up pivot right before skimmer climax!
    (wt(155), wt(162),   [-0.42, 1.58, 1.78],  [-0.56, 1.50, 0.65],  [-0.36, 1.54, 1.54],  [-0.56, 1.50, 0.65], 48),
    # Clean full-frame first-person POV hand sliding fake skimmer onto card slot!
    (wt(162), wt(171),   [0.30, 1.28, 1.24],   [0.30, 1.22, 0.44],   [0.30, 1.26, 1.02],   [0.30, 1.22, 0.44],  32),
    (wt(171), wt(178),   [-0.44, 1.44, 1.98],  [0.30, 1.22, 0.34],   [0.14, 1.36, 1.65],   [0.30, 1.22, 0.34],  44),
    (wt(178), wt(186),   [0.82, 1.42, 1.50],   [0.30, 1.22, 0.34],   [0.54, 1.35, 1.22],   [0.30, 1.22, 0.34],  48),
    (wt(186), wt(193),   [1.28, 1.52, 2.24],   [0.30, 1.22, 0.34],   [0.82, 1.42, 1.84],   [0.30, 1.22, 0.34],  42),
    # Victory morning wide pullout!
    (wt(193), wt(200),   [4.20, 4.65, 6.20],   [0.20, 1.35, -0.25],  [3.10, 2.30, 5.60],   [0.25, 1.30, -0.10], 32),
    (wt(200), TOTAL_DUR, [2.70, 2.02, 5.20],   [0.18, 1.25, 0.00],   [1.22, 1.52, 2.40],   [0.26, 1.30, 0.14],  38),
]


# ── Material & Collection helpers ──────────────────────────────────────────────
def make_col(name: str):
    c = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(c)
    return c


def link_obj(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)
    return obj


def set_smooth(obj):
    if obj.type != "MESH" or not obj.data:
        return
    mesh = obj.data
    mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
    mesh.update()


def set_bevel(obj, width=0.015, segments=2):
    mod = obj.modifiers.new("Bevel", "BEVEL")
    mod.width = width
    mod.segments = segments
    mod.limit_method = "ANGLE"
    mod.angle_limit = math.radians(32)
    return mod


def set_subsurf(obj, levels=1):
    mod = obj.modifiers.new("Subsurf", "SUBSURF")
    mod.levels = levels
    mod.render_levels = levels
    return mod


def make_toon_mat(name: str, color_hex: str, roughness=0.55, metallic=0.0,
                  bump_scale=0.0, bump_strength=0.08, emit_hex=None, emit_strength=0.0,
                  alpha=1.0, band_low=0.62, band_mid=0.84, spec=0.22):
    """Stylized Lockopia PBR-Cel Hybrid: soft 3-band Shader-to-RGB color + optional micro-bump."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (700, 0)

    if emit_hex and emit_strength > 0.0 and alpha >= 0.99 and bump_scale == 0.0 and spec == 0.0:
        mat.diffuse_color = hex_rgba(emit_hex, 1.0)
        em = nt.nodes.new("ShaderNodeEmission")
        em.location = (380, 0)
        em.inputs["Color"].default_value = hex_rgba(emit_hex)
        em.inputs["Strength"].default_value = emit_strength
        nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
        return mat

    base = hex_rgb(color_hex)
    # Workbench color support (fast Lockopia solid/studio/cavity rendering!)
    mat.diffuse_color = (*base, alpha)
    mat.roughness = roughness
    mat.metallic = metallic

    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (-100, 120)
    bsdf.inputs["Base Color"].default_value = (1.0, 1.0, 1.0, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = spec
    elif "Specular" in bsdf.inputs:
        bsdf.inputs["Specular"].default_value = spec

    if bump_scale > 0.0:
        tex_coord = nt.nodes.new("ShaderNodeTexCoord")
        tex_coord.location = (-680, -160)
        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.location = (-480, -160)
        noise.inputs["Scale"].default_value = bump_scale
        noise.inputs["Detail"].default_value = 5.0
        bump = nt.nodes.new("ShaderNodeBump")
        bump.location = (-280, -160)
        bump.inputs["Strength"].default_value = bump_strength
        bump.inputs["Distance"].default_value = 0.03
        nt.links.new(tex_coord.outputs["Object"], noise.inputs["Vector"])
        nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    if alpha < 0.99:
        # Clean translucent glass/overlay using Principled BSDF directly
        bsdf.inputs["Base Color"].default_value = (*base, 1.0)
        bsdf.inputs["Alpha"].default_value = alpha
        if emit_hex and emit_strength > 0.0 and "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = hex_rgba(emit_hex)
            bsdf.inputs["Emission Strength"].default_value = emit_strength
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
        if hasattr(mat, "blend_method"):
            mat.blend_method = "BLEND"
        return mat

    # Lockopia crisp 3-band Shader-to-RGB cel shading blended softly with white-keyed lighting
    s2rgb = nt.nodes.new("ShaderNodeShaderToRGB")
    s2rgb.location = (130, 120)
    nt.links.new(bsdf.outputs["BSDF"], s2rgb.inputs["Shader"])

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.location = (320, 120)
    ramp.color_ramp.interpolation = "EASE"
    e0 = ramp.color_ramp.elements[0]
    e0.position = 0.08
    e0.color = (base[0] * band_low, base[1] * band_low, base[2] * band_low, 1.0)
    e1 = ramp.color_ramp.elements[1]
    e1.position = 0.42
    e1.color = (base[0] * band_mid, base[1] * band_mid, base[2] * band_mid, 1.0)
    e2 = ramp.color_ramp.elements.new(0.76)
    e2.color = (min(base[0] * 1.08, 1.0), min(base[1] * 1.08, 1.0), min(base[2] * 1.08, 1.0), 1.0)

    nt.links.new(s2rgb.outputs["Color"], ramp.inputs["Fac"])

    if emit_hex and emit_strength > 0.0:
        add = nt.nodes.new("ShaderNodeAddShader")
        add.location = (540, 0)
        em = nt.nodes.new("ShaderNodeEmission")
        em.location = (320, -140)
        em.inputs["Color"].default_value = hex_rgba(emit_hex)
        em.inputs["Strength"].default_value = emit_strength
        nt.links.new(ramp.outputs["Color"], add.inputs[0])
        nt.links.new(em.outputs["Emission"], add.inputs[1])
        nt.links.new(add.outputs["Shader"], out.inputs["Surface"])
    else:
        nt.links.new(ramp.outputs["Color"], out.inputs["Surface"])

    return mat


def make_stripes_mat(name: str, c1_hex: str, c2_hex: str, scale=10.0):
    """Horizontal crisp cartoon villain sweater stripes (Lockopia signature!)."""
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = hex_rgba(c1_hex, 1.0)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (700, 0)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    tc.location = (-580, 0)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    sep.location = (-400, 0)
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.location = (-220, 0)
    wave.wave_type = "BANDS"
    wave.bands_direction = "Z"
    wave.inputs["Scale"].default_value = scale
    wave.inputs["Distortion"].default_value = 0.0
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.location = (-40, 0)
    cr.color_ramp.interpolation = "CONSTANT"
    cr.color_ramp.elements[0].position = 0.0
    cr.color_ramp.elements[0].color = hex_rgba(c1_hex)
    cr.color_ramp.elements[1].position = 0.5
    cr.color_ramp.elements[1].color = hex_rgba(c2_hex)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (180, 0)
    bsdf.inputs["Roughness"].default_value = 0.72
    s2rgb = nt.nodes.new("ShaderNodeShaderToRGB")
    s2rgb.location = (420, 0)
    nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
    nt.links.new(tc.outputs["Generated"], wave.inputs["Vector"])
    nt.links.new(wave.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(bsdf.outputs["BSDF"], s2rgb.inputs["Shader"])
    nt.links.new(s2rgb.outputs["Color"], out.inputs["Surface"])
    return mat


def make_emissive_mat(name: str, color_hex: str, strength=3.0, alpha=1.0):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = hex_rgba(color_hex, alpha)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = hex_rgba(color_hex)
    em.inputs["Strength"].default_value = strength
    if alpha < 0.99:
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mix = nt.nodes.new("ShaderNodeMixShader")
        mix.inputs["Fac"].default_value = alpha
        nt.links.new(tr.outputs["BSDF"], mix.inputs[1])
        nt.links.new(em.outputs["Emission"], mix.inputs[2])
        nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
        if hasattr(mat, "blend_method"):
            mat.blend_method = "BLEND"
    else:
        nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return mat


# ── Primitive builders (always cleanly beveled / smooth) ──────────────────────
def make_tex_mat(name: str, png_path: Path, tint_hex="#ffffff", alpha=1.0, use_backface=True):
    """Workbench TEXTURE-mode crisp flat comic material using PIL-free generated PNGs."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = hex_rgba(tint_hex, alpha)
    mat.use_backface_culling = use_backface
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tex = nt.nodes.new("ShaderNodeTexImage")
    img = bpy.data.images.load(str(png_path), check_existing=True)
    img.pack()
    tex.image = img
    tex.interpolation = "Closest" if "screen" in name.lower() or "bill" in name.lower() else "Linear"
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = hex_rgba(tint_hex, 1.0)
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    # Ensure Workbench picks this ImageTexture node as active!
    for n in nt.nodes:
        n.select = False
    tex.select = True
    nt.nodes.active = tex
    return mat


def make_ink_mat():
    name = "LockopiaInkHull"
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (0.012, 0.014, 0.020, 1.0)
    mat.use_backface_culling = True
    mat.roughness = 1.0
    mat.metallic = 0.0
    return mat


def add_ink_hull(obj, thickness=0.0085):
    """Zero-cost pure-black inverted-hull silhouette outline (exact Lockopia look in Workbench!)."""
    if obj.type != "MESH" or not obj.data:
        return obj
    ink_m = make_ink_mat()
    if len(obj.data.materials) == 0:
        return obj
    obj.data.materials.append(ink_m)
    mod = obj.modifiers.new("InkHull", "SOLIDIFY")
    mod.thickness = -abs(thickness)
    mod.offset = 1.0
    mod.use_flip_normals = True
    mod.use_rim = False
    mod.material_offset = len(obj.data.materials) - 1
    return obj


def box_uv(obj, scale_x=1.0, scale_y=1.0):
    """Fast deterministic planar/box UV projection so tiles, bricks & UI screens sit crisp."""
    if obj.type != "MESH" or not obj.data:
        return
    mesh = obj.data
    bm = bmesh.new()
    bm.from_mesh(mesh)
    uv_layer = bm.loops.layers.uv.verify()
    sx, sy, sz = obj.dimensions
    for face in bm.faces:
        n = face.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for loop in face.loops:
            v = loop.vert.co
            if az >= ax and az >= ay:
                u = (v.x * sx) * scale_x + 0.5
                w = (v.y * sy) * scale_y + 0.5
            elif ay >= ax:
                u = (v.x * sx) * scale_x + 0.5
                w = (v.z * sz) * scale_y + 0.5
            else:
                u = (v.y * sy) * scale_x + 0.5
                w = (v.z * sz) * scale_y + 0.5
            loop[uv_layer].uv = (u, w)
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()


def fit_front_uv(obj):
    """Exact 0..1 UV fit across the front (-Y) face (ideal for ATM screen UI & $100 bills)."""
    if obj.type != "MESH" or not obj.data:
        return
    mesh = obj.data
    bm = bmesh.new()
    bm.from_mesh(mesh)
    uv_layer = bm.loops.layers.uv.verify()
    xs = [v.co.x for v in bm.verts]
    zs = [v.co.z for v in bm.verts]
    x0, x1 = min(xs), max(xs)
    z0, z1 = min(zs), max(zs)
    dx = max(1e-5, x1 - x0)
    dz = max(1e-5, z1 - z0)
    for face in bm.faces:
        for loop in face.loops:
            v = loop.vert.co
            loop[uv_layer].uv = ((v.x - x0) / dx, (v.z - z0) / dz)
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()


def add_box(name, size, loc, mat, col, rot=(0, 0, 0), bevel=0.014, seg=2, parent=None, ink=0.008, uv_scale=None, front_uv=False):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if front_uv:
        fit_front_uv(o)
    elif uv_scale is not None:
        box_uv(o, uv_scale[0], uv_scale[1])
    if bevel > 0.0:
        set_bevel(o, bevel, seg)
    set_smooth(o)
    o.data.materials.append(mat)
    if ink > 0.0:
        add_ink_hull(o, ink)
    link_obj(o, col)
    if parent:
        o.parent = parent
    return o


def add_cyl(name, r, h, loc, mat, col, rot=(0, 0, 0), verts=20, bevel=0.0, parent=None, ink=0.007):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    if bevel > 0.0:
        set_bevel(o, bevel, 2)
    set_smooth(o)
    o.data.materials.append(mat)
    if ink > 0.0:
        add_ink_hull(o, ink)
    link_obj(o, col)
    if parent:
        o.parent = parent
    return o


def add_cone(name, r1, r2, h, loc, mat, col, rot=(0, 0, 0), verts=20, parent=None):
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r1, radius2=r2, depth=h, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    set_smooth(o)
    o.data.materials.append(mat)
    link_obj(o, col)
    if parent:
        o.parent = parent
    return o


def add_sphere(name, r, loc, mat, col, scale=(1, 1, 1), segs=22, rings=14, parent=None, ink=0.007):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segs, ring_count=rings, radius=r, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    set_smooth(o)
    o.data.materials.append(mat)
    if ink > 0.0:
        add_ink_hull(o, ink)
    link_obj(o, col)
    if parent:
        o.parent = parent
    return o


def add_torus(name, major_r, minor_r, loc, mat, col, rot=(0, 0, 0), maj_seg=32, min_seg=12, parent=None):
    bpy.ops.mesh.primitive_torus_add(
        major_radius=major_r, minor_radius=minor_r,
        major_segments=maj_seg, minor_segments=min_seg,
        location=loc, rotation=rot
    )
    o = bpy.context.active_object
    o.name = name
    set_smooth(o)
    o.data.materials.append(mat)
    link_obj(o, col)
    if parent:
        o.parent = parent
    return o


def add_coil_spring(name, radius, wire_r, turns, height, loc, mat, col, parent=None):
    """True 3D helical brass spring curve converted to mesh."""
    curve = bpy.data.curves.new(name + "_curve", "CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth = wire_r
    curve.bevel_resolution = 4
    spl = curve.splines.new("POLY")
    steps = turns * 14
    spl.points.add(steps)
    for i in range(steps + 1):
        t = i / steps
        ang = t * turns * math.tau
        spl.points[i].co = (math.cos(ang) * radius, math.sin(ang) * radius, -t * height, 1.0)
    o = bpy.data.objects.new(name, curve)
    o.location = loc
    o.data.materials.append(mat)
    link_obj(o, col)
    if parent:
        o.parent = parent
    return o


def add_empty(name, loc=(0, 0, 0), parent=None, col=None):
    e = bpy.data.objects.new(name, None)
    e.location = loc
    if col:
        col.objects.link(e)
    else:
        bpy.context.scene.collection.objects.link(e)
    if parent:
        e.parent = parent
    return e


def add_text_3d(name, body, size, depth, loc, rot, mat, col, align="CENTER", parent=None):
    tc = bpy.data.curves.new(name + "_txt", "FONT")
    tc.body = body
    tc.size = size
    tc.extrude = depth
    tc.bevel_depth = 0.005
    tc.align_x = align
    tc.align_y = "CENTER"
    o = bpy.data.objects.new(name, tc)
    o.location = loc
    o.rotation_euler = rot
    o.data.materials.append(mat)
    link_obj(o, col)
    if parent:
        o.parent = parent
    return o


def make_flat_role_mat(name: str, color_hex: str, use_backface=True):
    """Pure flat Workbench TEXTURE-mode color mat (strips glTF baseColor tex so Workbench picks exact role color!)."""
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = hex_rgba(color_hex, 1.0)
    mat.use_backface_culling = use_backface
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = hex_rgba(color_hex, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.92
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def planar_z_uv(mesh, scale_z=0.55):
    """Maps horizontal stripes / safety vest bands cleanly along character vertical height (Z)."""
    bm = bmesh.new()
    bm.from_mesh(mesh)
    uv_layer = bm.loops.layers.uv.verify()
    zs = [v.co.z for v in bm.verts]
    z0, z1 = min(zs), max(zs)
    dz = max(1e-5, z1 - z0)
    for face in bm.faces:
        for loop in face.loops:
            v = loop.vert.co
            loop[uv_layer].uv = (v.x * scale_z + 0.5, (v.z - z0) / dz)
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()


def find_bone(arm_obj, token: str):
    tok = token.lower()
    for pb in arm_obj.pose.bones:
        n = pb.name.lower()
        if tok in n:
            return pb
    return None


def reset_armature_pose(arm_obj):
    for pb in arm_obj.pose.bones:
        pb.rotation_mode = "QUATERNION"
        pb.rotation_quaternion = (1.0, 0.0, 0.0, 0.0)
        pb.location = (0.0, 0.0, 0.0)
        pb.scale = (1.0, 1.0, 1.0)


def point_bone_char_dir(arm_obj, pbone, char_dir):
    """Rotates a Mixamo bone so its length points along `char_dir` in armature-local space."""
    if pbone is None:
        return
    tgt = Vector(char_dir).normalized()
    bpy.context.view_layer.update()
    cur_vec = (pbone.tail - pbone.head)
    if cur_vec.length < 1e-6:
        return
    cur_dir = cur_vec.normalized()
    dq = cur_dir.rotation_difference(tgt)
    m = pbone.matrix.copy()
    loc = m.translation.copy()
    rot_m = dq.to_matrix().to_4x4() @ m.to_3x3().to_4x4()
    rot_m.translation = loc
    pbone.matrix = rot_m
    bpy.context.view_layer.update()


def build_glb_character(name, role, col, tex_paths, loc=(0, 0, 0), rot_z=0.0):
    """Imports CC-BY-4.0 Mixamo human_base.glb and restyles into Lockopia Thief/Host/Builder/Extra!"""
    glb_path = SCRIPT_DIR / "assets" / "human_base.glb"
    before_objs = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(glb_path))
    new_objs = [o for o in bpy.data.objects if o not in before_objs]

    arm_obj = next((o for o in new_objs if o.type == "ARMATURE"), None)
    meshes = [o for o in new_objs if o.type == "MESH"]
    # Clear sitting animation so character stands upright in clean T-pose!
    for o in new_objs:
        if o.animation_data:
            o.animation_data_clear()
    if arm_obj is not None:
        reset_armature_pose(arm_obj)

    root = add_empty(f"{name}_root", loc=loc, col=col)
    root.rotation_euler = (0, 0, rot_z)

    # Move all imported top-level objects cleanly under root & collection
    for o in new_objs:
        link_obj(o, col)
        if o.parent is None:
            o.parent = root

    bpy.context.view_layer.update()
    # Filter out glTF bone-display helper Icosphere BEFORE measuring height & grounding feet!
    real_meshes = [mo for mo in meshes if "icosphere" not in (mo.name.lower() + " " + (mo.data.materials[0].name.lower() if (mo.data.materials and mo.data.materials[0]) else ""))]
    # Normalize height to ~1.76m and ground feet cleanly at Z=0.0 inside root!
    if real_meshes:
        all_pts = []
        for mo in real_meshes:
            for c in mo.bound_box:
                all_pts.append(mo.matrix_world @ Vector(c))
        z_min = min(p.z for p in all_pts)
        z_max = max(p.z for p in all_pts)
        h_cur = max(0.01, z_max - z_min)
        sc = 1.76 / h_cur
        for o in new_objs:
            if o.parent == root:
                o.scale = (o.scale.x * sc, o.scale.y * sc, o.scale.z * sc)
                o.location.z -= (z_min - root.location.z) * sc
        # Detect glTF facing (Mixamo faces +Y or -Y; inspect nose/toes!)
        toe_pb = find_bone(arm_obj, "RightToeBase") if arm_obj else None
        foot_pb = find_bone(arm_obj, "RightFoot") if arm_obj else None
        if toe_pb and foot_pb:
            fwd_y = (arm_obj.matrix_world @ toe_pb.head).y - (arm_obj.matrix_world @ foot_pb.head).y
            if fwd_y > 0.0:
                # Model faces +Y, flip 180 deg so local front is -Y (matches scene cameras!)
                for o in new_objs:
                    if o.parent == root:
                        o.rotation_euler.z += math.pi
        print(f"[GLB] {name} ({role}): h={h_cur:.2f} -> scale={sc:.3f}, meshes={len(meshes)}, bones={len(arm_obj.pose.bones) if arm_obj else 0}", flush=True)

    # Role-based Lockopia Ligne-Claire materials!
    role_cfg = {
        "host":    {"top": ("flat", "#1a1f28"), "bot": "#2d4f85", "shoe": "#eef2f7", "skin": "#f0be96", "glasses": False, "hat": ("cap", "#161b24")},
        "thief":   {"top": ("tex", tex_paths["thief_stripes"]), "bot": "#1c212b", "shoe": "#20242c", "skin": "#dfb089", "glasses": True,  "hat": ("beanie", "#151921")},
        "builder": {"top": ("tex", tex_paths["builder_vest"]),  "bot": "#3b4350", "shoe": "#4e3929", "skin": "#eec09a", "glasses": False, "hat": ("hardhat", "#facc15")},
        "extra":   {"top": ("flat", "#149b9e"), "bot": "#bca27e", "shoe": "#f1f5f9", "skin": "#e8b48c", "glasses": False, "hat": ("none", None)},
    }[role]

    if role_cfg["top"][0] == "tex":
        m_top = make_tex_mat(f"{name}_TopTex", role_cfg["top"][1], "#ffffff")
    else:
        m_top = make_flat_role_mat(f"{name}_Top", role_cfg["top"][1])
    m_bot = make_flat_role_mat(f"{name}_Bot", role_cfg["bot"])
    m_shoe = make_flat_role_mat(f"{name}_Shoe", role_cfg["shoe"])
    m_skin = make_flat_role_mat(f"{name}_Skin", role_cfg["skin"])
    m_glass = make_flat_role_mat(f"{name}_Glasses", "#141820")

    for mo in meshes:
        nm = mo.name.lower()
        mat_nm = (mo.data.materials[0].name.lower() if (mo.data.materials and mo.data.materials[0]) else "")
        key = f"{nm} {mat_nm}"
        # Permanently DELETE glTF bone-display helper Icosphere so set_tree_vis can never re-show it!
        if "icosphere" in key or (not any(t in key for t in ("top", "bottom", "shoe", "body", "eyewear", "eyelash", "default"))):
            bpy.data.objects.remove(mo, do_unlink=True)
            continue
        if "eyewear" in key:
            mo.hide_render = not role_cfg["glasses"]
            mo.hide_viewport = not role_cfg["glasses"]
            mo.data.materials.clear()
            mo.data.materials.append(m_glass)
            continue
        if "eyelash" in key or "default_bodymat" in nm:
            mo.data.materials.clear()
            mo.data.materials.append(m_glass if "eyelash" in key else m_skin)
            continue
        if "top" in key:
            mo.data.materials.clear()
            mo.data.materials.append(m_top)
            if role_cfg["top"][0] == "tex":
                planar_z_uv(mo.data, scale_z=0.65)
            add_ink_hull(mo, 0.0045)
        elif "bottom" in key:
            mo.data.materials.clear()
            mo.data.materials.append(m_bot)
            add_ink_hull(mo, 0.0045)
        elif "shoe" in key:
            mo.data.materials.clear()
            mo.data.materials.append(m_shoe)
            add_ink_hull(mo, 0.0040)
        else:
            mo.data.materials.clear()
            mo.data.materials.append(m_skin)
            add_ink_hull(mo, 0.0038)
        print(f"  [GLB-MESH] {name}: obj={mo.name} mat={mat_nm}", flush=True)

    # Place crisp Lockopia hats snugly right on the exact skull crown of each Mixamo Head!
    head_pb = find_bone(arm_obj, "Head_06") or find_bone(arm_obj, "Head") if arm_obj else None
    hat_kind, hat_hex = role_cfg["hat"]
    if arm_obj is not None and head_pb is not None and hat_kind != "none":
        hat_m = make_flat_role_mat(f"{name}_Hat", hat_hex)
        bpy.context.view_layer.update()
        body_pts = []
        for mo in meshes:
            try:
                mn = mo.name
            except ReferenceError:
                continue
            mat_nm = (mo.data.materials[0].name.lower() if (mo.data.materials and mo.data.materials[0]) else "")
            if "body" in (mn.lower() + " " + mat_nm) and "eyelash" not in (mn.lower() + " " + mat_nm):
                for v in mo.data.vertices:
                    body_pts.append(mo.matrix_world @ v.co)
        skull_top = max((p.z for p in body_pts), default=root.location.z + 1.76)
        head_world = arm_obj.matrix_world @ head_pb.head
        crown_world = Vector((head_world.x, head_world.y, skull_top - 0.048))
        crown_local = root.matrix_world.inverted() @ crown_world
        print(f"  [HAT] {name} ({hat_kind}): skull_top={skull_top:.3f} head_w={tuple(round(x,3) for x in head_world)} local={tuple(round(x,3) for x in crown_local)}", flush=True)
        hat_piv = add_empty(f"{name}_HatPiv", loc=crown_local, parent=root, col=col)
        if hat_kind == "cap":
            add_sphere(f"{name}_CapDome", 0.118, (0, 0.008, -0.012), hat_m, col, scale=(0.94, 1.06, 0.78), segs=22, rings=12, parent=hat_piv, ink=0.005)
            add_cyl(f"{name}_CapBill", 0.095, 0.022, (0, -0.105, -0.028), hat_m, col, rot=(math.radians(10), 0, 0), verts=18, parent=hat_piv, ink=0.004)
            add_sphere(f"{name}_CapBtn", 0.015, (0, 0.008, 0.075), hat_m, col, parent=hat_piv, ink=0.003)
        elif hat_kind == "beanie":
            add_sphere(f"{name}_Beanie", 0.122, (0, 0.010, -0.005), hat_m, col, scale=(0.96, 1.06, 0.86), segs=22, rings=12, parent=hat_piv, ink=0.005)
            add_torus(f"{name}_BeanieCuff", 0.110, 0.022, (0, 0.008, -0.042), hat_m, col, maj_seg=22, min_seg=8, parent=hat_piv)
        elif hat_kind == "hardhat":
            add_sphere(f"{name}_HHat", 0.132, (0, 0.008, 0.004), hat_m, col, scale=(0.98, 1.10, 0.82), segs=22, rings=12, parent=hat_piv, ink=0.0055)
            add_torus(f"{name}_HHatBrim", 0.124, 0.018, (0, 0.004, -0.042), hat_m, col, maj_seg=22, min_seg=8, parent=hat_piv)
            add_box(f"{name}_HHatRidge", (0.028, 0.17, 0.028), (0, 0.008, 0.102), hat_m, col, bevel=0.006, parent=hat_piv, ink=0.003)

    return {"root": root, "arm": arm_obj, "glb": True, "hat_piv": bpy.data.objects.get(f"{name}_HatPiv"), "hat_base": bpy.data.objects.get(f"{name}_HatPiv").location.copy() if bpy.data.objects.get(f"{name}_HatPiv") else None}


# ── Lockopia Tall Stylized Comic Human Builder (~7.2 heads tall, zero ball joints!) ──
def build_character(name, col, shirt_mat, pants_mat, skin_mat, shoe_mat,
                    hat_kind="cap", hat_mat=None, hair_mat=None, vest_mat=None,
                    eye_mat=None, ink_mat=None, mouth_mat=None, loc=(0, 0, 0), rot_z=0.0):
    root = add_empty(f"{name}_root", loc=loc, col=col)
    root.rotation_euler = (0, 0, rot_z)
    cuff_mat = make_toon_mat("AnkleCuff", "#e8eef5", roughness=0.72)

    parts = {"root": root}
    # Slender realistic comic legs (thigh -> knee -> tapered shin -> white cuff -> sneaker!)
    for side, sx in (("L", -0.095), ("R", 0.095)):
        hip = add_empty(f"{name}_hip_{side}", loc=(sx, 0, 0.88), parent=root, col=col)
        add_cyl(f"{name}_thigh_{side}", 0.068, 0.41, (0, 0, -0.205), pants_mat, col, verts=16, parent=hip, ink=0.008)
        knee = add_empty(f"{name}_knee_{side}", loc=(0, 0, -0.41), parent=hip, col=col)
        add_cyl(f"{name}_shin_{side}", 0.058, 0.39, (0, 0, -0.195), pants_mat, col, verts=16, parent=knee, ink=0.008)
        # Signature Lockopia crisp trouser cuff band!
        add_cyl(f"{name}_cuff_{side}", 0.061, 0.036, (0, 0, -0.375), cuff_mat, col, verts=16, parent=knee, ink=0.005)
        add_sphere(f"{name}_shoe_{side}", 0.068, (0, -0.055, -0.425), shoe_mat, col, scale=(0.95, 1.72, 0.54), parent=knee, ink=0.007)
        parts[f"hip_{side}"] = hip
        parts[f"knee_{side}"] = knee

    # Fitted belt + tapered torso (NO toy capsule waist!)
    torso_piv = add_empty(f"{name}_torso_piv", loc=(0, 0, 0.91), parent=root, col=col)
    parts["torso"] = torso_piv
    add_box(f"{name}_belt", (0.31, 0.21, 0.052), (0, 0, 0.015), ink_mat, col, bevel=0.015, seg=1, parent=torso_piv, ink=0.0)
    add_box(f"{name}_chest", (0.34, 0.205, 0.48), (0, 0, 0.27), shirt_mat, col, bevel=0.048, seg=2, parent=torso_piv, ink=0.009)
    add_torus(f"{name}_collar", 0.080, 0.018, (0, 0, 0.515), shirt_mat, col, maj_seg=18, min_seg=8, parent=torso_piv)

    # Signature horizontal B&W burglar stripes wrapping cleanly around torso!
    if name == "Thief":
        stripe_w = make_toon_mat("StripeWhite", "#f1f4f9", roughness=0.72)
        for sz in (0.10, 0.21, 0.32, 0.43):
            add_box(f"{name}_stripe_{sz:.2f}", (0.352, 0.218, 0.054), (0, 0, sz), stripe_w, col, bevel=0.022, seg=1, parent=torso_piv, ink=0.004)

    # Optional orange builder hi-vis safety vest with crisp silver reflective bands!
    if vest_mat is not None:
        add_box(f"{name}_vest", (0.362, 0.228, 0.43), (0, 0, 0.275), vest_mat, col, bevel=0.042, seg=2, parent=torso_piv, ink=0.009)
        refl_mat = make_toon_mat("VestReflect", "#edf3fa", roughness=0.3)
        for rz in (0.16, 0.27):
            add_box(f"{name}_refl_{rz:.2f}", (0.370, 0.236, 0.032), (0, 0, rz), refl_mat, col, bevel=0.008, seg=1, parent=torso_piv, ink=0.003)

    # Sleek neck + refined oval comic head (front is -Y)
    add_cyl(f"{name}_neck", 0.056, 0.11, (0, 0, 0.56), skin_mat, col, verts=16, parent=torso_piv, ink=0.006)
    head_piv = add_empty(f"{name}_head_piv", loc=(0, 0, 0.72), parent=torso_piv, col=col)
    parts["head"] = head_piv

    add_sphere(f"{name}_head", 0.148, (0, 0, 0.01), skin_mat, col, scale=(0.90, 0.96, 1.12), segs=26, rings=16, parent=head_piv, ink=0.0085)
    for side, sx in (("L", -0.132), ("R", 0.132)):
        add_sphere(f"{name}_ear_{side}", 0.032, (sx, 0.01, 0.0), skin_mat, col, scale=(0.55, 0.85, 1.15), parent=head_piv, ink=0.005)
    add_sphere(f"{name}_nose", 0.024, (0, -0.146, -0.012), skin_mat, col, scale=(0.82, 1.22, 0.95), parent=head_piv, ink=0.004)

    white_mat = make_toon_mat("EyeWhite", "#fbfdff", roughness=0.3)
    for side, sx in (("L", -0.050), ("R", 0.050)):
        add_sphere(f"{name}_eye_w_{side}", 0.023, (sx, -0.132, 0.028), white_mat, col, scale=(0.95, 0.45, 0.85), parent=head_piv, ink=0.003)
        p = add_sphere(f"{name}_pupil_{side}", 0.013, (sx, -0.144, 0.027), eye_mat, col, scale=(0.95, 0.45, 1.05), parent=head_piv, ink=0.0)
        parts[f"pupil_{side}"] = p
        br = add_box(f"{name}_brow_{side}", (0.048, 0.014, 0.014), (sx, -0.138, 0.068), ink_mat, col, bevel=0.003, seg=1, parent=head_piv, ink=0.0)
        parts[f"brow_{side}"] = br

    mouth = add_box(f"{name}_mouth", (0.052, 0.012, 0.012), (0, -0.138, -0.062), mouth_mat, col, bevel=0.004, seg=1, parent=head_piv, ink=0.0)
    parts["mouth"] = mouth

    # Hair / Cap / Hardhat / Beanie
    if hat_kind == "cap" and hat_mat is not None:
        add_sphere(f"{name}_cap_dome", 0.158, (0, 0.01, 0.072), hat_mat, col, scale=(0.94, 1.0, 0.72), segs=22, rings=12, parent=head_piv, ink=0.0075)
        bill = add_cyl(f"{name}_cap_bill", 0.118, 0.028, (0, -0.118, 0.052), hat_mat, col, rot=(0.16, 0, 0), verts=20, bevel=0.008, parent=head_piv, ink=0.005)
        bill.scale = (1.02, 1.06, 1.0)
        add_sphere(f"{name}_cap_btn", 0.018, (0, 0.01, 0.180), hat_mat, col, parent=head_piv, ink=0.003)
        if hair_mat is not None:
            add_sphere(f"{name}_hair_back", 0.138, (0, 0.058, -0.01), hair_mat, col, scale=(0.96, 0.70, 0.62), parent=head_piv, ink=0.005)
    elif hat_kind == "beanie" and hat_mat is not None:
        add_sphere(f"{name}_beanie", 0.160, (0, 0.01, 0.082), hat_mat, col, scale=(0.94, 0.98, 0.78), segs=22, rings=12, parent=head_piv, ink=0.0075)
        add_torus(f"{name}_beanie_cuff", 0.144, 0.028, (0, 0.008, 0.055), hat_mat, col, maj_seg=22, min_seg=10, parent=head_piv)
    elif hat_kind == "hardhat" and hat_mat is not None:
        add_sphere(f"{name}_hhat", 0.172, (0, 0.005, 0.082), hat_mat, col, scale=(0.96, 1.02, 0.74), segs=22, rings=12, parent=head_piv, ink=0.008)
        brim = add_torus(f"{name}_hhat_brim", 0.162, 0.020, (0, -0.015, 0.052), hat_mat, col, maj_seg=22, min_seg=8, parent=head_piv)
        brim.scale = (1.0, 1.12, 0.55)
        add_box(f"{name}_hhat_ridge", (0.032, 0.19, 0.032), (0, 0.0, 0.195), hat_mat, col, bevel=0.008, parent=head_piv, ink=0.004)
    elif hair_mat is not None:
        add_sphere(f"{name}_hair", 0.158, (0, 0.018, 0.062), hair_mat, col, scale=(0.95, 1.0, 0.72), parent=head_piv, ink=0.0075)

    # Seamless overhanging shirt sleeves -> tapered forearm -> neat hand (ZERO ball shoulder/elbow spheres!)
    for side, sx in (("L", -0.215), ("R", 0.215)):
        sh = add_empty(f"{name}_sh_{side}", loc=(sx, 0, 0.45), parent=torso_piv, col=col)
        add_cyl(f"{name}_uarm_{side}", 0.058, 0.27, (0, 0, -0.12), shirt_mat, col, verts=16, bevel=0.012, parent=sh, ink=0.007)
        el = add_empty(f"{name}_el_{side}", loc=(0, 0, -0.25), parent=sh, col=col)
        add_cyl(f"{name}_farm_{side}", 0.044, 0.26, (0, 0, -0.12), skin_mat, col, verts=16, bevel=0.008, parent=el, ink=0.0065)
        hand = add_empty(f"{name}_hand_{side}", loc=(0, 0, -0.26), parent=el, col=col)
        add_sphere(f"{name}_palm_{side}", 0.048, (0, 0, 0), skin_mat, col, scale=(0.86, 0.72, 1.12), parent=hand, ink=0.0055)
        add_sphere(f"{name}_thumb_{side}", 0.020, (-0.032 if side == "R" else 0.032, -0.022, 0.010), skin_mat, col, scale=(0.8, 1.2, 0.8), parent=hand, ink=0.003)
        parts[f"sh_{side}"] = sh
        parts[f"el_{side}"] = el
        parts[f"hand_{side}"] = hand

    return parts


# ── Main Scene Construction ────────────────────────────────────────────────────
def build_scene(args):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.fps = args.fps
    scene.render.resolution_x = args.width
    scene.render.resolution_y = args.height
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"

    # ── EXACT Lockopia Ligne-Claire Engine (Flat Graphic Cel + Pure-Black Inverted-Hull Ink + Sobel Creases!) ──
    # Benchmarked from Popular Video References (1080x1920):
    #   - Zero glossy clay/specular highlights (show_specular_highlight = False)
    #   - Crisp bright flat pastel colors w/ real illustrated PNG textures (color_type = TEXTURE)
    #   - Razor-sharp pure black ~2px comic ink lines (Solidify Inverted-Hull + Backface Culling + gentle Sobel)
    #   - Crisp hard-edged cool cast shadows (shadow_intensity = 0.28)
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.render.use_freestyle = False
    scene.render.film_transparent = False
    scene.display.render_aa = "8"
    sh = scene.display.shading
    sh.light = "STUDIO"
    sh.studio_light = "basic.sl"
    sh.color_type = "TEXTURE"
    sh.background_type = "WORLD"
    sh.show_shadows = True
    sh.shadow_intensity = 0.21
    sh.show_cavity = False
    sh.show_backface_culling = True
    sh.show_object_outline = True
    sh.object_outline_color = (0.015, 0.018, 0.024)
    sh.show_specular_highlight = False
    sh.use_dof = False
    scene.display.light_direction = (0.52, -0.58, 0.64)

    # Generate crisp Lockopia flat-graphic PNG textures!
    tex_paths = gen_textures.generate_all(SCRIPT_DIR / "textures")

    # Collections
    col_world = make_col("World")
    col_atm = make_col("ATM")
    col_chars = make_col("Chars")
    col_sub = make_col("Subsurface")
    col_vfx = make_col("VFX")

    # Tier 6: Compositor Time-of-Day Flat Grade + Razor-Sharp Crease Ink Pass!
    scene.use_nodes = True
    cnt = scene.node_tree
    cnt.nodes.clear()
    rl = cnt.nodes.new("CompositorNodeRLayers")
    rl.location = (-720, 0)
    cb = cnt.nodes.new("CompositorNodeColorBalance")
    cb.location = (-440, 0)
    cb.correction_method = "LIFT_GAMMA_GAIN"
    cb.lift = (1.0, 1.0, 1.0)
    cb.gamma = (1.0, 1.0, 1.0)
    cb.gain = (1.0, 1.0, 1.0)

    # Crisp interior comic crease ink lines (detects corners, tile seams, bricks, collars, rivets!)
    sob = cnt.nodes.new("CompositorNodeFilter")
    sob.location = (-160, -240)
    sob.filter_type = "SOBEL"
    bw = cnt.nodes.new("CompositorNodeRGBToBW")
    bw.location = (20, -240)
    mr = cnt.nodes.new("CompositorNodeMapRange")
    mr.location = (200, -240)
    mr.use_clamp = True
    mr.inputs["From Min"].default_value = 0.24
    mr.inputs["From Max"].default_value = 0.56
    mr.inputs["To Min"].default_value = 0.0
    mr.inputs["To Max"].default_value = 0.85

    ink_mix = cnt.nodes.new("CompositorNodeMixRGB")
    ink_mix.location = (430, 0)
    ink_mix.blend_type = "MIX"
    ink_mix.inputs[2].default_value = (0.015, 0.018, 0.025, 1.0)

    comp = cnt.nodes.new("CompositorNodeComposite")
    comp.location = (690, 0)
    cnt.links.new(rl.outputs["Image"], cb.inputs["Image"])
    cnt.links.new(cb.outputs["Image"], sob.inputs["Image"])
    cnt.links.new(sob.outputs["Image"], bw.inputs["Image"])
    cnt.links.new(bw.outputs["Val"], mr.inputs["Value"])
    cnt.links.new(mr.outputs["Value"], ink_mix.inputs["Fac"])
    cnt.links.new(cb.outputs["Image"], ink_mix.inputs[1])
    cnt.links.new(ink_mix.outputs["Image"], comp.inputs["Image"])

    # ── World Sky (animated smoothly over emotional lighting arc!) ──
    world = bpy.data.worlds.new("SkyWorld")
    scene.world = world
    world.use_nodes = True
    wnt = world.node_tree
    wnt.nodes.clear()
    wout = wnt.nodes.new("ShaderNodeOutputWorld")
    bg = wnt.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = hex_rgba("#6bbcf0")
    bg.inputs["Strength"].default_value = 0.95
    wnt.links.new(bg.outputs["Background"], wout.inputs["Surface"])

    # ── Tier 1: Three-Point Lighting Rig (Key Sun + Cool Sky Fill + Rim Light) ──
    def add_sun(name, energy, color_hex, rot, angle_deg=4.5):
        ld = bpy.data.lights.new(name, "SUN")
        ld.energy = energy
        ld.color = hex_rgb(color_hex)
        ld.angle = math.radians(angle_deg)
        lo = bpy.data.objects.new(name, ld)
        lo.rotation_euler = rot
        scene.collection.objects.link(lo)
        return lo, ld

    key_obj, key_lt = add_sun("KeySun", 3.4, "#fff6e5", (math.radians(48), math.radians(16), math.radians(32)), 5.5)
    fill_obj, fill_lt = add_sun("FillSun", 0.95, "#b7dcff", (math.radians(122), math.radians(-18), math.radians(-145)), 24.0)
    rim_obj, rim_lt = add_sun("RimSun", 1.15, "#e6f3ff", (math.radians(65), math.radians(12), math.radians(170)), 14.0)

    # Local night streetlamp + alarm + torch point lights
    def add_point(name, energy, color_hex, loc, radius=0.22):
        ld = bpy.data.lights.new(name, "POINT")
        ld.energy = energy
        ld.color = hex_rgb(color_hex)
        ld.shadow_soft_size = radius
        lo = bpy.data.objects.new(name, ld)
        lo.location = loc
        scene.collection.objects.link(lo)
        return lo, ld

    lamp_obj, lamp_lt = add_point("StreetLampPt", 0.0, "#ffd99a", tv((-2.35, 3.85, 1.35)), 0.35)
    alarm_obj, alarm_lt = add_point("AlarmPt", 0.0, "#ff2638", tv((0.0, 1.9, 0.9)), 0.25)
    torch_obj, torch_lt = add_point("TorchPt", 0.0, "#ff8c1a", tv((0.18, 1.04, 0.56)), 0.18)

    # ── Palette (Tier 2: Procedural PBR-Cel Hybrid Materials) ──
    M = {
        "ink": make_toon_mat("Ink", "#0d0f14", roughness=0.9, spec=0.05),
        "stone": make_tex_mat("Stone", tex_paths["bank_stone"], "#efe6d5"),
        "brick": make_tex_mat("Brick", tex_paths["brick_wall"], "#e27f4b"),
        "stone_dark": make_toon_mat("StoneDark", "#d4cbb8", roughness=0.9),
        "navy": make_toon_mat("BankNavy", "#1b365d", roughness=0.9),
        "gold": make_toon_mat("Gold", "#f5c542", roughness=0.9),
        "glass": make_toon_mat("Glass", "#a5d8f3", roughness=0.9, alpha=0.30),
        "glass_relock": make_toon_mat("GlassRelock", "#92e8ff", roughness=0.9, alpha=0.58),
        "asphalt": make_tex_mat("Asphalt", tex_paths["asphalt_road"], "#4b5059"),
        "sidewalk": make_tex_mat("Sidewalk", tex_paths["sidewalk_tile"], "#dad6cc"),
        "wood_floor": make_tex_mat("WoodFloor", tex_paths["wood_floor"], "#c48f5a"),
        "line_w": make_toon_mat("LineWhite", "#f6f8fb", roughness=0.9),
        "line_y": make_toon_mat("LineYellow", "#f7cc2f", roughness=0.9),
        "concrete": make_tex_mat("Concrete", tex_paths["concrete_slab"], "#b4b8bf"),
        "earth": make_tex_mat("Earth", tex_paths["earth_strata"], "#8f6239"),
        "hazard": make_tex_mat("Hazard", tex_paths["hazard"], "#f2c22e"),
        "steel": make_tex_mat("Steel", tex_paths["steel_rivets"], "#6c7a8c"),
        "steel_dk": make_toon_mat("SteelDk", "#3d4652", roughness=0.9),
        "chrome": make_toon_mat("Chrome", "#dbe3ee", roughness=0.9),
        "brass": make_toon_mat("Brass", "#e6b43c", roughness=0.9),
        "atm_body": make_toon_mat("AtmBody", "#275890", roughness=0.9),
        "atm_front": make_toon_mat("AtmFront", "#e8ecf2", roughness=0.9),
        "atm_screen": make_tex_mat("AtmScreen", tex_paths["atm_screen"], "#32c9f7"),
        "atm_red": make_toon_mat("AtmRed", "#e53e3e", roughness=0.9),
        "atm_green": make_toon_mat("AtmGreen", "#2bc466", roughness=0.9),
        "bill": make_tex_mat("BillGreen", tex_paths["dollar_bill"], "#62c474"),
        "floor_glow_r": make_toon_mat("FloorGlowR", "#ff6b7a", roughness=0.9, alpha=0.45),
        "floor_glow_c": make_toon_mat("FloorGlowC", "#4ce6ff", roughness=0.9, alpha=0.42),
        "truck": make_toon_mat("TruckRed", "#cf3438", roughness=0.34, metallic=0.18, spec=0.62),
        "truck_bg": make_toon_mat("BgCarBlue", "#3a78b8", roughness=0.36, spec=0.55),
        "tire": make_toon_mat("Tire", "#22262e", roughness=0.88),
        "tree_leaf": make_toon_mat("Leaf", "#3ea357", roughness=0.72, bump_scale=14, bump_strength=0.08),
        "tree_leaf2": make_toon_mat("Leaf2", "#51ba65", roughness=0.72, bump_scale=14, bump_strength=0.08),
        "bark": make_toon_mat("Bark", "#6f4f35", roughness=0.88, bump_scale=22, bump_strength=0.12),
        "hydrant": make_toon_mat("Hydrant", "#e03a3a", roughness=0.36, spec=0.55),
        "bollard": make_toon_mat("Bollard", "#f2b824", roughness=0.4, spec=0.5),
        "skin": make_toon_mat("Skin", "#f0b992", roughness=0.58, spec=0.22),
        "skin_alt": make_toon_mat("SkinAlt", "#d89c74", roughness=0.60, spec=0.22),
        "black_shirt": make_toon_mat("BlackShirt", "#1a1f28", roughness=0.76, bump_scale=28, bump_strength=0.05),
        "jeans": make_toon_mat("Jeans", "#2c4c7c", roughness=0.82, bump_scale=24, bump_strength=0.05),
        "khakis": make_toon_mat("Khakis", "#b8a07a", roughness=0.78),
        "thief_stripe": make_stripes_mat("ThiefStripe", "#191c22", "#f1f4f9", scale=6.2),
        "thief_pants": make_toon_mat("ThiefPants", "#1e222b", roughness=0.82),
        "vest_orange": make_toon_mat("VestOrange", "#f97316", roughness=0.62),
        "hardhat": make_toon_mat("Hardhat", "#facc15", roughness=0.32, spec=0.62),
        "shoe_w": make_toon_mat("ShoeWhite", "#f1f5f9", roughness=0.58),
        "shoe_dk": make_toon_mat("ShoeDk", "#22262f", roughness=0.65),
        "hair_br": make_toon_mat("HairBr", "#3d2a1d", roughness=0.78),
        "cap_blk": make_toon_mat("CapBlk", "#181d26", roughness=0.68),
        "mouth": make_toon_mat("Mouth", "#6b2626", roughness=0.7),
        "city_a": make_toon_mat("CityA", "#7fa0be", roughness=0.78),
        "city_b": make_toon_mat("CityB", "#9bb3c9", roughness=0.78),
        "city_c": make_toon_mat("CityC", "#b3c3d4", roughness=0.78),
        "lamp_glow": make_emissive_mat("LampGlow", "#ffe4a0", strength=4.2),
        "spark": make_emissive_mat("Spark", "#ffd14a", strength=8.5),
        "flame_out": make_emissive_mat("FlameOut", "#ff6e1a", strength=7.5, alpha=0.88),
        "flame_in": make_emissive_mat("FlameIn", "#fff0a6", strength=12.0),
        "rf_cyan": make_emissive_mat("RfCyan", "#28e3ff", strength=4.5, alpha=0.78),
        "emi_orange": make_emissive_mat("EmiOrange", "#ff771c", strength=4.8, alpha=0.82),
        "ink_splat": make_toon_mat("InkSplat", "#d926c4", roughness=0.22, spec=0.75, emit_hex="#e635cf", emit_strength=0.65),
        "alarm_red": make_emissive_mat("AlarmRed", "#ff2638", strength=5.8),
        "pass_green": make_emissive_mat("PassGreen", "#22e66b", strength=4.5),
        "shock_yellow": make_toon_mat("ShockYel", "#facc15", roughness=0.35, emit_hex="#facc15", emit_strength=0.45),
        "skimmer": make_toon_mat("Skimmer", "#c9382e", roughness=0.32, spec=0.6),
        "card_blue": make_toon_mat("CardBlue", "#2563eb", roughness=0.28, spec=0.68),
        "extra_shirt": make_toon_mat("ExtraShirt", "#0ea5a8", roughness=0.72),
        "heat_glow": make_emissive_mat("HeatGlow", "#ff5e12", strength=6.5, alpha=0.92),
    }

    # ── Ground, Sidewalk, Crosswalk & Bank Corner Building ──
    road_obj = add_box("Road", (36.0, 26.0, 0.2), tv((0, -0.11, 10.5)), M["asphalt"], col_world, bevel=0.0, ink=0.0, uv_scale=(0.35, 0.35))
    # Crosswalk stripes
    for i in range(6):
        add_box(f"XWalk_{i}", (0.85, 2.35, 0.02), tv((-4.0 + i * 1.6, 0.01, 4.15)), M["line_w"], col_world, bevel=0.005, ink=0.0)
    # Dashed yellow center line
    for i in range(5):
        add_box(f"YLine_{i}", (1.9, 0.22, 0.02), tv((-7.5 + i * 3.8, 0.012, 7.3)), M["line_y"], col_world, bevel=0.004, ink=0.0)

    # Tiled Sidewalk slabs (exact Lockopia crisp grid + corner dots!)
    sidewalk_parts = [
        ("SW_Left", (8.0, 5.2, 0.18), (-4.75, -0.09, -0.6)),
        ("SW_Right", (8.0, 5.2, 0.18), (4.75, -0.09, -0.6)),
        ("SW_Back", (1.6, 3.2, 0.18), (0.0, -0.09, -1.75)),
    ]
    for nm, sz, p in sidewalk_parts:
        add_box(nm, sz, tv(p), M["sidewalk"], col_world, bevel=0.02, ink=0.006, uv_scale=(0.45, 0.45))
    sw_front = add_box("SW_Front", (1.6, 2.15, 0.18), tv((0.0, -0.09, 1.05)), M["sidewalk"], col_world, bevel=0.02, ink=0.006, uv_scale=(0.45, 0.45))

    # Bank Building (Cream Ashlar Stone + Terracotta Brick accents + Wood Lobby Floor + extruded 3D "BANK" sign!)
    add_box("BankBack", (9.2, 3.2, 6.2), tv((0.0, 3.1, -3.55)), M["stone"], col_world, bevel=0.04, uv_scale=(0.22, 0.22))
    add_box("BankLeftWall", (2.6, 2.4, 6.2), tv((-3.3, 3.1, -1.95)), M["brick"], col_world, bevel=0.04, uv_scale=(0.45, 0.45))
    add_box("BankRightWall", (2.6, 2.4, 6.2), tv((3.3, 3.1, -1.95)), M["brick"], col_world, bevel=0.04, uv_scale=(0.45, 0.45))
    add_box("BankHeader", (9.6, 3.4, 2.3), tv((0.0, 5.15, -2.05)), M["stone"], col_world, bevel=0.04, uv_scale=(0.22, 0.22))
    add_box("BankCornice", (10.1, 3.85, 0.42), tv((0.0, 6.45, -2.05)), M["stone_dark"], col_world, bevel=0.04)
    add_box("BankPlinth", (9.5, 0.65, 0.72), tv((0.0, 0.36, -0.82)), M["stone_dark"], col_world, bevel=0.02)
    # Recessed lobby warm wood plank floor & teller counter behind ATM/doors
    add_box("LobbyFloor", (4.8, 2.5, 0.18), tv((0.0, 0.08, -2.1)), M["wood_floor"], col_world, bevel=0.0, ink=0.0, uv_scale=(0.55, 0.55))
    add_box("LobbyCounter", (3.1, 0.6, 1.05), tv((0.0, 0.6, -2.7)), M["navy"], col_world, bevel=0.03)
    # Glass bank facade & mullions (skip ink hull on clear glass!)
    add_box("LobbyGlass", (4.2, 0.08, 3.4), tv((0.0, 1.9, -1.2)), M["glass"], col_world, bevel=0.0, ink=0.0)
    for mx in (-2.05, 0.0, 2.05):
        add_box(f"Mullion_{mx}", (0.14, 0.18, 3.5), tv((mx, 1.9, -1.18)), M["navy"], col_world, bevel=0.01)
    # Side windows with frames
    for wx in (-3.3, 3.3):
        add_box(f"Win_{wx}", (1.35, 0.12, 1.75), tv((wx, 2.35, -0.78)), M["glass"], col_world, bevel=0.0)
        add_box(f"WinSill_{wx}", (1.58, 0.24, 0.14), tv((wx, 1.44, -0.78)), M["stone_dark"], col_world, bevel=0.02)
        add_box(f"WinTop_{wx}", (1.58, 0.24, 0.14), tv((wx, 3.26, -0.78)), M["stone_dark"], col_world, bevel=0.02)
    # Navy fascia + extruded 3D golden "BANK" letters
    add_box("BankSign", (5.6, 0.36, 1.08), tv((0.0, 4.45, -0.58)), M["navy"], col_world, bevel=0.04)
    add_text_3d("BankSignText", "BANK", 0.68, 0.06, tv((0.0, 4.45, -0.37)), (math.radians(90), 0, 0), M["gold"], col_world)

    # Rooftop corner security dome cam + AC unit
    add_cyl("SecCamMount", 0.06, 0.28, tv((1.55, 3.35, -0.55)), M["steel_dk"], col_world)
    add_sphere("SecCamDome", 0.13, tv((1.55, 3.18, -0.55)), M["ink"], col_world)
    add_box("RoofAC", (1.6, 1.2, 0.78), tv((-2.5, 6.95, -2.5)), M["concrete"], col_world, bevel=0.03)

    # Street props (lived-in world!)
    # Bollards
    for bx in (-1.45, 1.45, -2.75, 2.75):
        add_cyl(f"Bollard_{bx}", 0.095, 0.88, tv((bx, 0.44, 1.45)), M["bollard"], col_world, bevel=0.02)
        add_cyl(f"BollardCap_{bx}", 0.10, 0.08, tv((bx, 0.88, 1.45)), M["ink"], col_world)
    # Streetlamp
    add_cyl("LampPole", 0.075, 4.05, tv((-2.85, 2.02, 1.25)), M["steel_dk"], col_world, verts=16)
    add_cyl("LampBase", 0.16, 0.45, tv((-2.85, 0.22, 1.25)), M["steel_dk"], col_world, verts=16, bevel=0.02)
    add_box("LampArm", (0.78, 0.1, 0.1), tv((-2.50, 4.02, 1.25)), M["steel_dk"], col_world, bevel=0.02)
    lamp_bulb = add_sphere("LampBulb", 0.16, tv((-2.25, 3.90, 1.25)), M["lamp_glow"], col_vfx, scale=(1.0, 1.0, 0.6))
    # Red fire hydrant
    add_cyl("HydrantBody", 0.12, 0.56, tv((2.35, 0.28, 1.45)), M["hydrant"], col_world, bevel=0.02)
    add_sphere("HydrantDome", 0.125, tv((2.35, 0.56, 1.45)), M["hydrant"], col_world)
    for hx in (-0.14, 0.14):
        add_cyl(f"HydCap_{hx}", 0.045, 0.08, tv((2.35 + hx, 0.42, 1.45)), M["hydrant"], col_world, rot=(0, math.radians(90), 0))
    # Stylized clustered park tree
    add_cyl("TreeTrunk", 0.16, 1.9, tv((-4.5, 0.95, 0.35)), M["bark"], col_world, verts=12)
    for i, (ox, oy, oz, rr, mat) in enumerate([
        (0.0, 2.45, 0.0, 0.95, M["tree_leaf"]),
        (-0.55, 2.15, 0.28, 0.68, M["tree_leaf2"]),
        (0.58, 2.22, -0.18, 0.72, M["tree_leaf"]),
        (0.05, 3.05, 0.12, 0.65, M["tree_leaf2"]),
    ]):
        add_sphere(f"TreeLeaf_{i}", rr, tv((-4.5 + ox, oy, 0.35 + oz)), mat, col_world, segs=18, rings=12)
    # Distant city skyline blocks (atmospheric perspective)
    for idx, (cx, cz, w, h, d, mc) in enumerate([
        (-11.5, -10.5, 4.2, 11.5, 4.0, M["city_a"]),
        (-6.0, -13.0, 5.0, 14.0, 4.5, M["city_b"]),
        (0.5, -14.5, 5.5, 16.5, 4.5, M["city_c"]),
        (7.5, -12.0, 4.8, 12.2, 4.2, M["city_a"]),
        (12.2, -9.8, 4.0, 9.8, 4.0, M["city_b"]),
    ]):
        add_box(f"SkyBldg_{idx}", (w, d, h), tv((cx, h * 0.5 - 0.2, cz)), mc, col_world, bevel=0.05)
    # Background parked blue sedan + richer street world (2nd tree, trash bin, bench, bank awning, cartoon tear)!
    bgcar = add_empty("BgCar", loc=tv((-6.8, 0.0, 4.9)), col=col_world)
    add_box("BgCarBody", (2.6, 1.35, 0.62), tv((0, 0.52, 0)), M["truck_bg"], col_world, bevel=0.08, parent=bgcar)
    add_box("BgCarCab", (1.45, 1.24, 0.54), tv((-0.15, 1.05, 0)), M["truck_bg"], col_world, bevel=0.08, parent=bgcar)
    add_box("BgCarWin", (1.30, 1.28, 0.38), tv((-0.15, 1.05, 0)), M["glass"], col_world, bevel=0.02, parent=bgcar)
    for wx in (-0.82, 0.82):
        for wz in (-0.65, 0.65):
            add_cyl(f"BgWheel_{wx}_{wz}", 0.28, 0.18, tv((wx, 0.28, wz)), M["tire"], col_world, rot=(math.radians(90), 0, 0), parent=bgcar)
    add_cyl("TreeTrunkR", 0.16, 1.9, tv((4.4, 0.95, 0.55)), M["bark"], col_world, verts=12)
    for i, (ox, oy, oz, rr, mat) in enumerate([
        (0.0, 2.45, 0.0, 0.90, M["tree_leaf2"]),
        (-0.52, 2.18, 0.25, 0.62, M["tree_leaf"]),
        (0.54, 2.22, -0.20, 0.66, M["tree_leaf"]),
    ]):
        add_sphere(f"TreeLeafR_{i}", rr, tv((4.4 + ox, oy, 0.55 + oz)), mat, col_world, segs=18, rings=12)
    add_cyl("TrashBin", 0.22, 0.72, tv((3.15, 0.36, 0.95)), M["navy"], col_world, verts=16, bevel=0.02)
    add_torus("TrashRim", 0.23, 0.03, tv((3.15, 0.72, 0.95)), M["steel"], col_world, maj_seg=18, min_seg=8)
    add_box("BenchSeat", (1.35, 0.42, 0.08), tv((-2.55, 0.42, -0.15)), M["bark"], col_world, bevel=0.015)
    add_box("BenchBack", (1.35, 0.08, 0.42), tv((-2.55, 0.70, -0.35)), M["bark"], col_world, bevel=0.015)
    add_box("BenchLegL", (0.08, 0.40, 0.42), tv((-3.08, 0.21, -0.15)), M["steel_dk"], col_world, bevel=0.01)
    add_box("BenchLegR", (0.08, 0.40, 0.42), tv((-2.02, 0.21, -0.15)), M["steel_dk"], col_world, bevel=0.01)
    add_box("BankAwning", (4.5, 1.05, 0.14), tv((0.0, 3.65, -0.75)), M["navy"], col_world, rot=(math.radians(14), 0, 0), bevel=0.02)
    tear_mat = make_toon_mat("CartoonTear", "#38bdf8", roughness=0.2)
    thief_tear = add_sphere("ThiefTear", 0.024, tv((-0.52, 1.56, 0.79)), tear_mat, col_vfx, scale=(0.75, 0.55, 1.35), ink=0.002)

    # ── Subsurface Cutaway (layered earth strata + hazard lip + concrete + rebar + 4 gold hex bolts!) ──
    add_box("SubEarthL", (3.6, 2.2, 1.8), tv((-2.55, -1.02, -0.35)), M["earth"], col_sub, bevel=0.02, uv_scale=(0.5, 0.55))
    add_box("SubEarthR", (3.6, 2.2, 1.8), tv((2.55, -1.02, -0.35)), M["earth"], col_sub, bevel=0.02, uv_scale=(0.5, 0.55))
    sub_slab = add_box("SubSlab", (1.62, 1.25, 1.15), tv((0.0, -0.68, -0.05)), M["concrete"], col_sub, bevel=0.02, uv_scale=(0.75, 0.75))
    # Yellow/black hazard stripe lip around cutaway pit (exact Lockopia White House detail!)
    add_box("HazardLip", (1.66, 0.14, 0.10), tv((0.0, -0.04, 0.56)), M["hazard"], col_sub, bevel=0.01, uv_scale=(1.2, 1.2))
    # Bright crisp front rebar grid (placed cleanly OUTSIDE concrete face at z=+0.60 so visible!)
    for rx in (-0.54, -0.27, 0.0, 0.27, 0.54):
        add_cyl(f"RebarV_{rx}", 0.024, 1.04, tv((rx, -0.68, 0.60)), M["atm_red"], col_sub, verts=10)
    for ry in (-0.30, -0.60, -0.90):
        add_cyl(f"RebarH_{ry}", 0.024, 1.42, tv((0.0, ry, 0.60)), M["atm_red"], col_sub, rot=(0, math.radians(90), 0), verts=10)
    # Steel base plate & 4 thick anchor bolts with bright brass hex nuts (placed clearly in front!)
    add_box("BasePlate", (1.16, 0.96, 0.09), tv((0.0, -0.01, 0.08)), M["steel"], col_sub, bevel=0.015)
    for bx in (-0.38, 0.38):
        for bz in (-0.25, 0.36):
            add_cyl(f"AnchorBolt_{bx}_{bz}", 0.052, 0.92, tv((bx, -0.46, bz)), M["chrome"], col_sub, verts=12)
            add_cyl(f"AnchorNut_{bx}_{bz}", 0.085, 0.075, tv((bx, 0.04, bz)), M["gold"], col_sub, verts=6)
            add_cyl(f"AnchorHook_{bx}_{bz}", 0.075, 0.19, tv((bx, -0.84, bz)), M["gold"], col_sub, rot=(0, math.radians(90), 0), verts=8)

    # ── ATM Machine (Detachable plastic front armor + Steel Safe + Internal Vault Cutaway!) ──
    atm_root = add_empty("ATM_root", loc=tv((0.0, 0.0, -0.05)), col=col_atm)
    # Inner riveted steel-and-concrete safe body (exact Lockopia steel rivet panels!)
    add_box("SafeOuter", (0.98, 0.78, 1.38), tv((0.0, 0.69, -0.04)), M["steel"], col_atm, bevel=0.028, parent=atm_root, uv_scale=(1.1, 0.9))
    add_box("SafeTopHead", (1.02, 0.82, 0.56), tv((0.0, 1.66, -0.04)), M["atm_body"], col_atm, bevel=0.032, parent=atm_root)
    # Safe vault door (swings open smoothly to reveal cash cassettes & ink packs!)
    safe_door_piv = add_empty("SafeDoorPiv", loc=tv((-0.44, 0.68, 0.34)), parent=atm_root, col=col_atm)
    add_box("SafeDoorSlab", (0.88, 0.11, 1.24), tv((0.44, 0.0, 0.0)), M["steel"], col_atm, bevel=0.022, parent=safe_door_piv)
    # 4-spoke safe handle wheel (twists ~18 deg resistance on JAM!)
    wheel_piv = add_empty("WheelPiv", loc=tv((0.64, 0.0, 0.085)), parent=safe_door_piv, col=col_atm)
    add_cyl("WheelHub", 0.065, 0.08, (0, 0, 0), M["chrome"], col_atm, rot=(math.radians(90), 0, 0), parent=wheel_piv)
    for k in range(4):
        ang = k * math.pi * 0.5
        sp = add_cyl(f"WheelSpoke_{k}", 0.018, 0.24, (0, -0.035, 0), M["chrome"], col_atm, rot=(0, ang, 0), parent=wheel_piv)
    # Top plastic armor shell (slides/pries forward at Frame 0 & peels away! Offset prevents z-fighting!)
    front_shell = add_empty("FrontShell", loc=tv((0.0, 0.0, 0.40)), parent=atm_root, col=col_atm)
    add_box("ShellPanel", (1.06, 0.12, 1.92), tv((0.0, 0.96, 0.0)), M["atm_front"], col_atm, bevel=0.032, parent=front_shell)
    add_box("ShellTrim", (1.10, 0.10, 0.24), tv((0.0, 1.88, 0.045)), M["atm_body"], col_atm, bevel=0.022, parent=front_shell)
    add_text_3d("AtmHeaderTxt", "ATM", 0.15, 0.015, tv((0.0, 1.88, 0.105)), (math.radians(90), 0, 0), M["line_w"], col_atm, parent=front_shell)
    # Glowing illustrated ATM screen ($400 BANK ATM UI!) + recessed frame
    add_box("ScreenBezel", (0.58, 0.06, 0.44), tv((-0.09, 1.44, 0.05)), M["ink"], col_atm, bevel=0.018, parent=front_shell, ink=0.0)
    add_box("ScreenGlow", (0.50, 0.02, 0.36), tv((-0.09, 1.44, 0.075)), M["atm_screen"], col_vfx, bevel=0.0, parent=front_shell, ink=0.0, front_uv=True)
    # Keypad buttons
    add_box("KeypadBase", (0.42, 0.05, 0.26), tv((-0.09, 1.06, 0.06)), M["steel_dk"], col_atm, bevel=0.012, parent=front_shell)
    for r in range(3):
        for c in range(4):
            add_box(f"Key_{r}_{c}", (0.055, 0.03, 0.05), tv((-0.21 + c * 0.08, 1.13 - r * 0.07, 0.088)), M["line_w"], col_atm, bevel=0.008, parent=front_shell)
    # Cash slot lip
    add_box("CashSlot", (0.50, 0.06, 0.10), tv((-0.09, 0.80, 0.065)), M["ink"], col_atm, bevel=0.01, parent=front_shell)
    # Card slot bezel (animatable jitter!)
    card_bezel = add_empty("CardBezel", loc=tv((0.30, 1.22, 0.075)), parent=front_shell, col=col_atm)
    add_box("BezelBody", (0.19, 0.11, 0.16), (0, 0, 0), M["atm_green"], col_atm, bevel=0.018, parent=card_bezel)
    add_box("BezelSlot", (0.11, 0.06, 0.022), (0, -0.045, 0), M["ink"], col_atm, bevel=0.0, parent=card_bezel)
    # Fake skimmer clip-on + blue chip card (sleek housing with slot lip!)
    skimmer_obj = add_empty("FakeSkimmer", loc=tv((0.30, 1.22, 0.49)), col=col_atm)
    add_box("SkimBody", (0.21, 0.07, 0.17), (0, 0, 0), M["skimmer"], col_atm, bevel=0.018, parent=skimmer_obj)
    add_box("SkimSlotLip", (0.12, 0.04, 0.032), (0, -0.04, 0), M["ink"], col_atm, bevel=0.004, parent=skimmer_obj)
    card_obj = add_box("BankCard", (0.11, 0.17, 0.014), tv((0.30, 1.22, 0.62)), M["card_blue"], col_atm, bevel=0.004)

    # ── Internal Relocker Vault Cutaway (HOLLOW Open Frame + Glass Shards + Brass Springs + Pins!) ──
    relock_root = add_empty("RelockRoot", loc=tv((0.0, 1.02, 0.46)), col=col_atm)
    add_box("RelockBack", (0.86, 0.04, 0.72), (0, 0.12, 0), M["steel_dk"], col_atm, bevel=0.008, parent=relock_root)
    add_box("RelockTop", (0.90, 0.24, 0.07), (0, 0.02, 0.36), M["steel_dk"], col_atm, bevel=0.012, parent=relock_root)
    add_box("RelockBot", (0.90, 0.24, 0.07), (0, 0.02, -0.36), M["steel_dk"], col_atm, bevel=0.012, parent=relock_root)
    add_box("RelockSideL", (0.07, 0.24, 0.72), (-0.42, 0.02, 0), M["steel_dk"], col_atm, bevel=0.012, parent=relock_root)
    add_box("RelockSideR", (0.07, 0.24, 0.72), (0.42, 0.02, 0), M["steel_dk"], col_atm, bevel=0.012, parent=relock_root)
    glass_plate = add_box("GlassPlate", (0.68, 0.028, 0.44), (0, -0.10, 0), M["glass_relock"], col_vfx, bevel=0.006, parent=relock_root, ink=0.0)
    # 12 flying 3D glass shards
    rng = random.Random(42)
    shards = []
    for i in range(12):
        sx = (i % 4 - 1.5) * 0.15
        sz = (i // 4 - 1.0) * 0.12
        sh = add_box(f"Shard_{i}", (0.12, 0.02, 0.10), (sx, -0.11, sz), M["glass_relock"], col_vfx, bevel=0.0, parent=relock_root, ink=0.0)
        shards.append((sh, Vector((sx, -0.11, sz)), Vector((rng.uniform(-0.7, 0.7), rng.uniform(-0.9, -0.2), rng.uniform(-0.4, 0.6))), Vector((rng.uniform(2, 6), rng.uniform(2, 6), rng.uniform(2, 6)))))
    # 4 helical brass coil springs + machined steel lock pins shooting straight down into sockets!
    pins = []
    springs = []
    for i in range(4):
        px = -0.24 + i * 0.16
        sp = add_coil_spring(f"Spring_{i}", 0.038, 0.011, 6, 0.22, (px, -0.02, 0.30), M["gold"], col_atm, parent=relock_root)
        pn = add_cyl(f"LockPin_{i}", 0.028, 0.24, (px, -0.02, 0.06), M["chrome"], col_atm, verts=16, bevel=0.004, parent=relock_root)
        add_cyl(f"PinSocket_{i}", 0.044, 0.12, (px, -0.02, -0.25), M["atm_red"], col_atm, verts=16, parent=relock_root)
        springs.append(sp)
        pins.append(pn)

    # ── Shock Sensor Housing + Swinging Pendulum Gauge ──
    shock_root = add_empty("ShockRoot", loc=tv((0.0, 1.50, 0.42)), col=col_atm)
    add_cyl("ShockBody", 0.18, 0.09, (0, 0, 0), M["steel_dk"], col_atm, rot=(math.radians(90), 0, 0), bevel=0.015, parent=shock_root)
    add_cyl("ShockFace", 0.15, 0.02, (0, -0.045, 0), M["shock_yellow"], col_atm, rot=(math.radians(90), 0, 0), parent=shock_root)
    shock_needle = add_box("ShockNeedle", (0.02, 0.025, 0.12), (0, -0.06, 0.04), M["alarm_red"], col_vfx, bevel=0.003, parent=shock_root)
    shock_led = add_sphere("ShockLED", 0.042, (0.12, -0.06, 0.12), M["alarm_red"], col_vfx, parent=shock_root)

    # ── Open Vault Cash Cassette + Illustrated $100 Bill Stacks + Exploding Ink Packs! ──
    cash_root = add_empty("CashRoot", loc=tv((0.0, 0.72, 0.36)), col=col_atm)
    add_box("CashTrayBack", (0.76, 0.24, 0.48), tv((0.0, 0.06, -0.02)), M["steel_dk"], col_atm, bevel=0.015, parent=cash_root)
    for ci, cz in enumerate((-0.05, 0.14)):
        for bi in range(4):
            add_box(f"Bills_{ci}_{bi}", (0.14, 0.22, 0.085), tv((-0.24 + bi * 0.16, -0.08 + ci * 0.22, 0.10)), M["bill"], col_atm, bevel=0.006, parent=cash_root, ink=0.004, front_uv=True)
            add_box(f"Band_{ci}_{bi}", (0.042, 0.226, 0.090), tv((-0.24 + bi * 0.16, -0.08 + ci * 0.22, 0.10)), M["line_w"], col_atm, bevel=0.002, parent=cash_root, ink=0.0)
    # Signature Lockopia flat pastel floor glow circles under ATM during alarm / RF beats!
    floor_glow_r = add_cyl("FloorGlowR", 1.35, 0.015, tv((0.0, 0.02, 0.35)), M["floor_glow_r"], col_vfx, verts=32, ink=0.0)
    floor_glow_c = add_cyl("FloorGlowC", 1.15, 0.015, tv((0.0, 0.025, 0.35)), M["floor_glow_c"], col_vfx, verts=32, ink=0.0)
    ink_droplets = []
    for i in range(28):
        r = rng.uniform(0.032, 0.068)
        d = add_sphere(f"InkDrop_{i}", r, (0, 0, 0), M["ink_splat"], col_vfx, segs=12, rings=8, parent=cash_root)
        ang = rng.uniform(0, math.tau)
        elev = rng.uniform(-0.35, 1.05)
        spd = rng.uniform(0.42, 1.15)
        ink_droplets.append((d, Vector((math.cos(ang) * spd, -abs(math.sin(ang)) * spd * 0.85, elev * spd))))

    # ── Pickup Truck + Detachable Bumper + Chain Links ──
    truck_root = add_empty("TruckRoot", loc=tv((0.0, 0.0, 3.8)), col=col_atm)
    add_box("TruckBed", (1.62, 1.95, 0.68), tv((0.0, 0.86, -0.78)), M["truck"], col_atm, bevel=0.06, parent=truck_root)
    add_box("TruckCab", (1.64, 1.65, 1.15), tv((0.0, 1.12, 0.92)), M["truck"], col_atm, bevel=0.08, parent=truck_root)
    add_box("TruckWindshield", (1.44, 0.10, 0.56), tv((0.0, 1.38, 1.72)), M["glass"], col_atm, bevel=0.02, parent=truck_root)
    add_box("TruckRearWin", (1.42, 0.08, 0.44), tv((0.0, 1.38, 0.10)), M["glass"], col_atm, bevel=0.02, parent=truck_root)
    for wx in (-0.84, 0.84):
        for wz in (-1.15, 1.18):
            add_cyl(f"TruckWheel_{wx}_{wz}", 0.42, 0.28, tv((wx, 0.42, wz)), M["tire"], col_atm, rot=(0, math.radians(90), 0), verts=22, parent=truck_root)
            add_cyl(f"TruckRim_{wx}_{wz}", 0.22, 0.30, tv((wx, 0.42, wz)), M["chrome"], col_atm, rot=(0, math.radians(90), 0), verts=14, parent=truck_root)
    bumper = add_box("TruckBumper", (1.68, 0.20, 0.24), tv((0.0, 0.52, -1.82)), M["chrome"], col_atm, bevel=0.03, parent=truck_root)
    # 12 steel chain links connecting ATM to truck bumper
    chain_links = []
    for i in range(12):
        cl = add_torus(f"Chain_{i}", 0.082, 0.022, (0, 0, 0), M["steel"], col_atm,
                       rot=(math.radians(90) if i % 2 == 0 else 0, math.radians(90) if i % 2 == 1 else 0, 0),
                       maj_seg=14, min_seg=8)
        chain_links.append(cl)

    # ── Crowbar, Cutting Torch + Flame + Sparks, RF & EMI Rings ──
    crowbar = add_cyl("Crowbar", 0.024, 0.72, (0, 0, 0), M["atm_red"], col_atm, verts=12)
    torch_body = add_cyl("TorchBody", 0.038, 0.44, (0, 0, 0), M["steel_dk"], col_atm, rot=(math.radians(70), 0, 0), verts=14)
    flame_out = add_cone("FlameOut", 0.065, 0.008, 0.32, (0, 0, 0), M["flame_out"], col_vfx, rot=(math.radians(-90), 0, 0))
    flame_in = add_cone("FlameIn", 0.034, 0.004, 0.19, (0, 0, 0), M["flame_in"], col_vfx, rot=(math.radians(-90), 0, 0))
    heat_pool = add_sphere("HeatPool", 0.14, tv((0.0, 1.02, 0.38)), M["heat_glow"], col_vfx, scale=(1.0, 0.25, 1.0))

    sparks = []
    for i in range(18):
        sp = add_sphere(f"Spark_{i}", 0.024, (0, 0, 0), M["spark"], col_vfx, scale=(0.7, 2.2, 0.7), segs=8, rings=6)
        ang = rng.uniform(0, math.tau)
        elev = rng.uniform(-0.3, 0.9)
        spd = rng.uniform(0.6, 1.8)
        sparks.append((sp, Vector((math.cos(ang) * spd, -abs(math.sin(ang)) * spd, elev * spd)), rng.uniform(0, 1)))

    # Color-coded invisible forces (Lockopia #7 rule: Crisp bright thin Cyan = RF, Orange = EMI jammer!)
    rf_rings = [add_torus(f"RFRing_{i}", 0.16, 0.009, tv((0.30, 1.22, 0.50)), M["rf_cyan"], col_vfx, rot=(math.radians(90), 0, 0), maj_seg=48) for i in range(3)]
    emi_rings = [add_torus(f"EMIRing_{i}", 0.20, 0.014, tv((0.30, 1.22, 0.52)), M["emi_orange"], col_vfx, rot=(math.radians(90), 0, 0), maj_seg=48) for i in range(3)]

    # ── First-Person POV Hand (clipping fake skimmer on close-up shot!) ──
    pov_hand = add_empty("POVHand", loc=tv((0.30, 1.18, 0.85)), col=col_chars)
    add_cyl("POVForearm", 0.068, 0.48, (0.04, -0.24, -0.06), M["thief_stripe"], col_chars, rot=(math.radians(82), 0, math.radians(-12)), verts=16, parent=pov_hand)
    add_sphere("POVWrist", 0.056, (0.0, -0.02, 0.0), M["skin"], col_chars, parent=pov_hand)
    add_sphere("POVPatch", 0.065, (0.0, 0.06, 0.0), M["skin"], col_chars, scale=(1.05, 1.25, 0.65), parent=pov_hand)
    for fi, fx in enumerate((-0.042, -0.014, 0.014, 0.042)):
        add_cyl(f"POVFinger_{fi}", 0.015, 0.085, (fx, 0.135, 0.01), M["skin"], col_chars, rot=(math.radians(90), 0, 0), verts=10, parent=pov_hand)

    # ── Real CC-BY-4.0 Mixamo Rigged Human Characters (Restyled into ALL 4 Lockopia Cast Roles!) ──
    host = build_glb_character("Host", "host", col_chars, tex_paths, loc=tv((0.92, 0.0, 0.55)), rot_z=math.radians(-28))
    thief = build_glb_character("Thief", "thief", col_chars, tex_paths, loc=tv((-0.56, 0.0, 0.65)), rot_z=math.radians(30))
    builder = build_glb_character("Builder", "builder", col_chars, tex_paths, loc=tv((-1.05, 0.0, 0.32)), rot_z=math.radians(22))
    extra = build_glb_character("Extra", "extra", col_chars, tex_paths, loc=tv((-4.5, 0.0, 2.0)), rot_z=math.radians(90))

    # ── Camera with real focal length + subtle DoF (Tier 3!) ──
    cam_data = bpy.data.cameras.new("MainCam")
    cam_data.lens = 38.0
    cam_data.sensor_width = 36.0
    cam_data.clip_start = 0.08
    cam_data.clip_end = 120.0
    cam_data.dof.use_dof = True
    cam_data.dof.aperture_fstop = 6.3
    cam_obj = bpy.data.objects.new("MainCam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    # ── Deterministic Per-Frame Animator (safe for parallel chunk splits!) ──
    def set_vis(obj, show: bool):
        obj.hide_render = not show
        obj.hide_viewport = not show

    def set_tree_vis(root_obj, show: bool):
        set_vis(root_obj, show)
        for ch in root_obj.children_recursive:
            set_vis(ch, show)

    def aim_camera(pos: Vector, tgt: Vector, focal: float):
        cam_obj.location = pos
        direction = tgt - pos
        cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
        cam_data.lens = focal
        cam_data.dof.focus_distance = max(0.5, direction.length)

    def grip_hand(arm, side: str, curl=0.9):
        """Curls all 5 Mixamo finger bones cleanly around props (crowbar/torch) or relaxed fist!"""
        pref = "LeftHand" if side == "L" else "RightHand"
        for f_name in ("Index", "Middle", "Ring", "Pinky"):
            for j in ("1", "2", "3"):
                pb = find_bone(arm, f"{pref}{f_name}{j}")
                if pb:
                    pb.rotation_mode = "XYZ"
                    pb.rotation_euler = (curl * 0.95, 0, 0)
        th = find_bone(arm, f"{pref}Thumb2")
        if th:
            th.rotation_mode = "XYZ"
            th.rotation_euler = (curl * 0.45, 0, curl * (0.35 if side == "L" else -0.35))

    def pose_char(ch, sh_l=(0, 0, 0), sh_r=(0, 0, 0), el_l=(-0.4, 0, 0), el_r=(-0.4, 0, 0),
                  torso=(0, 0, 0), head=(0, 0, 0), hip_l=(0, 0, 0), hip_r=(0, 0, 0),
                  knee_l=(0, 0, 0), knee_r=(0, 0, 0), brow_ang=0.0, grip_l=0.35, grip_r=0.35):
        if ch.get("glb"):
            arm = ch.get("arm")
            if arm is None:
                return
            reset_armature_pose(arm)
            # Map procedural shoulder/elbow/leg intent directly onto real Mixamo bones in character space!
            def arm_dir(pitch_x, roll_y, is_left):
                sx = -0.34 if is_left else 0.34
                return (sx + math.sin(roll_y) * 0.65, math.sin(pitch_x) * 0.92, -math.cos(pitch_x) * 0.92)
            def leg_dir(pitch_x, is_left):
                return (-0.04 if is_left else 0.04, -math.sin(pitch_x) * 0.85, -math.cos(pitch_x))

            point_bone_char_dir(arm, find_bone(arm, "LeftArm"), arm_dir(sh_l[0], sh_l[1], True))
            point_bone_char_dir(arm, find_bone(arm, "RightArm"), arm_dir(sh_r[0], sh_r[1], False))
            point_bone_char_dir(arm, find_bone(arm, "LeftForeArm"), arm_dir(sh_l[0] + el_l[0] * 0.85, sh_l[1] * 0.5, True))
            point_bone_char_dir(arm, find_bone(arm, "RightForeArm"), arm_dir(sh_r[0] + el_r[0] * 0.85, sh_r[1] * 0.5, False))
            point_bone_char_dir(arm, find_bone(arm, "LeftUpLeg"), leg_dir(hip_l[0], True))
            point_bone_char_dir(arm, find_bone(arm, "RightUpLeg"), leg_dir(hip_r[0], False))
            point_bone_char_dir(arm, find_bone(arm, "LeftLeg"), leg_dir(hip_l[0] - knee_l[0], True))
            point_bone_char_dir(arm, find_bone(arm, "RightLeg"), leg_dir(hip_r[0] - knee_r[0], False))
            grip_hand(arm, "L", grip_l)
            grip_hand(arm, "R", grip_r)
            sp = find_bone(arm, "Spine1")
            if sp:
                sp.rotation_mode = "XYZ"
                sp.rotation_euler = (torso[0] * 0.5, 0, torso[2] * 0.5)
            hd = find_bone(arm, "Head")
            if hd:
                hd.rotation_mode = "XYZ"
                hd.rotation_euler = (head[0] * 0.6, head[2] * 0.6, 0)
            return
        ch["sh_L"].rotation_euler = sh_l
        ch["sh_R"].rotation_euler = sh_r
        ch["el_L"].rotation_euler = el_l
        ch["el_R"].rotation_euler = el_r
        ch["torso"].rotation_euler = torso
        ch["head"].rotation_euler = head
        ch["hip_L"].rotation_euler = hip_l
        ch["hip_R"].rotation_euler = hip_r
        ch["knee_L"].rotation_euler = knee_l
        ch["knee_R"].rotation_euler = knee_r
        ch["brow_L"].rotation_euler = (0, brow_ang, 0)
        ch["brow_R"].rotation_euler = (0, -brow_ang, 0)

    def update_scene(t: float):
        # 1) Camera cut interpolation
        shot = SHOTS[-1]
        for s in SHOTS:
            if s[0] <= t < s[1]:
                shot = s
                break
        st = smooth((t - shot[0]) / max(0.01, shot[1] - shot[0]))
        cpos = lerp_v(shot[2], shot[4], st)
        ctgt = lerp_v(shot[3], shot[5], st)
        aim_camera(tv(cpos), tv(ctgt), shot[6])

        # 2) Lockopia Time-of-Day Emotional Lighting Arc (bright flat pastel + readable night brick!)
        if t < 24.0:
            sky_c = hex_rgb("#6bbcf2")
            key_c = hex_rgb("#fff6e5")
            key_e, fill_e, rim_e = 3.4, 0.95, 1.15
            sun_pitch = math.radians(48)
            lamp_e = 0.0
            cb.gain = (1.22, 1.22, 1.22)
            cb.gamma = (1.09, 1.09, 1.09)
            cb.lift = (1.05, 1.05, 1.06)
        elif t < 42.0:
            k = smooth((t - 24.0) / 6.0)
            sky_c = lerp_rgb(hex_rgb("#6bbcf2"), hex_rgb("#f0a467"), k)
            key_c = lerp_rgb(hex_rgb("#fff6e5"), hex_rgb("#ffb066"), k)
            key_e = lerp(3.4, 2.8, k)
            fill_e = lerp(0.95, 0.72, k)
            rim_e = lerp(1.15, 1.45, k)
            sun_pitch = lerp(math.radians(48), math.radians(24), k)
            lamp_e = lerp(0.0, 26.0, k)
            cb.gain = (lerp(1.14, 1.24, k), lerp(1.14, 1.06, k), lerp(1.14, 0.90, k))
            cb.gamma = (lerp(1.06, 1.10, k), lerp(1.06, 1.03, k), lerp(1.06, 0.96, k))
            cb.lift = (lerp(1.03, 1.05, k), lerp(1.03, 1.01, k), lerp(1.04, 0.97, k))
        elif t < T["loopIn"]:
            k = smooth((t - 42.0) / 4.5)
            sky_c = lerp_rgb(hex_rgb("#f0a467"), hex_rgb("#131824"), k)
            key_c = lerp_rgb(hex_rgb("#ffb066"), hex_rgb("#8eb2ff"), k)
            key_e = lerp(2.8, 1.15, k)
            fill_e = lerp(0.72, 0.45, k)
            rim_e = lerp(1.45, 1.55, k)
            sun_pitch = math.radians(32)
            lamp_e = lerp(26.0, 95.0, k)
            pulse = 0.08 * (0.5 + 0.5 * math.sin(t * 12.0)) if (T["vibeIn"] <= t < T["inkOut"]) else 0.0
            # Keep foreground crisp & warmly lit against deep charcoal-blue night sky (03_stad_97s_night.jpg!)
            cb.gain = (lerp(1.24, 1.02 + pulse, k), lerp(1.06, 1.00, k), lerp(0.90, 1.14, k))
            cb.gamma = (lerp(1.10, 1.02 + pulse * 0.6, k), lerp(1.03, 1.00, k), lerp(0.96, 1.08, k))
            cb.lift = (lerp(1.05, 0.97, k), lerp(1.01, 0.97, k), lerp(0.97, 1.04, k))
        else:
            k = smooth((t - T["loopIn"]) / 3.0)
            sky_c = lerp_rgb(hex_rgb("#131824"), hex_rgb("#73c2f5"), k)
            key_c = lerp_rgb(hex_rgb("#8eb2ff"), hex_rgb("#fff7e8"), k)
            key_e = lerp(1.15, 3.6, k)
            fill_e = lerp(0.45, 1.05, k)
            rim_e = lerp(1.55, 1.25, k)
            sun_pitch = math.radians(46)
            lamp_e = lerp(95.0, 0.0, k)
            cb.gain = (lerp(1.02, 1.16, k), lerp(1.00, 1.16, k), lerp(1.14, 1.16, k))
            cb.gamma = (lerp(1.02, 1.07, k), lerp(1.00, 1.07, k), lerp(1.08, 1.07, k))
            cb.lift = (lerp(0.97, 1.03, k), lerp(0.97, 1.03, k), lerp(1.04, 1.04, k))

        world.color = sky_c
        bg.inputs["Color"].default_value = (*sky_c, 1.0)
        key_lt.color = key_c
        key_lt.energy = key_e
        fill_lt.energy = fill_e
        rim_lt.energy = rim_e
        key_obj.rotation_euler = (sun_pitch, math.radians(16), math.radians(32))
        lamp_lt.energy = lamp_e

        # 3) Walk background pedestrian extra cleanly on the far sidewalk lane (never blocking host/ATM!)
        walk_x = -5.4 + (t * 0.55) % 4.0
        extra["root"].location = tv((walk_x, 0.0, 2.35))
        set_tree_vis(extra["root"], (t >= T["vaultIn"] and t < T["truckIn"]) or t >= T["loopIn"] + 2.5)
        wc = math.sin(t * 6.5) * 0.42
        pose_char(extra, hip_l=(wc, 0, 0), hip_r=(-wc, 0, 0),
                  knee_l=(max(0, -wc) * 0.6, 0, 0), knee_r=(max(0, wc) * 0.6, 0, 0),
                  sh_l=(-wc * 0.65, 0, 0), sh_r=(wc * 0.65, 0, 0))

        # 4) Default stage visibilities
        in_pry = t < T["vaultOut"]
        in_truck = T["truckIn"] <= t < T["truckOut"]
        in_sub = T["subIn"] <= t < T["subOut"]
        in_torch = T["torchIn"] <= t < T["torchOut"]
        in_glass = T["glassIn"] <= t < T["glassOut"]
        in_vibe = T["vibeIn"] <= t < T["vibeOut"]
        in_ink = T["inkIn"] <= t < T["inkOut"]
        in_skim = T["skimIn"] <= t < T["skimOut"]
        in_pov = T["skimIn"] <= t < wt(170)

        # Subsurface sidewalk & road open cleanly during anchor bolts shot!
        set_vis(sw_front, not in_sub)
        set_vis(road_obj, not in_sub)
        for so in col_sub.objects:
            set_vis(so, in_sub)
        set_vis(floor_glow_r, in_vibe or in_ink)
        set_vis(floor_glow_c, in_skim and t >= T["rfIn"])
        set_tree_vis(truck_root, in_truck)
        for cl in chain_links:
            set_vis(cl, in_truck)
        set_vis(crowbar, t < T["pryEnd"])
        set_vis(torch_body, in_torch)
        set_vis(flame_out, in_torch)
        set_vis(flame_in, in_torch)
        set_vis(heat_pool, in_torch)
        set_tree_vis(relock_root, in_glass)
        set_tree_vis(shock_root, in_vibe)
        set_tree_vis(cash_root, in_ink)
        set_tree_vis(skimmer_obj, in_skim)
        set_vis(card_obj, t >= T["cardIn"] and in_skim)
        set_tree_vis(pov_hand, in_pov)

        # 5) ATM Shell peel, safe door swing, handle jam twist, card bezel jitter!
        pry_k = smooth((t - T["pryStart"]) / max(0.01, T["pryEnd"] - T["pryStart"])) if t >= T["pryStart"] else 0.0
        if t < T["pryEnd"]:
            jig = math.sin(t * 28.0) * 0.035 if t < T["vaultIn"] else 0.0
            front_shell.location = tv((0.0, 0.0, 0.40 + pry_k * 0.28 + max(0, jig)))
            front_shell.rotation_euler = (math.radians(-6.0 * pry_k - 3.5 * abs(jig)), 0, 0)
            set_tree_vis(front_shell, True)
            set_tree_vis(safe_door_piv, pry_k > 0.25)
        elif in_glass or in_vibe or in_ink:
            front_shell.location = tv((0.0, 0.0, 1.35))
            set_tree_vis(front_shell, False)
            set_tree_vis(safe_door_piv, not in_glass)
        else:
            front_shell.location = tv((0.0, 0.0, 0.40))
            front_shell.rotation_euler = (0, 0, 0)
            set_tree_vis(front_shell, True)
            set_tree_vis(safe_door_piv, False)

        # Safe vault door opens for INK PACKS & stays cleanly tucked for relocker reveal!
        if in_ink:
            open_k = smooth((t - T["inkIn"]) / 0.55)
            safe_door_piv.rotation_euler = (0, 0, math.radians(-115.0 * open_k))
        elif in_vibe:
            safe_door_piv.rotation_euler = (0, 0, 0)
        else:
            safe_door_piv.rotation_euler = (0, 0, 0)

        # Safe wheel resistance twist (~18 deg) against jammed pins!
        if t >= T["jamAt"] and in_glass:
            twist = math.sin((t - T["jamAt"]) * 14.0) * math.radians(18.0) * clamp(1.0 - (t - T["jamAt"]) * 0.14)
            wheel_piv.rotation_euler = (0, twist, 0)
        else:
            wheel_piv.rotation_euler = (0, 0, 0)

        # 6) Pickup truck pulling + bumper snapping + chain whip!
        if in_truck:
            pull = smooth((t - T["truckIn"]) / max(0.1, T["snapAt"] - T["truckIn"]))
            snapped = t >= T["snapAt"]
            post_snap = max(0.0, t - T["snapAt"])
            truck_z = 3.8 + pull * 1.15 + (post_snap * 1.65 if snapped else 0.0)
            truck_root.location = tv((0.0, 0.0, truck_z))
            if snapped:
                bumper.location = tv((0.0, 0.52 + math.sin(post_snap * 9) * 0.18, -1.82 - min(1.4, post_snap * 1.6)))
                bumper.rotation_euler = (math.radians(min(45, post_snap * 95)), math.radians(12), math.radians(24))
            else:
                bumper.location = tv((0.0, 0.52, -1.82))
                bumper.rotation_euler = (0, 0, 0)
            p_atm = Vector(tv((0.0, 0.52, 0.34)))
            p_bmp = Vector(tv((0.0, 0.52, truck_z - 1.82 - (min(1.4, post_snap * 1.6) if snapped else 0.0))))
            for i, cl in enumerate(chain_links):
                f = (i + 0.5) / len(chain_links)
                pt = p_atm.lerp(p_bmp, f)
                if snapped:
                    pt.z -= math.sin(f * math.pi) * min(0.55, post_snap * 1.1)
                    pt.x += math.sin(post_snap * 18.0 + f * 7.0) * 0.14
                else:
                    pt.z -= math.sin(f * math.pi) * (0.28 * (1.0 - pull))
                cl.location = pt

        # 7) Crowbar prying right on Frame 0!
        if t < T["pryEnd"]:
            sw = math.sin(t * 16.0) * 0.24
            crowbar.location = tv((-0.26, 1.06, 0.58))
            crowbar.rotation_euler = (math.radians(22) + sw, math.radians(-18), math.radians(16))

        # 8) Cutting torch flame + glow
        if in_torch:
            tk = smooth((t - T["torchIn"]) / max(0.1, T["torchOut"] - T["torchIn"]))
            tx = -0.18 + tk * 0.36
            torch_body.location = tv((tx + 0.18, 1.04, 0.62))
            flame_out.location = tv((tx + 0.04, 1.02, 0.44))
            flame_in.location = tv((tx + 0.02, 1.02, 0.42))
            flick = 0.85 + 0.32 * math.sin(t * 48.0)
            flame_out.scale = (flick, flick, 0.9 + 0.25 * math.cos(t * 52.0))
            heat_pool.location = tv((tx, 1.02, 0.36))
            torch_lt.energy = 65.0 * flick
            torch_obj.location = tv((tx, 1.06, 0.52))
        else:
            torch_lt.energy = 0.0

        # 9) Sparks for Frame 0 crowbar & cutting torch!
        show_sparks = (t < T["pryEnd"]) or in_torch
        for sp, vel, phase in sparks:
            set_vis(sp, show_sparks)
            if show_sparks:
                u = ((t * 2.4 + phase) % 1.0)
                origin = Vector(tv((-0.02, 1.05, 0.44))) if t < T["pryEnd"] else Vector(tv(((-0.18 + smooth((t - T["torchIn"]) / 3.0) * 0.36), 1.02, 0.40)))
                sp.location = origin + Vector((vel.x * u * 0.65, -abs(vel.y) * u * 0.55, vel.z * u * 0.65 - 1.2 * u * u))
                s = max(0.15, 1.0 - u)
                sp.scale = (0.7 * s, 2.0 * s, 0.7 * s)

        # 10) Glass relocker shatter + coil springs shooting 4 pins straight down!
        if in_glass:
            broken = t >= T["glassBreak"]
            set_vis(glass_plate, not broken)
            bt = max(0.0, t - T["glassBreak"])
            for sh, base, vel, rvel in shards:
                set_vis(sh, broken)
                if broken:
                    sh.location = base + Vector((vel.x * bt * 0.7, vel.y * bt * 0.65, vel.z * bt * 0.5 - 1.8 * bt * bt))
                    sh.rotation_euler = (rvel.x * bt, rvel.y * bt, rvel.z * bt)
            pk = smooth((t - T["pinsAt"]) / 0.38) if t >= T["pinsAt"] else 0.0
            for i, (sp, pn) in enumerate(zip(springs, pins)):
                sp.scale = (1.0, 1.0, lerp(1.0, 1.95, pk))
                pn.location.z = lerp(0.05, -0.17, pk)

        # 11) Shock sensor pendulum swing + red alarm bounce!
        if in_vibe:
            swing = math.sin(t * 22.0) * math.radians(58.0)
            shock_needle.rotation_euler = (0, swing, 0)
            alarm_lt.energy = 58.0 * (0.5 + 0.5 * math.sin(t * 16.0))
        elif in_ink:
            alarm_lt.energy = 45.0 * (0.5 + 0.5 * math.sin(t * 12.0))
        else:
            alarm_lt.energy = 0.0

        # 12) Ink packs exploding FLAT comic magenta dye splashes across $100 bills!
        if in_ink:
            ib = max(0.0, t - T["inkBurst"])
            prog = min(ib, 0.42)
            for idx_d, (d, vel) in enumerate(ink_droplets):
                if ib > 0.0:
                    set_vis(d, True)
                    if idx_d < 14:
                        bx = ((idx_d % 4) - 1.5) * 0.16 + math.sin(idx_d * 3.1) * 0.04
                        bz = -0.10 + (idx_d // 4) * 0.08
                        d.location = Vector((bx, -0.22 - (idx_d % 2) * 0.015, bz))
                        sc = clamp(ib * 4.2, 0.25, 1.35)
                        d.scale = (sc * 1.45, sc * 0.22, sc * 1.15)
                    else:
                        d.location = Vector((0.0, -0.20, 0.02)) + Vector((vel.x * prog * 0.72, vel.y * prog * 0.45, vel.z * prog * 0.72))
                        sc = clamp(ib * 4.5, 0.2, 0.85)
                        d.scale = (sc * 1.1, sc * 0.28, sc * 1.1)
                else:
                    set_vis(d, False)

        # 13) Fake skimmer POV slide-on, card jitter & cyan RF vs orange EMI wave arcs!
        if in_skim:
            sk_k = smooth((t - T["skimIn"]) / 1.4)
            skimmer_obj.location = tv((0.30, 1.22, lerp(0.72, 0.49, sk_k)))
            if in_pov:
                pov_hand.location = tv((0.30, 1.18, lerp(0.84, 0.56, sk_k)))
            if t >= T["cardIn"]:
                card_k = smooth((t - T["cardIn"]) / 0.8)
                card_bezel.location = tv((0.30 + math.sin(t * 58.0) * 0.018, 1.22, 0.075))
                card_obj.location = tv((0.30, 1.22, lerp(0.68, 0.48, card_k)))
            else:
                card_bezel.location = tv((0.30, 1.22, 0.075))

        for i, rr in enumerate(rf_rings):
            show_rf = in_skim and t >= T["rfIn"]
            set_vis(rr, show_rf)
            if show_rf:
                u = ((t * 1.65 + i * 0.33) % 1.0)
                sc = 0.55 + u * 2.25
                rr.scale = (sc, sc, sc)
                rr.location = tv((0.30, 1.22, 0.46 + u * 0.25))

        for i, er in enumerate(emi_rings):
            show_emi = in_skim and t >= T["emiIn"]
            set_vis(er, show_emi)
            if show_emi:
                u = ((t * 2.1 + i * 0.33) % 1.0)
                sc = 0.65 + u * 2.75
                er.scale = (sc, sc, sc)
                er.location = tv((0.30, 1.22, 0.48 + u * 0.32))

        # 14) Live character poses & facial acting (Host, Thief, Builder!)
        bob = math.sin(t * 3.4) * 0.015
        host["root"].location = tv((0.92, bob, 0.55))
        thief["root"].location = tv((-0.56, bob * 0.8, 0.65))
        builder["root"].location = tv((-1.05, bob * 0.7, 0.32))

        # Hide builder except on engineering reveal beats; keep host & thief cleanly framed (no clipping!)
        in_hopeless = T["hopelessIn"] <= t < T["inkOut"]
        set_tree_vis(builder["root"], in_sub or (T["vaultIn"] <= t < T["vaultOut"]) or t >= T["loopIn"])
        set_tree_vis(thief["root"], not in_pov and not in_glass and not in_vibe and (t < T["truckOut"] or in_torch or in_ink or in_hopeless))
        # Signature Lockopia single cartoon blue teardrop + beanie follows bowed head during hopeless pivot!
        set_vis(thief_tear, in_hopeless)
        if thief.get("hat_piv") and thief.get("hat_base") is not None:
            hp, hb = thief["hat_piv"], thief["hat_base"]
            if in_hopeless:
                hp.location = (hb.x, hb.y - 0.095, hb.z - 0.068)
                hp.rotation_euler = (math.radians(-22), 0, 0)
            else:
                hp.location = hb
                hp.rotation_euler = (0, 0, 0)
        if in_hopeless:
            td = clamp((t - T["hopelessIn"]) / 1.0)
            thief_tear.location = tv((-0.52, 1.54 - td * 0.04, 0.78))

        nod = math.sin(t * 2.8) * 0.07
        if t < T["pryEnd"]:
            pose_char(thief, sh_r=(math.radians(-68) + math.sin(t * 16) * 0.22, math.radians(-18), 0),
                      el_r=(math.radians(-42), 0, 0), sh_l=(math.radians(-55), math.radians(15), 0),
                      el_l=(math.radians(-50), 0, 0), torso=(math.radians(14), 0, 0),
                      head=(nod, 0, 0), grip_l=0.95, grip_r=1.05)
            pose_char(host, sh_r=(math.radians(-52), math.radians(-20), 0),
                      el_r=(math.radians(-48) + math.sin(t * 4) * 0.14, 0, 0),
                      head=(nod, 0, math.radians(-16)), grip_l=0.35, grip_r=0.45)
            pose_char(builder, head=(nod, 0, 0))
        elif T["vaultIn"] <= t < T["vaultOut"]:
            pose_char(thief, sh_l=(math.radians(-28), math.radians(14), 0),
                      sh_r=(math.radians(-28), math.radians(-14), 0),
                      el_l=(math.radians(-58), 0, 0), el_r=(math.radians(-58), 0, 0),
                      head=(math.radians(-10) + nod, 0, 0), grip_l=0.5, grip_r=0.5)
            pose_char(host, sh_r=(math.radians(-58), math.radians(-16), 0),
                      el_r=(math.radians(-42) + math.sin(t * 4) * 0.12, 0, 0),
                      head=(nod, 0, math.radians(-18)), grip_l=0.3, grip_r=0.5)
            pose_char(builder, sh_r=(math.radians(-62), 0, 0), el_r=(math.radians(-38), 0, 0),
                      head=(nod, 0, math.radians(16)), grip_l=0.4, grip_r=0.75)
        elif in_truck or in_sub:
            pose_char(host, sh_l=(math.radians(-42), math.radians(12), 0), el_l=(math.radians(-52), 0, 0),
                      head=(nod, 0, math.radians(-22)), grip_l=0.45, grip_r=0.35)
            pose_char(builder, sh_r=(math.radians(-60), 0, 0), el_r=(math.radians(-35), 0, 0),
                      head=(nod, 0, math.radians(16)), grip_l=0.4, grip_r=0.7)
            pose_char(thief, sh_r=(math.radians(-35), 0, 0), sh_l=(math.radians(-35), 0, 0),
                      head=(math.radians(14) + nod, 0, 0), grip_l=0.9, grip_r=0.9)
        elif in_hopeless:
            pose_char(thief, sh_l=(math.radians(-12), math.radians(6), 0),
                      sh_r=(math.radians(-12), math.radians(-6), 0),
                      el_l=(math.radians(-22), 0, 0), el_r=(math.radians(-22), 0, 0),
                      torso=(math.radians(18), 0, 0), head=(math.radians(24), 0, 0), grip_l=0.6, grip_r=0.6)
            pose_char(host, sh_l=(math.radians(-22), 0, 0), sh_r=(math.radians(-22), 0, 0), head=(nod, 0, 0))
            pose_char(builder, head=(nod, 0, 0))
        elif in_glass or in_vibe or in_ink:
            pose_char(host, sh_l=(math.radians(-110), math.radians(18), 0),
                      sh_r=(math.radians(-110), math.radians(-18), 0),
                      el_l=(math.radians(-30), 0, 0), el_r=(math.radians(-30), 0, 0),
                      head=(nod, 0, 0), grip_l=0.25, grip_r=0.25)
            pose_char(thief, sh_l=(math.radians(-80), 0, 0), el_l=(math.radians(-90), 0, 0),
                      sh_r=(math.radians(-32), 0, 0), el_r=(math.radians(-45), 0, 0),
                      head=(math.radians(16) + nod, 0, 0), grip_l=0.9, grip_r=0.9)
            pose_char(builder, sh_r=(math.radians(-55), 0, 0), el_r=(math.radians(-45), 0, 0), head=(nod, 0, 0))
        else:
            pose_char(host, sh_r=(math.radians(-70), math.radians(-16), 0),
                      el_r=(math.radians(-35) + math.sin(t * 4) * 0.1, 0, 0),
                      sh_l=(math.radians(-22), math.radians(14), 0), el_l=(math.radians(-60), 0, 0),
                      head=(nod, 0, 0), grip_l=0.35, grip_r=0.45)
            pose_char(thief, sh_l=(math.radians(-20), math.radians(10), 0),
                      sh_r=(math.radians(-20), math.radians(-10), 0),
                      el_l=(math.radians(-35), 0, 0), el_r=(math.radians(-35), 0, 0),
                      head=(nod, 0, 0), grip_l=0.5, grip_r=0.5)
            pose_char(builder, sh_l=(math.radians(-65), math.radians(12), 0), el_l=(math.radians(-40), 0, 0),
                      head=(nod, 0, 0), grip_l=0.5, grip_r=0.4)

    # ── Render Preview or Frame Range ──
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    if args.mode == "preview":
        times = [0.0, 2.5, 9.0, 13.5, 17.5, 21.5, 26.0, 31.0, 35.5, 40.0, 44.0, 45.8, 49.5, 57.5]
        t_total0 = time.perf_counter()
        for idx, tt in enumerate(times):
            t0 = time.perf_counter()
            update_scene(tt)
            scene.frame_set(max(1, int(round(tt * args.fps)) + 1))
            bpy.context.view_layer.update()
            fp = out_dir / f"snap_{idx:02d}_{tt:.1f}s.png"
            scene.render.filepath = str(fp)
            bpy.ops.render.render(write_still=True)
            print(f"[PREVIEW] {idx + 1}/{len(times)} t={tt:.1f}s -> {fp.name} ({time.perf_counter() - t0:.2f}s)", flush=True)
        elapsed = time.perf_counter() - t_total0
        avg = elapsed / len(times)
        total_frames = int(round(TOTAL_DUR * args.fps))
        est_1 = total_frames * avg / 60.0
        print(f"[BENCH] avg={avg:.2f}s/frame | total={total_frames} frames | est_1runner={est_1:.1f}m | est_4runners={est_1/4:.1f}m | est_6runners={est_1/6:.1f}m", flush=True)
    else:
        f_start = max(1, args.start_frame)
        f_end = min(int(round(TOTAL_DUR * args.fps)), args.end_frame)
        t_total0 = time.perf_counter()
        count = 0
        for f in range(f_start, f_end + 1):
            tt = (f - 1) / float(args.fps)
            update_scene(tt)
            scene.frame_set(f)
            bpy.context.view_layer.update()
            fp = out_dir / f"frame_{f:05d}.png"
            scene.render.filepath = str(fp)
            bpy.ops.render.render(write_still=True)
            count += 1
            if count == 1 or count % 25 == 0 or f == f_end:
                el = time.perf_counter() - t_total0
                print(f"[FULL] frame {f}/{f_end} ({count}/{f_end - f_start + 1}) avg={el / count:.2f}s/f", flush=True)


def parse_args():
    argv = sys.argv
    argv = argv[argv.index("--") + 1:] if "--" in argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--mode", choices=["preview", "full"], default="preview")
    p.add_argument("--out", required=True)
    p.add_argument("--fps", type=int, default=30)
    p.add_argument("--samples", type=int, default=8)
    p.add_argument("--width", type=int, default=1080)
    p.add_argument("--height", type=int, default=1920)
    p.add_argument("--start-frame", type=int, default=1)
    p.add_argument("--end-frame", type=int, default=1795)
    return p.parse_args(argv)


if __name__ == "__main__":
    build_scene(parse_args())
