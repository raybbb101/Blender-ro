"""KAIRO ARACHNE-08 : a small clockwork-precise mechanical spider (units: mm, root scaled 0.001).

Drive train (all teeth are real involute / face-gear teeth and mesh in phase):
  coreless motor 9T -> A wheel 44T | A pinion 10T -> B wheel 40T | B pinion 12T -> main wheel 60T
  main wheel shares the central arbor with the 64T crown (face) gear, which drives eight 14T radial
  pinions. Each pinion shaft ends in a crank whose pin pushes a ball-jointed piston into the femur.
"""
import math
from mathutils import Euler
from lib import *

# ---------------- design constants ----------------
LEGS = [('R1', 40), ('R2', 76), ('R3', 110), ('R4', 146), ('L1', -40), ('L2', -76), ('L3', -110), ('L4', -146)]
OFFS = {'L1': 0.0, 'R2': 0.0, 'L3': 0.0, 'R4': 0.0, 'R1': 0.5, 'L2': 0.5, 'R3': 0.5, 'L4': 0.5}
LSCALE = {1: 1.12, 2: 1.0, 3: 0.94, 4: 1.08}
DUTY = 0.6
PMID = (1 + DUTY) / 2
Z_HIP, R_HIP = 24.0, 18.0
LF, LT, LTA, TAU = 22.0, 30.0, 13.0, R(-22)
FOOT_Z = 0.55           # rubber pad radius: tarsus tip sits this high when the pad touches the floor
REACH = 33.0
CROWN_N, PIN_N, M_DRV = 64, 14, 0.3
CROWN_Z0 = 15.0         # crown disk 15.0..16.0, teeth to 16.65
ZP = 16.0 + 0.33 + PIN_N * M_DRV / 2   # pinion axis height
R_PIN = 9.6
R_CRANK = 20.4          # crank disk inner face
CRANK_E = 1.7
# watch-style train (module 0.2)
M_TR = 0.2
GB = Vector((7.2 * math.cos(R(120)), 7.2 * math.sin(R(120)), 0))
GA = GB + Vector((5.0 * math.cos(R(10)), 5.0 * math.sin(R(10)), 0))
GM = GA + Vector((5.3 * math.cos(R(-70)), 5.3 * math.sin(R(-70)), 0))
TRAIN = {  # name: (centre, beta from driver, N driver, N driven)
    'B': (GB, R(120), 60, 12),
    'A': (GA, R(10), 40, 10),
    'M': (GM, R(-70), 44, 9),
}
HEAD_Y = -14.6


def leg_dir(az):
    a = R(az)
    return Vector((-math.sin(a), -math.cos(a), 0))   # forward = -Y, right side = -X


def leg_angle(az):
    d = leg_dir(az)
    return math.atan2(d.y, d.x)


def crank_psi(nm, az):
    ad = leg_angle(az)
    s = math.pi + math.pi / PIN_N + 2 * math.pi * (PMID - OFFS[nm]) - (CROWN_N / PIN_N) * ad
    return -s


def drive_spin(P, az):
    """pinion/crank rotation about its outward axis for global gait cycle count P."""
    return math.pi + math.pi / PIN_N + 2 * math.pi * P - (CROWN_N / PIN_N) * leg_angle(az)


def crown_angle(P):
    return 2 * math.pi * (PIN_N / CROWN_N) * P


def mesh_follow(th1, beta, n1, n2):
    return beta + math.pi - (n1 / n2) * (th1 - beta) - math.pi / n2


def train_angles(P):
    c = crown_angle(P)
    b = mesh_follow(c, TRAIN['B'][1], 60, 12)
    a = mesh_follow(b, TRAIN['A'][1], 40, 10)
    m = mesh_follow(a, TRAIN['M'][1], 44, 9)
    return c, b, a, m


# ---------------- materials ----------------
def materials():
    return dict(
        TI=pmat('Titanium_Gunmetal', '#8a8f97', 0.36, 1.0, aniso=0.25),
        TID=pmat('Titanium_Dark', '#4a4d53', 0.32, 1.0),
        BRASS=pmat('Brass', '#d8ad62', 0.2, 1.0),
        GOLD=pmat('Gold_Plate', '#efc977', 0.16, 1.0),
        STEEL=pmat('Steel_Polished', '#d9dce0', 0.1, 1.0),
        SATIN=pmat('Steel_Satin', '#b9bdc2', 0.28, 1.0, aniso=0.4),
        BLUE=pmat('Blued_Steel', '#2346a0', 0.2, 1.0, coat=0.4),
        RUBY=pmat('Ruby_Jewel', '#c0102c', 0.03, 0.0, coat=1.0, trans=0.55, ior=1.76),
        GLASS=pmat('Sapphire_Glass', '#f2f6fa', 0.0, 0.0, trans=1.0, ior=1.77),
        ANO=pmat('Black_Anodized', '#1d1e22', 0.34, 0.85),
        RUBBER=pmat('Rubber', '#141414', 0.78, 0.0),
        COPPER=pmat('Copper_Winding', '#c46e36', 0.24, 1.0),
        LENS=pmat('Eye_Lens', '#06090c', 0.02, 0.0, coat=1.0),
        EYE_C=pmat('Eye_Glow_Cyan', '#08262b', 0.3, 0.0, emis='#38e8ff', emis_str=6.0),
        EYE_R=pmat('Eye_Glow_Red', '#2a0505', 0.3, 0.0, emis='#ff3322', emis_str=5.0),
        PCB=pmat('PCB_Black', '#16191b', 0.45, 0.0, coat=0.5),
        CHIP=pmat('Chip_Epoxy', '#0d0d0e', 0.5, 0.0),
        LED=pmat('LED_Green', '#0b2a10', 0.2, 0.0, emis='#4dff6a', emis_str=4.0),
        WIRE_R=pmat('Wire_Red', '#9c1a1d', 0.45, 0.0, coat=0.3),
        WIRE_K=pmat('Wire_Black', '#151515', 0.5, 0.0, coat=0.3),
        CELL=pmat('Cell_Steel', '#cfd3d8', 0.16, 1.0),
        CERAMIC=pmat('Ceramic_White', '#e9e5dc', 0.4, 0.0),
    )


# ---------------- generic builders ----------------
def bev(o, w, segs=2, angle=35):
    m = o.modifiers.new('Bevel', 'BEVEL')
    m.width = w
    m.segments = segs
    m.limit_method = 'ANGLE'
    m.angle_limit = R(angle)
    m.use_clamp_overlap = True
    return m


def cylz(name, r, z0, z1, material, segs=32, bv=0.0, x=0.0, y=0.0, r2=None):
    bm = bmesh.new()
    bm_cyl(bm, r, z1 - z0, loc=(x, y, (z0 + z1) / 2), segs=segs, r2=r2)
    o = new_obj(name, bm, material)
    if bv:
        bev(o, bv)
    return o


def boxm(name, size, loc, material, bv=0.1, rot=None):
    bm = bmesh.new()
    bm_box(bm, size, loc, rot or (0, 0, 0))
    o = new_obj(name, bm, material)
    if bv:
        bev(o, bv)
    return o


def sphere(name, r, loc, material, seg=20, scale=(1, 1, 1)):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=max(8, seg // 2), radius=r,
                              matrix=Matrix.Translation(Vector(loc)) @ Matrix.Diagonal((*scale, 1)))
    return new_obj(name, bm, material)


def torus(name, R0, r, loc, material, rot=(0, 0, 0), seg=32, mseg=10):
    bm = bmesh.new()
    verts = []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        ring = []
        for j in range(mseg):
            b = 2 * math.pi * j / mseg
            p = Vector(((R0 + r * math.cos(b)) * math.cos(a), (R0 + r * math.cos(b)) * math.sin(a), r * math.sin(b)))
            ring.append(bm.verts.new(p))
        verts.append(ring)
    for i in range(seg):
        for j in range(mseg):
            a, b = verts[i], verts[(i + 1) % seg]
            bm.faces.new((a[j], b[j], b[(j + 1) % mseg], a[(j + 1) % mseg]))
    bmesh.ops.transform(bm, matrix=M(loc, rot), verts=bm.verts)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return new_obj(name, bm, material)


def taper(name, points, r0, r1, material, n=8, ring=12, caps=True):
    pts = catmull(points, n)
    bm = bmesh.new()
    rings = []
    N = len(pts)
    prev = None
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, N - 1)] - pts[max(i - 1, 0)]).normalized()
        if prev is None:
            up = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))
            nrm = t.cross(up).normalized()
        else:
            nrm = (prev - t * prev.dot(t)).normalized()
        prev = nrm
        bi = t.cross(nrm)
        r = r0 + (r1 - r0) * i / (N - 1)
        rings.append([bm.verts.new(p + r * (math.cos(2 * math.pi * k / ring) * nrm + math.sin(2 * math.pi * k / ring) * bi))
                      for k in range(ring)])
    for a, b in zip(rings, rings[1:]):
        for k in range(ring):
            bm.faces.new((a[k], a[(k + 1) % ring], b[(k + 1) % ring], b[k]))
    if caps:
        bm.faces.new(rings[0][::-1])
        bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return new_obj(name, bm, material)


def hull2d(pts):
    pts = sorted(set((round(p[0], 4), round(p[1], 4)) for p in pts))

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cross(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


def stadium(x0, x1, r0, r1, n=10, y=0.0):
    """2D outline around two circles (x0,y) r0 and (x1,y) r1 (CCW)."""
    pts = []
    for i in range(n + 1):
        a = -math.pi / 2 + math.pi * i / n
        pts.append((x1 + r1 * math.cos(a), y + r1 * math.sin(a)))
    for i in range(n + 1):
        a = math.pi / 2 + math.pi * i / n
        pts.append((x0 + r0 * math.cos(a), y + r0 * math.sin(a)))
    return pts


def screw(name, r, loc, material, axis=(0, 0, 1), h=None, slot=True):
    """Watch screw: domed blued head with a slot, local axis Z."""
    h = h or r * 0.7
    parts = [cylz(name + '_h', r, 0, h * 0.75, material, segs=20, bv=r * 0.18)]
    parts.append(sphere(name + '_d', r * 0.92, (0, 0, h * 0.6), material, seg=16, scale=(1, 1, 0.42)))
    o = fuse(name, parts)
    if slot:
        cut = boxm(name + '_cut', (r * 2.4, r * 0.28, h * 1.2), (0, 0, h * 0.95), material, bv=0)
        b = o.modifiers.new('slot', 'BOOLEAN')
        b.object = cut
        b.operation = 'DIFFERENCE'
        b.solver = 'EXACT'
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.select_all(action='DESELECT')
        o.select_set(True)
        bpy.ops.object.modifier_apply(modifier='slot')
        bpy.data.objects.remove(cut)
    o.rotation_euler = axis_rot(axis, (1, 0, 0) if abs(Vector(axis).x) < 0.9 else (0, 1, 0))
    o.location = loc
    return o


def bake_xform(o):
    """Apply loc/rot into mesh data (keeps the object at the origin)."""
    o.data.transform(o.matrix_basis)
    o.matrix_basis = Matrix.Identity(4)
    return o


def group(name, parts):
    """bake every part's transform then fuse (all parts built in a common frame)."""
    for p in parts:
        if p.type == 'MESH':
            for m in list(p.modifiers):
                pass
    objs = []
    for p in parts:
        bpy.ops.object.select_all(action='DESELECT')
        bpy.context.view_layer.objects.active = p
        p.select_set(True)
        bpy.ops.object.convert(target='MESH')
        bake_xform(p)
        objs.append(p)
    o = fuse(name, objs)
    o.data.shade_smooth()
    o.data.set_sharp_from_angle(angle=R(35))
    return o


PART_LIST = []


def part(o, ja, cat, desc, ex=(0, 0, 0), parent=None):
    o['ja'] = ja
    o['cat'] = cat
    o['desc'] = desc
    o['ex'] = [round(v, 3) for v in ex]
    if parent is not None:
        o.parent = parent
        o.matrix_parent_inverse = Matrix.Identity(4)
    PART_LIST.append(o)
    return o


def node(name, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    e = empty(name, loc, rot)
    e.empty_display_size = 1.5
    if parent is not None:
        e.parent = parent
        e.matrix_parent_inverse = Matrix.Identity(4)
    return e


# ---------------- leg kinematics ----------------
def leg_geom(nm):
    s = LSCALE[int(nm[1])]
    return LF * s, LT * s, LTA * s


def ik(nm, az, foot):
    """foot: Vector in Body frame (mm). returns yaw, femur pitch a, knee k (radians)."""
    d = leg_dir(az)
    t = Vector((0, 0, 1)).cross(d)
    hip = d * R_HIP + Vector((0, 0, Z_HIP))
    v = foot - hip
    x, y = v.dot(d), v.dot(t)
    yaw = math.atan2(y, x)
    r = math.hypot(x, y)
    h = v.z
    L1, LT_, LTA_ = leg_geom(nm)
    ex, ez = LT_ + LTA_ * math.cos(TAU), LTA_ * math.sin(TAU)
    L2 = math.hypot(ex, ez)
    dl = math.atan2(ez, ex)
    D = max(1e-6, min(math.hypot(r, h), L1 + L2 - 1e-4))
    ca = max(-1, min(1, (L1 * L1 + D * D - L2 * L2) / (2 * L1 * D)))
    a = math.atan2(h, r) + math.acos(ca)
    e = math.atan2(h - L1 * math.sin(a), r - L1 * math.cos(a))
    k = (e - dl) - a
    return yaw, a, k


def home_foot(nm, az):
    s = LSCALE[int(nm[1])]
    d = leg_dir(az)
    return d * (R_HIP + REACH * s) + Vector((0, 0, FOOT_Z))


# ---------------- per-part assembly helpers ----------------
def place(objs, loc=(0, 0, 0), rot=(0, 0, 0)):
    Mx = Matrix.Translation(Vector(loc)) @ Euler(rot).to_matrix().to_4x4()
    for o in objs:
        o.matrix_basis = Mx @ o.matrix_basis
    return objs


def lbl(o, ja, desc=None):
    o['pja'] = ja
    if desc:
        o['pdesc'] = desc
    return o


def solid(o):
    """apply modifiers / convert, keep the object transform (so identical parts share mesh data in the GLB)."""
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.view_layer.objects.active = o
    o.select_set(True)
    if o.type != 'MESH' or len(o.modifiers):
        bpy.ops.object.convert(target='MESH')
    o.data.shade_smooth()
    o.data.set_sharp_from_angle(angle=R(35))
    o.select_set(False)
    return o


ASMS = []


def assembly(name, pieces, ja, cat, desc, ex, parent, spread=1.0, loc=(0, 0, 0), rot=(0, 0, 0)):
    a = node(name, parent, loc, rot)
    for i, p in enumerate(pieces):
        solid(p)
        nm = f'{name}_{i:02d}'
        p.name = nm
        p.data.name = nm
        p.parent = a
        p.matrix_parent_inverse = Matrix.Identity(4)
        p['ja'] = p.get('pja') or ja
        p['cat'] = cat
        p['asm'] = ja
        p['desc'] = p.get('pdesc') or desc
        for k in ('pja', 'pdesc'):
            if k in p:
                del p[k]
        PART_LIST.append(p)
    ASMS.append(dict(node=a, pieces=pieces, ex=Vector(ex), spread=spread))
    return a


def ball_bearing(pre, ro, ri, w, n, MT, axis_rot=(0, 0, 0), loc=(0, 0, 0)):
    rm = (ro + ri) / 2
    br = (ro - ri) * 0.26
    out = [lbl(curve2d(pre + '_or', [circle_pts(ro, 40), circle_pts(rm + br * 0.7, 40)], w, MT['STEEL'], bev=w * 0.12), 'ベアリング外輪'),
           lbl(curve2d(pre + '_ir', [circle_pts(rm - br * 0.7, 40), circle_pts(ri, 32)], w, MT['STEEL'], bev=w * 0.12), 'ベアリング内輪'),
           lbl(curve2d(pre + '_cg', [circle_pts(rm + br * 0.35, 40), circle_pts(rm - br * 0.35, 40)], w * 0.35, MT['BRASS'], bev=0.01), 'ボールリテーナー（真鍮）')]
    for k in range(n):
        a = 2 * math.pi * k / n
        out.append(lbl(sphere(pre + f'_b{k}', br, (rm * math.cos(a), rm * math.sin(a), 0), MT['STEEL'], seg=12), 'ベアリング鋼球'))
    return place(out, loc, axis_rot)


def hexbolt(name, r, loc, MT, axis=(0, 0, 1)):
    h = cylz(name + '_h', r, 0, r * 0.7, MT['TID'], segs=6, bv=r * 0.12)
    w_ = cylz(name + '_w', r * 1.25, -r * 0.18, 0, MT['SATIN'], segs=20)
    o = fuse(name, [h, w_])
    o.rotation_euler = axis_rot(axis, (1, 0, 0) if abs(Vector(axis).x) < 0.9 else (0, 1, 0))
    o.location = loc
    return lbl(o, '六角ボルト（チタン）')


def strip(name, size, loc, MT, rot=(0, 0, 0), col='GLOW_C'):
    return lbl(boxm(name, size, loc, MT[col], bv=min(size) * 0.3, rot=rot), '発光ライン（エネルギー導光体）' if col == 'GLOW_C' else '警告ランプ（アンバー）')


# ---------------- the build ----------------
def build_spider():
    collection('MechSpider')
    MT = materials()
    MT['GLOW_C'] = pmat('Glow_Cyan', '#0a2a30', 0.3, 0.0, emis='#3de8ff', emis_str=8.0)
    MT['GLOW_A'] = pmat('Glow_Amber', '#2e1a04', 0.3, 0.0, emis='#ffa024', emis_str=6.0)
    MT['CORE'] = pmat('Plasma_Core', '#0b2c3a', 0.2, 0.0, emis='#6ff2ff', emis_str=14.0)
    PART_LIST.clear()
    ASMS.clear()
    root = node('Spider')
    root.scale = (0.001, 0.001, 0.001)
    body = node('Body', root)

    # ===== bottom (sternum) plate =====
    out = circle_pts(14.6, 96)
    holes = spoke_holes(12.6, 3.2, 6, 2.2, phase=R(30))
    holes.append(circle_pts(0.55, 20))
    p = lbl(curve2d('BP', [out] + holes, 1.0, MT['TI'], bev=0.12), 'ベースプレート（胸板）')
    p.location.z = 14.1
    pcs = [p, lbl(cylz('BPj', 0.7, 14.55, 14.75, MT['RUBY'], segs=20), 'ルビー軸受（中心）'),
           lbl(cylz('BPc', 1.25, 14.55, 14.7, MT['GOLD'], segs=24), '金シャトン')]
    pcs += [screw(f'BPs{i}', 0.55, (13.6 * math.cos(R(i * 60)), 13.6 * math.sin(R(i * 60)), 14.6), MT['BLUE']) for i in range(6)]
    pcs += [lbl(strip(f'BPl{i}', (5.0, 0.35, 0.25), (14.65 * math.cos(R(i * 60 + 30)), 14.65 * math.sin(R(i * 60 + 30)), 14.1), MT, rot=(0, 0, R(i * 60 + 120))), '発光ライン（胸板側面）') for i in range(6)]
    assembly('BasePlate', pcs, 'ベースプレート', 'フレーム',
             'チタン削り出しの底板。6本スポークで軽量化し、側面にシアンの導光ラインが走る。', (0, 0, -16), body, 1.6)

    # ===== crown gear =====
    disk_holes = spoke_holes(7.6, 2.2, 6, 1.4, curve=R(8))
    cd = lbl(curve2d('CrD', [circle_pts(11.0, 128)] + disk_holes + [circle_pts(0.5, 16)], 1.0, MT['BRASS'], bev=0.1), 'クラウンギア本体 64T',
             '上面に64枚の歯を持つフェースギア（モジュール0.3）。8本の脚ピニオンを同時に駆動する心臓部。')
    cd.location.z = 0.5
    bm = bmesh.new()
    pitch = 2 * math.pi / CROWN_N
    for k in range(CROWN_N):
        c = k * pitch
        vs = []
        for r in (8.5, 10.7):
            wb = (pitch * 0.5 + 0.22 * M_DRV / r)
            wt = pitch * 0.18
            for (ang, z) in ((-wb, 1.0), (wb, 1.0), (wt, 1.0 + 2.2 * M_DRV), (-wt, 1.0 + 2.2 * M_DRV)):
                vs.append(bm.verts.new((r * math.cos(c + ang), r * math.sin(c + ang), z)))
        a, b = vs[:4], vs[4:]
        for i in range(4):
            bm.faces.new((a[i], a[(i + 1) % 4], b[(i + 1) % 4], b[i]))
        bm.faces.new(a[::-1])
        bm.faces.new(b)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    teeth = lbl(new_obj('CrT', bm, MT['BRASS'], smooth=False), 'クラウンギア歯列（64枚）')
    bev(teeth, 0.03, 1)
    fuse_t = fuse('CrownGearBody', [cd, teeth])
    lbl(fuse_t, 'クラウンギア 64T（フェースギア）', '上面に64枚の歯を持つフェースギア（モジュール0.3）。中央軸でメインホイールと一体回転し、8本の脚ピニオンを同時に駆動する心臓部。')
    crown_n = node('CrownPivot', body, (0, 0, CROWN_Z0))
    mw = lbl(spur('MW', 60, M_TR, 0.5, MT['BRASS'], bore=0.45, spokes=5, curve=R(10)), 'メインホイール 60T',
             'モジュール0.2の真鍮製ホイール。クラウンギアと同じ軸に固定され、輪列の最終段トルクを伝える。')
    mw.location.z = 23.2 - CROWN_Z0
    assembly('CrownGear', [fuse_t,
                           lbl(cylz('CrH', 2.0, -0.2, 1.2, MT['BRASS'], bv=0.12), 'クラウンギアのハブ'),
                           lbl(cylz('CrA', 0.45, -1.0, 11.2, MT['STEEL'], segs=16), '中心真（センターアーバー）', '焼入れ鋼の中心軸。両端の細いホゾがルビー軸受に入る。'),
                           lbl(cylz('CrW', 1.0, 0.0, 0.25, MT['SATIN'], segs=24), 'スラストワッシャー'),
                           mw,
                           lbl(cylz('MWc', 1.2, 8.2 - 0.45, 8.2 + 0.4, MT['STEEL'], segs=24, bv=0.08), 'メインホイールのカナ留め')],
             'クラウンギア／メインホイール', '駆動系', '輪列の最終段。', (0, 0, -9), crown_n, 1.4)

    # ===== bearing posts =====
    for nm, az in LEGS:
        d = leg_dir(az)
        a = leg_angle(az)
        side = '右' if nm[0] == 'R' else '左'
        jn = f'{side}第{nm[1]}脚'
        pz = ZP - 18.2
        pp = [lbl(boxm('Po', (1.8, 3.0, 7.2), (0, 0, 0), MT['TI'], bv=0.25), 'ベアリングポスト'),
              lbl(place([cylz('Pb', 1.0, -1.1, 1.1, MT['GOLD'], segs=24)], (0.15, 0, pz), (0, R(90), 0))[0], '金ブッシュ'),
              lbl(place([cylz('Pj', 0.55, 0.95, 1.15, MT['RUBY'], segs=16)], (0.15, 0, pz), (0, R(90), 0))[0], 'ルビー軸受（ピニオン軸）'),
              screw('Ps1', 0.42, (0, 0.95, 3.6), MT['BLUE']), screw('Ps2', 0.42, (0, -0.95, 3.6), MT['BLUE']),
              strip('Pl', (0.22, 0.5, 4.0), (0.92, 0, -0.6), MT)]
        assembly(f'BearingPost_{nm}', pp, f'ベアリングポスト（{jn}）', 'フレーム', '上下プレートをつなぐ柱。金ブッシュとルビー軸受で脚ピニオン軸を支える。',
                 d * 6 + Vector((0, 0, -4)), body, 1.8, d * 14.2 + Vector((0, 0, 18.2)), (0, 0, a))

    # ===== middle plate =====
    def plate_r(th):
        best = 14.4
        dth = Vector((math.cos(th), math.sin(th), 0))
        for nm, az in LEGS:
            d = leg_dir(az)
            for rr in [19.9 - 0.05 * i for i in range(120)]:
                if rr <= best:
                    break
                p_ = dth * rr
                tt = max(0.0, min(17.8, p_.dot(d)))
                if (p_ - d * tt).length <= 1.85:
                    best = rr
                    break
        return best
    outl = []
    for i in range(720):
        th = 2 * math.pi * i / 720
        rr = plate_r(th)
        outl.append((rr * math.cos(th), rr * math.sin(th)))
    holes = []
    for (a0, a1) in ((200, 245), (255, 285), (295, 340)):
        A0, A1 = R(a0), R(a1)
        o_ = [(12.2 * math.cos(A0 + (A1 - A0) * i / 12), 12.2 * math.sin(A0 + (A1 - A0) * i / 12)) for i in range(13)]
        i_ = [(4.2 * math.cos(A1 - (A1 - A0) * i / 6), 4.2 * math.sin(A1 - (A1 - A0) * i / 6)) for i in range(7)]
        holes.append(o_ + i_)
    holes.append(circle_pts(0.6, 16))
    for nm, az in LEGS:
        c = leg_dir(az) * R_HIP
        holes.append(circle_pts(0.5, 14, c.x, c.y))
    mp = lbl(curve2d('MP', [outl] + holes, 0.8, MT['TI'], bev=0.1), 'ミドルプレート（地板）',
             '時計の地板にあたる主フレーム。8本のアーム先端に脚のヨー軸受を持ち、前側の窓からクラウンギアが覗ける。')
    mp.location.z = 22.2
    pcs = [mp]
    for nm, az in LEGS:
        c = leg_dir(az) * R_HIP
        pcs.append(lbl(cylz('Mhb', 1.45, 22.5, 22.85, MT['GOLD'], segs=24, x=c.x, y=c.y, bv=0.08), 'ヨー軸受ボス（金）'))
    for (x, y) in ((GB.x, GB.y), (GA.x, GA.y), (0, 0)):
        pcs.append(lbl(cylz('Mc', 0.95, 22.55, 22.72, MT['GOLD'], segs=20, x=x, y=y), '金シャトン'))
        pcs.append(lbl(cylz('Mj', 0.55, 22.6, 22.78, MT['RUBY'], segs=16, x=x, y=y), 'ルビー軸受'))
    for i, ang in enumerate((25, 155, 205, 335, 115)):
        a = R(ang)
        pcs.append(screw(f'Ms{i}', 0.5, (13.4 * math.cos(a), 13.4 * math.sin(a), 22.6), MT['BLUE']))
    assembly('MidPlate', pcs, 'ミドルプレート', 'フレーム', '主フレーム。', (0, 0, 0), body, 1.0)

    # ===== pillow blocks =====
    for nm, az in LEGS:
        d = leg_dir(az)
        side = '右' if nm[0] == 'R' else '左'
        jn = f'{side}第{nm[1]}脚'
        pz = ZP - 19.5
        pb = [lbl(boxm('PB', (1.2, 2.6, 4.6), (0, 0, 0), MT['TID'], bv=0.2), 'ピローブロック'),
              lbl(place([cylz('PBb', 0.85, -0.7, 0.7, MT['GOLD'], segs=20)], (0, 0, pz), (0, R(90), 0))[0], '金ブッシュ'),
              hexbolt('PBh1', 0.38, (0, 0.85, 2.3), MT), hexbolt('PBh2', 0.38, (0, -0.85, 2.3), MT)]
        assembly(f'PillowBlock_{nm}', pb, f'ピローブロック（{jn}）', 'フレーム', 'アーム下に吊り下げた外側軸受。クランク直前でピニオン軸を支える。',
                 d * 9 + Vector((0, 0, -7)), body, 1.8, d * 19.2 + Vector((0, 0, 19.5)), (0, 0, leg_angle(az)))

    # ===== train =====
    bnode = node('B_Pivot', body, (GB.x, GB.y, 22.6))
    bw = lbl(spur('BW', 40, M_TR, 0.4, MT['BRASS'], bore=0.4, spokes=4, curve=R(8)), '2番車 40T')
    bw.location.z = 1.5
    bp = lbl(spur('BPn', 12, M_TR, 0.75, MT['STEEL'], bev=0.02), '2番カナ 12T（焼入れ鋼）')
    bp.location.z = 0.6
    assembly('BWheel', [bw, bp, lbl(cylz('BA', 0.35, 0.0, 3.4, MT['STEEL'], segs=16), '2番真（アーバー）'),
                        lbl(cylz('BC', 0.8, 1.15, 1.85, MT['STEEL'], segs=20, bv=0.06), '2番車コレット')],
             '2番車', '駆動系', '大きいホイール(40T)と鋼のカナ(12T)が一本の真に固定された複合歯車。', (0, 0, 11), bnode, 2.5)
    anode = node('A_Pivot', body, (GA.x, GA.y, 22.6))
    aw = lbl(spur('AW', 44, M_TR, 0.4, MT['BRASS'], bore=0.4, spokes=5, curve=R(-8)), '3番車 44T')
    aw.location.z = 2.35
    ap = lbl(spur('APn', 10, M_TR, 0.65, MT['STEEL'], bev=0.02), '3番カナ 10T（焼入れ鋼）')
    ap.location.z = 1.5
    assembly('AWheel', [aw, ap, lbl(cylz('AA', 0.35, 0.0, 3.4, MT['STEEL'], segs=16), '3番真（アーバー）'),
                        lbl(cylz('AC', 0.8, 2.02, 2.68, MT['STEEL'], segs=20, bv=0.06), '3番車コレット')],
             '3番車', '駆動系', 'モーター直後の高速段。44Tでモーターの9Tピニオンを受け、10Tカナで2番車へ。', (0, 0, 15), anode, 2.5)

    # ===== top bridge =====
    pillars = [Vector((-7.5, 1.0, 0)), Vector((6.5, 8.5, 0)), Vector((-2.5, 12.0, 0))]
    hp = []
    for c, r in ((Vector((0, 0, 0)), 1.7), (GB, 1.7), (GA, 1.7), (GM, 3.6)) + tuple((p_, 1.3) for p_ in pillars):
        hp += circle_pts(r, 24, c.x, c.y)
    bo = hull2d(hp)
    bholes = [circle_pts(0.5, 16, GM.x, GM.y)]
    for (cx, cy, rr) in ((-3.2, 3.0, 1.2), (3.6, 9.0, 1.0), (-5.0, 9.6, 0.9)):
        bholes.append(circle_pts(rr, 24, cx, cy))
    br = lbl(curve2d('Br', [bo] + bholes, 0.7, MT['TI'], bev=0.1), 'トップブリッジ（受け）', '輪列の上側軸受。3本の鋼柱で地板に固定。')
    br.location.z = 26.35
    pcs = [br]
    for c in (Vector((0, 0, 0)), GB, GA):
        pcs.append(lbl(cylz('Brc', 0.95, 26.6, 26.8, MT['GOLD'], segs=20, x=c.x, y=c.y, bv=0.04), '金シャトン'))
        pcs.append(lbl(cylz('Brj', 0.55, 26.7, 26.86, MT['RUBY'], segs=16, x=c.x, y=c.y), 'ルビー軸受'))
    for i, p_ in enumerate(pillars):
        pcs.append(lbl(cylz(f'Brp{i}', 0.7, 22.6, 26.0, MT['STEEL'], segs=20, x=p_.x, y=p_.y), '鋼柱（ピラー）'))
        pcs.append(screw(f'Brs{i}', 0.55, (p_.x, p_.y, 26.7), MT['BLUE']))
    pcs.append(lbl(text('Brt', 'ARACHNE-08', 0.62, (-1.2, 4.6, 26.71), MT['GOLD'], rot=(0, 0, R(64)), extrude=0.03, align='CENTER'), '刻印「ARACHNE-08」'))
    assembly('TopBridge', pcs, 'トップブリッジ', 'フレーム', '輪列の上側軸受。', (0, 0, 20), body, 1.3)

    # ===== motor =====
    mnode = node('Motor', body, (GM.x, GM.y, 26.7))
    can = [lbl(cylz('Mb', 3.0, 0.0, 0.6, MT['SATIN'], bv=0.12, segs=40), 'モーター下フレーム'),
           lbl(cylz('Mt', 3.0, 5.6, 6.2, MT['SATIN'], bv=0.12, segs=40), 'モーター上フレーム'),
           lbl(cylz('Mbd', 3.05, 2.6, 3.4, MT['ANO'], segs=40), 'マグネットバンド（ネオジム）'),
           lbl(cylz('Mgl', 3.1, 2.85, 3.15, MT['GLOW_C'], segs=40), '発光ライン（モーター）')]
    for i in range(4):
        a = R(45 + 90 * i)
        can.append(lbl(boxm(f'Mbar{i}', (0.7, 0.9, 5.2), (2.75 * math.cos(a), 2.75 * math.sin(a), 3.1), MT['SATIN'], bv=0.12, rot=(0, 0, a)), 'フレーム支柱'))
    can.append(lbl(cylz('Mcap', 2.3, 6.2, 7.1, MT['CHIP'], bv=0.2, segs=32), 'ブラシキャップ'))
    for s_ in (-1, 1):
        can.append(lbl(boxm(f'Mterm{s_}', (0.35, 0.9, 1.0), (1.3 * s_, 0, 7.4), MT['GOLD'], bv=0.05), 'モーター端子（金メッキ）'))
    can.append(lbl(cylz('Mbear', 0.9, 7.1, 7.5, MT['GOLD'], segs=20, bv=0.05), '上部軸受'))
    can.append(lbl(cylz('Mfl', 3.6, -0.0, 0.25, MT['TID'], segs=40, bv=0.06), 'モーターフランジ'))
    for i in range(3):
        a = R(30 + 120 * i)
        can.append(screw(f'Mscr{i}', 0.36, (3.25 * math.cos(a), 3.25 * math.sin(a), 0.25), MT['BLUE']))
    assembly('MotorFrame', can, 'コアレスモーター', '駆動系', '直径6mmのオープンフレーム型コアレスモーター。窓から銅巻線が見える。', (0, 0, 22), mnode, 1.6)
    rot_n = node('MotorRotor', mnode)
    coil = [lbl(torus(f'Coil{i}', 2.25, 0.13, (0, 0, 0.85 + i * 0.27), MT['COPPER'], rot=(R(3 * ((-1) ** i)), 0, 0), seg=28, mseg=6), f'銅巻線 第{i + 1}層') for i in range(17)]
    coil.append(lbl(cylz('Ccore', 2.1, 0.7, 5.4, MT['COPPER'], segs=32), 'コイル芯（ハニカム巻き）'))
    coil.append(lbl(cylz('Mshaft', 0.3, -2.1, 7.9, MT['STEEL'], segs=16), 'モーター軸'))
    mpin = lbl(spur('MPn', 9, M_TR, 0.6, MT['STEEL'], bev=0.02), 'モーターピニオン 9T')
    mpin.location.z = 24.95 - 26.7
    coil.append(mpin)
    fw_holes = spoke_holes(2.5, 0.9, 6, 0.5, curve=R(12))
    fw = lbl(curve2d('Fw', [circle_pts(3.2, 64)] + fw_holes + [circle_pts(0.3, 12)], 0.55, MT['BRASS'], bev=0.08), 'フライホイール', 'モーター軸頂部の真鍮フライホイール。回転ムラを慣性でならす。')
    fw.location.z = 7.9
    coil += [fw, lbl(torus('Fwr', 3.05, 0.28, (0, 0, 7.9), MT['BRASS'], seg=48, mseg=10), 'フライホイール外周リム'), screw('Fws', 0.42, (0, 0, 8.15), MT['BLUE'])]
    for i in range(6):
        a = R(60 * i + 30)
        coil.append(lbl(sphere(f'Fwb{i}', 0.32, (2.55 * math.cos(a), 2.55 * math.sin(a), 8.25), MT['GOLD'], seg=12), 'バランスウェイト（金）'))
    assembly('MotorRotor_A', coil, 'ローター', '駆動系', 'ハニカム巻きの銅コイルが鉄心なしで回るローター。', (0, 0, 32), rot_n, 1.8)

    # ===== leg drives =====
    legs = {}
    for nm, az in LEGS:
        d = leg_dir(az)
        side = '右' if nm[0] == 'R' else '左'
        jn = f'{side}第{nm[1]}脚'
        mount = node(f'DriveMount_{nm}', body, d * R_PIN + Vector((0, 0, ZP)), axis_rot(d, (0, 0, 1)))
        drv = node(f'Drive_{nm}', mount)
        psi = crank_psi(nm, az)
        zc = R_CRANK - R_PIN
        pc_ = [lbl(spur('Pn', PIN_N, M_DRV, 1.6, MT['STEEL'], bev=0.03), '駆動ピニオン 14T'),
               lbl(cylz('Psh', 0.45, -1.1, zc + 0.7, MT['STEEL'], segs=16), '伝達シャフト'),
               lbl(cylz('Pco', 1.0, 1.0, 1.6, MT['STEEL'], segs=20, bv=0.08), 'シャフトカラー')]
        ck = lbl(curve2d('Ck', [stadium(0, CRANK_E, 1.55, 0.95, 10), circle_pts(0.45, 14)], 0.6, MT['TID'], bev=0.08), 'クランクアーム')
        ck.location.z = zc + 0.3
        cp = lbl(cylz('Cpin', 0.38, zc + 0.6, zc + 1.9, MT['STEEL'], segs=16, x=CRANK_E), 'クランクピン')
        cw = lbl(boxm('Ccw', (1.4, 1.9, 0.6), (-1.25, 0, zc + 0.3), MT['TID'], bv=0.12), 'カウンターウェイト')
        cl = lbl(cylz('Cgl', 0.62, zc - 0.05, zc + 0.02, MT['GLOW_A'], segs=20), '回転インジケーター（アンバー）')
        place([ck, cp, cw, cl], (0, 0, 0), (0, 0, psi))
        pc_ += [ck, cp, cw, cl]
        assembly(f'Drive_{nm}_A', pc_, f'駆動ユニット（{jn}）', '駆動系',
                 'クラウンギアから動力を受ける14Tピニオンと伝達軸、先端の偏心クランク。ピンが円を描いて脚のピストンを押し引きする。',
                 d * 4 + Vector((0, 0, -5)), drv, 1.6)
        pin_pt = node(f'CrankPin_{nm}', drv, (CRANK_E * math.cos(psi), CRANK_E * math.sin(psi), zc + 1.4))
        legs[nm] = dict(drive=drv, pin=pin_pt, mount=mount)

    # ===== legs =====
    for nm, az in LEGS:
        d = leg_dir(az)
        side = '右' if nm[0] == 'R' else '左'
        jn = f'{side}第{nm[1]}脚'
        lf, lt, lta = leg_geom(nm)
        hip = node(f'Hip_{nm}', body, d * R_HIP + Vector((0, 0, Z_HIP)), (0, 0, leg_angle(az)))
        # static hip bearing + shoulder armour
        sh = ball_bearing('HB', 1.4, 0.45, 0.4, 10, MT, loc=(0, 0, -1.33))
        arm = lbl(boxm('SA', (2.6, 3.4, 0.55), (-2.95, 0, -0.85), MT['TID'], bv=0.18), 'ショルダーアーマー', '腕の付け根を覆う装甲板。上面にシアンの導光ラインと4本の六角ボルト。')
        sh += [arm, strip('SAl', (2.0, 0.3, 0.14), (-2.95, 0, -0.52), MT)]
        for sx in (-1, 1):
            for sy in (-1, 1):
                sh.append(hexbolt('SAb', 0.24, (-2.95 + sx * 1.0, sy * 1.35, -0.575), MT))
        sh.append(strip('SAw', (0.35, 0.35, 0.2), (-4.05, 1.25, -0.5), MT, col='GLOW_A'))
        assembly(f'Shoulder_{nm}', sh, f'股関節ベアリング＆アーマー（{jn}）', '脚', '首振り軸を受けるボールベアリングと装甲板。',
                 d * 6 + Vector((0, 0, 7)), hip, 2.2)
        yaw = node(f'Yaw_{nm}', hip)
        yk = [lbl(cylz('Yb', 1.5, -1.15, -0.65, MT['TI'], bv=0.1, segs=28), 'ヨーク台座')]
        for s_ in (-1, 1):
            ch = lbl(curve2d('Ych', [stadium(-0.2, 0.0, 1.15, 1.25, 8), circle_pts(0.38, 12)], 0.4, MT['TI'], bev=0.06), 'ヨーク側板')
            place([ch], (0, s_ * 1.32, -0.15), (R(90), 0, 0))
            yk += [ch, lbl(boxm('Yw', (1.6, 0.4, 0.9), (0, s_ * 1.32, -0.75), MT['TI'], bv=0.08), 'ヨーク補強リブ')]
        yk.append(lbl(place([cylz('Yp', 0.38, -1.75, 1.75, MT['STEEL'], segs=14)], (0, 0, 0), (R(90), 0, 0))[0], 'ピッチピン'))
        for s_ in (-1, 1):
            yk.append(screw('Ycap', 0.48, (0, s_ * 1.6, 0), MT['BLUE'], axis=(0, s_, 0)))
        assembly(f'HipYoke_{nm}', yk, f'股関節ヨーク（{jn}）', '脚', '縦軸まわりに首振りし、横ピンで大腿節の上下を受ける二軸ジョイント。',
                 d * 10 + Vector((0, 0, 10)), yaw, 1.8)
        # femur
        fpv = node(f'FemurPivot_{nm}', yaw)
        fm = []
        for s_ in (-1, 1):
            prof = stadium(0, lf, 1.25, 0.95, 10)
            hl = [circle_pts(0.4, 12), circle_pts(0.4, 12, lf, 0)]
            for j in range(3):
                x0 = 3.2 + j * (lf - 6.4) / 3
                x1 = x0 + (lf - 6.4) / 3 - 1.0
                hl.append(stadium(x0, x1, 0.42 - 0.04 * j, 0.38 - 0.04 * j, 6))
            pl = lbl(curve2d('Fp', [prof] + hl, 0.45, MT['ANO'], bev=0.08), '大腿節サイドプレート', '黒アルマイト処理のフレーム板。肉抜き穴で軽量化。')
            fm.append(place([pl], (0, s_ * 0.8, 0), (R(90), 0, 0))[0])
            cov_o = [(3.0, -0.75), (lf * 0.55, -0.95), (lf - 3.2, -0.6), (lf - 3.0, 0.55), (lf * 0.55, 0.95), (3.2, 0.8)]
            cov = lbl(curve2d('Fc', [cov_o, stadium(lf * 0.3, lf * 0.45, 0.28, 0.28, 6)], 0.22, MT['TID'], bev=0.06), '大腿節アーマーカバー', '外側を覆うチタン装甲。小窓から骨格が覗く。')
            fm.append(place([cov], (0, s_ * 1.16, 0), (R(90), 0, 0))[0])
            fm.append(strip('Fl', (lf * 0.36, 0.1, 0.14), (lf * 0.68, s_ * 1.3, 0.05), MT))
            for j in range(3):
                fm.append(lbl(place([sphere('Fr', 0.17, (0, 0, 0), MT['SATIN'], seg=10, scale=(1, 1, 0.5))], (4.2 + j * (lf - 8) / 2, s_ * 1.28, -0.55), (s_ * R(-90), 0, 0))[0], 'リベット'))
        for x_ in (2.2, lf * 0.5, lf - 2.2):
            fm.append(lbl(place([cylz('Fs', 0.32, -0.6, 0.6, MT['STEEL'], segs=12)], (x_, 0, 0), (R(90), 0, 0))[0], 'スペーサーピン'))
        lug = lbl(curve2d('Flug', [stadium(0, 0, 0.8, 0.8, 6, 0), circle_pts(0.3, 10)], 1.15, MT['TI'], bev=0.08), 'ピストン取付ラグ')
        fm.append(place([lug], (4.2, 0, -1.6), (R(90), 0, 0))[0])
        fm.append(lbl(boxm('Fweb', (2.2, 1.15, 0.9), (4.2, 0, -0.95), MT['TI'], bv=0.12), 'ラグ補強ウェブ'))
        fm.append(lbl(taper('Fh', [(1.5, 0.0, 1.35), (lf * 0.5, 0, 1.75), (lf - 1.6, 0, 1.15)], 0.2, 0.2, MT['WIRE_K'], n=6, ring=8), '油圧ホース'))
        for x_, z_ in ((1.5, 1.35), (lf - 1.6, 1.15)):
            fm.append(lbl(place([cylz('Ff', 0.3, -0.25, 0.25, MT['GOLD'], segs=6)], (x_, 0, z_), (0, R(90), 0))[0], 'ホース継手（金）'))
        assembly(f'Femur_{nm}', fm, f'大腿節（{jn}）', '脚', 'ツインプレート構造の大腿節。', d * 18 + Vector((0, 0, 13)), fpv, 1.5)
        anchor = node(f'FemurAnchor_{nm}', fpv, (4.2, 0, -1.6))
        # knee
        kn = [lbl(place([cylz('Kp', 0.36, -1.25, 1.25, MT['STEEL'], segs=14)], (0, 0, 0), (R(90), 0, 0))[0], '膝ピン（焼入れ鋼）')]
        for s_ in (-1, 1):
            kn.append(screw('Kc', 0.45, (0, s_ * 1.12, 0), MT['BLUE'], axis=(0, s_, 0)))
        kn += ball_bearing('KB', 0.88, 0.38, 0.5, 8, MT, axis_rot=(R(90), 0, 0))
        for s_ in (-1, 1):
            kn.append(lbl(place([torus('Kled', 1.12, 0.09, (0, 0, 0), MT['GLOW_C'], seg=24, mseg=6)], (0, s_ * 1.02, 0), (R(90), 0, 0))[0], '膝LEDリング'))
        assembly(f'Knee_{nm}', kn, f'膝関節（{jn}）', '脚', '膝ピン・ボールベアリング・LEDリングからなる関節。', d * 26 + Vector((0, 0, 17)), fpv, 2.4, (lf, 0, 0))
        # tibia
        tibia = node(f'TibiaPivot_{nm}', fpv, (lf, 0, 0))
        prof = stadium(0, lt, 0.95, 0.62, 10)
        hl = [circle_pts(0.38, 12), circle_pts(0.3, 12, lt, 0)]
        for j in range(4):
            x0 = 2.6 + j * (lt - 5.0) / 4
            x1 = x0 + (lt - 5.0) / 4 - 0.9
            hl.append(stadium(x0, x1, 0.3, 0.26, 6))
        tp = lbl(curve2d('Tp', [prof] + hl, 0.9, MT['TI'], bev=0.1), '脛節フレーム', 'チタンの厚板から削り出した脛。')
        tb = [place([tp], (0, 0, 0), (R(90), 0, 0))[0]]
        for s_ in (-1, 1):
            tb.append(lbl(taper('Tr', [(2.0, s_ * 0.5, 0.55), (lt * 0.5, s_ * 0.5, 0.45), (lt - 1.8, s_ * 0.5, 0.25)], 0.16, 0.12, MT['SATIN'], n=4, ring=8), '補強リブ'))
            tb.append(lbl(place([cylz('Tk', 0.62, -0.18, 0.18, MT['TI'], segs=20)], (lt, s_ * 0.62, 0), (R(90), 0, 0))[0], '足首ナックル'))
        # cable drag chain along the top edge
        nlinks = int((lt - 7.0) / 1.55)
        for j in range(nlinks):
            x_ = 3.0 + j * 1.55
            lp = [place([curve2d('Lks', [stadium(0, 1.0, 0.36, 0.36, 6), circle_pts(0.12, 8), circle_pts(0.12, 8, 1.0, 0)], 0.12, MT['ANO'], bev=0.02)], (0, s_ * 0.42, 0), (R(90), 0, 0))[0] for s_ in (-1, 1)]
            lp.append(boxm('Lkt', (0.9, 0.8, 0.12), (0.5, 0, 0.3), MT['ANO'], bv=0.03))
            for o_ in lp:
                bake_xform(o_)
            lk = fuse('Link', lp)
            lk.location = (x_, 0, 1.0 + 0.004 * j)
            tb.append(lbl(lk, f'ケーブルチェーン リンク{j + 1}', '脚先センサーへの配線を守る樹脂製チェーンのコマ。'))
        tb.append(lbl(taper('Tcab', [(2.8, 0, 1.05), (lt * 0.5, 0, 1.0), (lt - 3.0, 0, 0.95)], 0.12, 0.12, MT['WIRE_R'], n=4, ring=6), 'センサーケーブル'))
        for j in range(4):
            tb.append(lbl(place([sphere('Tv', 0.13, (0, 0, 0), MT['SATIN'], seg=10, scale=(1, 1, 0.5))], (5.0 + j * (lt - 10) / 3, 0.46 * (1 if j % 2 else -1), -0.2), ((1 if j % 2 else -1) * R(-90), 0, 0))[0], 'リベット'))
        tb.append(strip('Tgl', (lt * 0.25, 0.1, 0.12), (lt * 0.62, 0.47, -0.25), MT, col='GLOW_A'))
        assembly(f'Tibia_{nm}', tb, f'脛節（{jn}）', '脚', 'チタン削り出しの脛とケーブルチェーン。', d * 34 + Vector((0, 0, 16)), tibia, 1.4)
        # tarsus
        tar = node(f'TarsusPivot_{nm}', tibia, (lt, 0, 0), (0, -TAU, 0))
        ta = [lbl(sphere('Tab', 0.55, (0, 0, 0), MT['STEEL'], seg=16), 'ボールジョイント'),
              lbl(taper('Tar', [(0.2, 0, 0), (lta * 0.5, 0, 0.05), (lta - 0.6, 0, 0)], 0.42, 0.24, MT['ANO'], n=4, ring=12), '跗節ロッド'),
              lbl(sphere('Tpad', 0.55, (lta, 0, 0), MT['RUBBER'], seg=14), 'グリップパッド（ゴム）')]
        for k, ang in enumerate((0, 28, -28)):
            cl = lbl(taper('Tcl', [(-1.2, 0, 0.1), (0.1, 0, 0.25), (0.9, 0, -0.3), (1.0, 0, -1.0)], 0.2 if k == 0 else 0.15, 0.04, MT['STEEL'], n=5, ring=8), '鋼の爪' if k == 0 else '補助爪')
            place([cl], (lta, 0, 0), (0, 0, R(ang)))
            ta.append(cl)
        for j in range(3):
            ta.append(lbl(place([torus('Tring', 0.42 - 0.04 * j, 0.07, (0, 0, 0), MT['GOLD'], seg=16, mseg=6)], (2.0 + j * (lta - 4) / 2, 0, 0), (0, R(90), 0))[0], '金リング'))
        ta.append(lbl(place([torus('Tsen', 0.36, 0.06, (0, 0, 0), MT['GLOW_C'], seg=16, mseg=6)], (lta - 1.1, 0, 0), (0, R(90), 0))[0], '接地センサーリング'))
        assembly(f'Tarsus_{nm}', ta, f'跗節（{jn}）', '脚', '先端に鋼の爪3本とゴムパッドを持つ末端節。', d * 42 + Vector((0, 0, 8)), tar, 1.8)
        # piston
        pcn = node(f'PistonCylN_{nm}', body)
        cyl_ = [lbl(place([cylz('Pcb', 0.62, -4.6, -0.75, MT['SATIN'], segs=20, bv=0.06)], (0, 0, 0), (R(90), 0, 0))[0], 'シリンダーチューブ'),
                lbl(sphere('Pce', 0.68, (0, 0, 0), MT['STEEL'], seg=16), 'ボールジョイント（クランク側）'),
                lbl(place([cylz('Pcg', 0.7, -4.75, -4.35, MT['GOLD'], segs=20, bv=0.04)], (0, 0, 0), (R(90), 0, 0))[0], 'グランドナット'),
                lbl(place([torus('Pcl', 0.66, 0.06, (0, 0, 0), MT['GLOW_C'], seg=20, mseg=6)], (0, -2.6, 0), (R(90), 0, 0))[0], '圧力インジケーターリング')]
        assembly(f'PistonCyl_{nm}', cyl_, f'ピストンシリンダー（{jn}）', '脚', 'クランクピンとボールジョイントで結合するシリンダー。', d * 14 + Vector((0, 0, -7)), pcn, 1.8)
        prn = node(f'PistonRodN_{nm}', body)
        rod_ = [lbl(place([cylz('Prr', 0.3, -5.2, -0.6, MT['STEEL'], segs=16)], (0, 0, 0), (R(90), 0, 0))[0], 'ピストンロッド（鏡面）'),
                lbl(sphere('Pre', 0.6, (0, 0, 0), MT['STEEL'], seg=16), 'ボールジョイント（大腿側）')]
        assembly(f'PistonRod_{nm}', rod_, f'ピストンロッド（{jn}）', '脚', '大腿節のラグを押し上げて脚を持ち上げる鋼ロッド。', d * 18 + Vector((0, 0, -4)), prn, 2.0)
        legs[nm].update(hip=hip, yaw=yaw, femur=fpv, tibia=tibia, tarsus=tar, anchor=anchor, pc=pcn, pr=prn)

    # ===== head =====
    hd = HEAD_Y
    loops = []
    for (y, w, h, z) in ((hd + 0.4, 5.2, 3.6, 22.8), (hd - 1.5, 6.4, 4.5, 23.2), (hd - 3.5, 6.2, 4.4, 23.4), (hd - 5.0, 5.2, 3.6, 23.3), (hd - 5.6, 3.8, 2.6, 23.2)):
        ring = []
        for k in range(32):
            t_ = 2 * math.pi * k / 32
            c_, s__ = math.cos(t_), math.sin(t_)
            x = w * math.copysign(abs(c_) ** (2 / 2.6), c_)
            zz = z + h * math.copysign(abs(s__) ** (2 / 2.6), s__)
            ring.append((x, y, zz))
        loops.append(ring)
    hp_ = [lbl(loft('Hs', loops, MT['TI'], bev=0.25, segs=2), 'ヘッドシェル', '眼のセンサー群を収めるチタンのヘッド。'),
           lbl(boxm('Hn', (6.6, 2.4, 3.0), (0, hd + 1.0, 23.4), MT['TID'], bv=0.3), 'ネックブロック')]
    for s_ in (-1, 1):
        hp_.append(screw('Hsc', 0.45, (s_ * 4.6, hd - 2.2, 27.0), MT['BLUE'], axis=(s_ * 0.4, 0, 1)))
        hp_.append(strip('Hl', (0.25, 3.2, 0.2), (s_ * 5.9, hd - 3.0, 24.4), MT, rot=(0, s_ * R(-35), 0)))
        hp_.append(hexbolt('Hb', 0.3, (s_ * 2.6, hd + 1.0, 24.9), MT))
    EY = [(2.0, hd - 5.3, 24.6, 1.55, 'C'), (-2.0, hd - 5.3, 24.6, 1.55, 'C'),
          (4.4, hd - 4.4, 25.9, 0.95, 'R'), (-4.4, hd - 4.4, 25.9, 0.95, 'R'),
          (2.7, hd - 2.6, 27.5, 0.62, 'R'), (-2.7, hd - 2.6, 27.5, 0.62, 'R'),
          (5.2, hd - 1.6, 26.6, 0.55, 'R'), (-5.2, hd - 1.6, 26.6, 0.55, 'R')]
    names = ['主眼カメラ（右）', '主眼カメラ（左）', '測距センサー（右前）', '測距センサー（左前）', '赤外センサー（右上）', '赤外センサー（左上）', '赤外センサー（右側）', '赤外センサー（左側）']
    eyes = []
    for i, (x, y, z, r, col) in enumerate(EY):
        n_ = (Vector((x * 0.55, y - hd + 2.2, z - 23.3)).normalized())
        rot = axis_rot(n_, (0, 0, 1) if abs(n_.z) < 0.9 else (1, 0, 0))
        e = [lbl(torus('Eb', r * 1.08, r * 0.2, (0, 0, 0), MT['STEEL'], seg=28, mseg=8), names[i] + '：ベゼル'),
             lbl(cylz('Ei', r * 0.92, -0.35 * r, -0.05 * r, MT['EYE_C'] if col == 'C' else MT['EYE_R'], segs=28), names[i] + '：発光センサー素子'),
             lbl(sphere('El', r, (0, 0, -0.2 * r), MT['LENS'], seg=24, scale=(1, 1, 0.62)), names[i] + '：サファイアレンズ')]
        if col == 'C':
            e.append(lbl(torus('Ea', r * 0.6, r * 0.06, (0, 0, -0.08 * r), MT['GOLD'], seg=24, mseg=6), names[i] + '：絞りリング'))
        eyes += place(e, Vector((x, y, z)) + n_ * 0.1, tuple(rot))
    assembly('Eyes', eyes, 'センサーアイ ×8', 'センサー', '本物のクモと同じ8眼配置。正面2眼はシアンの広角カメラ、残り6眼は赤外線の測距センサー。', (0, -14, 4), body, 1.8)
    assembly('HeadShell', hp_, 'ヘッドシェル', 'センサー', '頭部のチタン外殻。', (0, -9, 1), body, 1.4)
    # lidar turret (spins)
    lid_base = node('LidarBase', body, (0, hd - 0.6, 27.4))
    assembly('LidarMount', [lbl(cylz('Lb', 1.5, -0.3, 0.4, MT['TID'], bv=0.12, segs=28), 'LIDAR台座'),
                            lbl(cylz('Lr', 1.62, 0.1, 0.25, MT['GLOW_C'], segs=32), 'LIDAR発光リング')],
             'LIDAR台座', 'センサー', '頭頂の回転式レーザー測距ユニットの台座。', (0, -6, 10), lid_base, 1.5)
    lidar = node('Lidar', lid_base)
    assembly('LidarHead', [lbl(cylz('Lh', 1.2, 0.4, 1.6, MT['ANO'], bv=0.15, segs=28), 'LIDARヘッド'),
                           lbl(boxm('Lw', (0.9, 0.3, 0.6), (0, -1.12, 1.0), MT['EYE_R'], bv=0.08), 'レーザー射出窓'),
                           lbl(sphere('Ld', 1.15, (0, 0, 1.6), MT['LENS'], seg=24, scale=(1, 1, 0.45)), 'LIDARドーム')],
             'LIDARヘッド', 'センサー', '毎秒数回転しながら周囲の地形をスキャンするレーザー測距ヘッド。', (0, -6, 14), lidar, 1.5)
    # antennae
    for s_ in (-1, 1):
        sd = '左' if s_ > 0 else '右'
        an = [lbl(cylz('Ab', 0.45, 0, 0.8, MT['TID'], bv=0.08, segs=16), 'アンテナ基部'),
              lbl(taper('As1', [(0, 0, 0.6), (0, 0.6, 3.0), (0, 1.6, 5.4)], 0.16, 0.12, MT['SATIN'], n=6, ring=8), 'アンテナ下段'),
              lbl(sphere('Aj', 0.2, (0, 1.6, 5.4), MT['GOLD'], seg=12), 'アンテナ関節'),
              lbl(taper('As2', [(0, 1.6, 5.4), (0, 2.9, 7.2), (0, 4.4, 8.4)], 0.1, 0.06, MT['SATIN'], n=6, ring=8), 'アンテナ上段'),
              lbl(sphere('At', 0.22, (0, 4.4, 8.4), MT['GLOW_A'], seg=12), 'アンテナ先端ビーコン')]
        assembly(f'Antenna_{"L" if s_ > 0 else "R"}', an, f'通信アンテナ（{sd}）', 'センサー', '頭部後方の2本のアンテナ。先端のアンバービーコンが点滅する。',
                 (s_ * 4, -4, 12), body, 1.4, (s_ * 3.6, hd + 0.4, 26.0), (R(-12), s_ * R(14), 0))
    # fangs
    fangs = []
    for s_ in (-1, 1):
        fangs += [lbl(taper('Fb', [(s_ * 1.7, hd - 4.4, 20.2), (s_ * 1.8, hd - 5.6, 19.0), (s_ * 1.6, hd - 6.0, 17.6)], 0.95, 0.6, MT['TI'], n=6, ring=14), '鋏角の基節'),
                  lbl(taper('Ft', [(s_ * 1.6, hd - 5.9, 18.0), (s_ * 1.35, hd - 6.4, 16.6), (s_ * 0.9, hd - 6.0, 15.4), (s_ * 0.5, hd - 5.2, 14.9)], 0.42, 0.05, MT['STEEL'], n=6, ring=12), '牙（鏡面鋼）'),
                  lbl(torus('Fg', 0.85, 0.12, (s_ * 1.72, hd - 5.0, 19.6), MT['GOLD'], rot=(R(50), 0, 0), seg=20, mseg=6), '金リング')]
    assembly('Chelicerae', fangs, '鋏角（キバ）', 'センサー', '頭部下の一対のキバ。', (0, -10, -5), body, 1.6)
    for s_ in (-1, 1):
        nmp = 'L' if s_ > 0 else 'R'
        jn = '左' if s_ > 0 else '右'
        pp_n = node(f'Palp_{nmp}', body, (s_ * 4.6, hd - 3.0, 21.0))
        pp = [lbl(sphere('Pj0', 0.6, (0, 0, 0), MT['STEEL'], seg=14), '触肢の付け根ジョイント'),
              lbl(taper('Ps1', [(0, 0, 0), (s_ * 1.0, -2.2, 0.6), (s_ * 1.4, -4.2, 0.2)], 0.45, 0.36, MT['ANO'], n=6, ring=12), '触肢 第1節'),
              lbl(sphere('Pj1', 0.45, (s_ * 1.4, -4.2, 0.2), MT['STEEL'], seg=12), '触肢の関節'),
              lbl(taper('Ps2', [(s_ * 1.4, -4.2, 0.2), (s_ * 1.3, -5.6, -1.4), (s_ * 1.0, -6.0, -3.6)], 0.36, 0.2, MT['ANO'], n=6, ring=12), '触肢 第2節'),
              lbl(sphere('Ptp', 0.3, (s_ * 1.0, -6.0, -3.6), MT['GOLD'], seg=12), '触覚接点（金）')]
        assembly(f'Pedipalp_{nmp}', pp, f'触肢（{jn}）', 'センサー', '先端の金メッキ接点で床面の振動と温度を拾う触覚センサー。', (s_ * 4, -12, 0), pp_n, 1.6)

    # ===== dome =====
    rings = []
    for i in range(12):
        ph = R(90) * i / 12
        rr = 14.7 * math.cos(ph)
        zz = 22.65 + 15.0 * math.sin(ph)
        rings.append([(x, y, zz) for (x, y) in circle_pts(rr, 64)])
    dome = loft('Dg', rings, MT['GLASS'], caps=(False, False))
    sol = dome.modifiers.new('sol', 'SOLIDIFY')
    sol.thickness = 0.35
    sol.offset = 1.0
    assembly('DomeGlass', [lbl(dome, 'サファイアガラス・ドーム')], 'ガラスドーム', 'フレーム', '透明なサファイアの風防。内部の輪列とモーターが観察できる。', (0, 0, 38), body)
    rib = [lbl(torus('Dr', 14.75, 0.42, (0, 0, 22.75), MT['TI'], seg=96, mseg=10), 'ドームベースリング'),
           lbl(torus('Dgl', 14.95, 0.16, (0, 0, 22.45), MT['GLOW_C'], seg=96, mseg=8), '発光リング（ドーム基部）')]
    for k in range(6):
        a = R(30 + 60 * k)
        pts = []
        for i in range(13):
            ph = R(90) * i / 12 * 0.93
            pts.append((15.0 * math.cos(ph) * math.cos(a), 15.0 * math.cos(ph) * math.sin(a), 22.7 + 15.3 * math.sin(ph)))
        rib.append(lbl(taper(f'Drib{k}', pts, 0.36, 0.26, MT['TI'], n=3, ring=10), f'ドームリブ {k + 1}'))
        rib.append(hexbolt('Drb', 0.3, (15.2 * math.cos(a), 15.2 * math.sin(a), 22.9), MT, axis=(math.cos(a), math.sin(a), 0.3)))
    rib += [lbl(cylz('Dcap', 1.9, 37.2, 37.9, MT['TI'], bv=0.2, segs=32), 'ドーム頂部キャップ'), screw('Dscr', 0.6, (0, 0, 37.9), MT['BLUE'])]
    assembly('DomeRibs', rib, 'ドームフレーム', 'フレーム', 'ガラスドームを抱える6本のチタンリブ。', (0, 0, 31), body, 1.1)

    # ===== pedicel + abdomen =====
    ped = [lbl(taper('Pc', [(0, 13.8, 21.6), (0, 16.0, 22.2), (0, 18.6, 23.2)], 1.1, 1.0, MT['SATIN'], n=4, ring=20), 'ペディセル芯材')]
    for i in range(6):
        t_ = i / 5
        ped.append(lbl(torus(f'Pbl{i}', 1.35, 0.32, (0, 14.4 + 3.6 * t_, 21.8 + 1.2 * t_), MT['ANO'], rot=(R(75), 0, 0), seg=24, mseg=8), f'蛇腹カバー {i + 1}'))
    assembly('Pedicel', ped, 'ペディセル（腰の関節）', 'フレーム', '胸部と腹部をつなぐ蛇腹付きの可撓ジョイント。', (0, 8, 0), body, 1.6)
    abd = node('Abdomen', body, (0, 18.4, 23.2))
    AC = Vector((0, 29.0 - 18.4, 24.4 - 23.2))
    RX, RY, RZ = 10.0, 12.5, 9.0

    def ell_ring(y, sc, a0=None, a1=None, n=56):
        t = (y - AC.y) / RY
        k = math.sqrt(max(0.0, 1 - t * t)) * sc
        angs = [2 * math.pi * i / n for i in range(n)] if a0 is None else [a0 + (a1 - a0) * i / (n - 1) for i in range(n)]
        return [Vector((RX * k * math.cos(ph), y, AC.z + RZ * k * math.sin(ph))) for ph in angs]

    def band(name, y0, y1, sc, gap=None, material=MT['TI']):
        bm = bmesh.new()
        rws = []
        for i in range(7):
            y = y0 + (y1 - y0) * i / 6
            pts = ell_ring(y, sc, R(90) + gap, R(90) - gap + 2 * math.pi, 48) if gap else ell_ring(y, sc)
            rws.append([bm.verts.new(p_) for p_ in pts])
        n_ = len(rws[0])
        for a, b in zip(rws, rws[1:]):
            for k in range(n_ if not gap else n_ - 1):
                bm.faces.new((a[k], a[(k + 1) % n_], b[(k + 1) % n_], b[k]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        o = new_obj(name, bm, material)
        s = o.modifiers.new('sol', 'SOLIDIFY')
        s.thickness = 0.45
        s.offset = -1
        bev(o, 0.12, 2, 40)
        return o
    ys = [AC.y - RY + 0.9, AC.y - 7.2, AC.y - 2.6, AC.y + 2.4, AC.y + 7.0, AC.y + RY - 1.4]
    ab = []
    for i in range(5):
        gap = R(46) if i in (1, 2, 3) else None
        ab.append(lbl(band(f'Ab{i}', ys[i] - (0.5 if i else 0), ys[i + 1] + 0.5, 1.0 + 0.04 * (i % 2), gap, MT['TI'] if i % 2 == 0 else MT['TID']),
                      f'腹部装甲リング {i + 1}', 'エビの殻のように重なる腹部の装甲リング。'))
    for i in range(1, 5):
        y = ys[i]
        t = (y - AC.y) / RY
        k = math.sqrt(max(0.0, 1 - t * t)) * 1.03
        pts = [(RX * k * math.cos(2 * math.pi * j / 56), y, AC.z + RZ * k * math.sin(2 * math.pi * j / 56)) for j in range(57)]
        g = taper(f'Aseam{i}', pts, 0.13, 0.13, MT['GLOW_C'], n=2, ring=6)
        ab.append(lbl(g, f'発光シーム {i}', '装甲リングの継ぎ目から漏れるプラズマコアの光。'))
    for i in range(6):
        a = R(200 + i * 28)
        ab.append(hexbolt('Abh', 0.32, (RX * 0.98 * math.cos(a), AC.y - 4.9 + (i % 2) * 9.6, AC.z + RZ * 0.98 * math.sin(a)), MT, axis=(math.cos(a), 0, math.sin(a))))
    assembly('AbdomenArmor', ab, '腹部装甲', '電源・制御', '腹部を守る5枚の装甲リング。', (0, 12, 5), abd, 1.5)
    bm = bmesh.new()
    rws = [[bm.verts.new(p_) for p_ in ell_ring(ys[1] + (ys[4] - ys[1]) * i / 8, 0.985, R(90) - R(48), R(90) + R(48), 18)] for i in range(9)]
    for a, b in zip(rws, rws[1:]):
        for k in range(17):
            bm.faces.new((a[k], a[k + 1], b[k + 1], b[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    win = new_obj('Aw', bm, MT['GLASS'])
    s = win.modifiers.new('sol', 'SOLIDIFY')
    s.thickness = 0.3
    assembly('AbdomenWindow', [lbl(win, '腹部ガラス窓')], '腹部ガラス窓', '電源・制御', 'プラズマコアと基板を観察するためのサファイア窓。', (0, 10, 24), abd)
    # plasma core
    cc = AC + Vector((0, 0.4, -2.4))
    core = [lbl(place([cylz('Cg', 2.6, -5.0, 5.0, MT['GLASS'], segs=40)], cc, (R(90), 0, 0))[0], '封じ込めガラス管'),
            lbl(place([cylz('Cr', 0.9, -4.6, 4.6, MT['CORE'], segs=28)], cc, (R(90), 0, 0))[0], 'プラズマコア（発光体）', '腹部のエネルギー源。磁場で閉じ込めたプラズマが脈動しながら光る。')]
    for s_ in (-1, 1):
        core.append(lbl(place([cylz('Cc', 3.0, -0.6, 0.6, MT['TID'], segs=40, bv=0.18)], cc + Vector((0, s_ * 5.4, 0)), (R(90), 0, 0))[0], 'コア端子キャップ'))
        core.append(lbl(place([cylz('Ce', 1.2, 0.5, 0.9, MT['GOLD'], segs=24)], cc + Vector((0, s_ * 5.4, 0)), (s_ * R(-90), 0, 0))[0], '電極（金）'))
    for j in range(6):
        core.append(lbl(place([torus('Cring', 2.78, 0.16, (0, 0, 0), MT['SATIN'], seg=40, mseg=8)], cc + Vector((0, -3.8 + j * 1.52, 0)), (R(90), 0, 0))[0], f'磁場コイルリング {j + 1}'))
    for k, (sx, sz) in enumerate(((-1, 1), (1, 1), (-1, -1), (1, -1))):
        p0 = cc + Vector((sx * 1.6, -5.6, sz * 1.6))
        core.append(lbl(taper('Cp', [p0, p0 + Vector((sx * 1.2, 2.5, sz * 1.4)), p0 + Vector((sx * 1.4, 8.4, sz * 1.3)), p0 + Vector((sx * 0.2, 11.2, sz * 0.2))], 0.22, 0.22, MT['COPPER'], n=6, ring=8), f'冷却パイプ {k + 1}'))
    assembly('PlasmaCore', core, 'プラズマコア', '電源・制御', '腹部のエネルギー源。磁場コイルで閉じ込めたプラズマを冷却パイプで冷やす。', (0, 6, -18), abd, 2.0)
    # control board
    pcb_o = []
    for i in range(40):
        a = 2 * math.pi * i / 40
        c_, s__ = math.cos(a), math.sin(a)
        pcb_o.append((6.1 * math.copysign(abs(c_) ** 0.5, c_), 8.0 * math.copysign(abs(s__) ** 0.5, s__)))
    comp = [lbl(curve2d('PCB', [pcb_o] + [circle_pts(0.35, 10, 4.6 * sx, 6.4 * sy) for sx in (-1, 1) for sy in (-1, 1)], 0.6, MT['PCB'], bev=0.05), '制御基板（ブラック）'),
            lbl(boxm('Pmcu', (3.6, 3.6, 0.6), (0, -1.6, 0.6), MT['CHIP'], bv=0.08), '歩行制御マイコン', '8本脚の歩容パターンを生成するマイコン。'),
            lbl(text('Plogo', 'KAIRO', 0.55, (0, -1.6, 0.91), MT['SATIN'], rot=(0, 0, 0), extrude=0.0, align='CENTER'), '刻印「KAIRO」')]
    for k in range(4):
        for j in range(8):
            off = -1.4 + j * 0.4
            if k < 2:
                comp.append(lbl(boxm('Ppin', (0.42, 0.16, 0.12), ((1.95 if k else -1.95), -1.6 + off, 0.36), MT['GOLD'], bv=0), f'マイコンのリードピン {k * 8 + j + 1}'))
            else:
                comp.append(lbl(boxm('Ppin', (0.16, 0.42, 0.12), (off, -1.6 + (1.95 if k == 3 else -1.95), 0.36), MT['GOLD'], bv=0), f'マイコンのリードピン {k * 8 + j + 1}'))
    comp += [lbl(cylz('Pc1', 0.9, 0.3, 2.4, MT['SATIN'], segs=24, bv=0.1, x=-3.2, y=2.8), '電解コンデンサ（大）'),
             lbl(cylz('Pc2', 0.7, 0.3, 1.8, MT['SATIN'], segs=24, bv=0.1, x=3.3, y=3.0), '電解コンデンサ（小）'),
             lbl(torus('Pind', 1.05, 0.42, (0.2, 3.8, 0.75), MT['COPPER'], seg=28, mseg=10), 'パワーインダクタ'),
             lbl(boxm('Pxt', (2.0, 0.9, 0.7), (3.0, -5.0, 0.6), MT['SATIN'], bv=0.2), '水晶振動子'),
             lbl(boxm('Pled', (0.8, 0.5, 0.35), (-3.0, -5.2, 0.45), MT['LED'], bv=0.05), '状態表示LED'),
             lbl(boxm('Pdrv', (2.2, 1.6, 0.5), (-2.6, 5.6, 0.55), MT['CHIP'], bv=0.06), 'モータードライバIC')]
    for k in range(6):
        comp.append(lbl(boxm('Pr', (0.6, 0.32, 0.25), (-3.5, -2.4 + k * 0.7, 0.42), MT['CERAMIC'], bv=0.04), f'チップ抵抗 R{k + 1}'))
    for k in range(4):
        comp.append(lbl(boxm('Pcc', (0.5, 0.28, 0.28), (3.6, -2.4 + k * 0.7, 0.44), MT['COPPER'], bv=0.04), f'積層セラミックコンデンサ C{k + 1}'))
    for k in range(7):
        y_ = -4.0 + k * 1.2
        comp.append(lbl(taper('Ptr', [(2.4, -1.6 + (k - 3) * 0.4, 0.31), (3.6, y_ * 0.6, 0.31), (4.8, y_, 0.31)], 0.07, 0.07, MT['GOLD'], n=3, ring=4), f'配線パターン {k + 1}'))
    for sx in (-1, 1):
        for sy in (-1, 1):
            comp.append(screw('Pscr', 0.32, (4.6 * sx, 6.4 * sy, 0.3), MT['BLUE']))
    assembly('ControlBoard', comp, '制御基板', '電源・制御', '歩行パターンを生成するマイコンやモータードライバを載せた黒基板。', (0, 4, 18), abd, 1.8, AC + Vector((0, 0.3, 2.3)))
    spin = [lbl(cylz('Sc', 1.5, 0, 1.4, MT['TID'], r2=0.9, bv=0.1, segs=28), '糸いぼ本体')]
    for k in range(3):
        a = R(120 * k + 90)
        spin.append(lbl(cylz(f'Sn{k}', 0.32, 1.2, 2.2, MT['GOLD'], segs=14, x=0.55 * math.cos(a), y=0.55 * math.sin(a)), f'射出ノズル {k + 1}'))
    spin.append(lbl(cylz('Sg', 1.25, 1.2, 1.32, MT['GLOW_A'], segs=28), '射出インジケーター'))
    assembly('Spinneret', spin, '糸いぼ（ワイヤー射出ノズル）', '電源・制御', '腹部後端の3連ノズル。極細のアンカーワイヤーを射出して壁を登る、という設定。',
             (0, 16, 0), abd, 2.0, AC + Vector((0, RY - 1.2, -0.4)), (R(-78), 0, 0))
    t0 = GM + Vector((0, 0, 26.7 + 7.4))
    wl = []
    for s_, mm_ in ((-1, MT['WIRE_K']), (1, MT['WIRE_R'])):
        pts = [t0 + Vector((1.3 * s_, 0.2, 0.3)), t0 + Vector((1.3 * s_ + 1.2, 1.6, 0.6)), Vector((3.5 + 0.4 * s_, 9.0, 31.2)),
               Vector((1.5 + 0.4 * s_, 12.6, 26.0)), Vector((0.35 * s_, 15.0, 22.6)), Vector((0.35 * s_, 18.6, 23.4)),
               Vector((0.6 * s_, 21.5, 25.6)), Vector((1.2 * s_, 24.4, 27.0))]
        wl.append(lbl(taper(f'Wire{s_}', pts, 0.24, 0.24, mm_, n=8, ring=8), '電源ケーブル（マイナス・黒）' if s_ < 0 else '電源ケーブル（プラス・赤）'))
    assembly('PowerWires', wl, '電源ケーブル', '電源・制御', 'コアからモーター端子へ電力を送る極細ケーブル。', (0, 4, 14), body, 1.0)
    return root, body, legs


def compute_explode(body):
    """per-part explode vector in the body frame: assembly offset + spread from the assembly centre."""
    bpy.context.view_layer.update()
    bi = body.matrix_world.inverted()
    for A in ASMS:
        cs = []
        for p in A['pieces']:
            bb = [Vector(c) for c in p.bound_box]
            cl = sum(bb, Vector()) / 8
            cs.append(bi @ (p.matrix_world @ cl))
        ac = sum(cs, Vector()) / len(cs)
        for p, c in zip(A['pieces'], cs):
            e = A['ex'] + (c - ac) * (A['spread'] - 1.0)
            p['ex'] = [round(v, 3) for v in e]



# ---------------- gait (same algorithm as the web viewer) ----------------
class Gait:
    def __init__(self):
        self.P = 0.0
        self.feet = {}
        self.swing = {}
        self.pos = Vector((0, 0, 0))
        self.head = 0.0

    def body_to_world(self, p, pos=None, head=None):
        pos = self.pos if pos is None else pos
        head = self.head if head is None else head
        return Matrix.Rotation(head, 3, 'Z') @ p + pos

    def world_to_body(self, p):
        return Matrix.Rotation(-self.head, 3, 'Z') @ (p - self.pos)

    def phase(self, nm):
        return (self.P + OFFS[nm]) % 1.0

    def init(self):
        for nm, az in LEGS:
            self.feet[nm] = self.body_to_world(home_foot(nm, az))
            self.swing[nm] = None

    def step(self, dt, v, w, stride=20.0):
        f = v * DUTY / stride if v > 1e-6 else 0.0
        oldP = self.P
        self.P += f * dt
        self.pos = self.pos + Matrix.Rotation(self.head, 3, 'Z') @ Vector((0, -v * dt, 0))
        self.head += w * dt
        for nm, az in LEGS:
            p1 = self.phase(nm)
            if p1 >= DUTY:
                if self.swing[nm] is None:
                    self.swing[nm] = self.feet[nm].copy()
                u = (p1 - DUTY) / (1 - DUTY)
                tgt = self.target(nm, az, v, w, f)
                s = u * u * (3 - 2 * u)
                p = self.swing[nm].lerp(tgt, s)
                p.z = FOOT_Z + 7.0 * math.sin(math.pi * u)
                self.feet[nm] = p
            elif self.swing[nm] is not None:
                self.feet[nm] = self.target(nm, az, v, w, f, landing=True)
                self.swing[nm] = None

    def target(self, nm, az, v, w, f, landing=False):
        if f <= 0:
            return self.body_to_world(home_foot(nm, az))
        u = 1.0 if landing else (self.phase(nm) - DUTY) / (1 - DUTY)
        t_left = (1 - u) * (1 - DUTY) / f + 0.5 * DUTY / f
        h = self.head + w * t_left
        pos = self.pos + Matrix.Rotation(self.head, 3, 'Z') @ Vector((0, -v * t_left, 0))
        return self.body_to_world(home_foot(nm, az), pos, h)

    def pose(self):
        out = {}
        for nm, az in LEGS:
            out[nm] = ik(nm, az, self.world_to_body(self.feet[nm]))
        return out


def apply_pose(legs, body, P, pose, frame=None):
    O = bpy.data.objects
    c, b, a, m = train_angles(P)
    rots = [(O['CrownPivot'], c), (O['B_Pivot'], b), (O['A_Pivot'], a), (O['MotorRotor'], m)]
    for nm, az in LEGS:
        L = legs[nm]
        yaw, fa, k = pose[nm]
        L['yaw'].rotation_euler.z = yaw
        L['femur'].rotation_euler.y = -fa
        L['tibia'].rotation_euler.y = -k
        rots.append((L['drive'], drive_spin(P, az)))
    for o, v in rots:
        o.rotation_euler.z = v
    bpy.context.view_layer.update()
    bw = body.matrix_world.inverted()
    for nm, az in LEGS:
        L = legs[nm]
        pin = bw @ L['pin'].matrix_world.translation
        anc = bw @ L['anchor'].matrix_world.translation
        dv = anc - pin
        L['pc'].location = pin
        L['pc'].rotation_euler = dv.to_track_quat('-Y', 'Z').to_euler()
        L['pr'].location = anc
        L['pr'].rotation_euler = (-dv).to_track_quat('-Y', 'Z').to_euler()
    if frame is not None:
        for o, v in rots:
            o.keyframe_insert('rotation_euler', index=2, frame=frame)
        for nm, az in LEGS:
            L = legs[nm]
            L['yaw'].keyframe_insert('rotation_euler', index=2, frame=frame)
            L['femur'].keyframe_insert('rotation_euler', index=1, frame=frame)
            L['tibia'].keyframe_insert('rotation_euler', index=1, frame=frame)
            for o in (L['pc'], L['pr']):
                o.keyframe_insert('location', frame=frame)
                o.keyframe_insert('rotation_euler', frame=frame)


def stand(legs, body, P=0.0):
    g = Gait()
    g.P = P
    g.init()
    apply_pose(legs, body, P, g.pose())
    return g
