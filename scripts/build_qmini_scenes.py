"""
Blender 4.3 High-Craft Stylized Miniature Q-Scene Builder — ALL 24 Solar Terms.
PURE SCENE MINIATURES ONLY (ZERO characters, ZERO faces, ZERO eyes, ZERO figurines).
Features smooth beveled chunky proportions, Catmull-Clark rounded forms, lush pillowy
foliage/clouds/snow mounds, glossy jelly-water pools, satin ceramic & brushed gold PBR.

Exports:
  - assets/models/01-lichun.glb .. 24-dahan.glb
  - assets/models/SolarTerms_24_QMini_Master.blend
  - assets/models/cycles_qmini_4hero_closeup.png (2x2 hero close-up quality audit)
  - assets/models/cycles_qmini_24sheet.png (6x4 complete catalog sheet)
"""
import math
import os
import bpy
import bmesh
from mathutils import Vector, Matrix, Euler

PROJECT_ROOT = r"C:\Users\ASUS\.gemini\antigravity\scratch\solar-terms-3d"
MODELS_DIR = os.path.join(PROJECT_ROOT, "assets", "models")
BLEND_OUT = os.path.join(MODELS_DIR, "SolarTerms_24_QMini_Master.blend")
HERO_PREVIEW_OUT = os.path.join(MODELS_DIR, "cycles_qmini_4hero_closeup.png")
SHEET_PREVIEW_OUT = os.path.join(MODELS_DIR, "cycles_qmini_24sheet.png")
os.makedirs(MODELS_DIR, exist_ok=True)


# ---------------------------------------------------------------------------
# Clean Scene & Smooth Mesh Utilities (Blender 4.3)
# ---------------------------------------------------------------------------
def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=False)
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for mesh in list(bpy.data.meshes):
        bpy.data.meshes.remove(mesh, do_unlink=True)
    for mat in list(bpy.data.materials):
        bpy.data.materials.remove(mat, do_unlink=True)
    for col in list(bpy.data.collections):
        bpy.data.collections.remove(col)


def make_col(name):
    col = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(col)
    return col


def finish_obj(name, bm, col, mat, loc=None, rot=None, smooth="all", bevel_w=0.0, bevel_seg=3):
    if bevel_w > 0.0 and len(bm.edges) > 0:
        bmesh.ops.bevel(
            bm,
            geom=list(bm.edges),
            offset=bevel_w,
            offset_type="OFFSET",
            segments=bevel_seg,
            profile=0.5,
            affect="EDGES",
            clamp_overlap=True,
        )
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    if smooth == "all":
        for p in mesh.polygons:
            p.use_smooth = True
    elif smooth == "smart":
        for p in mesh.polygons:
            p.use_smooth = abs(p.normal.z) < 0.992
    else:
        for p in mesh.polygons:
            p.use_smooth = False
    obj = bpy.data.objects.new(name, mesh)
    col.objects.link(obj)
    if mat:
        obj.data.materials.append(mat)
    if loc is not None:
        obj.location = Vector(loc)
    if rot is not None:
        obj.rotation_euler = Euler(rot, "XYZ")
    return obj


# ---------------------------------------------------------------------------
# Tactile Q-Miniature Toy-Museum PBR Material Palette
# ---------------------------------------------------------------------------
def pbr(name, rgb, metallic=0.0, rough=0.32, coat=0.0, trans=0.0, ior=1.46, emit=None, emit_s=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*rgb, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Specular IOR Level"].default_value = 0.52
    bsdf.inputs["IOR"].default_value = ior
    bsdf.inputs["Coat Weight"].default_value = coat
    bsdf.inputs["Transmission Weight"].default_value = trans
    if emit and emit_s > 0:
        bsdf.inputs["Emission Color"].default_value = (*emit, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emit_s
    return m


def build_materials():
    return {
        # Plinth & Architectural Ceramics (Soft Matte Clay + Glazed Porcelain)
        "base_slate": pbr("QSlateClay", (0.14, 0.17, 0.22), 0.02, 0.44, coat=0.20),
        "base_warm": pbr("QWarmClay", (0.28, 0.21, 0.16), 0.0, 0.56, coat=0.12),
        "celadon": pbr("QCeladonGlaze", (0.46, 0.68, 0.63), 0.02, 0.16, coat=0.85),
        "celadon_soft": pbr("QSoftCeladon", (0.68, 0.82, 0.78), 0.0, 0.18, coat=0.80),
        "porcelain": pbr("QCreamPorcelain", (0.93, 0.91, 0.86), 0.0, 0.22, coat=0.65),
        "jade_white": pbr("QMuttonJade", (0.90, 0.94, 0.90), 0.0, 0.16, coat=0.75, emit=(0.80, 0.88, 0.84), emit_s=0.14),
        "stone_soft": pbr("QSoftStone", (0.48, 0.52, 0.56), 0.0, 0.52, coat=0.12),
        "rock_cute": pbr("QMountainClay", (0.24, 0.29, 0.36), 0.0, 0.54, coat=0.15),
        "soil_warm": pbr("QSoilClay", (0.32, 0.22, 0.14), 0.0, 0.68),
        # Metals & Lacquer Wood
        "brass": pbr("QSatinBrass", (0.82, 0.66, 0.34), 0.88, 0.24, coat=0.35),
        "gold": pbr("QChampagneGold", (0.94, 0.78, 0.38), 0.94, 0.18, coat=0.45),
        "vermilion": pbr("QLacquerVermilion", (0.76, 0.17, 0.15), 0.02, 0.22, coat=0.75),
        "wood_warm": pbr("QWarmWood", (0.34, 0.19, 0.11), 0.0, 0.40, coat=0.25),
        "wood_dark": pbr("QRosewood", (0.20, 0.11, 0.07), 0.0, 0.34, coat=0.35),
        "bark": pbr("QSoftBark", (0.22, 0.15, 0.11), 0.0, 0.64),
        "terracotta": pbr("QTerracotta", (0.70, 0.32, 0.19), 0.0, 0.54, coat=0.15),
        # Roof Glazes
        "roof_teal": pbr("QRoofTeal", (0.18, 0.36, 0.40), 0.06, 0.18, coat=0.82),
        "roof_gold": pbr("QRoofAmberGold", (0.88, 0.64, 0.20), 0.42, 0.20, coat=0.80),
        "roof_slate": pbr("QRoofInkTile", (0.18, 0.22, 0.28), 0.04, 0.26, coat=0.65),
        # Nature & Botanicals (Lush Pastel-Saturated Tactile Clay)
        "grass_spring": pbr("QSpringGrass", (0.42, 0.72, 0.36), 0.0, 0.48),
        "moss_jade": pbr("QMossJade", (0.24, 0.58, 0.40), 0.0, 0.46),
        "tea_deep": pbr("QTeaEmerald", (0.16, 0.48, 0.32), 0.0, 0.42, coat=0.22),
        "bamboo": pbr("QBambooGreen", (0.30, 0.64, 0.34), 0.0, 0.24, coat=0.55),
        "bamboo_cream": pbr("QBambooCream", (0.76, 0.66, 0.38), 0.0, 0.34, coat=0.35),
        "willow": pbr("QWillowMint", (0.52, 0.80, 0.42), 0.0, 0.44),
        "wheat_gold": pbr("QWheatGold", (0.92, 0.74, 0.26), 0.18, 0.32, emit=(0.94, 0.74, 0.26), emit_s=0.12),
        "petal_pink": pbr("QSakuraPink", (0.96, 0.62, 0.74), 0.0, 0.28, coat=0.45, emit=(0.96, 0.66, 0.76), emit_s=0.14),
        "peony_rose": pbr("QPeonyRose", (0.88, 0.24, 0.48), 0.0, 0.24, coat=0.50, emit=(0.90, 0.28, 0.52), emit_s=0.16),
        "plum_red": pbr("QPlumRuby", (0.86, 0.16, 0.28), 0.0, 0.22, coat=0.55, emit=(0.90, 0.22, 0.34), emit_s=0.20),
        "cherry": pbr("QGlossCherry", (0.84, 0.10, 0.16), 0.0, 0.08, coat=0.95),
        "melon": pbr("QMelonCoral", (0.92, 0.26, 0.30), 0.0, 0.22, coat=0.65),
        "persimmon": pbr("QPersimmonOrange", (0.96, 0.38, 0.10), 0.0, 0.18, coat=0.75, emit=(0.98, 0.42, 0.12), emit_s=0.20),
        "maple": pbr("QMapleVermilion", (0.86, 0.22, 0.14), 0.0, 0.38, emit=(0.88, 0.26, 0.14), emit_s=0.12),
        "ginkgo": pbr("QGinkgoGold", (0.96, 0.74, 0.18), 0.14, 0.28, coat=0.45, emit=(0.98, 0.76, 0.22), emit_s=0.22),
        "wintersweet": pbr("QWintersweet", (0.98, 0.82, 0.22), 0.0, 0.18, coat=0.75, emit=(0.98, 0.84, 0.24), emit_s=0.26),
        "reed_cream": pbr("QReedCream", (0.84, 0.84, 0.76), 0.0, 0.52),
        "pine_winter": pbr("QWinterPine", (0.28, 0.50, 0.50), 0.0, 0.48),
        # Water, Ice, Snow, Clouds & Warm Glow
        "water_jelly": pbr("QJellyTeal", (0.14, 0.62, 0.64), 0.02, 0.07, coat=0.95, trans=0.35, ior=1.33, emit=(0.14, 0.56, 0.60), emit_s=0.16),
        "water_sapphire": pbr("QSapphireWater", (0.12, 0.34, 0.68), 0.02, 0.07, coat=0.95, trans=0.35, ior=1.33, emit=(0.14, 0.38, 0.72), emit_s=0.18),
        "snow": pbr("QPillowSnow", (0.94, 0.97, 1.00), 0.0, 0.50, coat=0.18, emit=(0.76, 0.86, 0.96), emit_s=0.10),
        "ice": pbr("QCrystalIce", (0.72, 0.92, 1.00), 0.04, 0.06, coat=0.95, trans=0.58, ior=1.31, emit=(0.60, 0.86, 1.00), emit_s=0.22),
        "dew": pbr("QPearlDew", (0.88, 0.96, 1.00), 0.02, 0.04, coat=0.98, trans=0.68, ior=1.34, emit=(0.76, 0.90, 1.00), emit_s=0.22),
        "cloud": pbr("QFluffyCloud", (0.92, 0.94, 0.98), 0.0, 0.48, emit=(0.78, 0.84, 0.92), emit_s=0.16),
        "storm_cloud": pbr("QStormCloud", (0.28, 0.32, 0.46), 0.0, 0.52, emit=(0.24, 0.28, 0.44), emit_s=0.14),
        "warm_glow": pbr("QWarmLantern", (1.0, 0.76, 0.36), 0.0, 0.24, emit=(1.0, 0.72, 0.30), emit_s=1.9),
        "firefly": pbr("QFireflyOrb", (0.86, 1.0, 0.42), 0.0, 0.16, emit=(0.86, 1.0, 0.44), emit_s=2.3),
    }


# ---------------------------------------------------------------------------
# Silky-Smooth Q-Miniature Geometry Primitives
# ---------------------------------------------------------------------------
def lathe_smooth(bm, prof, seg=36, z0=0.0, cap_b=True, cap_t=True, ph=0.0):
    rings = []
    for r, z in prof:
        rings.append([
            bm.verts.new((math.cos(i / seg * math.tau + ph) * r, math.sin(i / seg * math.tau + ph) * r, z + z0))
            for i in range(seg)
        ])
    for k in range(len(rings) - 1):
        r0, r1 = rings[k], rings[k + 1]
        for i in range(seg):
            ni = (i + 1) % seg
            bm.faces.new((r0[i], r0[ni], r1[ni], r1[i]))
    if cap_b and prof[0][0] > 1e-4:
        bm.faces.new(list(reversed(rings[0])))
    if cap_t and prof[-1][0] > 1e-4:
        bm.faces.new(rings[-1])
    return rings


def add_rbox(col, M, name, loc, dim, mat_k, rot=(0, 0, 0), bevel=0.025):
    """Smoothly beveled chunky box — never a razor-sharp primitive cube!"""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Diagonal((*dim, 1.0)))
    bw = min(bevel, min(dim) * 0.34)
    return finish_obj(name, bm, col, M[mat_k], loc=loc, rot=rot, smooth="all", bevel_w=bw, bevel_seg=3)


def add_puff(bm, center, rad, scale_xyz=(1, 1, 1), sub=2):
    m = Matrix.Translation(center) @ Matrix.Diagonal((*scale_xyz, 1.0))
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=rad, matrix=m)


def add_q_base(col, M, tag, rim_k="base_slate", waist_k="celadon", trim_k="gold", top_k="grass_spring", water_ring=False, r=0.96):
    """
    Signature Collectible Q-Miniature Rounded Ceramic Diorama Island Base:
    Soft-beveled circular cushion silhouette with celadon glazed waist,
    satin champagne-gold groove ring, plump pillowed terrain/water top,
    and smooth pebble-sculpted floating cushion underside.
    """
    # Smoothly rounded circular porcelain/slate saucer body
    bm = bmesh.new()
    prof = [
        (0.06, -0.34),
        (r * 0.44, -0.31),
        (r * 0.72, -0.24),
        (r * 0.88, -0.15),
        (r * 0.96, -0.06),
        (r * 1.00, 0.00),
        (r * 1.00, 0.07),
        (r * 0.96, 0.115),
        (r * 0.89, 0.125),
        (r * 0.85, 0.095),
    ]
    lathe_smooth(bm, prof, seg=48, cap_b=True, cap_t=True)
    finish_obj(f"{tag}_BaseBody", bm, col, M[rim_k], smooth="all")

    # Glazed waist band around base
    bm_w = bmesh.new()
    lathe_smooth(bm_w, [(r * 0.955, -0.105), (r * 0.985, -0.055), (r * 0.985, -0.005), (r * 0.965, 0.02)], seg=48, cap_b=False, cap_t=False)
    finish_obj(f"{tag}_BaseWaist", bm_w, col, M[waist_k], smooth="all")

    # Satin champagne-gold floating ring collars
    add_q_torus(col, M, f"{tag}_GoldRimT", r * 0.985, 0.017, trim_k, loc=(0, 0, 0.068), segM=56, segm=14)
    add_q_torus(col, M, f"{tag}_GoldRimB", r * 0.935, 0.014, trim_k, loc=(0, 0, -0.115), segM=56, segm=12)

    # Plump pillowed top terrain / glossy water cushion
    bm_t = bmesh.new()
    if water_ring:
        lathe_smooth(bm_t, [(r * 0.88, 0.075), (r * 0.88, 0.105), (r * 0.84, 0.11)], seg=48)
    else:
        lathe_smooth(bm_t, [(r * 0.89, 0.075), (r * 0.88, 0.115), (r * 0.76, 0.145), (r * 0.42, 0.162), (0.04, 0.168)], seg=48)
    finish_obj(f"{tag}_TopCushion", bm_t, col, M[top_k], smooth="all")


def add_q_torus(col, M, name, R, r, mat_k="gold", rot=(0, 0, 0), loc=(0, 0, 0), segM=56, segm=14):
    bm = bmesh.new()
    rings = []
    for i in range(segM):
        th = i / segM * math.tau
        ct, st = math.cos(th), math.sin(th)
        rings.append([
            bm.verts.new(((R + r * math.cos(j / segm * math.tau)) * ct, (R + r * math.cos(j / segm * math.tau)) * st, r * math.sin(j / segm * math.tau)))
            for j in range(segm)
        ])
    for i in range(segM):
        ni = (i + 1) % segM
        for j in range(segm):
            nj = (j + 1) % segm
            bm.faces.new((rings[i][j], rings[ni][j], rings[ni][nj], rings[i][nj]))
    return finish_obj(name, bm, col, M[mat_k], loc=loc, rot=rot, smooth="all")


def add_q_tube(col, M, name, pts_r, mat_k="bark", seg=12):
    bm = bmesh.new()
    rings = []
    for idx, (pt, rad) in enumerate(pts_r):
        pt = Vector(pt)
        if idx == 0:
            tan = (Vector(pts_r[1][0]) - pt).normalized()
        elif idx == len(pts_r) - 1:
            tan = (pt - Vector(pts_r[idx - 1][0])).normalized()
        else:
            tan = (Vector(pts_r[idx + 1][0]) - Vector(pts_r[idx - 1][0])).normalized()
        up = Vector((0, 0, 1)) if abs(tan.z) < 0.92 else Vector((1, 0, 0))
        s = tan.cross(up).normalized()
        b = s.cross(tan).normalized()
        rings.append([bm.verts.new(pt + (s * math.cos(i / seg * math.tau) + b * math.sin(i / seg * math.tau)) * rad) for i in range(seg)])
    for k in range(len(rings) - 1):
        for i in range(seg):
            ni = (i + 1) % seg
            bm.faces.new((rings[k][i], rings[k][ni], rings[k + 1][ni], rings[k + 1][i]))
    # Smooth rounded dome caps at both ends!
    c0 = Vector(pts_r[0][0])
    c1 = Vector(pts_r[-1][0])
    tip0 = bm.verts.new(c0 - (Vector(pts_r[1][0]) - c0).normalized() * (pts_r[0][1] * 0.5))
    tip1 = bm.verts.new(c1 + (c1 - Vector(pts_r[-2][0])).normalized() * (pts_r[-1][1] * 0.6))
    for i in range(seg):
        ni = (i + 1) % seg
        bm.faces.new((rings[0][ni], rings[0][i], tip0))
        bm.faces.new((rings[-1][i], rings[-1][ni], tip1))
    return finish_obj(name, bm, col, M[mat_k], smooth="all")


def add_q_mound(col, M, name, loc, rx, ry, h, mat_k="moss_jade", snow_cap=False):
    """Smooth pillowy stylized hill / snow mound — zero jagged polygons!"""
    bm = bmesh.new()
    prof = []
    for k in range(9):
        t = k / 8.0
        ang = t * (math.pi * 0.5)
        r = math.cos(ang) ** 0.78
        z = math.sin(ang) * h
        prof.append((max(0.01, r), z))
    rings = []
    seg = 28
    for r, z in prof:
        rings.append([
            bm.verts.new((math.cos(i / seg * math.tau) * rx * r, math.sin(i / seg * math.tau) * ry * r, z))
            for i in range(seg)
        ])
    for k in range(len(rings) - 1):
        for i in range(seg):
            ni = (i + 1) % seg
            bm.faces.new((rings[k][i], rings[k][ni], rings[k + 1][ni], rings[k + 1][i]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    finish_obj(name, bm, col, M[mat_k], loc=loc, smooth="all")
    if snow_cap:
        # Draped pillowy snow blanket hugging the upper 48% of the rounded peak with scalloped snow hem
        bm_s = bmesh.new()
        s_rings = []
        seg_s = 28
        for k in range(6):
            u = k / 5.0
            t = 0.44 + u * 0.56
            ang = t * (math.pi * 0.5)
            r_base = (math.cos(ang) ** 0.78) * 1.045
            z_base = math.sin(ang) * h + 0.022
            ring = []
            for i in range(seg_s):
                a = i / seg_s * math.tau
                scallop = -0.045 * h * (1.0 - u) * (0.5 + 0.5 * math.sin(a * 5.0))
                ring.append(bm_s.verts.new((math.cos(a) * rx * max(0.015, r_base), math.sin(a) * ry * max(0.015, r_base), z_base + scallop)))
            s_rings.append(ring)
        for k in range(5):
            for i in range(seg_s):
                ni = (i + 1) % seg_s
                bm_s.faces.new((s_rings[k][i], s_rings[k][ni], s_rings[k + 1][ni], s_rings[k + 1][i]))
        bm_s.faces.new(s_rings[-1])
        bm_s.faces.new(list(reversed(s_rings[0])))
        finish_obj(f"{name}_SnowCap", bm_s, col, M["snow"], loc=loc, smooth="all")


def add_q_pebbles(col, M, name, positions_r, mat_k="stone_soft"):
    bm = bmesh.new()
    for (x, y, z), r in positions_r:
        add_puff(bm, (x, y, z), r, (1.22, 0.96, 0.62), sub=2)
    return finish_obj(name, bm, col, M[mat_k], smooth="all")


def add_q_foliage_puff(col, M, name, center, sc=1.0, mat_k="grass_spring"):
    """Lush, plump multi-sphere designer-toy canopy cluster."""
    bm = bmesh.new()
    cx, cy, cz = center
    offsets = [
        (0.0, 0.0, 0.05, 0.17),
        (-0.12, 0.05, 0.0, 0.13),
        (0.13, 0.04, 0.01, 0.135),
        (0.02, -0.11, -0.01, 0.125),
        (-0.04, 0.12, 0.02, 0.12),
        (0.06, -0.04, 0.12, 0.11),
    ]
    for ox, oy, oz, rad in offsets:
        add_puff(bm, (cx + ox * sc, cy + oy * sc, cz + oz * sc), rad * sc, (1.08, 1.02, 0.86), sub=2)
    return finish_obj(name, bm, col, M[mat_k], smooth="all")


def add_q_cloud(col, M, name, loc, sc=1.0, mat_k="cloud"):
    """Plump, puffy cute stylized cloud pillow."""
    bm = bmesh.new()
    for ox, oy, oz, rad in [
        (-0.18, 0.0, -0.01, 0.095),
        (-0.07, 0.02, 0.05, 0.135),
        (0.07, -0.01, 0.04, 0.125),
        (0.19, 0.0, -0.01, 0.092),
        (0.00, 0.0, -0.03, 0.115),
    ]:
        add_puff(bm, (ox * sc, oy * sc, oz * sc), rad * sc, (1.15, 0.82, 0.78), sub=2)
    return finish_obj(name, bm, col, M[mat_k], loc=loc, smooth="all")


def add_q_pavilion(col, M, tag, center=(0, 0, 0.15), sc=1.0, roof_k="roof_teal", col_k="vermilion", snow_roof=False):
    """Chubby, lovingly rounded Q-miniature Oriental hexagonal pavilion with upturned curled eaves!"""
    cx, cy, cz = center
    # Rounded circular cream-porcelain terrace deck
    bm_d = bmesh.new()
    lathe_smooth(bm_d, [(0.44 * sc, -0.04 * sc), (0.43 * sc, 0.04 * sc), (0.39 * sc, 0.07 * sc)], seg=32, z0=cz)
    finish_obj(f"{tag}_Deck", bm_d, col, M["porcelain"], loc=(cx, cy, 0), smooth="all")

    # 6 Chunky rounded pillars with plump stone drum feet
    for i in range(6):
        a = i / 6 * math.tau
        px, py = cx + math.cos(a) * 0.27 * sc, cy + math.sin(a) * 0.27 * sc
        bm_p = bmesh.new()
        lathe_smooth(bm_p, [(0.046 * sc, 0.06 * sc), (0.042 * sc, 0.10 * sc), (0.032 * sc, 0.12 * sc), (0.030 * sc, 0.44 * sc), (0.040 * sc, 0.46 * sc)], seg=16, z0=cz)
        finish_obj(f"{tag}_Col{i}", bm_p, col, M[col_k], loc=(px, py, 0), smooth="all")

    # Cozy rounded timber lintel ring beam
    add_q_torus(col, M, f"{tag}_Beam", 0.275 * sc, 0.026 * sc, "wood_warm", loc=(cx, cy, cz + 0.44 * sc), segM=32, segm=10)

    # Plump, thick, smoothly curved upturned hexagonal canopy roof (smooth concave flare!)
    bm_r = bmesh.new()
    z0 = cz + 0.44 * sc
    prof_r = [
        (0.28 * sc, -0.02 * sc),
        (0.50 * sc, 0.00 * sc),
        (0.55 * sc, 0.045 * sc),   # cute thick upturned lip!
        (0.51 * sc, 0.085 * sc),
        (0.36 * sc, 0.15 * sc),
        (0.22 * sc, 0.24 * sc),
        (0.11 * sc, 0.34 * sc),
        (0.03 * sc, 0.40 * sc),
    ]
    lathe_smooth(bm_r, prof_r, seg=6, z0=z0)
    finish_obj(f"{tag}_Roof", bm_r, col, M["snow" if snow_roof else roof_k], loc=(cx, cy, 0), smooth="all", bevel_w=0.016 * sc, bevel_seg=2)

    # Gold roof ridge collar & plump golden lotus gourd finial
    add_q_torus(col, M, f"{tag}_EaveGold", 0.51 * sc, 0.014 * sc, "gold", loc=(cx, cy, z0 + 0.05 * sc), segM=6, segm=10)
    bm_f = bmesh.new()
    lathe_smooth(bm_f, [(0.062 * sc, 0.38 * sc), (0.032 * sc, 0.43 * sc), (0.056 * sc, 0.48 * sc), (0.044 * sc, 0.53 * sc), (0.006 * sc, 0.59 * sc)], seg=20, z0=z0)
    finish_obj(f"{tag}_Finial", bm_f, col, M["gold"], loc=(cx, cy, 0), smooth="all")


def add_q_bridge(col, M, tag, p0, p1, arch_h=0.22, width=0.20, mat_k="porcelain", rail_k="wood_warm"):
    """Plump rounded stone arch bridge with cute curved railings & end posts."""
    v0, v1 = Vector(p0), Vector(p1)
    dv = v1 - v0
    side = Vector((-dv.y, dv.x, 0)).normalized() * (width * 0.5)
    bm = bmesh.new()
    prev = None
    for s in range(17):
        u = s / 16.0
        c = v0.lerp(v1, u)
        c.z += math.sin(u * math.pi) * arch_h
        ring = [
            bm.verts.new(c - side),
            bm.verts.new(c + side),
            bm.verts.new(c + side + Vector((0, 0, 0.058))),
            bm.verts.new(c - side + Vector((0, 0, 0.058))),
        ]
        if prev:
            for j in range(4):
                nj = (j + 1) % 4
                bm.faces.new((prev[j], prev[nj], ring[nj], ring[j]))
        prev = ring
    finish_obj(f"{tag}_Deck", bm, col, M[mat_k], smooth="all", bevel_w=0.014, bevel_seg=2)

    # Twin curved arched handrail tubes + cute rounded finial posts
    for sgn in (-1, 1):
        pts = []
        for s in range(9):
            u = s / 8.0
            c = v0.lerp(v1, u) + side * (sgn * 0.88)
            c.z += math.sin(u * math.pi) * arch_h + 0.105
            pts.append((c, 0.014))
        add_q_tube(col, M, f"{tag}_Rail{sgn}", pts, rail_k, 10)
        for u in (0.06, 0.5, 0.94):
            pc = v0.lerp(v1, u) + side * (sgn * 0.88)
            pc.z += math.sin(u * math.pi) * arch_h + 0.04
            add_q_tube(col, M, f"{tag}_Post{sgn}_{int(u*10)}", [(pc, 0.016), (pc + Vector((0, 0, 0.085)), 0.016)], rail_k, 8)


def add_q_boat(col, M, tag, loc=(0, 0, 0.11), rot_z=0.0, sc=1.0, has_awning=True, snow_awning=False):
    """Chubby, adorable rounded wooden Jiangnan boat with curved bamboo awning & warm bow lantern (zero human figure!)."""
    bm = bmesh.new()
    prof_pts = [(-0.32, 0.02, 0.10), (-0.20, 0.125, 0.065), (0.0, 0.145, 0.055), (0.20, 0.125, 0.065), (0.32, 0.02, 0.11)]
    rings = []
    for x, w, zt in prof_pts:
        rings.append([
            bm.verts.new((x * sc, -w * sc, zt * sc)),
            bm.verts.new((x * sc, -w * 0.65 * sc, 0.0)),
            bm.verts.new((x * sc, w * 0.65 * sc, 0.0)),
            bm.verts.new((x * sc, w * sc, zt * sc)),
        ])
    for k in range(len(rings) - 1):
        for j in range(4):
            nj = (j + 1) % 4
            bm.faces.new((rings[k][j], rings[k][nj], rings[k + 1][nj], rings[k + 1][j]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    finish_obj(f"{tag}_Hull", bm, col, M["wood_warm"], loc=loc, rot=(0, 0, rot_z), smooth="all", bevel_w=0.015 * sc, bevel_seg=2)

    if has_awning:
        bm_a = bmesh.new()
        add_puff(bm_a, (0.0, 0.0, 0.11 * sc), 0.135 * sc, (1.32, 0.92, 0.72), sub=3)
        finish_obj(f"{tag}_Awning", bm_a, col, M["snow" if snow_awning else "bamboo_cream"], loc=loc, rot=(0, 0, rot_z), smooth="all")

    # Warm glowing tiny bow lantern orb
    bm_l = bmesh.new()
    ca, sa = math.cos(rot_z), math.sin(rot_z)
    lx = loc[0] + ca * 0.25 * sc
    ly = loc[1] + sa * 0.25 * sc
    add_puff(bm_l, (lx, ly, loc[2] + 0.13 * sc), 0.038 * sc, (1, 1, 1.15), sub=2)
    finish_obj(f"{tag}_BowLantern", bm_l, col, M["warm_glow"], smooth="all")


def add_q_blossom(col, M, name, center, sc=0.072, mat_k="petal_pink", cnt=5, core_k="gold"):
    """Plump five-petal flower cushion with golden pearl center."""
    bm = bmesh.new()
    c = Vector(center)
    for i in range(cnt):
        a = i / cnt * math.tau
        dv = Vector((math.cos(a), math.sin(a), 0.28)).normalized()
        mr = dv.to_track_quat("Z", "Y").to_matrix().to_4x4()
        ms = Matrix.Diagonal((sc * 0.65, sc * 0.36, sc * 0.92, 1.0))
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0, matrix=Matrix.Translation(c + dv * (sc * 0.46)) @ mr @ ms)
    finish_obj(name, bm, col, M[mat_k], smooth="all")
    bm_c = bmesh.new()
    add_puff(bm_c, c + Vector((0, 0, sc * 0.18)), sc * 0.30, sub=2)
    finish_obj(f"{name}_Core", bm_c, col, M[core_k], smooth="all")


def add_q_lotus(col, M, tag, center=(0, 0, 0.12), sc=1.0, mat_k="petal_pink"):
    """Plump, sculptural multi-layered cupped Q-lotus / peony flower."""
    cx, cy, cz = center
    rings = [
        (8, 0.40 * sc, 0.155 * sc, math.radians(22), 0.0, 0.0, 0.11 * sc),
        (8, 0.33 * sc, 0.135 * sc, math.radians(46), 0.025 * sc, math.pi / 8, 0.12 * sc),
        (6, 0.24 * sc, 0.105 * sc, math.radians(66), 0.045 * sc, 0.2, 0.10 * sc),
    ]
    for ri, (cnt, L, W, tilt, zb, ph, lift) in enumerate(rings):
        bm = bmesh.new()
        for pi in range(cnt):
            zr = pi / cnt * math.tau + ph
            grid = []
            for ui in range(7):
                u = ui / 6.0
                hw = W * (math.sin(u * math.pi) ** 0.65) * (1.0 - 0.15 * u)
                row = []
                for vi in range(5):
                    v = vi / 4.0 * 2.0 - 1.0
                    cup = (1.0 - v * v) * 0.055 * sc * math.sin(u * math.pi)
                    xl, yl, zl = u * L, v * hw, math.sin(u * math.pi * 0.85) * lift - cup
                    xr = xl * math.cos(tilt) - zl * math.sin(tilt)
                    zr2 = xl * math.sin(tilt) + zl * math.cos(tilt)
                    row.append(bm.verts.new((cx + xr * math.cos(zr) - yl * math.sin(zr), cy + xr * math.sin(zr) + yl * math.cos(zr), cz + zb + zr2)))
                grid.append(row)
            for ui in range(6):
                for vi in range(4):
                    bm.faces.new((grid[ui][vi], grid[ui + 1][vi], grid[ui + 1][vi + 1], grid[ui][vi + 1]))
        ret = bmesh.ops.extrude_face_region(bm, geom=bm.faces[:])
        bmesh.ops.translate(bm, verts=[g for g in ret["geom"] if isinstance(g, bmesh.types.BMVert)], vec=Vector((0, 0, -0.022 * sc)))
        finish_obj(f"{tag}_Ring{ri}", bm, col, M[mat_k], smooth="all")

    bm_h = bmesh.new()
    lathe_smooth(bm_h, [(0.04 * sc, 0.0), (0.095 * sc, 0.10 * sc), (0.125 * sc, 0.17 * sc), (0.09 * sc, 0.20 * sc)], seg=24, z0=cz)
    finish_obj(f"{tag}_Heart", bm_h, col, M["gold"], loc=(cx, cy, 0), smooth="all")


def add_q_leaf_pad(col, M, name, loc, rad=0.28, rot_z=0.0, mat_k="moss_jade", dew=True):
    bm = bmesh.new()
    seg = 28
    c = bm.verts.new((0, 0, -0.02))
    out = [bm.verts.new((math.cos(i / seg * math.tau) * rad * (0.62 if i == 0 else 1.0), math.sin(i / seg * math.tau) * rad * (0.62 if i == 0 else 1.0), 0.024 + 0.020 * math.sin(i / seg * math.tau * 5))) for i in range(seg)]
    for i in range(seg):
        bm.faces.new((c, out[i], out[(i + 1) % seg]))
    ret = bmesh.ops.extrude_face_region(bm, geom=bm.faces[:])
    bmesh.ops.translate(bm, verts=[g for g in ret["geom"] if isinstance(g, bmesh.types.BMVert)], vec=Vector((0, 0, -0.020)))
    finish_obj(name, bm, col, M[mat_k], loc=loc, rot=(0, 0, rot_z), smooth="all")
    if dew:
        bm_d = bmesh.new()
        add_puff(bm_d, (loc[0] + rad * 0.14, loc[1] - rad * 0.08, loc[2] + 0.045), rad * 0.16, (1.05, 1.05, 0.88), sub=3)
        finish_obj(f"{name}_Dew", bm_d, col, M["dew"], smooth="all")


def add_q_lantern(col, M, tag, loc=(0, 0, 0.26), sc=1.0, roof_k="vermilion"):
    """Plump, glowing cozy Oriental hexagonal silk palace lantern with smooth beveled ribs."""
    lx, ly, lz = loc
    bm_b = bmesh.new()
    lathe_smooth(bm_b, [(0.24 * sc, 0), (0.20 * sc, 0.08 * sc), (0.23 * sc, 0.13 * sc)], seg=24, z0=lz)
    finish_obj(f"{tag}_LanBase", bm_b, col, M["wood_dark"], loc=(lx, ly, 0), smooth="all")

    bm_c = bmesh.new()
    lathe_smooth(bm_c, [(0.19 * sc, 0.12 * sc), (0.25 * sc, 0.28 * sc), (0.25 * sc, 0.42 * sc), (0.20 * sc, 0.56 * sc)], seg=12, z0=lz)
    finish_obj(f"{tag}_LanCore", bm_c, col, M["warm_glow"], loc=(lx, ly, 0), smooth="all")

    for i in range(6):
        a = i / 6 * math.tau
        ca, sa = math.cos(a), math.sin(a)
        add_q_tube(col, M, f"{tag}_Rib{i}", [
            ((lx + ca * 0.20 * sc, ly + sa * 0.20 * sc, lz + 0.11 * sc), 0.018 * sc),
            ((lx + ca * 0.26 * sc, ly + sa * 0.26 * sc, lz + 0.34 * sc), 0.018 * sc),
            ((lx + ca * 0.21 * sc, ly + sa * 0.21 * sc, lz + 0.56 * sc), 0.018 * sc),
        ], "wood_dark", 8)

    bm_r = bmesh.new()
    lathe_smooth(bm_r, [(0.21 * sc, 0.54 * sc), (0.39 * sc, 0.59 * sc), (0.36 * sc, 0.64 * sc), (0.20 * sc, 0.74 * sc), (0.07 * sc, 0.84 * sc), (0.02 * sc, 0.88 * sc)], seg=6, z0=lz)
    finish_obj(f"{tag}_LanRoof", bm_r, col, M[roof_k], loc=(lx, ly, 0), smooth="all", bevel_w=0.015 * sc, bevel_seg=2)

    bm_f = bmesh.new()
    lathe_smooth(bm_f, [(0.065 * sc, 0.86 * sc), (0.03 * sc, 0.91 * sc), (0.052 * sc, 0.96 * sc), (0.008 * sc, 1.05 * sc)], seg=16, z0=lz)
    finish_obj(f"{tag}_LanCrown", bm_f, col, M["gold"], loc=(lx, ly, 0), smooth="all")


def add_q_wheat(col, M, tag, base, lean=(0.14, 0.04), h=0.68, mat_k="wheat_gold"):
    bx, by, bz = base
    lx, ly = lean
    pts = [((bx, by, bz), 0.016), ((bx + lx * 0.4, by + ly * 0.4, bz + h * 0.48), 0.013), ((bx + lx * 0.9, by + ly * 0.9, bz + h * 0.85), 0.010), ((bx + lx * 1.2, by + ly * 1.2, bz + h), 0.006)]
    add_q_tube(col, M, f"{tag}_Stem", pts, mat_k, 8)
    bm = bmesh.new()
    p0, p1 = Vector(pts[2][0]), Vector(pts[3][0])
    for i in range(6):
        u = i / 5.0
        add_puff(bm, p0.lerp(p1, u), 0.034 * (1.0 - 0.3 * abs(u - 0.4)), (0.85, 0.85, 1.45), sub=2)
    finish_obj(f"{tag}_Ear", bm, col, M[mat_k], smooth="all")


def add_q_ice_crystal(col, M, name, loc, h=0.30, r=0.065, rot=(0, 0, 0)):
    bm = bmesh.new()
    lathe_smooth(bm, [(r, 0.0), (r * 0.88, h * 0.72), (0.008, h)], seg=6)
    return finish_obj(name, bm, col, M["ice"], loc=loc, rot=rot, smooth="all", bevel_w=0.010, bevel_seg=2)


# ---------------------------------------------------------------------------
# ALL 24 HIGH-CRAFT Q-MINIATURE SCENE BUILDERS (PURE SCENES, ZERO CHARACTERS)
# ---------------------------------------------------------------------------
def build_01_lichun(M):
    c = make_col("01_Lichun")
    add_q_base(c, M, "Q01", waist_k="celadon_soft", top_k="water_jelly", water_ring=True)
    # Soft glossy thawing ice cushions over spring stream
    for i, (ix, iy, ir, rz) in enumerate([(-0.38, 0.22, 0.26, 0.2), (0.36, 0.26, 0.22, 1.0), (-0.30, -0.34, 0.22, 0.8)]):
        bm = bmesh.new()
        lathe_smooth(bm, [(ir, 0.09), (ir * 0.96, 0.14), (ir * 0.82, 0.155)], seg=12)
        finish_obj(f"Q01_IcePad{i}", bm, c, M["ice"], loc=(ix, iy, 0), rot=(0, 0, rz), smooth="all")
    add_q_mound(c, M, "Q01_MossBank", (0.38, 0.20, 0.09), 0.32, 0.28, 0.20, "grass_spring")
    add_q_bridge(c, M, "Q01_Bridge", (-0.42, -0.06, 0.10), (0.32, 0.04, 0.10), arch_h=0.20)
    add_q_tube(c, M, "Q01_JasmineBough", [((0.40, 0.22, 0.20), 0.055), ((0.44, 0.14, 0.46), 0.042), ((0.22, 0.02, 0.74), 0.028), ((-0.08, -0.06, 0.90), 0.016)], "bark")
    for i, p in enumerate([(0.40, 0.14, 0.48), (0.28, 0.04, 0.68), (0.10, -0.02, 0.82), (-0.06, -0.06, 0.90), (0.34, 0.22, 0.58)]):
        add_q_blossom(c, M, f"Q01_Flower{i}", p, 0.072, "wintersweet" if i % 2 == 0 else "willow", 5)
    add_q_torus(c, M, "Q01_SunArch", 0.76, 0.016, "gold", rot=(math.radians(78), math.radians(12), 0.25), loc=(0, 0, 0.52))
    add_q_pebbles(c, M, "Q01_Pebbles", [((-0.44, -0.14, 0.12), 0.06), ((-0.52, -0.04, 0.11), 0.045), ((0.22, -0.30, 0.11), 0.05)])
    return c


def build_02_yushui(M):
    c = make_col("02_Yushui")
    add_q_base(c, M, "Q02", waist_k="celadon_soft", top_k="water_jelly", water_ring=True)
    for i, rr in enumerate([0.22, 0.40, 0.58]):
        add_q_torus(c, M, f"Q02_Ripple{i}", rr, 0.011, "dew", loc=(0.04, -0.04, 0.115))
    add_q_leaf_pad(c, M, "Q02_Leaf0", (-0.30, 0.20, 0.30), 0.38, 0.5, "celadon", dew=True)
    add_q_leaf_pad(c, M, "Q02_Leaf1", (0.32, -0.16, 0.24), 0.34, -1.2, "moss_jade", dew=True)
    add_q_leaf_pad(c, M, "Q02_Leaf2", (-0.12, -0.34, 0.18), 0.28, 2.2, "celadon_soft", dew=True)
    for i, (tx, ty, tz) in enumerate([(-0.30, 0.20, 0.30), (0.32, -0.16, 0.24), (-0.12, -0.34, 0.18)]):
        add_q_tube(c, M, f"Q02_Stem{i}", [((tx * 0.45, ty * 0.45, 0.10), 0.028), ((tx, ty, tz - 0.01), 0.018)], "moss_jade", 10)
    # Plump crystal teardrop raindrops suspended mid-air + tiny fluffy rain cloud
    add_q_cloud(c, M, "Q02_RainCloud", (0.04, 0.06, 1.06), 1.05, "cloud")
    for i, (dx, dy, dz, sc) in enumerate([(0.02, 0.04, 0.72, 1.25), (-0.24, 0.22, 0.58, 1.0), (0.28, -0.10, 0.54, 1.1), (0.14, 0.22, 0.86, 0.9), (-0.10, -0.24, 0.48, 0.95)]):
        bm = bmesh.new()
        lathe_smooth(bm, [(0.004, 0.13 * sc), (0.032 * sc, 0.07 * sc), (0.056 * sc, 0.02 * sc), (0.046 * sc, -0.02 * sc), (0.004, -0.036 * sc)], seg=20)
        finish_obj(f"Q02_Drop{i}", bm, c, M["dew"], loc=(dx, dy, dz), smooth="all")
    return c


def build_03_jingzhe(M):
    c = make_col("03_Jingzhe")
    add_q_base(c, M, "Q03", rim_k="base_warm", waist_k="soil_warm", top_k="grass_spring")
    add_q_mound(c, M, "Q03_Hill", (-0.18, 0.06, 0.12), 0.52, 0.44, 0.26, "grass_spring")
    # Plump glossy bamboo shoots popping out of spring hill
    for i, (bx, by, bh) in enumerate([(-0.32, -0.12, 0.42), (-0.14, -0.24, 0.32), (-0.42, 0.08, 0.28)]):
        bm = bmesh.new()
        lathe_smooth(bm, [(0.095, 0.18), (0.085, 0.18 + bh * 0.45), (0.042, 0.18 + bh * 0.85), (0.008, 0.18 + bh)], seg=16)
        finish_obj(f"Q03_Shoot{i}", bm, c, M["willow"], loc=(bx, by, 0), smooth="all")
    # Lush peach tree with puffy sakura canopy
    add_q_tube(c, M, "Q03_PeachTrunk", [((0.36, 0.18, 0.14), 0.058), ((0.40, 0.08, 0.48), 0.042), ((0.22, -0.04, 0.72), 0.028)], "bark")
    add_q_foliage_puff(c, M, "Q03_PeachPuff", (0.28, 0.02, 0.72), 1.15, "petal_pink")
    # Cozy puffy storm cloud & chunky golden thunderbolt prism
    add_q_cloud(c, M, "Q03_StormCloud", (-0.10, 0.08, 1.06), 1.40, "storm_cloud")
    add_q_tube(c, M, "Q03_Bolt", [((-0.06, 0.08, 0.96), 0.032), ((-0.16, 0.08, 0.76), 0.026), ((0.04, 0.08, 0.66), 0.024), ((-0.06, 0.08, 0.44), 0.012)], "warm_glow", 10)
    # Warm golden glowing earth-awakening pearls along base waist
    for i, a in enumerate([0.3, 1.2, -0.5, -1.5, 2.3]):
        bm = bmesh.new()
        add_puff(bm, (math.cos(a) * 0.94, math.sin(a) * 0.94, -0.04), 0.042, sub=2)
        finish_obj(f"Q03_Spark{i}", bm, c, M["warm_glow"], smooth="all")
    return c


def build_04_chunfen(M):
    c = make_col("04_Chunfen")
    add_q_base(c, M, "Q04", waist_k="petal_pink", top_k="water_jelly", water_ring=True)
    # Chubby sculpted lotus pedestal + iconic silky white-jade Vernal Equinox Egg
    bm_p = bmesh.new()
    lathe_smooth(bm_p, [(0.38, 0.10), (0.34, 0.18), (0.24, 0.24), (0.30, 0.30), (0.26, 0.32)], seg=36)
    finish_obj("Q04_Pedestal", bm_p, c, M["porcelain"], smooth="all")
    bm_egg = bmesh.new()
    prof = [(max(0.004, math.sin(i / 20 * math.pi) * 0.24 * (1.0 - 0.18 * math.cos(i / 20 * math.pi))), 0.32 + (1.0 - math.cos(i / 20 * math.pi)) * 0.31) for i in range(21)]
    lathe_smooth(bm_egg, prof, seg=36, cap_b=False, cap_t=False)
    finish_obj("Q04_JadeEgg", bm_egg, c, M["jade_white"], smooth="all")
    add_q_torus(c, M, "Q04_RingA", 0.66, 0.020, "gold", rot=(math.pi / 2, 0, 0), loc=(0, 0, 0.65))
    add_q_torus(c, M, "Q04_RingB", 0.58, 0.016, "brass", rot=(math.radians(72), 0, math.pi / 2), loc=(0, 0, 0.65))
    for side in (-1, 1):
        add_q_tube(c, M, f"Q04_Twig{side}", [((side * 0.56, 0.10, 0.11), 0.042), ((side * 0.64, 0.04, 0.44), 0.030), ((side * 0.50, -0.06, 0.72), 0.018)], "bark")
        add_q_blossom(c, M, f"Q04_BlmA{side}", (side * 0.62, 0.04, 0.48), 0.078, "petal_pink")
        add_q_blossom(c, M, f"Q04_BlmB{side}", (side * 0.50, -0.06, 0.72), 0.072, "petal_pink")
    return c


def build_05_qingming(M):
    c = make_col("05_Qingming")
    add_q_base(c, M, "Q05", waist_k="celadon", top_k="water_jelly", water_ring=True)
    add_q_mound(c, M, "Q05_BankL", (-0.56, 0.10, 0.09), 0.28, 0.34, 0.16, "grass_spring")
    add_q_mound(c, M, "Q05_BankR", (0.52, 0.16, 0.09), 0.32, 0.36, 0.18, "grass_spring")
    add_q_bridge(c, M, "Q05_Bridge", (-0.56, 0.04, 0.13), (0.52, 0.04, 0.13), arch_h=0.30, width=0.22)
    add_q_boat(c, M, "Q05_Boat", loc=(-0.12, -0.40, 0.11), rot_z=0.20, sc=0.92, has_awning=False)
    # Adorable miniature open vermilion oiled-paper umbrella resting on the boat!
    bm_um = bmesh.new()
    lathe_smooth(bm_um, [(0.19, 0.28), (0.14, 0.34), (0.06, 0.37), (0.01, 0.38)], seg=16)
    finish_obj("Q05_Umbrella", bm_um, c, M["vermilion"], loc=(-0.10, -0.38, 0.0), rot=(0.18, -0.14, 0), smooth="all")
    add_q_tube(c, M, "Q05_UmHandle", [((-0.10, -0.38, 0.14), 0.012), ((-0.08, -0.36, 0.36), 0.010)], "bamboo_cream", 8)
    # Lush Q-style weeping willow with pillowy mint-green canopy & soft hanging willow ribbons
    add_q_tube(c, M, "Q05_WillowTrunk", [((0.48, 0.28, 0.18), 0.062), ((0.44, 0.20, 0.56), 0.046), ((0.26, 0.12, 0.84), 0.032)], "bark")
    add_q_foliage_puff(c, M, "Q05_WillowCrown", (0.28, 0.14, 0.86), 1.35, "willow")
    for i in range(6):
        a = i / 6 * math.tau
        ox, oy = 0.28 + math.cos(a) * 0.22, 0.14 + math.sin(a) * 0.22
        add_q_tube(c, M, f"Q05_Vine{i}", [
            ((ox, oy, 0.80), 0.016),
            ((ox + 0.05, oy - 0.03, 0.64), 0.014),
            ((ox + 0.09, oy - 0.05, 0.46), 0.011),
            ((ox + 0.11, oy - 0.06, 0.34), 0.007),
        ], "willow", 8)
    return c


def build_06_guyu(M):
    c = make_col("06_Guyu")
    add_q_base(c, M, "Q06", waist_k="moss_jade", top_k="tea_deep")
    # 4 Plump pillowy concentric stepped emerald tea-mountain cushions
    for ti, (rad, z0, z1, ox, oy) in enumerate([
        (0.84, 0.10, 0.24, 0.0, 0.0),
        (0.68, 0.22, 0.36, -0.03, 0.02),
        (0.52, 0.34, 0.48, 0.02, -0.02),
        (0.36, 0.46, 0.58, 0.0, 0.0),
    ]):
        bm = bmesh.new()
        lathe_smooth(bm, [(rad, z0), (rad * 1.01, (z0 + z1) * 0.5), (rad * 0.94, z1), (rad * 0.78, z1 + 0.018)], seg=36)
        finish_obj(f"Q06_TeaTerrace{ti}", bm, c, M["tea_deep" if ti % 2 == 0 else "grass_spring"], loc=(ox, oy, 0), smooth="all")
    add_q_lotus(c, M, "Q06_Peony", center=(0, 0, 0.60), sc=1.15, mat_k="peony_rose")
    add_q_cloud(c, M, "Q06_MistCloud", (-0.42, 0.30, 0.92), 0.85, "cloud")
    for i, p in enumerate([(-0.44, -0.22, 0.82), (0.44, 0.18, 0.90), (0.30, -0.34, 0.74)]):
        bm = bmesh.new()
        add_puff(bm, p, 0.044, (1, 1, 1.25), sub=2)
        finish_obj(f"Q06_Dew{i}", bm, c, M["dew"], smooth="all")
    return c


def build_07_lixia(M):
    c = make_col("07_Lixia")
    add_q_base(c, M, "Q07", waist_k="celadon", top_k="grass_spring")
    # Plump glossy Ru-celadon porcelain footed bowl overflowing with juicy green plums & glossy ruby cherries
    bm_b = bmesh.new()
    lathe_smooth(bm_b, [(0.26, 0.12), (0.22, 0.18), (0.46, 0.28), (0.52, 0.40), (0.48, 0.43), (0.43, 0.30), (0.20, 0.24)], seg=40)
    finish_obj("Q07_Bowl", bm_b, c, M["celadon_soft"], loc=(0.12, -0.10, 0), smooth="all")
    for i, (fp, fr, mk) in enumerate([
        ((-0.02, -0.04, 0.40), 0.115, "willow"),
        ((0.24, -0.02, 0.41), 0.120, "moss_jade"),
        ((0.12, -0.24, 0.40), 0.112, "willow"),
        ((-0.12, -0.20, 0.42), 0.078, "cherry"),
        ((0.36, -0.16, 0.43), 0.080, "cherry"),
        ((0.14, -0.08, 0.53), 0.082, "cherry"),
        ((0.04, 0.08, 0.42), 0.075, "cherry"),
    ]):
        bm = bmesh.new()
        add_puff(bm, fp, fr, sub=3)
        finish_obj(f"Q07_Fruit{i}", bm, c, M[mk], smooth="all")
    add_q_pavilion(c, M, "Q07_BambooPav", center=(-0.28, 0.30, 0.14), sc=0.72, roof_k="bamboo", col_k="bamboo_cream")
    return c


def build_08_xiaoman(M):
    c = make_col("08_Xiaoman")
    add_q_base(c, M, "Q08", waist_k="moss_jade", top_k="water_jelly", water_ring=True)
    for ti, (z0, z1, rad) in enumerate([(0.10, 0.22, 0.56), (0.20, 0.32, 0.42)]):
        bm = bmesh.new()
        lathe_smooth(bm, [(rad, z0), (rad * 0.98, z1), (rad * 0.85, z1 + 0.02)], seg=28)
        finish_obj(f"Q08_Paddy{ti}", bm, c, M["grass_spring" if ti == 0 else "moss_jade"], loc=(-0.26, 0.16, 0), smooth="all")
    # Chunky cozy Q-miniature wooden irrigation waterwheel
    wc = Vector((0.28, -0.06, 0.48))
    add_q_torus(c, M, "Q08_RimA", 0.34, 0.028, "wood_warm", rot=(math.pi / 2, 0, 0), loc=(wc.x, wc.y - 0.07, wc.z))
    add_q_torus(c, M, "Q08_RimB", 0.34, 0.028, "wood_warm", rot=(math.pi / 2, 0, 0), loc=(wc.x, wc.y + 0.07, wc.z))
    for i in range(8):
        a = i / 8 * math.tau
        po = Vector((wc.x + math.cos(a) * 0.35, wc.y, wc.z + math.sin(a) * 0.35))
        add_q_tube(c, M, f"Q08_Spoke{i}", [(wc, 0.016), (po, 0.014)], "bamboo_cream", 8)
        add_rbox(c, M, f"Q08_Paddle{i}", po, (0.075, 0.17, 0.042), "wood_dark", rot=(0, -a, 0), bevel=0.012)
    add_q_tube(c, M, "Q08_Axle", [((wc.x, wc.y - 0.20, wc.z), 0.036), ((wc.x, wc.y + 0.20, wc.z), 0.036)], "gold", 12)
    add_q_tube(c, M, "Q08_LegL", [((wc.x - 0.18, wc.y - 0.17, 0.10), 0.028), ((wc.x, wc.y - 0.17, wc.z), 0.024)], "wood_dark", 10)
    add_q_tube(c, M, "Q08_LegR", [((wc.x + 0.18, wc.y - 0.17, 0.10), 0.028), ((wc.x, wc.y - 0.17, wc.z), 0.024)], "wood_dark", 10)
    for i, (wx, wy) in enumerate([(-0.44, 0.22), (-0.30, 0.34), (-0.18, 0.14), (-0.50, 0.04), (-0.34, -0.18)]):
        add_q_wheat(c, M, f"Q08_Wheat{i}", (wx, wy, 0.30 if i < 3 else 0.12), lean=(0.10, -0.05), h=0.58, mat_k="willow" if i % 2 == 0 else "wheat_gold")
    return c


def build_09_mangzhong(M):
    c = make_col("09_Mangzhong")
    add_q_base(c, M, "Q09", waist_k="brass", trim_k="gold", top_k="base_warm")
    # Chubby carved stone courtyard table + glossy celadon Song wine ewer & white-jade cups
    bm_t = bmesh.new()
    lathe_smooth(bm_t, [(0.26, 0.12), (0.20, 0.28), (0.38, 0.33), (0.38, 0.39), (0.34, 0.41)], seg=32)
    finish_obj("Q09_Table", bm_t, c, M["stone_soft"], loc=(-0.18, -0.08, 0), smooth="all")
    bm_ew = bmesh.new()
    lathe_smooth(bm_ew, [(0.10, 0.40), (0.17, 0.52), (0.15, 0.64), (0.072, 0.72), (0.088, 0.80), (0.052, 0.84)], seg=32)
    finish_obj("Q09_Ewer", bm_ew, c, M["celadon"], loc=(-0.20, -0.08, 0), smooth="all")
    add_q_tube(c, M, "Q09_Spout", [((-0.06, -0.08, 0.56), 0.028), ((0.03, -0.08, 0.68), 0.018), ((0.08, -0.08, 0.78), 0.013)], "celadon", 10)
    add_q_tube(c, M, "Q09_Handle", [((-0.32, -0.08, 0.74), 0.018), ((-0.42, -0.08, 0.64), 0.018), ((-0.36, -0.08, 0.50), 0.018)], "celadon", 10)
    for ci, (cx, cy) in enumerate([(0.00, -0.22), (-0.12, -0.28)]):
        bm_cp = bmesh.new()
        lathe_smooth(bm_cp, [(0.042, 0.40), (0.062, 0.48), (0.054, 0.48), (0.032, 0.42)], seg=20)
        finish_obj(f"Q09_Cup{ci}", bm_cp, c, M["jade_white"], loc=(cx, cy, 0), smooth="all")
    for i in range(8):
        a = -0.7 + i * 0.30
        r = 0.46 + (i % 2) * 0.14
        add_q_wheat(c, M, f"Q09_Wheat{i}", (math.cos(a) * r + 0.14, math.sin(a) * r + 0.08, 0.12), lean=(0.14, 0.06), h=0.72 + (i % 3) * 0.10)
    return c


def build_10_xiazhi(M):
    c = make_col("10_Xiazhi")
    add_q_base(c, M, "Q10", waist_k="celadon", top_k="water_jelly", water_ring=True)
    add_q_lotus(c, M, "Q10_Lotus", center=(0, -0.06, 0.14), sc=1.06, mat_k="petal_pink")
    add_q_leaf_pad(c, M, "Q10_Leaf0", (-0.48, -0.24, 0.13), 0.27, 0.4)
    add_q_leaf_pad(c, M, "Q10_Leaf1", (0.46, -0.26, 0.14), 0.26, -0.7)
    add_q_leaf_pad(c, M, "Q10_Leaf2", (-0.40, 0.34, 0.13), 0.23, 2.0)
    # Chunky satin-brass Summer Solstice Sundial
    dl = Vector((0, 0.26, 0.80))
    dr = Euler((math.radians(52), 0, 0), "XYZ")
    for side in (-1, 1):
        add_q_tube(c, M, f"Q10_Arm{side}", [((side * 0.30, 0.26, 0.12), 0.032), ((side * 0.38, 0.26, 0.46), 0.025), ((side * 0.36, 0.26, 0.80), 0.020)], "brass")
    bm_sd = bmesh.new()
    lathe_smooth(bm_sd, [(0.31, -0.026), (0.35, -0.014), (0.35, 0.014), (0.31, 0.026)], seg=44)
    finish_obj("Q10_Dial", bm_sd, c, M["brass"], loc=dl, rot=dr, smooth="all")
    add_q_torus(c, M, "Q10_Rim", 0.365, 0.020, "gold", rot=dr, loc=dl)
    bm_tk = bmesh.new()
    for ti in range(12):
        ta = ti / 12 * math.tau
        tl = 0.068 if ti % 3 == 0 else 0.044
        rm = 0.275 - tl * 0.5
        bmesh.ops.create_cube(bm_tk, size=1.0, matrix=Matrix.Translation((math.cos(ta) * rm, math.sin(ta) * rm, 0.026)) @ Matrix.Rotation(ta, 4, "Z") @ Matrix.Diagonal((tl, 0.015 if ti % 3 == 0 else 0.010, 0.012, 1.0)))
    finish_obj("Q10_Ticks", bm_tk, c, M["gold"], loc=dl, rot=dr, smooth="all", bevel_w=0.003, bevel_seg=2)
    bm_gn = bmesh.new()
    lathe_smooth(bm_gn, [(0.008, -0.24), (0.022, 0), (0.006, 0.36)], seg=16)
    finish_obj("Q10_Gnomon", bm_gn, c, M["gold"], loc=dl, rot=dr, smooth="all")
    return c


def build_11_xiaoshu(M):
    c = make_col("11_Xiaoshu")
    add_q_base(c, M, "Q11", waist_k="bamboo", top_k="moss_jade")
    # Plump glossy jade bamboo culms with cute gold rings
    for bi, (bx, by, bh, lean) in enumerate([(-0.46, 0.24, 1.02, 0.12), (-0.28, 0.38, 0.90, 0.06), (-0.54, 0.02, 0.82, 0.16), (0.44, 0.28, 0.94, -0.12)]):
        for k in range(4):
            z0 = 0.12 + k * (bh / 4)
            z1 = z0 + bh / 4
            x0, x1 = bx + lean * (k / 4), bx + lean * ((k + 1) / 4)
            add_q_tube(c, M, f"Q11_Bam{bi}_{k}", [((x0, by, z0), 0.040), ((x1, by, z1), 0.038)], "bamboo", 12)
            add_q_torus(c, M, f"Q11_Node{bi}_{k}", 0.044, 0.010, "bamboo_cream", loc=(x1, by, z1), segM=20, segm=8)
    # Adorable chunky carved stone garden lantern with warm candle glow
    bm_sl = bmesh.new()
    lathe_smooth(bm_sl, [(0.20, 0.12), (0.16, 0.20), (0.095, 0.24), (0.095, 0.44), (0.20, 0.48), (0.20, 0.53)], seg=24)
    finish_obj("Q11_LanternFoot", bm_sl, c, M["stone_soft"], loc=(-0.06, 0.06, 0), smooth="all")
    bm_sc = bmesh.new()
    lathe_smooth(bm_sc, [(0.135, 0.52), (0.145, 0.68)], seg=16)
    finish_obj("Q11_LanternCore", bm_sc, c, M["warm_glow"], loc=(-0.06, 0.06, 0), smooth="all")
    bm_sr = bmesh.new()
    lathe_smooth(bm_sr, [(0.28, 0.67), (0.26, 0.72), (0.15, 0.80), (0.04, 0.86), (0.01, 0.89)], seg=6)
    finish_obj("Q11_LanternCap", bm_sr, c, M["stone_soft"], loc=(-0.06, 0.06, 0), smooth="all", bevel_w=0.015, bevel_seg=2)
    # Cute round cream silk fan resting beside lantern
    bm_fan = bmesh.new()
    lathe_smooth(bm_fan, [(0.23, -0.014), (0.23, 0.014)], seg=36)
    finish_obj("Q11_SilkFan", bm_fan, c, M["porcelain"], loc=(0.26, -0.22, 0.32), rot=(math.radians(66), math.radians(-18), 0.4), smooth="all")
    add_q_torus(c, M, "Q11_FanRim", 0.235, 0.016, "wood_warm", rot=(math.radians(66), math.radians(-18), 0.4), loc=(0.26, -0.22, 0.32))
    # Glowing plump firefly orbs
    for fi, fp in enumerate([(0.14, 0.10, 0.80), (-0.24, -0.18, 0.68), (0.34, -0.04, 0.90), (-0.10, 0.34, 0.96), (0.08, -0.34, 0.56)]):
        bm_ff = bmesh.new()
        add_puff(bm_ff, fp, 0.032, sub=2)
        finish_obj(f"Q11_Firefly{fi}", bm_ff, c, M["firefly"], smooth="all")
    return c


def build_12_dashu(M):
    c = make_col("12_Dashu")
    add_q_base(c, M, "Q12", rim_k="wood_dark", waist_k="wood_warm", top_k="wood_warm")
    # Chubby translucent chilled crystal-glass ice bowl
    bm_gl = bmesh.new()
    lathe_smooth(bm_gl, [(0.36, 0.13), (0.54, 0.26), (0.58, 0.42), (0.53, 0.43), (0.47, 0.28), (0.32, 0.19)], seg=40)
    finish_obj("Q12_IceBowl", bm_gl, c, M["ice"], smooth="all")
    # Rounded glossy ice cubes
    for i, (ix, iy, iz, rx, ry) in enumerate([(-0.18, 0.12, 0.32, 0.3, 0.4), (0.16, 0.14, 0.33, -0.4, 0.2), (0.04, -0.18, 0.31, 0.2, -0.5), (-0.14, -0.14, 0.34, 0.5, 0.1)]):
        add_rbox(c, M, f"Q12_IceCube{i}", (ix, iy, iz), (0.15, 0.15, 0.15), "ice", rot=(rx, ry, i), bevel=0.032)
    # Plump rounded watermelon slice cushions + emerald rind arcs!
    for wi, (wx, wy, wz, rz) in enumerate([(-0.04, 0.04, 0.44, 0.3), (0.20, -0.08, 0.40, -0.8)]):
        bm_w = bmesh.new()
        # Rounded half-moon melon slice
        seg = 16
        f_verts = [bm_w.verts.new((math.cos(i / seg * math.pi) * 0.22, -0.045, math.sin(i / seg * math.pi) * 0.22 - 0.04)) for i in range(seg + 1)]
        b_verts = [bm_w.verts.new((math.cos(i / seg * math.pi) * 0.22, 0.045, math.sin(i / seg * math.pi) * 0.22 - 0.04)) for i in range(seg + 1)]
        bm_w.faces.new(f_verts)
        bm_w.faces.new(list(reversed(b_verts)))
        for i in range(seg):
            bm_w.faces.new((f_verts[i], b_verts[i], b_verts[i + 1], f_verts[i + 1]))
        bm_w.faces.new((f_verts[-1], b_verts[-1], b_verts[0], f_verts[0]))
        finish_obj(f"Q12_Melon{wi}", bm_w, c, M["melon"], loc=(wx, wy, wz), rot=(0.15, -0.1, rz), smooth="all", bevel_w=0.014, bevel_seg=2)
    add_q_cloud(c, M, "Q12_CloudA", (-0.14, 0.22, 0.98), 1.35, "cloud")
    add_q_cloud(c, M, "Q12_CloudB", (0.26, 0.14, 0.88), 0.95, "gold")
    return c


def build_13_liqiu(M):
    c = make_col("13_Liqiu")
    add_q_base(c, M, "Q13", waist_k="brass", top_k="water_jelly", water_ring=True)
    for i, rr in enumerate([0.16, 0.30, 0.44]):
        add_q_torus(c, M, f"Q13_Ripple{i}", rr, 0.010, "gold", loc=(-0.10, -0.18, 0.115))
    # Rounded whitewashed garden wall with cozy tiled coping
    add_rbox(c, M, "Q13_Wall", (0.0, 0.36, 0.42), (1.02, 0.13, 0.58), "porcelain", bevel=0.024)
    add_rbox(c, M, "Q13_Roof", (0.0, 0.36, 0.74), (1.14, 0.24, 0.10), "roof_teal", bevel=0.028)
    # Lush Q-style autumn golden tree with plump canopy
    add_q_tube(c, M, "Q13_Trunk", [((0.44, 0.16, 0.11), 0.062), ((0.40, 0.06, 0.52), 0.048), ((0.20, -0.04, 0.80), 0.030)], "bark")
    add_q_foliage_puff(c, M, "Q13_GoldCanopy", (0.24, -0.02, 0.84), 1.35, "ginkgo")
    # Oversized plump golden ginkgo leaf hovering over mirror ripples ("一叶知秋")
    bm_lf = bmesh.new()
    seg = 14
    sv = bm_lf.verts.new((0, 0, 0))
    arc = [bm_lf.verts.new((math.cos(-0.95 + i / seg * 1.9) * 0.26, math.sin(-0.95 + i / seg * 1.9) * 0.26, 0.025 * math.sin(i / seg * math.pi * 2))) for i in range(seg + 1)]
    for i in range(seg):
        bm_lf.faces.new((sv, arc[i], arc[i + 1]))
    ret = bmesh.ops.extrude_face_region(bm_lf, geom=bm_lf.faces[:])
    bmesh.ops.translate(bm_lf, verts=[g for g in ret["geom"] if isinstance(g, bmesh.types.BMVert)], vec=Vector((0, 0, -0.024)))
    finish_obj("Q13_HeroLeaf", bm_lf, c, M["gold"], loc=(-0.12, -0.20, 0.44), rot=(0.35, -0.22, 0.6), smooth="all", bevel_w=0.008, bevel_seg=2)
    return c


def build_14_chushu(M):
    c = make_col("14_Chushu")
    add_q_base(c, M, "Q14", waist_k="water_sapphire", top_k="water_sapphire", water_ring=True)
    for i, (sx, sz) in enumerate([(-0.54, 0.24), (-0.42, 0.18), (-0.30, 0.13)]):
        add_rbox(c, M, f"Q14_Pier{i}", (sx, 0.18, sz), (0.24, 0.42, 0.10), "stone_soft", bevel=0.022)
    add_q_boat(c, M, "Q14_Boat", loc=(-0.06, 0.06, 0.115), rot_z=-0.28, sc=1.02, has_awning=True)
    # 3 Warm glowing plump lotus river lanterns drifting downstream
    for li, (lx, ly, sc) in enumerate([(0.34, -0.26, 0.42), (0.12, -0.40, 0.34), (0.48, 0.06, 0.36)]):
        add_q_lotus(c, M, f"Q14_Lantern{li}", center=(lx, ly, 0.115), sc=sc, mat_k="warm_glow")
    add_q_cloud(c, M, "Q14_CloudA", (-0.18, 0.18, 0.96), 1.35, "cloud")
    add_q_cloud(c, M, "Q14_CloudB", (0.28, 0.24, 0.84), 0.95, "cloud")
    return c


def build_15_bailu(M):
    c = make_col("15_Bailu")
    add_q_base(c, M, "Q15", waist_k="celadon_soft", top_k="celadon_soft", water_ring=True)
    # Plump curving silver reed stalks + fluffy cream reed plumes + glossy diamond dew spheres
    for ri, (b0, ln, h) in enumerate([
        ((-0.48, 0.16, 0.11), (0.30, -0.10), 0.88),
        ((-0.34, 0.30, 0.11), (0.34, -0.18), 0.96),
        ((-0.54, -0.06, 0.11), (0.26, 0.08), 0.76),
        ((0.48, 0.22, 0.11), (-0.32, -0.14), 0.92),
        ((0.36, 0.32, 0.11), (-0.28, -0.22), 0.82),
        ((0.52, -0.02, 0.11), (-0.24, 0.06), 0.72),
    ]):
        bx, by, bz = b0
        lx, ly = ln
        pts = [((bx, by, bz), 0.020), ((bx + lx * 0.4, by + ly * 0.4, bz + h * 0.55), 0.015), ((bx + lx * 0.95, by + ly * 0.95, bz + h * 0.92), 0.011), ((bx + lx * 1.25, by + ly * 1.25, bz + h * 0.86), 0.007)]
        add_q_tube(c, M, f"Q15_Reed{ri}", pts, "reed_cream", 8)
        tip = Vector(pts[3][0])
        bm_p = bmesh.new()
        add_puff(bm_p, tip, 0.062, (1.4, 0.75, 0.75), sub=2)
        finish_obj(f"Q15_Plume{ri}", bm_p, c, M["snow"], smooth="all")
        bm_d = bmesh.new()
        add_puff(bm_d, tip + Vector((0, 0, -0.06)), 0.048 if ri < 2 else 0.036, sub=3)
        finish_obj(f"Q15_Dew{ri}", bm_d, c, M["dew"], smooth="all")
    bm_h = bmesh.new()
    add_puff(bm_h, (0, -0.06, 0.36), 0.165, sub=4)
    finish_obj("Q15_HeroDew", bm_h, c, M["dew"], smooth="all")
    add_q_torus(c, M, "Q15_Ripple", 0.32, 0.011, "dew", loc=(0, -0.06, 0.115))
    return c


def build_16_qiufen(M):
    c = make_col("16_Qiufen")
    add_q_base(c, M, "Q16", waist_k="brass", trim_k="gold", top_k="base_warm")
    bm_rb = bmesh.new()
    lathe_smooth(bm_rb, [(0.62, 0.10), (0.58, 0.17), (0.48, 0.21), (0.42, 0.23)], seg=36)
    finish_obj("Q16_WoodBase", bm_rb, c, M["wood_dark"], smooth="all")
    cz = 0.74
    for i in range(4):
        a = i / 4 * math.tau + math.pi / 4
        ca, sa = math.cos(a), math.sin(a)
        add_q_tube(c, M, f"Q16_Arm{i}", [((ca * 0.44, sa * 0.44, 0.20), 0.034), ((ca * 0.62, sa * 0.62, 0.42), 0.026), ((ca * 0.64, sa * 0.64, cz), 0.020)], "brass")
    add_q_torus(c, M, "Q16_Horizon", 0.64, 0.026, "brass", loc=(0, 0, cz))
    add_q_torus(c, M, "Q16_Meridian", 0.58, 0.022, "gold", rot=(math.pi / 2, 0, 0), loc=(0, 0, cz))
    add_q_torus(c, M, "Q16_Polar", 0.53, 0.018, "brass", rot=(math.pi / 2, 0, math.pi / 2), loc=(0, 0, cz))
    erot = Euler((math.radians(23.5), math.radians(14), 0), "XYZ")
    add_q_torus(c, M, "Q16_Ecliptic", 0.69, 0.020, "gold", rot=erot, loc=(0, 0, cz))
    bm_n = bmesh.new()
    rm = erot.to_matrix()
    for i in range(24):
        a = i / 24 * math.tau
        wp = rm @ Vector((math.cos(a) * 0.69, math.sin(a) * 0.69, 0)) + Vector((0, 0, cz))
        add_puff(bm_n, wp, 0.030 if i % 6 == 0 else 0.018, sub=2)
    finish_obj("Q16_Nodes", bm_n, c, M["gold"], smooth="all")
    bm_bi = bmesh.new()
    lathe_smooth(bm_bi, [(0.085, -0.04), (0.11, -0.056), (0.27, -0.056), (0.31, -0.024), (0.31, 0.024), (0.27, 0.056), (0.11, 0.056), (0.085, 0.04), (0.085, -0.04)], seg=48, cap_b=False, cap_t=False)
    finish_obj("Q16_JadeBi", bm_bi, c, M["jade_white"], loc=(0, 0, cz), rot=(math.radians(80), 0, math.radians(15)), smooth="all")
    add_q_tube(c, M, "Q16_OsmBranch", [((0.52, -0.26, 0.14), 0.042), ((0.68, -0.18, 0.40), 0.030), ((0.76, -0.02, 0.66), 0.020), ((0.66, 0.16, 0.90), 0.012)], "bark")
    for gi, gp in enumerate([(0.68, -0.14, 0.42), (0.76, -0.02, 0.62), (0.72, 0.08, 0.78), (0.64, 0.18, 0.90)]):
        add_q_blossom(c, M, f"Q16_Osm{gi}", gp, 0.072, "ginkgo", 6)
    return c


def build_17_hanlu(M):
    c = make_col("17_Hanlu")
    add_q_base(c, M, "Q17", waist_k="maple", top_k="base_warm")
    add_q_mound(c, M, "Q17_Hill", (0.0, 0.06, 0.10), 0.66, 0.58, 0.56, "rock_cute")
    for si in range(6):
        t = si / 5.0
        a = -0.8 + t * 1.4
        r = 0.60 - t * 0.22
        add_rbox(c, M, f"Q17_Step{si}", (math.cos(a) * r, math.sin(a) * r - 0.04, 0.16 + t * 0.36), (0.16, 0.11, 0.055), "porcelain", rot=(0, 0, a), bevel=0.016)
    add_q_pavilion(c, M, "Q17_SummitPav", center=(0.0, 0.04, 0.58), sc=0.62, roof_k="vermilion", col_k="wood_dark")
    add_q_tube(c, M, "Q17_MapleTrunk", [((-0.44, -0.22, 0.14), 0.054), ((-0.50, -0.10, 0.48), 0.038), ((-0.38, 0.06, 0.72), 0.026)], "bark")
    add_q_foliage_puff(c, M, "Q17_MapleCrown", (-0.42, 0.02, 0.72), 1.25, "maple")
    for ki, kp in enumerate([(0.36, -0.32, 0.22), (0.24, -0.40, 0.20), (0.46, -0.20, 0.23)]):
        add_q_blossom(c, M, f"Q17_Mum{ki}", kp, 0.075, "ginkgo", 7)
    return c


def build_18_shuangjiang(M):
    c = make_col("18_Shuangjiang")
    add_q_base(c, M, "Q18", waist_k="persimmon", top_k="base_slate")
    add_q_mound(c, M, "Q18_Rock", (-0.20, 0.16, 0.10), 0.46, 0.38, 0.30, "rock_cute", snow_cap=True)
    add_q_tube(c, M, "Q18_Trunk", [((-0.24, 0.16, 0.28), 0.074), ((-0.18, 0.06, 0.60), 0.056), ((0.06, -0.06, 0.84), 0.038), ((0.36, -0.14, 0.94), 0.024)], "bark")
    add_q_tube(c, M, "Q18_BoughL", [((-0.14, 0.04, 0.64), 0.040), ((-0.42, -0.14, 0.80), 0.024), ((-0.54, -0.20, 0.86), 0.016)], "bark")
    # Plump glossy Q-miniature persimmons with cute green leaf caps & pillowy white frost hats!
    for pi, (px, py, pz, pr) in enumerate([
        (0.08, -0.06, 0.76, 0.125), (0.34, -0.14, 0.86, 0.115),
        (-0.36, -0.12, 0.72, 0.112), (-0.50, -0.20, 0.78, 0.100),
        (0.20, 0.10, 0.82, 0.105), (-0.14, -0.18, 0.62, 0.104),
    ]):
        bm_p = bmesh.new()
        add_puff(bm_p, (px, py, pz), pr, (1.12, 1.12, 0.86), sub=3)
        finish_obj(f"Q18_Persimmon{pi}", bm_p, c, M["persimmon"], smooth="all")
        bm_f = bmesh.new()
        add_puff(bm_f, (px, py, pz + pr * 0.66), pr * 0.62, (1.0, 1.0, 0.42), sub=2)
        finish_obj(f"Q18_Frost{pi}", bm_f, c, M["snow"], smooth="all")
    add_q_ice_crystal(c, M, "Q18_IceA", (0.44, -0.22, 0.12), 0.28, 0.058, (0.12, -0.18, 0.4))
    add_q_ice_crystal(c, M, "Q18_IceB", (0.52, -0.10, 0.12), 0.20, 0.044, (-0.1, -0.22, 1.1))
    return c


def build_19_lidong(M):
    c = make_col("19_Lidong")
    add_q_base(c, M, "Q19", waist_k="terracotta", top_k="water_jelly", water_ring=True)
    add_rbox(c, M, "Q19_Porch", (-0.14, 0.10, 0.15), (0.90, 0.76, 0.11), "wood_warm", bevel=0.028)
    # Chubby Cozy Clay Stove (红泥小火炉) + glowing embers + plump celadon teapot & cups!
    bm_st = bmesh.new()
    lathe_smooth(bm_st, [(0.22, 0.20), (0.27, 0.30), (0.25, 0.42), (0.19, 0.43), (0.19, 0.36)], seg=32)
    finish_obj("Q19_Stove", bm_st, c, M["terracotta"], loc=(-0.14, 0.08, 0), smooth="all")
    bm_em = bmesh.new()
    add_puff(bm_em, (-0.14, 0.08, 0.40), 0.16, (1.0, 1.0, 0.36), sub=2)
    finish_obj("Q19_Embers", bm_em, c, M["warm_glow"], smooth="all")
    bm_tp = bmesh.new()
    lathe_smooth(bm_tp, [(0.12, 0.44), (0.20, 0.54), (0.18, 0.64), (0.10, 0.69), (0.115, 0.72), (0.04, 0.78)], seg=32)
    finish_obj("Q19_Teapot", bm_tp, c, M["celadon"], loc=(-0.14, 0.08, 0), smooth="all")
    add_q_tube(c, M, "Q19_Spout", [((0.04, 0.08, 0.56), 0.028), ((0.14, 0.08, 0.66), 0.018)], "celadon", 10)
    add_q_tube(c, M, "Q19_Handle", [((-0.32, 0.08, 0.64), 0.020), ((-0.40, 0.08, 0.56), 0.020), ((-0.32, 0.08, 0.48), 0.020)], "celadon", 10)
    for ci, (cx, cy) in enumerate([(0.14, -0.14), (-0.02, -0.22)]):
        bm_c = bmesh.new()
        lathe_smooth(bm_c, [(0.044, 0.20), (0.064, 0.28), (0.056, 0.28), (0.036, 0.22)], seg=20)
        finish_obj(f"Q19_Cup{ci}", bm_c, c, M["jade_white"], loc=(cx, cy, 0), smooth="all")
    for ii, (ix, iy, ir) in enumerate([(0.44, -0.18, 0.21), (0.48, 0.14, 0.19), (0.30, -0.40, 0.17)]):
        bm_i = bmesh.new()
        lathe_smooth(bm_i, [(ir, 0.095), (ir * 0.94, 0.135), (ir * 0.80, 0.145)], seg=12)
        finish_obj(f"Q19_Ice{ii}", bm_i, c, M["ice"], loc=(ix, iy, 0), rot=(0, 0, ii * 0.8), smooth="all")
    return c


def build_20_xiaoxue(M):
    c = make_col("20_Xiaoxue")
    add_q_base(c, M, "Q20", waist_k="roof_slate", top_k="snow")
    add_rbox(c, M, "Q20_Wall", (0.0, 0.24, 0.48), (1.04, 0.14, 0.70), "porcelain", bevel=0.026)
    add_rbox(c, M, "Q20_Roof", (0.0, 0.24, 0.86), (1.16, 0.26, 0.10), "roof_slate", bevel=0.030)
    add_rbox(c, M, "Q20_SnowCap", (0.0, 0.24, 0.93), (1.12, 0.24, 0.07), "snow", bevel=0.030)
    bm_gl = bmesh.new()
    lathe_smooth(bm_gl, [(0.25, -0.085), (0.25, 0.085)], seg=36)
    finish_obj("Q20_WindowGlow", bm_gl, c, M["warm_glow"], loc=(0.0, 0.24, 0.48), rot=(math.pi / 2, 0, 0), smooth="all")
    add_q_torus(c, M, "Q20_WinRim", 0.26, 0.028, "wood_dark", rot=(math.pi / 2, 0, 0), loc=(0.0, 0.24, 0.48))
    for li in range(4):
        add_rbox(c, M, f"Q20_Lat{li}", (0.0, 0.155, 0.48), (0.48, 0.026, 0.024), "wood_dark", rot=(0, li / 4 * math.pi, 0), bevel=0.006)
    add_q_tube(c, M, "Q20_Plum", [((-0.48, -0.26, 0.12), 0.052), ((-0.38, -0.18, 0.46), 0.038), ((-0.14, -0.16, 0.70), 0.024), ((0.18, -0.14, 0.80), 0.015)], "bark")
    for bi, bp in enumerate([(-0.34, -0.18, 0.50), (-0.16, -0.16, 0.70), (0.04, -0.14, 0.76), (0.18, -0.14, 0.80)]):
        add_q_blossom(c, M, f"Q20_Bud{bi}", bp, 0.064, "plum_red", 5)
    return c


def build_21_daxue(M):
    c = make_col("21_Daxue")
    add_q_base(c, M, "Q21", waist_k="ice", top_k="water_jelly", water_ring=True)
    # Twin plush snow-blanketed rounded mountain peaks flanking icy jade canyon river!
    add_q_mound(c, M, "Q21_PeakL", (-0.44, 0.10, 0.10), 0.40, 0.44, 0.62, "rock_cute", snow_cap=True)
    add_q_mound(c, M, "Q21_PeakR", (0.46, 0.16, 0.10), 0.38, 0.42, 0.64, "rock_cute", snow_cap=True)
    add_q_pavilion(c, M, "Q21_CliffPav", center=(0.45, 0.15, 0.72), sc=0.44, roof_k="snow", col_k="vermilion", snow_roof=True)
    # Pillowy snow-laden Q-miniature pine curving out from left snow cliff
    add_q_tube(c, M, "Q21_Pine", [((-0.38, 0.06, 0.56), 0.044), ((-0.26, 0.02, 0.82), 0.030), ((-0.12, 0.00, 0.90), 0.018)], "bark")
    add_q_foliage_puff(c, M, "Q21_PineGreen", (-0.22, 0.02, 0.86), 0.96, "pine_winter")
    add_q_foliage_puff(c, M, "Q21_PineSnow", (-0.22, 0.02, 0.93), 0.98, "snow")
    # Cozy snow-awning boat drifting in frozen canyon with warm bow lantern (zero human character!)
    add_q_boat(c, M, "Q21_SnowBoat", loc=(0.02, -0.18, 0.115), rot_z=0.16, sc=0.95, has_awning=True, snow_awning=True)
    add_q_ice_crystal(c, M, "Q21_IceA", (-0.26, -0.42, 0.10), 0.22, 0.048, (0.14, 0.16, 0.3))
    add_q_ice_crystal(c, M, "Q21_IceB", (0.32, -0.36, 0.10), 0.18, 0.042, (-0.12, -0.14, 1.2))
    return c


def build_22_dongzhi(M):
    c = make_col("22_Dongzhi")
    add_q_base(c, M, "Q22", waist_k="vermilion", trim_k="gold", top_k="snow")
    # Three-tier rounded Imperial White-Jade Celestial Altar (圜丘坛)
    for ti, (rad, z0, z1) in enumerate([(0.76, 0.10, 0.20), (0.56, 0.19, 0.29), (0.38, 0.28, 0.38)]):
        bm = bmesh.new()
        lathe_smooth(bm, [(rad, z0), (rad, z1 - 0.02), (rad * 0.94, z1)], seg=40)
        finish_obj(f"Q22_Altar{ti}", bm, c, M["jade_white"], smooth="all")
    for i in range(12):
        a = i / 12 * math.tau
        bm = bmesh.new()
        lathe_smooth(bm, [(0.026, 0.19), (0.024, 0.29), (0.034, 0.32), (0.012, 0.34)], seg=12)
        finish_obj(f"Q22_Post{i}", bm, c, M["porcelain"], loc=(math.cos(a) * 0.70, math.sin(a) * 0.70, 0), smooth="all")
    # Sculpted rounded Brass & Gold Winter Solstice Gnomon (圭表台)
    add_rbox(c, M, "Q22_GuiRule", (0.06, 0.0, 0.42), (0.52, 0.12, 0.075), "brass", bevel=0.018)
    add_rbox(c, M, "Q22_BiaoPillar", (-0.16, 0.0, 0.70), (0.08, 0.08, 0.62), "gold", bevel=0.020)
    add_q_tube(c, M, "Q22_PlumTree", [((-0.52, -0.20, 0.18), 0.058), ((-0.54, 0.02, 0.50), 0.044), ((-0.34, 0.22, 0.82), 0.028), ((0.06, 0.26, 1.04), 0.016)], "bark")
    for pi, pp in enumerate([(-0.48, 0.08, 0.58), (-0.34, 0.22, 0.82), (-0.12, 0.26, 0.96), (0.08, 0.26, 1.04)]):
        add_q_blossom(c, M, f"Q22_Plum{pi}", pp, 0.078, "plum_red", 5)
    return c


def build_23_xiaohan(M):
    c = make_col("23_Xiaohan")
    add_q_base(c, M, "Q23", waist_k="ice", top_k="snow")
    add_q_pavilion(c, M, "Q23_SnowPav", center=(-0.14, 0.14, 0.15), sc=0.84, roof_k="snow", col_k="vermilion", snow_roof=True)
    for i in range(6):
        a = i / 6 * math.tau
        ix, iy = -0.14 + math.cos(a) * 0.42, 0.14 + math.sin(a) * 0.42
        add_q_ice_crystal(c, M, f"Q23_Icicle{i}", (ix, iy, 0.56), 0.22 + (i % 2) * 0.06, 0.032, (math.pi, 0, 0))
    add_q_tube(c, M, "Q23_WintersweetTree", [((0.46, -0.24, 0.13), 0.056), ((0.52, -0.10, 0.46), 0.042), ((0.36, 0.08, 0.74), 0.026), ((0.14, 0.18, 0.94), 0.015)], "bark")
    for wi, wp in enumerate([(0.50, -0.10, 0.50), (0.42, 0.00, 0.68), (0.30, 0.10, 0.82), (0.14, 0.18, 0.94), (0.44, -0.18, 0.36)]):
        add_q_blossom(c, M, f"Q23_Flower{wi}", wp, 0.076, "wintersweet", 5, core_k="vermilion")
    add_q_ice_crystal(c, M, "Q23_Spire", (0.42, 0.28, 0.13), 0.36, 0.074, (-0.12, -0.15, 0.5))
    return c


def build_24_dahan(M):
    c = make_col("24_Dahan")
    add_q_base(c, M, "Q24", waist_k="vermilion", trim_k="gold", top_k="snow")
    add_rbox(c, M, "Q24_PalaceWall", (0.0, 0.34, 0.44), (1.06, 0.15, 0.64), "vermilion", bevel=0.026)
    add_rbox(c, M, "Q24_GoldTiles", (0.0, 0.34, 0.80), (1.18, 0.26, 0.11), "roof_gold", bevel=0.032)
    add_rbox(c, M, "Q24_WallSnow", (0.0, 0.34, 0.88), (1.12, 0.24, 0.08), "snow", bevel=0.032)
    for ti, (rad, z0, z1) in enumerate([(0.54, 0.12, 0.20), (0.40, 0.20, 0.28)]):
        bm = bmesh.new()
        lathe_smooth(bm, [(rad, z0), (rad * 0.95, z1)], seg=36)
        finish_obj(f"Q24_Stair{ti}", bm, c, M["jade_white"], loc=(0, -0.06, 0), smooth="all")
    add_q_lantern(c, M, "Q24", loc=(0, -0.06, 0.28), sc=0.98)
    add_q_ice_crystal(c, M, "Q24_IceL", (-0.50, -0.22, 0.12), 0.30, 0.062, (0.14, 0.18, 0.2))
    add_q_ice_crystal(c, M, "Q24_IceR", (0.50, -0.22, 0.12), 0.26, 0.056, (0.12, -0.16, 0.9))
    for ei, ep in enumerate([(-0.34, -0.04, 0.94), (0.32, -0.08, 0.88), (0.14, -0.28, 1.06), (-0.18, -0.24, 0.82)]):
        bm = bmesh.new()
        add_puff(bm, ep, 0.030, sub=2)
        finish_obj(f"Q24_Ember{ei}", bm, c, M["warm_glow"], smooth="all")
    return c


BUILDERS = [
    ("01-lichun", build_01_lichun),
    ("02-yushui", build_02_yushui),
    ("03-jingzhe", build_03_jingzhe),
    ("04-chunfen", build_04_chunfen),
    ("05-qingming", build_05_qingming),
    ("06-guyu", build_06_guyu),
    ("07-lixia", build_07_lixia),
    ("08-xiaoman", build_08_xiaoman),
    ("09-mangzhong", build_09_mangzhong),
    ("10-xiazhi", build_10_xiazhi),
    ("11-xiaoshu", build_11_xiaoshu),
    ("12-dashu", build_12_dashu),
    ("13-liqiu", build_13_liqiu),
    ("14-chushu", build_14_chushu),
    ("15-bailu", build_15_bailu),
    ("16-qiufen", build_16_qiufen),
    ("17-hanlu", build_17_hanlu),
    ("18-shuangjiang", build_18_shuangjiang),
    ("19-lidong", build_19_lidong),
    ("20-xiaoxue", build_20_xiaoxue),
    ("21-daxue", build_21_daxue),
    ("22-dongzhi", build_22_dongzhi),
    ("23-xiaohan", build_23_xiaohan),
    ("24-dahan", build_24_dahan),
]


def export_glb(col, slug):
    bpy.ops.object.select_all(action="DESELECT")
    for obj in col.objects:
        obj.select_set(True)
    path = os.path.join(MODELS_DIR, f"{slug}.glb")
    bpy.ops.export_scene.gltf(
        filepath=path,
        export_format="GLB",
        use_selection=True,
        export_apply=True,
        export_materials="EXPORT",
        export_yup=True,
    )
    return os.path.getsize(path) / 1024.0


def setup_studio_cycles():
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 22
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = "OPENIMAGEDENOISE"
    scene.render.image_settings.file_format = "PNG"

    world = bpy.data.worlds.new("QMiniStudioWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.042, 0.056, 0.088, 1.0)
    bg.inputs["Strength"].default_value = 0.95

    lcol = make_col("25_Studio_LookDev")
    for lname, energy, size, loc, rot, rgb in [
        ("KeyLight", 2600, 12.0, (5.0, -14.0, 9.5), (math.radians(52), 0, math.radians(18)), (1.0, 0.95, 0.88)),
        ("FillLight", 1300, 14.0, (-8.0, -10.0, 4.5), (math.radians(70), 0, math.radians(-35)), (0.76, 0.88, 1.0)),
        ("RimLight", 1800, 12.0, (0.0, 11.0, 8.5), (math.radians(125), 0, 0), (1.0, 0.90, 0.74)),
    ]:
        ld = bpy.data.lights.new(lname, type="AREA")
        ld.energy = energy
        ld.size = size
        ld.color = rgb
        lo = bpy.data.objects.new(lname, ld)
        lo.location = Vector(loc)
        lo.rotation_euler = Euler(rot, "XYZ")
        lcol.objects.link(lo)
    return scene, lcol


def render_4hero_closeup(cols, scene, lcol):
    # Render 4 iconic seasons (清明 05, 夏至 10, 秋分 16, 大雪 21) up close in 2x2 showcase
    hero_idxs = [4, 9, 15, 20]
    for i, col in enumerate(cols):
        hide = i not in hero_idxs
        for obj in col.objects:
            obj.hide_render = hide
    positions = [(-1.35, 0.0, 1.10), (1.35, 0.0, 1.10), (-1.35, 0.0, -1.10), (1.35, 0.0, -1.10)]
    for idx, (ox, oy, oz) in zip(hero_idxs, positions):
        for obj in cols[idx].objects:
            obj.location += Vector((ox, oy, oz))

    scene.render.resolution_x = 1400
    scene.render.resolution_y = 1120
    scene.render.filepath = HERO_PREVIEW_OUT
    cd = bpy.data.cameras.new("HeroCam")
    cd.type = "ORTHO"
    cd.ortho_scale = 5.4
    co = bpy.data.objects.new("HeroCam", cd)
    co.location = Vector((0.0, -8.5, 3.0))
    co.rotation_euler = (Vector((0.0, 0.0, 0.35)) - co.location).to_track_quat("-Z", "Y").to_euler()
    lcol.objects.link(co)
    scene.camera = co
    bpy.ops.render.render(write_still=True)
    print(f"HERO_CLOSEUP_OK {HERO_PREVIEW_OUT}")

    # Restore positions & visibility
    for idx, (ox, oy, oz) in zip(hero_idxs, positions):
        for obj in cols[idx].objects:
            obj.location -= Vector((ox, oy, oz))
    for col in cols:
        for obj in col.objects:
            obj.hide_render = False


def render_24_sheet(cols, scene, lcol):
    sx, sz = 2.50, 2.55
    for idx, col in enumerate(cols):
        r = idx // 6
        ci = idx % 6
        ox, oz = (ci - 2.5) * sx, (1.5 - r) * sz
        for obj in col.objects:
            obj.location.x += ox
            obj.location.z += oz

    scene.render.resolution_x = 1800
    scene.render.resolution_y = 1200
    scene.render.filepath = SHEET_PREVIEW_OUT
    cd = bpy.data.cameras.new("SheetCam")
    cd.type = "ORTHO"
    cd.ortho_scale = 16.8
    co = bpy.data.objects.new("SheetCam", cd)
    co.location = Vector((0.0, -18.0, 5.8))
    co.rotation_euler = (Vector((0.0, 0.0, 0.32)) - co.location).to_track_quat("-Z", "Y").to_euler()
    lcol.objects.link(co)
    scene.camera = co
    bpy.ops.render.render(write_still=True)
    print(f"SHEET24_OK {SHEET_PREVIEW_OUT}")


def main():
    reset_scene()
    M = build_materials()
    cols = []
    tot_kb = 0.0
    for slug, fn in BUILDERS:
        col = fn(M)
        kb = export_glb(col, slug)
        tot_kb += kb
        cols.append(col)
        print(f"QMINI_GLB_OK {slug}.glb ({kb:.1f} KB, {len(col.objects)} meshes)")

    print(f"ALL_24_QMINI_READY count={len(cols)} total_mb={tot_kb/1024:.2f}")
    scene, lcol = setup_studio_cycles()
    render_4hero_closeup(cols, scene, lcol)
    render_24_sheet(cols, scene, lcol)
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    print(f"BLEND_OK {BLEND_OUT}")


if __name__ == "__main__":
    main()
