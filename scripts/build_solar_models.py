"""
Blender 4.3 Parametric Solid 3D Modeling Builder — ALL 24 Solar Terms Edition.
Generates 24 distinct, museum-grade Oriental solid 3D sculptures (01-lichun.glb .. 24-dahan.glb),
saves an editable 24-collection master .blend, and renders a 6x4 Cycles studio verification sheet.

Run:
  "C:\\Program Files\\Blender Foundation\\Blender 4.3\\blender.exe" --background --python scripts/build_solar_models.py
"""
import math
import os
import bpy
import bmesh
from mathutils import Vector, Matrix, Euler

PROJECT_ROOT = r"C:\Users\ASUS\.gemini\antigravity\scratch\solar-terms-3d"
MODELS_DIR = os.path.join(PROJECT_ROOT, "assets", "models")
BLEND_OUT = os.path.join(MODELS_DIR, "SolarTerms_24_Master.blend")
PREVIEW_OUT = os.path.join(MODELS_DIR, "cycles_24terms_sheet.png")
os.makedirs(MODELS_DIR, exist_ok=True)


# ---------------------------------------------------------------------------
# Scene & Mesh Helpers (Blender 4.3 Compliant)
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


def create_obj(name, bm, col, mat, smooth="smart", loc=None, rot=None):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    if smooth == "smart":
        for p in mesh.polygons:
            p.use_smooth = abs(p.normal.z) < 0.985
    elif smooth == "all":
        for p in mesh.polygons:
            p.use_smooth = True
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
# Oriental Museum PBR Material Library
# ---------------------------------------------------------------------------
def pbr(name, rgb, metallic=0.0, rough=0.35, coat=0.0, trans=0.0, ior=1.48, emit=None, emit_s=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*rgb, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Specular IOR Level"].default_value = 0.55
    bsdf.inputs["IOR"].default_value = ior
    bsdf.inputs["Coat Weight"].default_value = coat
    bsdf.inputs["Transmission Weight"].default_value = trans
    if emit and emit_s > 0:
        bsdf.inputs["Emission Color"].default_value = (*emit, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emit_s
    return m


def build_materials():
    return {
        "slate": pbr("Slate", (0.10, 0.12, 0.16), 0.05, 0.54),
        "rock": pbr("Rock", (0.06, 0.07, 0.10), 0.04, 0.72),
        "earth": pbr("EarthStrata", (0.20, 0.14, 0.10), 0.0, 0.80),
        "celadon": pbr("Celadon", (0.43, 0.60, 0.57), 0.02, 0.18, coat=0.75),
        "celadon_pale": pbr("PaleCeladon", (0.64, 0.76, 0.74), 0.02, 0.16, coat=0.80),
        "brass": pbr("Brass", (0.76, 0.60, 0.30), 0.92, 0.25),
        "gold": pbr("Gold", (0.92, 0.75, 0.34), 0.96, 0.18),
        "wheat_gold": pbr("WheatGold", (0.86, 0.68, 0.24), 0.32, 0.34, emit=(0.88, 0.68, 0.22), emit_s=0.14),
        "vermilion": pbr("Vermilion", (0.64, 0.11, 0.10), 0.02, 0.28, coat=0.55),
        "rosewood": pbr("Rosewood", (0.16, 0.08, 0.05), 0.0, 0.36, coat=0.25),
        "bamboo": pbr("Bamboo", (0.28, 0.56, 0.30), 0.0, 0.28, coat=0.45),
        "bamboo_gold": pbr("BambooGold", (0.66, 0.56, 0.28), 0.05, 0.34, coat=0.35),
        "jade_white": pbr("WhiteJade", (0.88, 0.91, 0.88), 0.0, 0.16, coat=0.65, emit=(0.76, 0.84, 0.82), emit_s=0.12),
        "jade_green": pbr("EmeraldJade", (0.15, 0.50, 0.36), 0.0, 0.20, coat=0.65),
        "spring_bud": pbr("SpringBud", (0.46, 0.74, 0.30), 0.0, 0.26, coat=0.35, emit=(0.48, 0.76, 0.28), emit_s=0.12),
        "water_teal": pbr("TealWater", (0.10, 0.48, 0.50), 0.04, 0.08, coat=0.85, trans=0.42, ior=1.33, emit=(0.12, 0.52, 0.55), emit_s=0.15),
        "water_cobalt": pbr("CobaltWater", (0.08, 0.24, 0.54), 0.05, 0.08, coat=0.85, trans=0.38, ior=1.33, emit=(0.12, 0.32, 0.68), emit_s=0.18),
        "petal_pink": pbr("BlushPetal", (0.92, 0.56, 0.68), 0.0, 0.24, coat=0.35, emit=(0.94, 0.60, 0.72), emit_s=0.14),
        "peony_crimson": pbr("PeonyCrimson", (0.82, 0.18, 0.42), 0.0, 0.24, coat=0.40, emit=(0.88, 0.24, 0.48), emit_s=0.18),
        "plum_crimson": pbr("PlumCrimson", (0.80, 0.12, 0.22), 0.0, 0.26, coat=0.40, emit=(0.88, 0.18, 0.28), emit_s=0.22),
        "cherry_red": pbr("CherryRed", (0.76, 0.07, 0.12), 0.02, 0.10, coat=0.90),
        "melon_red": pbr("MelonRed", (0.88, 0.20, 0.24), 0.0, 0.22, coat=0.60, emit=(0.90, 0.24, 0.24), emit_s=0.12),
        "persimmon": pbr("Persimmon", (0.92, 0.32, 0.08), 0.0, 0.20, coat=0.65, emit=(0.96, 0.36, 0.10), emit_s=0.22),
        "maple_red": pbr("MapleRed", (0.78, 0.16, 0.10), 0.0, 0.34, emit=(0.84, 0.20, 0.10), emit_s=0.14),
        "osmanthus": pbr("Osmanthus", (0.94, 0.70, 0.18), 0.22, 0.30, emit=(0.96, 0.74, 0.22), emit_s=0.30),
        "wintersweet": pbr("Wintersweet", (0.95, 0.78, 0.18), 0.02, 0.20, coat=0.65, emit=(0.98, 0.80, 0.20), emit_s=0.32),
        "bark": pbr("InkBark", (0.09, 0.07, 0.07), 0.0, 0.78),
        "plaster": pbr("WhitePlaster", (0.86, 0.85, 0.82), 0.0, 0.68),
        "roof_teal": pbr("RoofTeal", (0.14, 0.26, 0.30), 0.08, 0.22, coat=0.72),
        "roof_gold": pbr("RoofGold", (0.82, 0.58, 0.16), 0.45, 0.22, coat=0.75),
        "snow": pbr("Snow", (0.91, 0.95, 0.99), 0.0, 0.62, emit=(0.72, 0.84, 0.96), emit_s=0.08),
        "ice": pbr("IceCrystal", (0.68, 0.90, 1.00), 0.05, 0.06, coat=0.92, trans=0.65, ior=1.31, emit=(0.56, 0.84, 1.0), emit_s=0.24),
        "dew": pbr("CrystalDew", (0.86, 0.95, 1.00), 0.04, 0.04, coat=0.95, trans=0.72, ior=1.34, emit=(0.74, 0.88, 1.0), emit_s=0.22),
        "amber_glow": pbr("AmberGlow", (1.0, 0.72, 0.28), 0.0, 0.28, emit=(1.0, 0.68, 0.24), emit_s=2.0),
        "firefly": pbr("FireflyGlow", (0.82, 0.98, 0.38), 0.0, 0.20, emit=(0.82, 1.0, 0.38), emit_s=2.4),
        "cloud_silver": pbr("CloudSilver", (0.82, 0.86, 0.92), 0.02, 0.42, emit=(0.70, 0.76, 0.86), emit_s=0.14),
        "terracotta": pbr("Terracotta", (0.58, 0.24, 0.14), 0.0, 0.68),
        "reed_silver": pbr("ReedSilver", (0.78, 0.80, 0.74), 0.04, 0.44, emit=(0.72, 0.76, 0.72), emit_s=0.10),
        "pine_frost": pbr("PineFrost", (0.36, 0.54, 0.56), 0.0, 0.56, emit=(0.52, 0.68, 0.72), emit_s=0.10),
    }


# ---------------------------------------------------------------------------
# Reusable Architectural & Organic Parametric Primitives
# ---------------------------------------------------------------------------
def lathe(bm, prof, seg=24, z0=0.0, cap_b=True, cap_t=True, ph=0.0):
    rings = []
    for r, z in prof:
        ring = [bm.verts.new((math.cos(i / seg * math.tau + ph) * r, math.sin(i / seg * math.tau + ph) * r, z + z0)) for i in range(seg)]
        rings.append(ring)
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


def add_plinth(col, M, tag, r=0.92, h=0.24, waist_mat="celadon", trim_mat="brass", rock_mat="rock", top_mat=None):
    ph = math.pi / 8.0
    bm = bmesh.new()
    lathe(bm, [(r * 0.84, -h * 0.65), (r * 0.94, -h * 0.45), (r * 0.90, -h * 0.15), (r, 0.0), (r, h * 0.22), (r * 0.95, h * 0.28)], seg=8, ph=ph)
    create_obj(f"{tag}_Plinth", bm, col, M["slate"], "flat")

    bm_w = bmesh.new()
    lathe(bm_w, [(r * 0.935, -h * 0.42), (r * 0.935, -h * 0.14)], seg=8, cap_b=False, cap_t=False, ph=ph)
    create_obj(f"{tag}_Waist", bm_w, col, M[waist_mat], "flat")

    for sub, zb, rb, th in [("TrimT", 0.02, r * 1.015, 0.03), ("TrimB", -h * 0.46, r * 0.96, 0.026)]:
        bm_t = bmesh.new()
        lathe(bm_t, [(rb * 0.96, zb - th * 0.5), (rb, zb - th * 0.2), (rb, zb + th * 0.2), (rb * 0.96, zb + th * 0.5)], seg=8, cap_b=False, cap_t=False, ph=ph)
        create_obj(f"{tag}_{sub}", bm_t, col, M[trim_mat], "flat")

    if top_mat:
        bm_p = bmesh.new()
        lathe(bm_p, [(r * 0.89, 0.055), (r * 0.89, 0.085)], seg=8, ph=ph)
        create_obj(f"{tag}_TopSurface", bm_p, col, M[top_mat], "flat")

    # Tapered floating island rocky underside
    bm_r = bmesh.new()
    seg = 12
    rings = []
    for s in range(5):
        t = s / 4.0
        z = -h * 0.64 - t * 0.44
        br = r * 0.78 * (1.0 - t * 0.9)
        ring = []
        for i in range(seg):
            a = i / seg * math.tau
            rad = max(0.03, br * (1.0 + 0.15 * math.sin(a * 3 + s * 1.6) + 0.09 * math.cos(a * 5 - s)))
            ring.append(bm_r.verts.new((math.cos(a) * rad, math.sin(a) * rad, z)))
        rings.append(ring)
    apex = bm_r.verts.new((0, 0, -h * 0.64 - 0.52))
    for k in range(4):
        for i in range(seg):
            ni = (i + 1) % seg
            bm_r.faces.new((rings[k][i], rings[k + 1][i], rings[k + 1][ni], rings[k][ni]))
    for i in range(seg):
        ni = (i + 1) % seg
        bm_r.faces.new((rings[-1][i], apex, rings[-1][ni]))
    bm_r.faces.new(rings[0])
    create_obj(f"{tag}_UnderRock", bm_r, col, M[rock_mat], "flat")


def add_torus(col, M, name, R, r, mat_k="brass", rot=(0, 0, 0), loc=(0, 0, 0), segM=56, segm=12):
    bm = bmesh.new()
    rings = []
    for i in range(segM):
        th = i / segM * math.tau
        ct, st = math.cos(th), math.sin(th)
        ring = []
        for j in range(segm):
            ph = j / segm * math.tau
            cp, sp = math.cos(ph), math.sin(ph)
            ring.append(bm.verts.new(((R + r * cp) * ct, (R + r * cp) * st, r * sp)))
        rings.append(ring)
    for i in range(segM):
        ni = (i + 1) % segM
        for j in range(segm):
            nj = (j + 1) % segm
            bm.faces.new((rings[i][j], rings[ni][j], rings[ni][nj], rings[i][nj]))
    return create_obj(name, bm, col, M[mat_k], "all", loc=loc, rot=rot)


def add_tube(col, M, name, pts_r, mat_k="bark", seg=10):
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
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    return create_obj(name, bm, col, M[mat_k], "all")


def add_blossom(col, M, name, center, sc=0.06, mat_k="petal_pink", cnt=5):
    bm = bmesh.new()
    c = Vector(center)
    for i in range(cnt):
        a = i / cnt * math.tau
        dv = Vector((math.cos(a), math.sin(a), 0.36)).normalized()
        mr = dv.to_track_quat("Z", "Y").to_matrix().to_4x4()
        ms = Matrix.Diagonal((sc * 0.56, sc * 0.24, sc * 0.92, 1.0))
        ml = Matrix.Translation(c + dv * (sc * 0.52))
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0, matrix=ml @ mr @ ms)
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=sc * 0.34, matrix=Matrix.Translation(c))
    return create_obj(name, bm, col, M[mat_k], "all")


def add_lotus_flower(col, M, tag, center=(0, 0, 0.14), scale=1.0, mat_k="petal_pink", rings_spec=None):
    if rings_spec is None:
        rings_spec = [
            (8, 0.42 * scale, 0.14 * scale, math.radians(24), 0.0, 0.0, 0.11 * scale),
            (8, 0.34 * scale, 0.12 * scale, math.radians(46), 0.02 * scale, math.pi / 8, 0.13 * scale),
            (6, 0.25 * scale, 0.09 * scale, math.radians(66), 0.04 * scale, 0.2, 0.11 * scale),
        ]
    cx0, cy0, cz0 = center
    for ri, (cnt, L, W, tilt, zb, ph, lift) in enumerate(rings_spec):
        bm = bmesh.new()
        for pi in range(cnt):
            zr = pi / cnt * math.tau + ph
            grid = []
            for ui in range(7):
                u = ui / 6.0
                hw = W * (math.sin(u * math.pi) ** 0.72) * (1.0 - 0.18 * u)
                row = []
                for vi in range(5):
                    v = vi / 4.0 * 2.0 - 1.0
                    cup = (1.0 - v * v) * 0.05 * scale * math.sin(u * math.pi)
                    xl, yl, zl = u * L, v * hw, math.sin(u * math.pi * 0.85) * lift - cup
                    xr = xl * math.cos(tilt) - zl * math.sin(tilt)
                    zr2 = xl * math.sin(tilt) + zl * math.cos(tilt)
                    wx = cx0 + xr * math.cos(zr) - yl * math.sin(zr)
                    wy = cy0 + xr * math.sin(zr) + yl * math.cos(zr)
                    row.append(bm.verts.new((wx, wy, cz0 + zb + zr2)))
                grid.append(row)
            for ui in range(6):
                for vi in range(4):
                    bm.faces.new((grid[ui][vi], grid[ui + 1][vi], grid[ui + 1][vi + 1], grid[ui][vi + 1]))
        ret = bmesh.ops.extrude_face_region(bm, geom=bm.faces[:])
        bmesh.ops.translate(bm, verts=[g for g in ret["geom"] if isinstance(g, bmesh.types.BMVert)], vec=Vector((0, 0, -0.015 * scale)))
        create_obj(f"{tag}_Ring{ri}", bm, col, M[mat_k], "all")

    bm_c = bmesh.new()
    lathe(bm_c, [(0.03 * scale, 0.0), (0.08 * scale, 0.10 * scale), (0.11 * scale, 0.16 * scale), (0.09 * scale, 0.18 * scale)], seg=16, z0=cz0)
    create_obj(f"{tag}_Heart", bm_c, col, M["gold"], "smart", loc=(cx0, cy0, 0))


def add_lotus_leaf(col, M, name, loc, rad=0.28, rot_z=0.0, mat_k="jade_green", dew=True):
    bm = bmesh.new()
    seg = 24
    c = bm.verts.new((0, 0, -0.02))
    out = []
    for i in range(seg):
        a = i / seg * math.tau
        notch = 0.62 if i == 0 else 1.0
        out.append(bm.verts.new((math.cos(a) * rad * notch, math.sin(a) * rad * notch, 0.022 + 0.022 * math.sin(a * 5))))
    for i in range(seg):
        bm.faces.new((c, out[i], out[(i + 1) % seg]))
    ret = bmesh.ops.extrude_face_region(bm, geom=bm.faces[:])
    bmesh.ops.translate(bm, verts=[g for g in ret["geom"] if isinstance(g, bmesh.types.BMVert)], vec=Vector((0, 0, -0.014)))
    create_obj(name, bm, col, M[mat_k], "all", loc=loc, rot=(0, 0, rot_z))
    if dew:
        bm_d = bmesh.new()
        bmesh.ops.create_icosphere(bm_d, subdivisions=3, radius=rad * 0.12, matrix=Matrix.Translation((loc[0] + rad * 0.14, loc[1] - rad * 0.08, loc[2] + 0.038)))
        create_obj(f"{name}_Dew", bm_d, col, M["dew"], "all")


def add_pavilion(col, M, tag, center=(0, 0, 0.16), sc=1.0, roof_k="roof_teal", col_k="vermilion", tiers=2):
    cx, cy, cz = center
    bm_b = bmesh.new()
    lathe(bm_b, [(0.44 * sc, -0.06 * sc), (0.41 * sc, 0.0), (0.38 * sc, 0.02 * sc)], seg=6, z0=cz)
    create_obj(f"{tag}_Base", bm_b, col, M["jade_white"], "flat", loc=(cx, cy, 0))
    for i in range(6):
        a = i / 6 * math.tau
        bm_p = bmesh.new()
        lathe(bm_p, [(0.032 * sc, 0), (0.020 * sc, 0.03 * sc), (0.019 * sc, 0.40 * sc)], seg=10, z0=cz + 0.02 * sc)
        create_obj(f"{tag}_Col{i}", bm_p, col, M[col_k], "smart", loc=(cx + math.cos(a) * 0.28 * sc, cy + math.sin(a) * 0.28 * sc, 0))
    roof_specs = [(0.40 * sc, 0.52 * sc, 0.30 * sc, 0.20 * sc, 0.21 * sc), (0.63 * sc, 0.39 * sc, 0.19 * sc, 0.02 * sc, 0.24 * sc)]
    if tiers == 1:
        roof_specs = [(0.40 * sc, 0.52 * sc, 0.26 * sc, 0.02 * sc, 0.28 * sc)]
    top_z = cz
    for ti, (z0, re, rm, rt, ht) in enumerate(roof_specs):
        bm_r = bmesh.new()
        lathe(bm_r, [(re * 0.94, z0 - 0.02 * sc), (re, z0 + 0.035 * sc), (rm, z0 + ht * 0.36), (rm * 0.6 + rt * 0.4, z0 + ht * 0.72), (max(0.012, rt), z0 + ht)], seg=6, z0=cz)
        create_obj(f"{tag}_Roof{ti}", bm_r, col, M[roof_k], "flat", loc=(cx, cy, 0))
        top_z = cz + z0 + ht
    bm_f = bmesh.new()
    lathe(bm_f, [(0.045 * sc, 0), (0.02 * sc, 0.04 * sc), (0.038 * sc, 0.08 * sc), (0.004 * sc, 0.20 * sc)], seg=12, z0=top_z)
    create_obj(f"{tag}_Finial", bm_f, col, M["gold"], "all", loc=(cx, cy, 0))


def add_arch_bridge(col, M, name, p0, p1, arch_h=0.22, width=0.17, mat_k="jade_white"):
    bm = bmesh.new()
    v0, v1 = Vector(p0), Vector(p1)
    dv = v1 - v0
    side = Vector((-dv.y, dv.x, 0)).normalized() * (width * 0.5)
    prev = None
    for s in range(17):
        u = s / 16.0
        c = v0.lerp(v1, u)
        c.z += math.sin(u * math.pi) * arch_h
        ring = [bm.verts.new(c - side), bm.verts.new(c + side), bm.verts.new(c + side + Vector((0, 0, 0.048))), bm.verts.new(c - side + Vector((0, 0, 0.048)))]
        if prev:
            for j in range(4):
                nj = (j + 1) % 4
                bm.faces.new((prev[j], prev[nj], ring[nj], ring[j]))
        prev = ring
    return create_obj(name, bm, col, M[mat_k], "smart")


def add_boat(col, M, name, loc=(0, 0, 0.11), rot_z=0.0, sc=1.0, mat_k="rosewood"):
    bm = bmesh.new()
    lens = [(-0.34, 0.01, 0.07), (-0.22, 0.09, 0.04), (0.0, 0.11, 0.035), (0.22, 0.09, 0.04), (0.34, 0.01, 0.08)]
    rings = []
    for x, w, zt in lens:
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
    return create_obj(name, bm, col, M[mat_k], "smart", loc=loc, rot=(0, 0, rot_z))


def add_mountain(col, M, name, loc=(0, 0, 0.08), rx=0.35, ry=0.28, h=0.68, mat_k="slate", snow_cap=False):
    bm = bmesh.new()
    seg = 12
    rings = []
    for k in range(6):
        t = k / 5.0
        z = t * h
        rad_m = (1.0 - t) ** 0.78
        ring = []
        for i in range(seg):
            a = i / seg * math.tau
            jag = 1.0 + 0.18 * math.sin(a * 3 + k * 1.3) + 0.10 * math.cos(a * 5)
            ring.append(bm.verts.new((math.cos(a) * rx * rad_m * jag, math.sin(a) * ry * rad_m * jag, z)))
        rings.append(ring)
    apex = bm.verts.new((0, 0, h * 1.04))
    for k in range(5):
        for i in range(seg):
            ni = (i + 1) % seg
            bm.faces.new((rings[k][i], rings[k][ni], rings[k + 1][ni], rings[k + 1][i]))
    for i in range(seg):
        ni = (i + 1) % seg
        bm.faces.new((rings[-1][i], rings[-1][ni], apex))
    bm.faces.new(list(reversed(rings[0])))
    create_obj(name, bm, col, M[mat_k], "flat", loc=loc)
    if snow_cap:
        bm_s = bmesh.new()
        lathe(bm_s, [(rx * 0.42, h * 0.62), (rx * 0.24, h * 0.86), (0.01, h * 1.06)], seg=10)
        create_obj(f"{name}_Snow", bm_s, col, M["snow"], "flat", loc=loc)


def add_cloud_ribbon(col, M, name, loc, sc=1.0, mat_k="cloud_silver"):
    bm = bmesh.new()
    for ox, oy, oz, rad in [(-0.18, 0, 0, 0.09), (-0.06, 0.02, 0.04, 0.12), (0.09, -0.01, 0.02, 0.11), (0.20, 0, -0.01, 0.08)]:
        m = Matrix.Translation((ox * sc, oy * sc, oz * sc)) @ Matrix.Diagonal((1.35, 0.75, 0.65, 1.0))
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=rad * sc, matrix=m)
    return create_obj(name, bm, col, M[mat_k], "all", loc=loc)


def add_palace_lantern(col, M, tag, z0=0.34, sc=1.0):
    bm_b = bmesh.new()
    lathe(bm_b, [(0.23 * sc, 0), (0.18 * sc, 0.08 * sc), (0.21 * sc, 0.12 * sc)], seg=6, z0=z0)
    create_obj(f"{tag}_LanBase", bm_b, col, M["rosewood"], "flat")
    bm_c = bmesh.new()
    lathe(bm_c, [(0.18 * sc, 0.12 * sc), (0.22 * sc, 0.34 * sc), (0.19 * sc, 0.56 * sc)], seg=6, z0=z0)
    create_obj(f"{tag}_LanCore", bm_c, col, M["amber_glow"], "flat")
    for i in range(6):
        a = i / 6 * math.tau
        ca, sa = math.cos(a), math.sin(a)
        add_tube(col, M, f"{tag}_Rib{i}", [((ca * 0.195 * sc, sa * 0.195 * sc, z0 + 0.11 * sc), 0.013 * sc), ((ca * 0.235 * sc, sa * 0.235 * sc, z0 + 0.34 * sc), 0.013 * sc), ((ca * 0.205 * sc, sa * 0.205 * sc, z0 + 0.57 * sc), 0.013 * sc)], "rosewood", 6)
    bm_r = bmesh.new()
    lathe(bm_r, [(0.21 * sc, 0.55 * sc), (0.37 * sc, 0.60 * sc), (0.20 * sc, 0.72 * sc), (0.07 * sc, 0.82 * sc), (0.02 * sc, 0.88 * sc)], seg=6, z0=z0)
    create_obj(f"{tag}_LanRoof", bm_r, col, M["vermilion"], "flat")
    bm_f = bmesh.new()
    lathe(bm_f, [(0.055 * sc, 0.86 * sc), (0.022 * sc, 0.91 * sc), (0.04 * sc, 0.95 * sc), (0.005 * sc, 1.06 * sc)], seg=12, z0=z0)
    create_obj(f"{tag}_LanCrown", bm_f, col, M["gold"], "all")


def add_wheat_stalk(col, M, name, base, lean=(0.14, 0.04), h=0.72, mat_k="wheat_gold"):
    bx, by, bz = base
    lx, ly = lean
    pts = [((bx, by, bz), 0.012), ((bx + lx * 0.35, by + ly * 0.35, bz + h * 0.45), 0.010), ((bx + lx * 0.82, by + ly * 0.82, bz + h * 0.82), 0.008), ((bx + lx * 1.15, by + ly * 1.15, bz + h), 0.005)]
    add_tube(col, M, f"{name}_Stem", pts, mat_k, 6)
    # Plump sculpted bearded grain ear at top
    bm = bmesh.new()
    tip = Vector(pts[2][0])
    end = Vector(pts[3][0])
    for i in range(6):
        u = i / 5.0
        p = tip.lerp(end, u)
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.026 * (1.0 - 0.35 * abs(u - 0.4)), matrix=Matrix.Translation(p) @ Matrix.Diagonal((0.7, 0.7, 1.5, 1.0)))
    create_obj(f"{name}_Ear", bm, col, M[mat_k], "all")


def add_ice_spire(col, M, name, loc, h=0.32, r=0.055, rot=(0, 0, 0)):
    bm = bmesh.new()
    lathe(bm, [(r, 0), (r * 0.85, h * 0.72), (0.002, h)], seg=6)
    return create_obj(name, bm, col, M["ice"], "flat", loc=loc, rot=rot)


# ---------------------------------------------------------------------------
# ALL 24 UNIQUE BESPOKE SOLAR TERM 3D BUILDERS
# ---------------------------------------------------------------------------
def build_01_lichun(M):
    c = make_col("01_Lichun")
    add_plinth(c, M, "S01", top_mat="water_teal")
    # Cracking translucent ice floes over spring brook
    for i, (ix, iy, ir, rz) in enumerate([(-0.36, 0.22, 0.28, 0.2), (0.32, 0.26, 0.24, 1.1), (-0.30, -0.30, 0.22, 0.7)]):
        bm = bmesh.new()
        lathe(bm, [(ir, 0.08), (ir * 0.96, 0.125)], seg=6)
        create_obj(f"S01_IceFloe{i}", bm, c, M["ice"], "flat", loc=(ix, iy, 0), rot=(0, 0, rz))
    add_arch_bridge(c, M, "S01_Bridge", (-0.42, -0.05, 0.09), (0.34, 0.05, 0.09), arch_h=0.20)
    # Golden winter-jasmine & willow shoots
    add_tube(c, M, "S01_Branch", [((0.40, 0.26, 0.09), 0.048), ((0.44, 0.18, 0.38), 0.034), ((0.24, 0.04, 0.68), 0.022), ((-0.08, -0.08, 0.88), 0.012)], "bark")
    for i, p in enumerate([(0.40, 0.16, 0.44), (0.28, 0.06, 0.64), (0.10, -0.02, 0.78), (-0.06, -0.08, 0.88), (0.34, 0.22, 0.54)]):
        add_blossom(c, M, f"S01_Jasmine{i}", p, 0.056, "wintersweet" if i % 2 == 0 else "spring_bud", 5)
    # Dawn brass sundial pin & meridian ring
    add_torus(c, M, "S01_DawnRing", 0.78, 0.012, "gold", rot=(math.radians(76), math.radians(15), 0.3), loc=(0, 0, 0.50))
    bm_g = bmesh.new()
    lathe(bm_g, [(0.08, 0.09), (0.04, 0.18), (0.012, 0.66), (0.003, 0.78)], seg=12)
    create_obj("S01_Gnomon", bm_g, c, M["brass"], "smart", loc=(-0.18, 0.24, 0))
    return c


def build_02_yushui(M):
    c = make_col("02_Yushui")
    add_plinth(c, M, "S02", waist_mat="celadon_pale", top_mat="water_teal")
    # Concentric water ripple rings
    for i, rr in enumerate([0.24, 0.44, 0.64]):
        add_torus(c, M, f"S02_Ripple{i}", rr, 0.008, "dew", loc=(0.05, -0.04, 0.092))
    # Oversized sculpted celadon & emerald rain leaves
    add_lotus_leaf(c, M, "S02_Leaf0", (-0.28, 0.22, 0.28), 0.38, 0.5, "celadon", dew=True)
    add_lotus_leaf(c, M, "S02_Leaf1", (0.32, -0.14, 0.22), 0.34, -1.2, "jade_green", dew=True)
    add_lotus_leaf(c, M, "S02_Leaf2", (-0.12, -0.34, 0.16), 0.28, 2.2, "celadon_pale", dew=True)
    # Stems supporting raised leaves
    for i, (tx, ty, tz) in enumerate([(-0.28, 0.22, 0.28), (0.32, -0.14, 0.22), (-0.12, -0.34, 0.16)]):
        add_tube(c, M, f"S02_Stem{i}", [((tx * 0.5, ty * 0.5, 0.08), 0.022), ((tx, ty, tz - 0.01), 0.014)], "jade_green", 8)
    # Suspended translucent teardrop crystal raindrops mid-air
    for i, (dx, dy, dz, sc) in enumerate([(0.02, 0.04, 0.78, 1.3), (-0.24, 0.24, 0.62, 1.0), (0.28, -0.10, 0.56, 1.1), (0.14, 0.26, 0.92, 0.85), (-0.10, -0.26, 0.50, 0.9)]):
        bm = bmesh.new()
        lathe(bm, [(0.002, 0.13 * sc), (0.026 * sc, 0.07 * sc), (0.048 * sc, 0.025 * sc), (0.040 * sc, -0.015 * sc), (0.002, -0.03 * sc)], seg=16)
        create_obj(f"S02_Drop{i}", bm, c, M["dew"], "all", loc=(dx, dy, dz))
    return c


def build_03_jingzhe(M):
    c = make_col("03_Jingzhe")
    add_plinth(c, M, "S03", waist_mat="earth", rock_mat="earth")
    # Cutaway sculpted earth terrace
    bm_e = bmesh.new()
    lathe(bm_e, [(0.86, 0.06), (0.82, 0.22), (0.72, 0.26)], seg=8, ph=math.pi / 8)
    create_obj("S03_SoilDeck", bm_e, c, M["earth"], "flat")
    # Luminous golden waking beetles/gems embedded along cutaway rim
    for i, a in enumerate([0.3, 1.1, -0.5, -1.4, 2.2]):
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.042, matrix=Matrix.Translation((math.cos(a) * 0.83, math.sin(a) * 0.83, 0.14)) @ Matrix.Diagonal((1.2, 0.9, 0.8, 1.0)))
        create_obj(f"S03_AwakenGem{i}", bm, c, M["amber_glow"], "all")
    # Rising bamboo shoots
    for i, (bx, by, bh) in enumerate([(-0.34, -0.14, 0.42), (-0.18, -0.26, 0.30), (-0.42, 0.06, 0.26)]):
        bm = bmesh.new()
        lathe(bm, [(0.075, 0.24), (0.060, 0.24 + bh * 0.5), (0.008, 0.24 + bh)], seg=10)
        create_obj(f"S03_Shoot{i}", bm, c, M["spring_bud"], "smart", loc=(bx, by, 0))
    # Peach blossom bough + floating thundercloud & sculpted golden lightning prism
    add_tube(c, M, "S03_Peach", [((0.36, 0.24, 0.24), 0.044), ((0.40, 0.12, 0.56), 0.030), ((0.20, -0.02, 0.78), 0.018)], "bark")
    for i, p in enumerate([(0.38, 0.14, 0.56), (0.28, 0.04, 0.72), (0.18, -0.04, 0.80)]):
        add_blossom(c, M, f"S03_PeachBlossom{i}", p, 0.062, "petal_pink")
    add_cloud_ribbon(c, M, "S03_ThunderCloud", (-0.06, 0.08, 1.05), 1.45, "slate")
    add_tube(c, M, "S03_Lightning", [((-0.02, 0.08, 0.96), 0.024), ((-0.12, 0.08, 0.78), 0.020), ((0.06, 0.08, 0.68), 0.018), ((-0.04, 0.08, 0.46), 0.008)], "amber_glow", 6)
    return c


def build_04_chunfen(M):
    c = make_col("04_Chunfen")
    add_plinth(c, M, "S04", top_mat="water_teal")
    # Symmetrical carved white-jade lotus pedestal in dead center
    bm_b = bmesh.new()
    lathe(bm_b, [(0.36, 0.08), (0.30, 0.16), (0.22, 0.22), (0.28, 0.28)], seg=24)
    create_obj("S04_Pedestal", bm_b, c, M["jade_white"], "smart")
    # Iconic Balancing White-Jade Vernal Equinox Egg (春分竖蛋!)
    bm_egg = bmesh.new()
    prof = []
    for i in range(17):
        t = i / 16.0 * math.pi
        r = math.sin(t) * (0.22 * (1.0 - 0.18 * math.cos(t)))
        z = 0.29 + (1.0 - math.cos(t)) * 0.29
        prof.append((max(0.002, r), z))
    lathe(bm_egg, prof, seg=32, cap_b=False, cap_t=False)
    create_obj("S04_JadeEgg", bm_egg, c, M["jade_white"], "all")
    # Symmetrical twin brass equinoctial meridian rings
    add_torus(c, M, "S04_RingA", 0.64, 0.016, "gold", rot=(math.pi / 2, 0, 0), loc=(0, 0, 0.62))
    add_torus(c, M, "S04_RingB", 0.56, 0.013, "brass", rot=(math.radians(72), 0, math.pi / 2), loc=(0, 0, 0.62))
    # Symmetrical peach blossoms flanking left & right
    for side in (-1, 1):
        add_tube(c, M, f"S04_Branch{side}", [((side * 0.54, 0.12, 0.09), 0.036), ((side * 0.62, 0.06, 0.42), 0.024), ((side * 0.48, -0.06, 0.72), 0.014)], "bark")
        add_blossom(c, M, f"S04_BloomA{side}", (side * 0.60, 0.06, 0.46), 0.060, "petal_pink")
        add_blossom(c, M, f"S04_BloomB{side}", (side * 0.48, -0.06, 0.72), 0.056, "petal_pink")
    return c


def build_05_qingming(M):
    c = make_col("05_Qingming")
    add_plinth(c, M, "S05", top_mat="water_teal")
    add_arch_bridge(c, M, "S05_ArchBridge", (-0.64, 0.02, 0.09), (0.58, 0.02, 0.09), arch_h=0.34, width=0.20)
    # Miniature Jiangnan boat + vermilion oiled-paper umbrella
    add_boat(c, M, "S05_Sampan", loc=(-0.18, -0.40, 0.095), rot_z=0.25, sc=0.88)
    bm_um = bmesh.new()
    lathe(bm_um, [(0.16, 0.25), (0.10, 0.30), (0.008, 0.33)], seg=12)
    create_obj("S05_UmbrellaTop", bm_um, c, M["vermilion"], "flat", loc=(-0.14, -0.38, 0.0), rot=(0.18, -0.12, 0))
    add_tube(c, M, "S05_UmbrellaPole", [((-0.14, -0.38, 0.12), 0.008), ((-0.12, -0.36, 0.32), 0.007)], "bamboo_gold", 6)
    # Weeping willow tree arching over right bridge pier
    add_tube(c, M, "S05_WillowTrunk", [((0.46, 0.32, 0.09), 0.056), ((0.42, 0.24, 0.50), 0.042), ((0.24, 0.14, 0.82), 0.026)], "bark")
    for i in range(7):
        a = i / 7 * math.tau
        ox, oy = 0.24 + math.cos(a) * 0.24, 0.14 + math.sin(a) * 0.24
        add_tube(c, M, f"S05_WillowStrand{i}", [((ox, oy, 0.80), 0.012), ((ox + 0.03, oy - 0.02, 0.52), 0.010), ((ox + 0.05, oy - 0.04, 0.24), 0.005)], "spring_bud", 6)
    return c


def build_06_guyu(M):
    c = make_col("06_Guyu")
    add_plinth(c, M, "S06", waist_mat="jade_green")
    # 4-tier sculpted emerald terraced tea mountains
    for ti, (rad, z0, z1, ox, oy) in enumerate([
        (0.84, 0.06, 0.18, 0.0, 0.0),
        (0.68, 0.18, 0.30, -0.04, 0.03),
        (0.52, 0.30, 0.42, 0.02, -0.02),
        (0.36, 0.42, 0.54, 0.0, 0.0),
    ]):
        bm = bmesh.new()
        lathe(bm, [(rad, z0), (rad * 0.96, z1 - 0.015), (rad * 0.92, z1)], seg=24)
        create_obj(f"S06_TeaTier{ti}", bm, c, M["jade_green" if ti % 2 == 0 else "spring_bud"], "smart", loc=(ox, oy, 0))
    # Grand Crown Tree Peony blooming at summit
    add_lotus_flower(c, M, "S06_Peony", center=(0.0, 0.0, 0.56), scale=1.08, mat_k="peony_crimson")
    # Floating pearlescent rain beads
    for i, p in enumerate([(-0.46, -0.22, 0.82), (0.44, 0.18, 0.90), (-0.18, 0.42, 1.02), (0.32, -0.34, 0.72)]):
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.034, matrix=Matrix.Translation(p))
        create_obj(f"S06_RainPearl{i}", bm, c, M["dew"], "all")
    return c


def build_07_lixia(M):
    c = make_col("07_Lixia")
    add_plinth(c, M, "S07", waist_mat="celadon")
    # Sculpted Ru-celadon footed bowl brimming with glossy green plums & ruby cherries
    bm_bowl = bmesh.new()
    lathe(bm_bowl, [(0.24, 0.08), (0.20, 0.14), (0.44, 0.24), (0.50, 0.36), (0.46, 0.38), (0.42, 0.28), (0.20, 0.20)], seg=32)
    create_obj("S07_CeladonBowl", bm_bowl, c, M["celadon_pale"], "smart")
    # Plump glossy green plums & ruby cherries nestled inside bowl
    fruits = [
        ((-0.14, 0.06, 0.36), 0.105, "spring_bud"),
        ((0.12, 0.10, 0.37), 0.110, "jade_green"),
        ((0.00, -0.14, 0.36), 0.102, "spring_bud"),
        ((-0.24, -0.10, 0.38), 0.068, "cherry_red"),
        ((0.24, -0.06, 0.39), 0.072, "cherry_red"),
        ((0.02, 0.04, 0.48), 0.074, "cherry_red"),
        ((-0.08, 0.20, 0.38), 0.066, "cherry_red"),
    ]
    for i, (fp, fr, mk) in enumerate(fruits):
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=3, radius=fr, matrix=Matrix.Translation(fp))
        create_obj(f"S07_Fruit{i}", bm, c, M[mk], "all")
    # Open bamboo pavilion corner framing behind bowl
    add_pavilion(c, M, "S07_PavCorner", center=(-0.22, 0.32, 0.12), sc=0.72, roof_k="bamboo", col_k="bamboo_gold", tiers=1)
    return c


def build_08_xiaoman(M):
    c = make_col("08_Xiaoman")
    add_plinth(c, M, "S08", top_mat="water_teal")
    # Stepped emerald rice terraces on left
    for ti, (z0, z1, rad) in enumerate([(0.08, 0.18, 0.56), (0.18, 0.28, 0.42)]):
        bm = bmesh.new()
        lathe(bm, [(rad, z0), (rad * 0.94, z1)], seg=12)
        create_obj(f"S08_Paddy{ti}", bm, c, M["jade_green"], "smart", loc=(-0.26, 0.18, 0))
    # Authentic spoked dark-wood Oriental Irrigation Waterwheel!
    wc = Vector((0.26, -0.06, 0.46))
    add_torus(c, M, "S08_WheelRimA", 0.34, 0.022, "rosewood", rot=(math.pi / 2, 0, 0), loc=(wc.x, wc.y - 0.06, wc.z))
    add_torus(c, M, "S08_WheelRimB", 0.34, 0.022, "rosewood", rot=(math.pi / 2, 0, 0), loc=(wc.x, wc.y + 0.06, wc.z))
    for i in range(10):
        a = i / 10 * math.tau
        p_out = Vector((wc.x + math.cos(a) * 0.35, wc.y, wc.z + math.sin(a) * 0.35))
        add_tube(c, M, f"S08_Spoke{i}", [(wc, 0.012), (p_out, 0.010)], "bamboo_gold", 6)
        bm_b = bmesh.new()
        bmesh.ops.create_cube(bm_b, size=1.0, matrix=Matrix.Translation(p_out) @ Matrix.Rotation(-a, 4, "Y") @ Matrix.Diagonal((0.06, 0.15, 0.032, 1.0)))
        create_obj(f"S08_Paddle{i}", bm_b, c, M["rosewood"], "flat")
    # Axle & timber A-frame support
    add_tube(c, M, "S08_Axle", [((wc.x, wc.y - 0.18, wc.z), 0.026), ((wc.x, wc.y + 0.18, wc.z), 0.026)], "brass", 10)
    add_tube(c, M, "S08_FrameL", [((wc.x - 0.16, wc.y - 0.16, 0.09), 0.022), ((wc.x, wc.y - 0.16, wc.z), 0.020)], "rosewood", 8)
    add_tube(c, M, "S08_FrameR", [((wc.x + 0.16, wc.y - 0.16, 0.09), 0.022), ((wc.x, wc.y - 0.16, wc.z), 0.020)], "rosewood", 8)
    # Ripening green-gold wheat stalks
    for i, (wx, wy) in enumerate([(-0.44, 0.24), (-0.30, 0.36), (-0.18, 0.14), (-0.52, 0.06), (-0.36, -0.18)]):
        add_wheat_stalk(c, M, f"S08_Wheat{i}", (wx, wy, 0.26 if i < 3 else 0.10), lean=(0.10, -0.06), h=0.58, mat_k="spring_bud" if i % 2 == 0 else "wheat_gold")
    return c


def build_09_mangzhong(M):
    c = make_col("09_Mangzhong")
    add_plinth(c, M, "S09", waist_mat="brass", trim_mat="gold")
    # Carved stone garden table holding Song celadon wine ewer & jade cups
    bm_t = bmesh.new()
    lathe(bm_t, [(0.24, 0.07), (0.18, 0.24), (0.34, 0.28), (0.34, 0.33)], seg=16)
    create_obj("S09_StoneTable", bm_t, c, M["slate"], "smart", loc=(-0.16, -0.08, 0))
    # Song-dynasty celadon ewer (执壶)
    bm_ew = bmesh.new()
    lathe(bm_ew, [(0.08, 0.33), (0.13, 0.44), (0.12, 0.56), (0.055, 0.64), (0.068, 0.72), (0.045, 0.75)], seg=24)
    create_obj("S09_WineEwer", bm_ew, c, M["celadon"], "all", loc=(-0.18, -0.08, 0))
    add_tube(c, M, "S09_Spout", [((-0.07, -0.08, 0.48), 0.022), ((0.02, -0.08, 0.60), 0.014), ((0.06, -0.08, 0.70), 0.009)], "celadon", 8)
    add_tube(c, M, "S09_Handle", [((-0.28, -0.08, 0.66), 0.012), ((-0.36, -0.08, 0.58), 0.012), ((-0.31, -0.08, 0.44), 0.012)], "celadon", 8)
    # Two white-jade cups & fresh green plums
    for ci, (cx, cy) in enumerate([(-0.02, -0.22), (-0.12, -0.28)]):
        bm_cp = bmesh.new()
        lathe(bm_cp, [(0.032, 0.33), (0.048, 0.40), (0.042, 0.40), (0.026, 0.35)], seg=16)
        create_obj(f"S09_Cup{ci}", bm_cp, c, M["jade_white"], "all", loc=(cx, cy, 0))
    # Sweeping waves of luminous golden bearded wheat ears on right/back
    for i in range(9):
        a = -0.7 + i * 0.28
        r = 0.44 + (i % 3) * 0.12
        add_wheat_stalk(c, M, f"S09_Wheat{i}", (math.cos(a) * r + 0.14, math.sin(a) * r + 0.10, 0.07), lean=(0.16, 0.08), h=0.72 + (i % 3) * 0.12, mat_k="wheat_gold")
    return c


def build_10_xiazhi(M):
    c = make_col("10_Xiazhi")
    add_plinth(c, M, "S10", top_mat="water_teal")
    add_lotus_flower(c, M, "S10_Lotus", center=(0, -0.04, 0.13), scale=1.02, mat_k="petal_pink")
    add_lotus_leaf(c, M, "S10_Leaf0", (-0.46, -0.24, 0.12), 0.25, 0.4)
    add_lotus_leaf(c, M, "S10_Leaf1", (0.45, -0.26, 0.13), 0.24, -0.7)
    add_lotus_leaf(c, M, "S10_Leaf2", (-0.38, 0.34, 0.12), 0.22, 2.0)
    # Brushed-brass Summer Solstice Equatorial Sundial with 12 raised hour ticks
    d_loc = Vector((0, 0.25, 0.78))
    d_rot = Euler((math.radians(52), 0, 0), "XYZ")
    for side in (-1, 1):
        add_tube(c, M, f"S10_Arm{side}", [((side * 0.28, 0.25, 0.10), 0.025), ((side * 0.36, 0.25, 0.44), 0.019), ((side * 0.34, 0.25, 0.78), 0.015)], "brass")
    bm_sd = bmesh.new()
    lathe(bm_sd, [(0.31, -0.018), (0.34, -0.010), (0.34, 0.010), (0.31, 0.018)], seg=36)
    create_obj("S10_DialPlate", bm_sd, c, M["brass"], "smart", loc=d_loc, rot=d_rot)
    add_torus(c, M, "S10_DialRim", 0.355, 0.014, "gold", rot=d_rot, loc=d_loc)
    bm_tk = bmesh.new()
    for ti in range(12):
        ta = ti / 12 * math.tau
        tl = 0.068 if ti % 3 == 0 else 0.044
        rm = 0.275 - tl * 0.5
        bmesh.ops.create_cube(bm_tk, size=1.0, matrix=Matrix.Translation((math.cos(ta) * rm, math.sin(ta) * rm, 0.020)) @ Matrix.Rotation(ta, 4, "Z") @ Matrix.Diagonal((tl, 0.011 if ti % 3 == 0 else 0.007, 0.008, 1.0)))
    create_obj("S10_Ticks", bm_tk, c, M["gold"], "flat", loc=d_loc, rot=d_rot)
    bm_gn = bmesh.new()
    lathe(bm_gn, [(0.005, -0.24), (0.016, 0), (0.004, 0.36)], seg=12)
    create_obj("S10_Gnomon", bm_gn, c, M["gold"], "all", loc=d_loc, rot=d_rot)
    return c


def build_11_xiaoshu(M):
    c = make_col("11_Xiaoshu")
    add_plinth(c, M, "S11", waist_mat="jade_green")
    # Tall segmented jade bamboo grove
    for bi, (bx, by, bh, lean) in enumerate([(-0.46, 0.24, 1.05, 0.14), (-0.30, 0.38, 0.92, 0.08), (-0.54, 0.04, 0.84, 0.18), (0.44, 0.28, 0.96, -0.14), (0.34, 0.40, 0.80, -0.10)]):
        segs = 5
        for k in range(segs):
            z0 = 0.07 + k * (bh / segs)
            z1 = z0 + bh / segs
            x0, x1 = bx + lean * (k / segs), bx + lean * ((k + 1) / segs)
            add_tube(c, M, f"S11_Bam{bi}_{k}", [((x0, by, z0), 0.030), ((x1, by, z1), 0.028)], "bamboo", 10)
            add_torus(c, M, f"S11_Node{bi}_{k}", 0.033, 0.006, "bamboo_gold", loc=(x1, by, z1), segM=16, segm=6)
    # Song carved stone garden lantern with warm glowing core
    bm_sl = bmesh.new()
    lathe(bm_sl, [(0.16, 0.07), (0.12, 0.14), (0.07, 0.18), (0.07, 0.40), (0.17, 0.44), (0.17, 0.48)], seg=6)
    create_obj("S11_StoneLanternBase", bm_sl, c, M["slate"], "flat", loc=(-0.06, 0.06, 0))
    bm_sc = bmesh.new()
    lathe(bm_sc, [(0.11, 0.48), (0.11, 0.64)], seg=6)
    create_obj("S11_LanternGlow", bm_sc, c, M["amber_glow"], "flat", loc=(-0.06, 0.06, 0))
    bm_sr = bmesh.new()
    lathe(bm_sr, [(0.24, 0.63), (0.16, 0.72), (0.04, 0.79), (0.01, 0.83)], seg=6)
    create_obj("S11_LanternRoof", bm_sr, c, M["slate"], "flat", loc=(-0.06, 0.06, 0))
    # Translucent round silk fan (团扇) resting on right front
    bm_fan = bmesh.new()
    lathe(bm_fan, [(0.22, -0.008), (0.22, 0.008)], seg=32)
    create_obj("S11_SilkFan", bm_fan, c, M["jade_white"], "smart", loc=(0.24, -0.22, 0.28), rot=(math.radians(66), math.radians(-18), 0.4))
    add_torus(c, M, "S11_FanRim", 0.225, 0.010, "rosewood", rot=(math.radians(66), math.radians(-18), 0.4), loc=(0.24, -0.22, 0.28))
    # Glowing firefly orbs drifting through bamboo dusk
    for fi, fp in enumerate([(0.14, 0.12, 0.78), (-0.24, -0.18, 0.66), (0.34, -0.04, 0.88), (-0.12, 0.34, 0.96), (0.08, -0.34, 0.54), (0.42, 0.16, 0.64)]):
        bm_ff = bmesh.new()
        bmesh.ops.create_icosphere(bm_ff, subdivisions=2, radius=0.022, matrix=Matrix.Translation(fp))
        create_obj(f"S11_Firefly{fi}", bm_ff, c, M["firefly"], "all")
    return c


def build_12_dashu(M):
    c = make_col("12_Dashu")
    add_plinth(c, M, "S12", top_mat="rosewood")
    # Wide chilled crystal-glass ice basin
    bm_gl = bmesh.new()
    lathe(bm_gl, [(0.34, 0.09), (0.52, 0.22), (0.56, 0.38), (0.52, 0.38), (0.46, 0.24), (0.30, 0.15)], seg=32)
    create_obj("S12_GlassBasin", bm_gl, c, M["ice"], "smart")
    # Faceted ice cubes glistening inside
    for i, (ix, iy, iz, rx, ry) in enumerate([(-0.18, 0.12, 0.28, 0.3, 0.4), (0.16, 0.14, 0.29, -0.4, 0.2), (0.04, -0.18, 0.27, 0.2, -0.5), (-0.14, -0.14, 0.30, 0.5, 0.1)]):
        bm_cb = bmesh.new()
        bmesh.ops.create_cube(bm_cb, size=0.14, matrix=Matrix.Translation((ix, iy, iz)) @ Euler((rx, ry, i)).to_matrix().to_4x4())
        create_obj(f"S12_IceCube{i}", bm_cb, c, M["ice"], "flat")
    # Sculpted crimson watermelon wedges with emerald rind rising out of ice!
    for wi, (wx, wy, wz, rz) in enumerate([(-0.04, 0.04, 0.42, 0.3), (0.18, -0.06, 0.38, -0.8)]):
        bm_w = bmesh.new()
        # Triangular wedge prism
        v0 = bm_w.verts.new((-0.20, -0.04, -0.08))
        v1 = bm_w.verts.new((0.20, -0.04, -0.08))
        v2 = bm_w.verts.new((0.0, -0.04, 0.24))
        v3 = bm_w.verts.new((-0.20, 0.04, -0.08))
        v4 = bm_w.verts.new((0.20, 0.04, -0.08))
        v5 = bm_w.verts.new((0.0, 0.04, 0.24))
        bm_w.faces.new((v0, v1, v2))
        bm_w.faces.new((v5, v4, v3))
        bm_w.faces.new((v0, v3, v4, v1))
        bm_w.faces.new((v1, v4, v5, v2))
        bm_w.faces.new((v2, v5, v3, v0))
        create_obj(f"S12_Melon{wi}", bm_w, c, M["melon_red"], "flat", loc=(wx, wy, wz), rot=(0.15, -0.1, rz))
    # Sculpted silver-gold summer thunderhead clouds floating above
    add_cloud_ribbon(c, M, "S12_CloudA", (-0.12, 0.22, 0.94), 1.4, "cloud_silver")
    add_cloud_ribbon(c, M, "S12_CloudB", (0.24, 0.14, 0.84), 1.05, "gold")
    return c


def build_13_liqiu(M):
    c = make_col("13_Liqiu")
    add_plinth(c, M, "S13", top_mat="slate")
    # Dark mirror pool with golden ripple rings
    for i, rr in enumerate([0.16, 0.30, 0.44]):
        add_torus(c, M, f"S13_GoldRipple{i}", rr, 0.007, "gold", loc=(-0.10, -0.16, 0.092))
    # Classical whitewashed garden wall with dark tiled coping on back
    bm_w = bmesh.new()
    bmesh.ops.create_cube(bm_w, size=1.0, matrix=Matrix.Translation((0.0, 0.38, 0.40)) @ Matrix.Diagonal((1.05, 0.10, 0.62, 1.0)))
    create_obj("S13_GardenWall", bm_w, c, M["plaster"], "flat")
    bm_rf = bmesh.new()
    bmesh.ops.create_cube(bm_rf, size=1.0, matrix=Matrix.Translation((0.0, 0.38, 0.74)) @ Matrix.Diagonal((1.14, 0.22, 0.08, 1.0)))
    create_obj("S13_WallCoping", bm_rf, c, M["roof_teal"], "flat")
    # Gnarled autumn paulownia/ginkgo tree arching forward
    add_tube(c, M, "S13_Tree", [((0.44, 0.18, 0.09), 0.056), ((0.40, 0.08, 0.52), 0.042), ((0.18, -0.06, 0.84), 0.024), ((-0.08, -0.14, 0.96), 0.012)], "bark")
    for i, p in enumerate([(0.34, 0.06, 0.66), (0.18, -0.02, 0.84), (0.00, -0.10, 0.94), (0.42, 0.14, 0.56)]):
        add_blossom(c, M, f"S13_Canopy{i}", p, 0.085, "osmanthus" if i % 2 == 0 else "wheat_gold", 6)
    # Hero Oversized Glowing Golden Ginkgo Fan Leaf spiraling downward ("一叶知秋")
    bm_lf = bmesh.new()
    seg = 12
    stem_v = bm_lf.verts.new((0, 0, 0))
    arc = [bm_lf.verts.new((math.cos(a) * 0.24, math.sin(a) * 0.24, 0.03 * math.sin(a * 4))) for a in [(-0.95 + i / seg * 1.9) for i in range(seg + 1)]]
    for i in range(seg):
        bm_lf.faces.new((stem_v, arc[i], arc[i + 1]))
    ret = bmesh.ops.extrude_face_region(bm_lf, geom=bm_lf.faces[:])
    bmesh.ops.translate(bm_lf, verts=[g for g in ret["geom"] if isinstance(g, bmesh.types.BMVert)], vec=Vector((0, 0, -0.016)))
    create_obj("S13_HeroGoldenLeaf", bm_lf, c, M["gold"], "all", loc=(-0.12, -0.18, 0.44), rot=(0.35, -0.25, 0.6))
    return c


def build_14_chushu(M):
    c = make_col("14_Chushu")
    add_plinth(c, M, "S14", waist_mat="water_cobalt", top_mat="water_cobalt")
    # Stepped riverside stone dock on left
    for i, (sx, sz) in enumerate([(-0.54, 0.22), (-0.42, 0.16), (-0.30, 0.11)]):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((sx, 0.16, sz)) @ Matrix.Diagonal((0.24, 0.44, 0.10, 1.0)))
        create_obj(f"S14_DockStep{i}", bm, c, M["slate"], "flat")
    add_boat(c, M, "S14_RiverBoat", loc=(-0.06, 0.06, 0.10), rot_z=-0.32, sc=1.05)
    # 3 Glowing Translucent Lotus River Lanterns floating downstream!
    for li, (lx, ly, sc) in enumerate([(0.34, -0.26, 0.38), (0.14, -0.38, 0.30), (0.48, 0.06, 0.32)]):
        add_lotus_flower(c, M, f"S14_Lantern{li}", center=(lx, ly, 0.10), scale=sc, mat_k="amber_glow")
    # Crisp high autumn sculpted white clouds floating above
    add_cloud_ribbon(c, M, "S14_HighCloudA", (-0.18, 0.18, 0.94), 1.35, "cloud_silver")
    add_cloud_ribbon(c, M, "S14_HighCloudB", (0.28, 0.24, 0.80), 0.95, "cloud_silver")
    return c


def build_15_bailu(M):
    c = make_col("15_Bailu")
    add_plinth(c, M, "S15", waist_mat="celadon_pale", top_mat="celadon_pale")
    # Graceful arching silver reed plumes sweeping over mirror wetland
    reed_specs = [
        ((-0.46, 0.16, 0.09), (0.30, -0.10), 0.88),
        ((-0.34, 0.28, 0.09), (0.34, -0.18), 0.98),
        ((-0.52, -0.06, 0.09), (0.26, 0.08), 0.76),
        ((0.46, 0.22, 0.09), (-0.32, -0.14), 0.92),
        ((0.36, 0.32, 0.09), (-0.28, -0.22), 0.82),
        ((0.50, -0.02, 0.09), (-0.24, 0.06), 0.72),
    ]
    for ri, (b0, ln, h) in enumerate(reed_specs):
        bx, by, bz = b0
        lx, ly = ln
        pts = [((bx, by, bz), 0.015), ((bx + lx * 0.4, by + ly * 0.4, bz + h * 0.55), 0.011), ((bx + lx * 0.95, by + ly * 0.95, bz + h * 0.92), 0.008), ((bx + lx * 1.25, by + ly * 1.25, bz + h * 0.86), 0.004)]
        add_tube(c, M, f"S15_Reed{ri}", pts, "reed_silver", 6)
        # Plume tuft + gleaming diamond morning dew pearl
        tip = Vector(pts[3][0])
        bm_p = bmesh.new()
        bmesh.ops.create_icosphere(bm_p, subdivisions=2, radius=0.048, matrix=Matrix.Translation(tip) @ Matrix.Diagonal((1.4, 0.65, 0.65, 1.0)))
        create_obj(f"S15_Plume{ri}", bm_p, c, M["snow"], "all")
        bm_d = bmesh.new()
        bmesh.ops.create_icosphere(bm_d, subdivisions=3, radius=0.044 if ri < 2 else 0.032, matrix=Matrix.Translation(tip + Vector((0, 0, -0.05))))
        create_obj(f"S15_DewJewel{ri}", bm_d, c, M["dew"], "all")
    # Central hero liquid-diamond dew sphere hovering over pale celadon pond
    bm_hero = bmesh.new()
    bmesh.ops.create_icosphere(bm_hero, subdivisions=4, radius=0.14, matrix=Matrix.Translation((0, -0.06, 0.34)))
    create_obj("S15_HeroDewSphere", bm_hero, c, M["dew"], "all")
    add_torus(c, M, "S15_DewRipple", 0.28, 0.007, "dew", loc=(0, -0.06, 0.095))
    return c


def build_16_qiufen(M):
    c = make_col("16_Qiufen")
    add_plinth(c, M, "S16", waist_mat="brass", trim_mat="gold")
    bm_rb = bmesh.new()
    lathe(bm_rb, [(0.62, 0.05), (0.58, 0.12), (0.48, 0.16), (0.42, 0.18)], seg=16)
    create_obj("S16_RosewoodBase", bm_rb, c, M["rosewood"], "smart")
    cz = 0.72
    for i in range(4):
        a = i / 4 * math.tau + math.pi / 4
        ca, sa = math.cos(a), math.sin(a)
        add_tube(c, M, f"S16_Arm{i}", [((ca * 0.44, sa * 0.44, 0.16), 0.028), ((ca * 0.62, sa * 0.62, 0.38), 0.022), ((ca * 0.64, sa * 0.64, cz), 0.015)], "brass")
    add_torus(c, M, "S16_Horizon", 0.64, 0.022, "brass", loc=(0, 0, cz))
    add_torus(c, M, "S16_Meridian", 0.58, 0.018, "gold", rot=(math.pi / 2, 0, 0), loc=(0, 0, cz))
    add_torus(c, M, "S16_Polar", 0.53, 0.015, "brass", rot=(math.pi / 2, 0, math.pi / 2), loc=(0, 0, cz))
    erot = Euler((math.radians(23.5), math.radians(14), 0), "XYZ")
    add_torus(c, M, "S16_Ecliptic", 0.69, 0.016, "gold", rot=erot, loc=(0, 0, cz))
    bm_n = bmesh.new()
    rm = erot.to_matrix()
    for i in range(24):
        a = i / 24 * math.tau
        wp = rm @ Vector((math.cos(a) * 0.69, math.sin(a) * 0.69, 0)) + Vector((0, 0, cz))
        bmesh.ops.create_icosphere(bm_n, subdivisions=2, radius=0.025 if i % 6 == 0 else 0.014, matrix=Matrix.Translation(wp))
    create_obj("S16_24Nodes", bm_n, c, M["gold"], "all")
    bm_bi = bmesh.new()
    lathe(bm_bi, [(0.085, -0.032), (0.105, -0.044), (0.275, -0.044), (0.305, -0.020), (0.305, 0.020), (0.275, 0.044), (0.105, 0.044), (0.085, 0.032), (0.085, -0.032)], seg=48, cap_b=False, cap_t=False)
    create_obj("S16_JadeBiMoon", bm_bi, c, M["jade_white"], "all", loc=(0, 0, cz), rot=(math.radians(80), 0, math.radians(15)))
    add_tube(c, M, "S16_OsmanthusBranch", [((0.52, -0.26, 0.10), 0.036), ((0.68, -0.18, 0.36), 0.026), ((0.76, -0.02, 0.62), 0.018), ((0.66, 0.16, 0.88), 0.010)], "bark")
    for gi, gp in enumerate([(0.66, -0.14, 0.38), (0.76, -0.02, 0.58), (0.72, 0.08, 0.74), (0.64, 0.18, 0.88)]):
        add_blossom(c, M, f"S16_Osm{gi}", gp, 0.060, "osmanthus", 6)
    return c


def build_17_hanlu(M):
    c = make_col("17_Hanlu")
    add_plinth(c, M, "S17", waist_mat="vermilion")
    add_mountain(c, M, "S17_Cliff", loc=(0.0, 0.06, 0.06), rx=0.66, ry=0.58, h=0.68, mat_k="slate")
    # Winding carved stone steps ascending right slope
    for si in range(7):
        t = si / 6.0
        a = -0.8 + t * 1.4
        r = 0.62 - t * 0.24
        bm_s = bmesh.new()
        bmesh.ops.create_cube(bm_s, size=1.0, matrix=Matrix.Translation((math.cos(a) * r, math.sin(a) * r - 0.04, 0.12 + t * 0.42)) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Diagonal((0.14, 0.10, 0.045, 1.0)))
        create_obj(f"S17_Step{si}", bm_s, c, M["jade_white"], "flat")
    # Summit octagonal crimson-roofed pavilion (重阳登高亭)
    add_pavilion(c, M, "S17_SummitPav", center=(0.0, 0.04, 0.64), sc=0.62, roof_k="vermilion", col_k="rosewood", tiers=1)
    # Fiery crimson maple tree & golden chrysanthemums
    add_tube(c, M, "S17_MapleTrunk", [((-0.44, -0.22, 0.10), 0.046), ((-0.50, -0.10, 0.46), 0.032), ((-0.38, 0.08, 0.74), 0.020)], "bark")
    for mi, mp in enumerate([(-0.50, -0.10, 0.56), (-0.40, 0.06, 0.74), (-0.30, 0.14, 0.82), (-0.54, -0.18, 0.44)]):
        add_blossom(c, M, f"S17_Maple{mi}", mp, 0.092, "maple_red", 6)
    for ki, kp in enumerate([(0.36, -0.32, 0.18), (0.24, -0.40, 0.16), (0.46, -0.20, 0.20)]):
        add_blossom(c, M, f"S17_Mum{ki}", kp, 0.062, "osmanthus", 7)
    return c


def build_18_shuangjiang(M):
    c = make_col("18_Shuangjiang")
    add_plinth(c, M, "S18", waist_mat="slate")
    add_mountain(c, M, "S18_FrostRock", loc=(-0.20, 0.18, 0.06), rx=0.46, ry=0.38, h=0.34, mat_k="slate", snow_cap=True)
    # Dramatic gnarled persimmon tree heavy with glowing orange-vermilion frosted persimmons
    add_tube(c, M, "S18_Trunk", [((-0.24, 0.16, 0.26), 0.066), ((-0.18, 0.06, 0.58), 0.050), ((0.06, -0.06, 0.84), 0.034), ((0.36, -0.14, 0.94), 0.020)], "bark")
    add_tube(c, M, "S18_BoughL", [((-0.14, 0.04, 0.62), 0.034), ((-0.42, -0.14, 0.78), 0.020), ((-0.54, -0.20, 0.84), 0.012)], "bark")
    persimmon_locs = [
        (0.08, -0.06, 0.76, 0.105),
        (0.32, -0.14, 0.86, 0.098),
        (-0.36, -0.12, 0.72, 0.095),
        (-0.50, -0.20, 0.78, 0.086),
        (0.20, 0.08, 0.82, 0.090),
        (-0.14, -0.16, 0.62, 0.088),
    ]
    for pi, (px, py, pz, pr) in enumerate(persimmon_locs):
        bm_p = bmesh.new()
        bmesh.ops.create_icosphere(bm_p, subdivisions=3, radius=pr, matrix=Matrix.Translation((px, py, pz)) @ Matrix.Diagonal((1.08, 1.08, 0.84, 1.0)))
        create_obj(f"S18_Persimmon{pi}", bm_p, c, M["persimmon"], "all")
        # White frost cap dusting top of each persimmon!
        bm_f = bmesh.new()
        lathe(bm_f, [(pr * 0.72, pz + pr * 0.58), (pr * 0.42, pz + pr * 0.76), (0.008, pz + pr * 0.82)], seg=12)
        create_obj(f"S18_FrostCap{pi}", bm_f, c, M["snow"], "all", loc=(px, py, 0))
    add_ice_spire(c, M, "S18_FrostShardA", (0.44, -0.22, 0.09), 0.26, 0.05, (0.12, -0.18, 0.4))
    add_ice_spire(c, M, "S18_FrostShardB", (0.52, -0.10, 0.09), 0.18, 0.038, (-0.1, -0.22, 1.1))
    return c


def build_19_lidong(M):
    c = make_col("19_Lidong")
    add_plinth(c, M, "S19", top_mat="water_teal")
    # Sheltered dark-wood veranda deck on left half
    bm_d = bmesh.new()
    bmesh.ops.create_cube(bm_d, size=1.0, matrix=Matrix.Translation((-0.14, 0.10, 0.13)) @ Matrix.Diagonal((0.92, 0.78, 0.10, 1.0)))
    create_obj("S19_PorchDeck", bm_d, c, M["rosewood"], "flat")
    # Traditional Terracotta Charcoal Brazier (红泥小火炉) with glowing embers!
    bm_st = bmesh.new()
    lathe(bm_st, [(0.20, 0.18), (0.24, 0.28), (0.22, 0.40), (0.17, 0.40), (0.17, 0.34)], seg=24)
    create_obj("S19_ClayStove", bm_st, c, M["terracotta"], "smart", loc=(-0.14, 0.08, 0))
    bm_em = bmesh.new()
    lathe(bm_em, [(0.16, 0.36), (0.14, 0.41)], seg=16)
    create_obj("S19_Embers", bm_em, c, M["amber_glow"], "all", loc=(-0.14, 0.08, 0))
    # Ceramic teapot warming atop brazier
    bm_tp = bmesh.new()
    lathe(bm_tp, [(0.10, 0.42), (0.17, 0.50), (0.15, 0.60), (0.08, 0.64), (0.095, 0.67), (0.025, 0.72)], seg=24)
    create_obj("S19_Teapot", bm_tp, c, M["celadon"], "all", loc=(-0.14, 0.08, 0))
    add_tube(c, M, "S19_Spout", [((0.02, 0.08, 0.52), 0.022), ((0.12, 0.08, 0.62), 0.014)], "celadon", 8)
    add_tube(c, M, "S19_Handle", [((-0.30, 0.08, 0.60), 0.015), ((-0.36, 0.08, 0.52), 0.015), ((-0.30, 0.08, 0.46), 0.015)], "celadon", 8)
    # Two warm tea cups
    for ci, (cx, cy) in enumerate([(0.12, -0.14), (-0.02, -0.20)]):
        bm_c = bmesh.new()
        lathe(bm_c, [(0.036, 0.18), (0.052, 0.25), (0.046, 0.25), (0.030, 0.20)], seg=16)
        create_obj(f"S19_Cup{ci}", bm_c, c, M["jade_white"], "all", loc=(cx, cy, 0))
    # Translucent first-ice sheets edging right pond
    for ii, (ix, iy, ir) in enumerate([(0.44, -0.18, 0.22), (0.48, 0.14, 0.20), (0.30, -0.40, 0.18)]):
        bm_i = bmesh.new()
        lathe(bm_i, [(ir, 0.085), (ir * 0.96, 0.115)], seg=6)
        create_obj(f"S19_FirstIce{ii}", bm_i, c, M["ice"], "flat", loc=(ix, iy, 0), rot=(0, 0, ii * 0.8))
    return c


def build_20_xiaoxue(M):
    c = make_col("20_Xiaoxue")
    add_plinth(c, M, "S20", waist_mat="slate")
    # Classical Chinese courtyard wall with warm candlelit circular moon-window (月洞花窗)
    bm_w = bmesh.new()
    bmesh.ops.create_cube(bm_w, size=1.0, matrix=Matrix.Translation((0.0, 0.24, 0.46)) @ Matrix.Diagonal((1.06, 0.12, 0.72, 1.0)))
    create_obj("S20_CourtWall", bm_w, c, M["plaster"], "flat")
    # Snow-dusted dark tiled roof ridge atop wall
    bm_rf = bmesh.new()
    bmesh.ops.create_cube(bm_rf, size=1.0, matrix=Matrix.Translation((0.0, 0.24, 0.85)) @ Matrix.Diagonal((1.18, 0.24, 0.09, 1.0)))
    create_obj("S20_WallRoof", bm_rf, c, M["roof_teal"], "flat")
    bm_sn = bmesh.new()
    bmesh.ops.create_cube(bm_sn, size=1.0, matrix=Matrix.Translation((0.0, 0.24, 0.91)) @ Matrix.Diagonal((1.14, 0.22, 0.04, 1.0)))
    create_obj("S20_RoofSnow", bm_sn, c, M["snow"], "flat")
    # Glowing circular candlelit moon-window + carved rosewood lattice bars!
    bm_gl = bmesh.new()
    lathe(bm_gl, [(0.24, -0.075), (0.24, 0.075)], seg=32)
    create_obj("S20_WindowGlow", bm_gl, c, M["amber_glow"], "smart", loc=(0.0, 0.24, 0.46), rot=(math.pi / 2, 0, 0))
    add_torus(c, M, "S20_WindowRim", 0.25, 0.022, "rosewood", rot=(math.pi / 2, 0, 0), loc=(0.0, 0.24, 0.46))
    for li in range(4):
        a = li / 4 * math.pi
        bm_bar = bmesh.new()
        bmesh.ops.create_cube(bm_bar, size=1.0, matrix=Matrix.Translation((0.0, 0.16, 0.46)) @ Matrix.Rotation(a, 4, "Y") @ Matrix.Diagonal((0.46, 0.02, 0.018, 1.0)))
        create_obj(f"S20_Lattice{li}", bm_bar, c, M["rosewood"], "flat")
    # Twisting winter plum branch in foreground with swelling ruby buds
    add_tube(c, M, "S20_PlumTwig", [((-0.48, -0.26, 0.09), 0.046), ((-0.38, -0.18, 0.44), 0.032), ((-0.14, -0.16, 0.68), 0.020), ((0.18, -0.14, 0.78), 0.011)], "bark")
    for bi, bp in enumerate([(-0.34, -0.18, 0.48), (-0.16, -0.16, 0.68), (0.04, -0.14, 0.74), (0.18, -0.14, 0.78)]):
        add_blossom(c, M, f"S20_PlumBud{bi}", bp, 0.046, "plum_crimson", 5)
    return c


def build_21_daxue(M):
    c = make_col("21_Daxue")
    add_plinth(c, M, "S21", top_mat="ice")
    # Twin steep snow-covered canyon cliffs flanking frozen jade river (寒江独钓)
    add_mountain(c, M, "S21_CliffLeft", loc=(-0.44, 0.10, 0.06), rx=0.40, ry=0.48, h=0.82, mat_k="slate", snow_cap=True)
    add_mountain(c, M, "S21_CliffRight", loc=(0.46, 0.18, 0.06), rx=0.38, ry=0.44, h=0.92, mat_k="slate", snow_cap=True)
    # Miniature snow-roofed cliff pavilion on right peak
    add_pavilion(c, M, "S21_CliffPav", center=(0.44, 0.16, 0.80), sc=0.38, roof_k="snow", col_k="rosewood", tiers=1)
    # Frosted pine clinging to left cliff
    add_tube(c, M, "S21_PineTrunk", [((-0.38, 0.06, 0.70), 0.036), ((-0.26, 0.02, 0.90), 0.024), ((-0.10, 0.00, 0.96), 0.014)], "bark")
    for pi, pp in enumerate([(-0.28, 0.04, 0.92), (-0.14, 0.00, 0.98), (-0.36, 0.10, 0.84)]):
        bm_pf = bmesh.new()
        bmesh.ops.create_icosphere(bm_pf, subdivisions=2, radius=0.11, matrix=Matrix.Translation(pp) @ Matrix.Diagonal((1.4, 1.1, 0.45, 1.0)))
        create_obj(f"S21_PineBough{pi}", bm_pf, c, M["snow"], "all")
    # Solitary wooden fishing boat + bamboo-hat figure in the icy canyon river!
    add_boat(c, M, "S21_LoneBoat", loc=(0.02, -0.18, 0.10), rot_z=0.18, sc=0.90)
    bm_hat = bmesh.new()
    lathe(bm_hat, [(0.075, 0.22), (0.04, 0.26), (0.004, 0.28)], seg=12)
    create_obj("S21_BambooHat", bm_hat, c, M["snow"], "flat", loc=(0.04, -0.18, 0.0))
    bm_body = bmesh.new()
    lathe(bm_body, [(0.045, 0.13), (0.035, 0.22)], seg=10)
    create_obj("S21_Fisherman", bm_body, c, M["bamboo_gold"], "smart", loc=(0.04, -0.18, 0.0))
    return c


def build_22_dongzhi(M):
    c = make_col("22_Dongzhi")
    add_plinth(c, M, "S22", waist_mat="vermilion", trim_mat="gold")
    # Three-tier circular Imperial White-Jade Celestial Altar (冬至祭天圜丘坛)
    for ti, (rad, z0, z1) in enumerate([(0.74, 0.06, 0.15), (0.54, 0.15, 0.24), (0.36, 0.24, 0.33)]):
        bm_t = bmesh.new()
        lathe(bm_t, [(rad, z0), (rad, z1 - 0.015), (rad * 0.96, z1)], seg=32)
        create_obj(f"S22_Altar{ti}", bm_t, c, M["jade_white"], "smart")
    for i in range(12):
        a = i / 12 * math.tau
        bm_p = bmesh.new()
        lathe(bm_p, [(0.020, 0.15), (0.018, 0.25), (0.026, 0.27), (0.010, 0.29)], seg=8)
        create_obj(f"S22_Post{i}", bm_p, c, M["jade_white"], "all", loc=(math.cos(a) * 0.68, math.sin(a) * 0.68, 0))
    # Authentic Chinese Winter Solstice Jade & Brass Gnomon (圭表台!)
    bm_gui = bmesh.new()
    bmesh.ops.create_cube(bm_gui, size=1.0, matrix=Matrix.Translation((0.06, 0.0, 0.36)) @ Matrix.Diagonal((0.52, 0.10, 0.06, 1.0)))
    create_obj("S22_GuiRule", bm_gui, c, M["brass"], "flat")
    bm_biao = bmesh.new()
    bmesh.ops.create_cube(bm_biao, size=1.0, matrix=Matrix.Translation((-0.16, 0.0, 0.66)) @ Matrix.Diagonal((0.06, 0.06, 0.64, 1.0)))
    create_obj("S22_BiaoPillar", bm_biao, c, M["gold"], "flat")
    # Crimson winter plum arching gracefully over solstice gnomon
    add_tube(c, M, "S22_PlumTree", [((-0.52, -0.20, 0.14), 0.052), ((-0.54, 0.02, 0.48), 0.038), ((-0.34, 0.22, 0.80), 0.024), ((0.06, 0.26, 1.02), 0.013)], "bark")
    for pi, pp in enumerate([(-0.48, 0.08, 0.56), (-0.34, 0.22, 0.80), (-0.12, 0.26, 0.94), (0.08, 0.26, 1.02)]):
        add_blossom(c, M, f"S22_Plum{pi}", pp, 0.066, "plum_crimson", 5)
    return c


def build_23_xiaohan(M):
    c = make_col("23_Xiaohan")
    add_plinth(c, M, "S23", waist_mat="ice", top_mat="snow")
    # Upturned snow-covered classical palace roof corner hung with glistening refractive icicles
    add_pavilion(c, M, "S23_SnowPav", center=(-0.14, 0.14, 0.14), sc=0.84, roof_k="snow", col_k="vermilion", tiers=1)
    # 6 Hanging crystal-clear icicles around the upturned eaves!
    for i in range(6):
        a = i / 6 * math.tau
        ix, iy = -0.14 + math.cos(a) * 0.40, 0.14 + math.sin(a) * 0.40
        add_ice_spire(c, M, f"S23_Icicle{i}", (ix, iy, 0.54), 0.22 + (i % 2) * 0.06, 0.026, (math.pi, 0, 0))
    # Gnarled dark branch bursting with waxy golden wintersweet (蜡梅) blossoms!
    add_tube(c, M, "S23_WintersweetBranch", [((0.46, -0.24, 0.09), 0.050), ((0.52, -0.10, 0.42), 0.036), ((0.36, 0.08, 0.72), 0.022), ((0.14, 0.18, 0.92), 0.012)], "bark")
    for wi, wp in enumerate([(0.50, -0.10, 0.46), (0.42, 0.00, 0.64), (0.30, 0.10, 0.78), (0.14, 0.18, 0.92), (0.44, -0.18, 0.34)]):
        add_blossom(c, M, f"S23_Wintersweet{wi}", wp, 0.064, "wintersweet", 5)
    add_ice_spire(c, M, "S23_IceSpire", (0.42, 0.28, 0.09), 0.36, 0.065, (-0.12, -0.15, 0.5))
    return c


def build_24_dahan(M):
    c = make_col("24_Dahan")
    add_plinth(c, M, "S24", waist_mat="vermilion", trim_mat="gold", top_mat="snow")
    # Iconic Forbidden-City Snow-Covered Vermilion Palace Wall & Glazed Gold Tile Coping
    bm_w = bmesh.new()
    bmesh.ops.create_cube(bm_w, size=1.0, matrix=Matrix.Translation((0.0, 0.34, 0.42)) @ Matrix.Diagonal((1.08, 0.14, 0.66, 1.0)))
    create_obj("S24_PalaceWall", bm_w, c, M["vermilion"], "flat")
    bm_g = bmesh.new()
    bmesh.ops.create_cube(bm_g, size=1.0, matrix=Matrix.Translation((0.0, 0.34, 0.78)) @ Matrix.Diagonal((1.18, 0.26, 0.10, 1.0)))
    create_obj("S24_GoldTiles", bm_g, c, M["roof_gold"], "flat")
    bm_sn = bmesh.new()
    bmesh.ops.create_cube(bm_sn, size=1.0, matrix=Matrix.Translation((0.0, 0.34, 0.85)) @ Matrix.Diagonal((1.12, 0.22, 0.05, 1.0)))
    create_obj("S24_WallSnow", bm_sn, c, M["snow"], "flat")
    # Stepped Imperial White-Jade Snow Stairs
    for ti, (rad, z0, z1) in enumerate([(0.52, 0.08, 0.16), (0.38, 0.16, 0.24)]):
        bm_st = bmesh.new()
        lathe(bm_st, [(rad, z0), (rad * 0.95, z1)], seg=24)
        create_obj(f"S24_Stair{ti}", bm_st, c, M["jade_white"], "smart", loc=(0, -0.06, 0))
    # Grand Glowing Hexagonal Imperial Silk Palace Lantern centered in snow courtyard!
    add_palace_lantern(c, M, "S24", z0=0.24, sc=0.95)
    # Flanking glacial ice crystals + rising New-Year golden embers
    add_ice_spire(c, M, "S24_IceL", (-0.50, -0.22, 0.09), 0.32, 0.055, (0.14, 0.18, 0.2))
    add_ice_spire(c, M, "S24_IceR", (0.50, -0.22, 0.09), 0.28, 0.050, (0.12, -0.16, 0.9))
    for ei, ep in enumerate([(-0.34, -0.04, 0.92), (0.32, -0.08, 0.86), (0.14, -0.28, 1.04), (-0.18, -0.24, 0.78)]):
        bm_e = bmesh.new()
        bmesh.ops.create_icosphere(bm_e, subdivisions=2, radius=0.024, matrix=Matrix.Translation(ep))
        create_obj(f"S24_Ember{ei}", bm_e, c, M["amber_glow"], "all")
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


def render_24_contact_sheet(cols):
    # Lay out all 24 sculpted models in an orderly 6x4 gallery matrix (4 rows: Spring, Summer, Autumn, Winter)
    spacing_x, spacing_y = 2.45, 2.55
    for idx, col in enumerate(cols):
        row = idx // 6
        col_i = idx % 6
        ox = (col_i - 2.5) * spacing_x
        oz = (1.5 - row) * spacing_y
        for obj in col.objects:
            obj.location.x += ox
            obj.location.z += oz

    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 18
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = "OPENIMAGEDENOISE"
    scene.render.resolution_x = 1800
    scene.render.resolution_y = 1200
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = PREVIEW_OUT

    world = bpy.data.worlds.new("MuseumWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.032, 0.045, 0.072, 1.0)
    bg.inputs["Strength"].default_value = 0.9

    lcol = make_col("25_Studio_LookDev")
    for lname, energy, size, loc, rot, rgb in [
        ("KeyLight", 2400, 12.0, (4.0, -14.0, 9.0), (math.radians(55), 0, math.radians(15)), (1.0, 0.94, 0.86)),
        ("FillLight", 1100, 14.0, (-8.0, -10.0, 4.0), (math.radians(72), 0, math.radians(-35)), (0.72, 0.86, 1.0)),
        ("RimLight", 1600, 12.0, (0.0, 10.0, 8.0), (math.radians(125), 0, 0), (1.0, 0.88, 0.72)),
    ]:
        ld = bpy.data.lights.new(lname, type="AREA")
        ld.energy = energy
        ld.size = size
        ld.color = rgb
        lo = bpy.data.objects.new(lname, ld)
        lo.location = Vector(loc)
        lo.rotation_euler = Euler(rot, "XYZ")
        lcol.objects.link(lo)

    cd = bpy.data.cameras.new("SheetCam")
    cd.type = "ORTHO"
    cd.ortho_scale = 16.5
    co = bpy.data.objects.new("SheetCam", cd)
    co.location = Vector((0.0, -18.0, 5.4))
    co.rotation_euler = (Vector((0.0, 0.0, 0.3)) - co.location).to_track_quat("-Z", "Y").to_euler()
    lcol.objects.link(co)
    scene.camera = co

    bpy.ops.render.render(write_still=True)
    print(f"SHEET_OK {PREVIEW_OUT}")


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
        print(f"GLB_OK {slug}.glb ({kb:.1f} KB, {len(col.objects)} meshes)")

    print(f"ALL_24_GLB_READY count={len(cols)} total_mb={tot_kb/1024:.2f}")
    render_24_contact_sheet(cols)
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    print(f"BLEND_OK {BLEND_OUT}")


if __name__ == "__main__":
    main()
