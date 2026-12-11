"""KAIRO ARACHNE-08 : a small clockwork-precise mechanical spider (units: mm, root scaled 0.001).

Drive train (all teeth are real involute / face-gear teeth and mesh in phase):
  coreless motor 9T -> A wheel 44T | A pinion 10T -> B wheel 40T | B pinion 12T -> main wheel 60T
  main wheel shares the central arbor with the 64T crown (face) gear, which drives eight 14T radial
  pinions. Each pinion shaft ends in a crank whose pin pushes a ball-jointed piston into the femur.
"""
import math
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


# ---------------- the build ----------------
def build_spider():
    collection('MechSpider')
    MT = materials()
    PART_LIST.clear()
    root = node('Spider')
    root.scale = (0.001, 0.001, 0.001)
    body = node('Body', root)

    # ===== bottom (sternum) plate =====
    out = circle_pts(14.6, 96)
    holes = spoke_holes(12.6, 3.2, 6, 2.2, phase=R(30))
    holes.append(circle_pts(0.55, 20))
    p = curve2d('BasePlate_p', [out] + holes, 1.0, MT['TI'], bev=0.12)
    p.location.z = 14.1
    jw = cylz('BasePlate_j', 0.7, 14.55, 14.75, MT['RUBY'], segs=20)
    chat = cylz('BasePlate_c', 1.25, 14.55, 14.7, MT['GOLD'], segs=24)
    sc = [screw(f'BasePlate_s{i}', 0.55, (13.6 * math.cos(R(i * 60)), 13.6 * math.sin(R(i * 60)), 14.6), MT['BLUE'], (0, 0, 1)) for i in range(6)]
    part(group('BasePlate', [p, jw, chat] + sc), 'ベースプレート（胸板）', 'フレーム',
         'チタン削り出しの底板。6本スポークで軽量化し、中央にクラウンギア下側のルビー軸受を持つ。', (0, 0, -16), body)

    # ===== crown (face) gear =====
    disk_holes = spoke_holes(7.6, 2.2, 6, 1.4, curve=R(8))
    cd = curve2d('Crown_disk', [circle_pts(11.0, 128)] + disk_holes + [circle_pts(0.5, 16)], 1.0, MT['BRASS'], bev=0.1)
    cd.location.z = 0.5
    bm = bmesh.new()
    pitch = 2 * math.pi / CROWN_N
    for k in range(CROWN_N):
        c = k * pitch
        # rack-like face tooth, tapered with radius (keeps constant module along the pitch line)
        for (ri, ro) in ((8.5, 10.7),):
            vs = []
            for r in (ri, ro):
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
    teeth = new_obj('Crown_teeth', bm, MT['BRASS'], smooth=False)
    bev(teeth, 0.03, 1)
    hub = cylz('Crown_hub', 2.0, -0.2, 1.2, MT['BRASS'], bv=0.12)
    arb = cylz('Crown_arbor', 0.45, -1.0, 11.2, MT['STEEL'], segs=16)
    crown = group('CrownGear', [cd, teeth, hub, arb])
    crown_n = node('CrownPivot', body, (0, 0, CROWN_Z0))
    part(crown, 'クラウンギア 64T（フェースギア）', '駆動系',
         '上面に64枚の歯を持つフェースギア（モジュール0.3）。中央軸でメインホイールと一体回転し、8本の脚ピニオンを同時に駆動する心臓部。',
         (0, 0, -9), crown_n)

    # ===== cage posts + bearing posts =====
    posts = []
    for nm, az in LEGS:
        d = leg_dir(az)
        a = leg_angle(az)
        b = boxm(f'Post_{nm}', (1.8, 3.0, 7.2), (0, 0, 0), MT['TI'], bv=0.25)
        cut = cylz(f'Post_{nm}_bush', 1.0, -1.1, 1.1, MT['GOLD'], segs=24)
        cut.rotation_euler = (0, R(90), 0)
        cut.location = (0.15, 0, ZP - 18.2)
        jj = cylz(f'Post_{nm}_jw', 0.55, 0.95, 1.15, MT['RUBY'], segs=16)
        jj.rotation_euler = (0, R(90), 0)
        jj.location = (0.15, 0, ZP - 18.2)
        g = group(f'BearingPost_{nm}', [b, cut, jj])
        g.location = d * 14.2 + Vector((0, 0, 18.2))
        g.rotation_euler = (0, 0, a)
        posts.append(g)
    for i, ang in enumerate((90, 270)):
        a = R(ang)
        pl = cylz(f'Pillar_{i}', 0.9, -3.6, 3.6, MT['TI'], bv=0.2, segs=20)
        pl.location = (13.8 * math.cos(a), 13.8 * math.sin(a), 18.2)
        posts.append(pl)
    part(group('CagePosts', posts), 'ベアリングポスト ×8', 'フレーム',
         '上下プレートをつなぐ柱。各ポストに金色のブッシュとルビー軸受が入り、脚ピニオン軸を支える。', (0, 0, -4), body)

    # ===== middle (pillar) plate with 8 leg arms =====
    def plate_r(th):
        best = 14.4
        dth = Vector((math.cos(th), math.sin(th), 0))
        for nm, az in LEGS:
            d = leg_dir(az)
            c = d * 17.8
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
    # front windows to look down at the crown gear and pinions
    for (a0, a1) in ((200, 245), (255, 285), (295, 340)):
        A0, A1 = R(a0), R(a1)
        o_ = [(12.2 * math.cos(A0 + (A1 - A0) * i / 12), 12.2 * math.sin(A0 + (A1 - A0) * i / 12)) for i in range(13)]
        i_ = [(4.2 * math.cos(A1 - (A1 - A0) * i / 6), 4.2 * math.sin(A1 - (A1 - A0) * i / 6)) for i in range(7)]
        holes.append(o_ + i_)
    holes.append(circle_pts(0.6, 16))
    for nm, az in LEGS:
        c = leg_dir(az) * R_HIP
        holes.append(circle_pts(0.5, 14, c.x, c.y))
    mp = curve2d('MidPlate_p', [outl] + holes, 0.8, MT['TI'], bev=0.1)
    mp.location.z = 22.2
    extra = []
    for nm, az in LEGS:
        c = leg_dir(az) * R_HIP
        extra.append(cylz(f'Mid_hipboss_{nm}', 1.45, 22.5, 22.85, MT['GOLD'], segs=24, x=c.x, y=c.y, bv=0.08))
        extra.append(cylz(f'Mid_hipjw_{nm}', 0.6, 22.8, 22.92, MT['RUBY'], segs=16, x=c.x, y=c.y))
    for (x, y) in ((GB.x, GB.y), (GA.x, GA.y), (0, 0)):
        extra.append(cylz('Mid_chaton', 0.95, 22.55, 22.72, MT['GOLD'], segs=20, x=x, y=y))
        extra.append(cylz('Mid_jw', 0.55, 22.6, 22.78, MT['RUBY'], segs=16, x=x, y=y))
    for i, ang in enumerate((25, 155, 205, 335, 115)):
        a = R(ang)
        extra.append(screw(f'Mid_s{i}', 0.5, (13.4 * math.cos(a), 13.4 * math.sin(a), 22.6), MT['BLUE']))
    part(group('MidPlate', [mp] + extra), 'ミドルプレート（地板）', 'フレーム',
         '時計の地板にあたる主フレーム。8本のアーム先端に脚のヨー軸受（ルビー）を持ち、前側の窓からクラウンギアが覗ける。',
         (0, 0, 0), body)

    # ===== pillow blocks under the arms =====
    pbs = []
    for nm, az in LEGS:
        d = leg_dir(az)
        b = boxm(f'PB_{nm}', (1.2, 2.6, 4.6), (0, 0, 0), MT['TID'], bv=0.2)
        bu = cylz(f'PB_{nm}_b', 0.85, -0.7, 0.7, MT['GOLD'], segs=20)
        bu.rotation_euler = (0, R(90), 0)
        bu.location = (0, 0, ZP - 19.5)
        g = group(f'PillowBlock_{nm}', [b, bu])
        g.location = d * 19.2 + Vector((0, 0, 19.5))
        g.rotation_euler = (0, 0, leg_angle(az))
        pbs.append(g)
    part(group('PillowBlocks', pbs), 'ピローブロック軸受 ×8', 'フレーム',
         'アーム下に吊り下げた外側軸受。クランク直前でピニオン軸を支え、たわみを防ぐ。', (0, 0, -6), body)

    # ===== watch train =====
    c0, b0, a0, m0 = 0, 0, 0, 0
    tr = {}
    # main wheel on the crown arbor
    mw = spur('MainWheel_g', 60, M_TR, 0.5, MT['BRASS'], bore=0.45, spokes=5, curve=R(10))
    mw.location.z = 23.2 - CROWN_Z0
    mwc = cylz('MainWheel_c', 1.2, 23.2 - CROWN_Z0 - 0.45, 23.2 - CROWN_Z0 + 0.4, MT['STEEL'], segs=24, bv=0.08)
    main = group('MainWheel', [mw, mwc])
    part(main, 'メインホイール 60T', '駆動系',
         'モジュール0.2の真鍮製ホイール。クラウンギアと同じ軸に固定され、輪列の最終段トルクを伝える。', (0, 0, 7), crown_n)
    # B arbor
    bnode = node('B_Pivot', body, (GB.x, GB.y, 22.6))
    bw = spur('BWheel_g', 40, M_TR, 0.4, MT['BRASS'], bore=0.4, spokes=4, curve=R(8))
    bw.location.z = 24.1 - 22.6
    bp = spur('BPinion_g', 12, M_TR, 0.75, MT['STEEL'], bev=0.02)
    bp.location.z = 23.2 - 22.6
    ba = cylz('BArbor', 0.35, 0.0, 3.4, MT['STEEL'], segs=16)
    bcol = cylz('BCollet', 0.8, 1.5 - 0.35, 1.5 + 0.35, MT['STEEL'], segs=20, bv=0.06)
    part(group('BWheel', [bw, bp, ba, bcol]), '2番車 40T＋カナ 12T', '駆動系',
         '大きいホイール(40T)と鋼のカナ(12T)が一本の真に固定された複合歯車。1段で1/3.3に減速。', (0, 0, 11), bnode)
    anode = node('A_Pivot', body, (GA.x, GA.y, 22.6))
    aw = spur('AWheel_g', 44, M_TR, 0.4, MT['BRASS'], bore=0.4, spokes=5, curve=R(-8))
    aw.location.z = 24.95 - 22.6
    ap = spur('APinion_g', 10, M_TR, 0.65, MT['STEEL'], bev=0.02)
    ap.location.z = 24.1 - 22.6
    aa = cylz('AArbor', 0.35, 0.0, 3.4, MT['STEEL'], segs=16)
    acol = cylz('ACollet', 0.8, 2.35 - 0.33, 2.35 + 0.33, MT['STEEL'], segs=20, bv=0.06)
    part(group('AWheel', [aw, ap, aa, acol]), '3番車 44T＋カナ 10T', '駆動系',
         'モーター直後の高速段。44Tホイールでモーターの9Tピニオンを受け、10Tカナで2番車へ。', (0, 0, 15), anode)

    # ===== top bridge =====
    pillars = [Vector((-7.5, 1.0, 0)), Vector((6.5, 8.5, 0)), Vector((-2.5, 12.0, 0))]
    hp = []
    for c, r in ((Vector((0, 0, 0)), 1.7), (GB, 1.7), (GA, 1.7), (GM, 3.6)) + tuple((p_, 1.3) for p_ in pillars):
        hp += circle_pts(r, 24, c.x, c.y)
    bo = hull2d(hp)
    bholes = [circle_pts(0.5, 16, GM.x, GM.y)]
    # decorative skeleton windows
    for (cx, cy, rr) in ((-3.2, 3.0, 1.2), (3.6, 9.0, 1.0), (-5.0, 9.6, 0.9)):
        bholes.append(circle_pts(rr, 24, cx, cy))
    br = curve2d('Bridge_p', [bo] + bholes, 0.7, MT['TI'], bev=0.1)
    br.location.z = 26.35
    bx = []
    for c in (Vector((0, 0, 0)), GB, GA):
        bx.append(cylz('Br_chaton', 0.95, 26.6, 26.8, MT['GOLD'], segs=20, x=c.x, y=c.y, bv=0.04))
        bx.append(cylz('Br_jw', 0.55, 26.7, 26.86, MT['RUBY'], segs=16, x=c.x, y=c.y))
    for i, p_ in enumerate(pillars):
        bx.append(cylz(f'Br_pillar{i}', 0.7, 22.6, 26.0, MT['STEEL'], segs=20, x=p_.x, y=p_.y))
    tx = text('Br_txt', 'ARACHNE-08', 0.62, (-1.2, 4.6, 26.71), MT['GOLD'], rot=(0, 0, R(64)), extrude=0.03, align='CENTER')
    bx.append(tx)
    part(group('TopBridge', [br] + bx), 'トップブリッジ（受け）', 'フレーム',
         '輪列の上側軸受。3つのルビーを金シャトンで留め、「ARACHNE-08」の刻印入り。3本の鋼柱で地板に固定。',
         (0, 0, 20), body)
    bscr = [screw(f'Br_scr{i}', 0.55, (p_.x, p_.y, 26.7), MT['BLUE']) for i, p_ in enumerate(pillars)]
    part(group('BridgeScrews', bscr), 'ブルースチールねじ ×3', 'フレーム',
         '熱処理で青く焼き色を付けた鋼ねじ。トップブリッジを柱に固定する。', (0, 0, 25), body)

    # ===== motor (open frame coreless) =====
    mnode = node('Motor', body, (GM.x, GM.y, 26.7))
    mz0 = 0.2
    can = [cylz('Mot_base', 3.0, 0.0, 0.6, MT['SATIN'], bv=0.12, segs=40),
           cylz('Mot_top', 3.0, 5.6, 6.2, MT['SATIN'], bv=0.12, segs=40),
           cylz('Mot_band', 3.05, 2.6, 3.4, MT['ANO'], segs=40)]
    for i in range(4):
        a = R(45 + 90 * i)
        b_ = boxm(f'Mot_bar{i}', (0.7, 0.9, 5.2), (2.75 * math.cos(a), 2.75 * math.sin(a), 3.1), MT['SATIN'], bv=0.12, rot=(0, 0, a))
        can.append(b_)
    can.append(cylz('Mot_cap', 2.3, 6.2, 7.1, MT['CHIP'], bv=0.2, segs=32))
    for s_ in (-1, 1):
        can.append(boxm(f'Mot_term{s_}', (0.35, 0.9, 1.0), (1.3 * s_, 0, 7.4), MT['GOLD'], bv=0.05))
    can.append(cylz('Mot_bear', 0.9, 7.1, 7.5, MT['GOLD'], segs=20, bv=0.05))
    can.append(cylz('Mot_flange', 3.6, -0.0, 0.25, MT['TID'], segs=40, bv=0.06))
    for i in range(3):
        a = R(30 + 120 * i)
        can.append(screw(f'Mot_scr{i}', 0.36, (3.25 * math.cos(a), 3.25 * math.sin(a), 0.25), MT['BLUE']))
    part(group('MotorFrame', can), 'コアレスモーター（ハウジング）', '駆動系',
         '直径6mmのオープンフレーム型コアレスモーター。窓から銅巻線が見える。上部ブラシ端子に電源線が入る。', (0, 0, 22), mnode)
    rot_n = node('MotorRotor', mnode)
    coil = [torus(f'Coil{i}', 2.25, 0.13, (0, 0, 0.85 + i * 0.27), MT['COPPER'], rot=(R(3 * ((-1) ** i)), 0, 0), seg=28, mseg=6)
            for i in range(17)]
    coil.append(cylz('Coil_core', 2.1, 0.7, 5.4, MT['COPPER'], segs=32))
    coil.append(cylz('Mot_shaft', 0.3, -2.1, 7.9, MT['STEEL'], segs=16))
    mpin = spur('MotorPinion_g', 9, M_TR, 0.6, MT['STEEL'], bev=0.02)
    mpin.location.z = 24.95 - 26.7
    coil.append(mpin)
    part(group('MotorRotor', coil), 'ローター（銅巻線）＋9Tピニオン', '駆動系',
         'ハニカム巻きの銅コイルが鉄心なしで回るローター。下端の9Tピニオンで3番車を駆動。', (0, 0, 31), rot_n)
    fw_holes = spoke_holes(2.5, 0.9, 6, 0.5, curve=R(12))
    fw = curve2d('Fly_p', [circle_pts(3.2, 64)] + fw_holes + [circle_pts(0.3, 12)], 0.55, MT['BRASS'], bev=0.08)
    fw.location.z = 7.9
    fwr = torus('Fly_rim', 3.05, 0.28, (0, 0, 7.9), MT['BRASS'], seg=48, mseg=10)
    fws = screw('Fly_scr', 0.42, (0, 0, 8.15), MT['BLUE'])
    for i in range(12):
        a = R(30 * i)
    part(group('Flywheel', [fw, fwr, fws]), 'フライホイール', '駆動系',
         'モーター軸頂部の真鍮フライホイール。回転ムラを慣性でならし、歩行をなめらかにする。', (0, 0, 40), rot_n)

    # ===== leg drives (pinion + shaft + crank) =====
    legs = {}
    for nm, az in LEGS:
        d = leg_dir(az)
        side = '右' if nm[0] == 'R' else '左'
        jn = f'{side}第{nm[1]}脚'
        mount = node(f'DriveMount_{nm}', body, d * R_PIN + Vector((0, 0, ZP)), axis_rot(d, (0, 0, 1)))
        drv = node(f'Drive_{nm}', mount)
        pn = spur(f'Pin_{nm}_g', PIN_N, M_DRV, 1.6, MT['STEEL'], bev=0.03)
        sh = cylz(f'Pin_{nm}_sh', 0.45, -1.1, R_CRANK + 0.7 - R_PIN, MT['STEEL'], segs=16)
        col = cylz(f'Pin_{nm}_col', 1.0, 1.0, 1.6, MT['STEEL'], segs=20, bv=0.08)
        part(group(f'DrivePinion_{nm}', [pn, sh, col]), f'駆動ピニオン 14T（{jn}）', '駆動系',
             'クラウンギアから動力を受ける焼入れ鋼の14Tピニオンと伝達軸。軸の先端にクランクが付く。', d * -5 + Vector((0, 0, -3)), drv)
        psi = crank_psi(nm, az)
        zc = R_CRANK - R_PIN
        ck_o = stadium(0, CRANK_E, 1.55, 0.95, 10)
        ck = curve2d(f'Crank_{nm}_p', [ck_o, circle_pts(0.45, 14)], 0.6, MT['TID'], bev=0.08)
        ck.location.z = zc + 0.3
        cp = cylz(f'Crank_{nm}_pin', 0.38, zc + 0.6, zc + 1.9, MT['STEEL'], segs=16, x=CRANK_E)
        cw = boxm(f'Crank_{nm}_cw', (1.4, 1.9, 0.6), (-1.25, 0, zc + 0.3), MT['TID'], bv=0.12)
        crk = group(f'Crank_{nm}', [ck, cp, cw])
        crk.data.transform(Matrix.Rotation(psi, 4, 'Z'))
        part(crk, f'クランク（{jn}）', '駆動系',
             '偏心ピン付きクランク。ピンが円を描くことで脚のピストンを押し引きし、持ち上げ動作を生む。各脚で位相がずれている。',
             d * 6 + Vector((0, 0, -3)), drv)
        pin_pt = node(f'CrankPin_{nm}', drv, (CRANK_E * math.cos(psi), CRANK_E * math.sin(psi), zc + 1.4))
        legs[nm] = dict(drive=drv, pin=pin_pt, mount=mount)

    # ===== legs =====
    for nm, az in LEGS:
        d = leg_dir(az)
        side = '右' if nm[0] == 'R' else '左'
        jn = f'{side}第{nm[1]}脚'
        lf, lt, lta = leg_geom(nm)
        hip = node(f'Hip_{nm}', body, d * R_HIP + Vector((0, 0, Z_HIP)), (0, 0, leg_angle(az)))
        yaw = node(f'Yaw_{nm}', hip)
        # hip yoke
        y_parts = [cylz(f'Yk_{nm}_base', 1.5, -1.15, -0.65, MT['TI'], bv=0.1, segs=28)]
        for s_ in (-1, 1):
            ch = curve2d(f'Yk_{nm}_ch{s_}', [stadium(-0.2, 0.0, 1.15, 1.25, 8), circle_pts(0.38, 12)], 0.4, MT['TI'], bev=0.06)
            ch.rotation_euler = (R(90), 0, 0)
            ch.location = (0, s_ * 1.32, -0.15)
            y_parts.append(ch)
            y_parts.append(boxm(f'Yk_{nm}_w{s_}', (1.6, 0.4, 0.9), (0, s_ * 1.32, -0.75), MT['TI'], bv=0.08))
        y_parts.append(cylz(f'Yk_{nm}_pin', 0.38, -1.75, 1.75, MT['STEEL'], segs=14))
        y_parts[-1].rotation_euler = (R(90), 0, 0)
        for s_ in (-1, 1):
            y_parts.append(screw(f'Yk_{nm}_cap{s_}', 0.48, (0, s_ * 1.6, 0), MT['BLUE'], axis=(0, s_, 0)))
        part(group(f'HipYoke_{nm}', y_parts), f'股関節ヨーク（{jn}）', '脚',
             '脚の付け根。縦軸まわりに首振り（ヨー）し、横ピンで大腿節の上下（ピッチ）を受ける二軸ジョイント。',
             d * 8 + Vector((0, 0, 5)), yaw)
        # femur: twin skeleton plates
        fem_parts = []
        for s_ in (-1, 1):
            prof = stadium(0, lf, 1.25, 0.95, 10)
            hl = [circle_pts(0.4, 12), circle_pts(0.4, 12, lf, 0)]
            for j in range(3):
                x0 = 3.2 + j * (lf - 6.4) / 3
                x1 = x0 + (lf - 6.4) / 3 - 1.0
                hl.append(stadium(x0, x1, 0.42 - 0.04 * j, 0.38 - 0.04 * j, 6))
            pl = curve2d(f'Fem_{nm}_pl{s_}', [prof] + hl, 0.45, MT['ANO'], bev=0.08)
            pl.rotation_euler = (R(90), 0, 0)
            pl.location = (0, s_ * 0.8, 0)
            fem_parts.append(pl)
        for x_ in (2.2, lf * 0.5, lf - 2.2):
            sp_ = cylz(f'Fem_{nm}_sp', 0.32, -0.6, 0.6, MT['STEEL'], segs=12)
            sp_.rotation_euler = (R(90), 0, 0)
            sp_.location = (x_, 0, 0)
            fem_parts.append(sp_)
        lug = curve2d(f'Fem_{nm}_lug', [stadium(0, 0, 0.8, 0.8, 6, 0) , circle_pts(0.3, 10)], 1.15, MT['TI'], bev=0.08)
        lug.rotation_euler = (R(90), 0, 0)
        lug.location = (4.2, 0, -1.6)
        fem_parts.append(lug)
        fem_parts.append(boxm(f'Fem_{nm}_web', (2.2, 1.15, 0.9), (4.2, 0, -0.95), MT['TI'], bv=0.12))
        hose = taper(f'Fem_{nm}_hose', [(1.5, 0.0, 1.35), (lf * 0.5, 0, 1.75), (lf - 1.6, 0, 1.15)], 0.2, 0.2, MT['WIRE_K'], n=6, ring=8)
        fem_parts.append(hose)
        femur = group(f'Femur_{nm}', fem_parts)
        fpv = node(f'FemurPivot_{nm}', yaw)
        part(femur, f'大腿節（{jn}）', '脚',
             '黒アルマイト処理のツインプレート構造。肉抜き穴で軽量化し、下側のラグにピストンが結合する。',
             d * 16 + Vector((0, 0, 9)), fpv)
        anchor = node(f'FemurAnchor_{nm}', fpv, (4.2, 0, -1.6))
        # knee pin
        kp = [cylz(f'Kp_{nm}', 0.36, -1.25, 1.25, MT['STEEL'], segs=14)]
        kp[0].rotation_euler = (R(90), 0, 0)
        for s_ in (-1, 1):
            kp.append(screw(f'Kp_{nm}_c{s_}', 0.45, (0, s_ * 1.12, 0), MT['BLUE'], axis=(0, s_, 0)))
        kpin = group(f'KneePin_{nm}', kp)
        kpin.location = (lf, 0, 0)
        part(kpin, f'膝ピン（{jn}）', '脚', '焼入れ鋼の関節ピン。両端をブルースチールのキャップねじで抜け止め。',
             (0, 0, 0), fpv)
        kpin['ex'] = [round(v, 3) for v in (d * 22 + Vector((0, 0, 12)))]
        # tibia: single thick plate + guard
        tibia = node(f'TibiaPivot_{nm}', fpv, (lf, 0, 0))
        prof = stadium(0, lt, 0.95, 0.62, 10)
        hl = [circle_pts(0.38, 12), circle_pts(0.3, 12, lt, 0)]
        for j in range(4):
            x0 = 2.6 + j * (lt - 5.0) / 4
            x1 = x0 + (lt - 5.0) / 4 - 0.9
            hl.append(stadium(x0, x1, 0.3, 0.26, 6))
        tp = curve2d(f'Tib_{nm}_p', [prof] + hl, 0.9, MT['TI'], bev=0.1)
        tp.rotation_euler = (R(90), 0, 0)
        tparts = [tp]
        for s_ in (-1, 1):
            rib = taper(f'Tib_{nm}_rib{s_}', [(2.0, s_ * 0.5, 0.55), (lt * 0.5, s_ * 0.5, 0.45), (lt - 1.8, s_ * 0.5, 0.25)], 0.16, 0.12, MT['SATIN'], n=4, ring=8)
            tparts.append(rib)
        for s_ in (-1, 1):
            tparts.append(cylz(f'Tib_{nm}_ak{s_}', 0.62, -0.18, 0.18, MT['TI'], segs=20))
            tparts[-1].rotation_euler = (R(90), 0, 0)
            tparts[-1].location = (lt, s_ * 0.62, 0)
        tib = group(f'Tibia_{nm}', tparts)
        part(tib, f'脛節（{jn}）', '脚', 'チタンの厚板から削り出した脛。両側に補強リブが走り、先端で跗節を挟み込む。',
             d * 26 + Vector((0, 0, 12)), tibia)
        # tarsus
        tar = node(f'TarsusPivot_{nm}', tibia, (lt, 0, 0), (0, -TAU, 0))
        ta = [sphere(f'Tar_{nm}_ball', 0.55, (0, 0, 0), MT['STEEL'], seg=16),
              taper(f'Tar_{nm}_rod', [(0.2, 0, 0), (lta * 0.5, 0, 0.05), (lta - 0.6, 0, 0)], 0.42, 0.24, MT['ANO'], n=4, ring=12),
              taper(f'Tar_{nm}_claw', [(lta - 1.2, 0, 0.1), (lta + 0.1, 0, 0.25), (lta + 0.9, 0, -0.3), (lta + 1.0, 0, -1.0)], 0.2, 0.05, MT['STEEL'], n=5, ring=8),
              sphere(f'Tar_{nm}_pad', 0.55, (lta, 0, 0), MT['RUBBER'], seg=14)]
        for j in range(3):
            ta.append(torus(f'Tar_{nm}_ring{j}', 0.42 - 0.04 * j, 0.07, (2.0 + j * (lta - 4) / 2, 0, 0), MT['GOLD'], rot=(0, R(90), 0), seg=16, mseg=6))
        tars = group(f'Tarsus_{nm}', ta)
        part(tars, f'跗節＋爪（{jn}）', '脚', '先端に鋼の爪とゴムパッドを持つ末端節。パッドが床をつかみ、爪は段差に引っ掛ける。',
             d * 34 + Vector((0, 0, 6)), tar)
        # piston (axis local -Y) cylinder at the crank pin, rod at the femur lug
        cyl_ = [cylz(f'Pc_{nm}_b', 0.62, -4.6, -0.75, MT['SATIN'], segs=20, bv=0.06),
                sphere(f'Pc_{nm}_eye', 0.68, (0, 0, 0), MT['STEEL'], seg=16),
                cylz(f'Pc_{nm}_g', 0.7, -4.75, -4.35, MT['GOLD'], segs=20, bv=0.04)]
        for o_ in cyl_[:1] + cyl_[2:]:
            o_.rotation_euler = (R(90), 0, 0)
        pc = group(f'PistonCyl_{nm}', cyl_)
        part(pc, f'ピストンシリンダー（{jn}）', '脚', 'クランクピンとボールジョイントで結合するシリンダー。伸縮で軸ズレを吸収する。',
             d * 12 + Vector((0, 0, -6)), node(f'PistonCylN_{nm}', body))
        pc = pc.parent
        rod_ = [cylz(f'Pr_{nm}_r', 0.3, -5.2, -0.6, MT['STEEL'], segs=16), sphere(f'Pr_{nm}_eye', 0.6, (0, 0, 0), MT['STEEL'], seg=16)]
        rod_[0].rotation_euler = (R(90), 0, 0)
        pr = group(f'PistonRod_{nm}', rod_)
        part(pr, f'ピストンロッド（{jn}）', '脚', '鏡面仕上げの鋼ロッド。大腿節のラグを押し上げて脚を持ち上げる。',
             d * 16 + Vector((0, 0, -3)), node(f'PistonRodN_{nm}', body))
        pr = pr.parent
        legs[nm].update(hip=hip, yaw=yaw, femur=fpv, tibia=tibia, tarsus=tar, anchor=anchor, pc=pc, pr=pr)

    # ===== head / eye turret =====
    hd = HEAD_Y
    loops = []
    for i, (y, w, h, z) in enumerate(((hd + 0.4, 5.2, 3.6, 22.8), (hd - 1.5, 6.4, 4.5, 23.2), (hd - 3.5, 6.2, 4.4, 23.4), (hd - 5.0, 5.2, 3.6, 23.3), (hd - 5.6, 3.8, 2.6, 23.2))):
        ring = []
        for k in range(32):
            t_ = 2 * math.pi * k / 32
            c_, s__ = math.cos(t_), math.sin(t_)
            ex_ = 2.6
            x = w * math.copysign(abs(c_) ** (2 / ex_), c_)
            zz = z + h * math.copysign(abs(s__) ** (2 / ex_), s__)
            ring.append((x, y, zz))
        loops.append(ring)
    head = loft('Head_shell', loops, MT['TI'], bev=0.25, segs=2)
    hp_ = [head]
    eyes = []
    EY = [(2.0, hd - 5.3, 24.6, 1.55, 'C'), (-2.0, hd - 5.3, 24.6, 1.55, 'C'),
          (4.4, hd - 4.4, 25.9, 0.95, 'R'), (-4.4, hd - 4.4, 25.9, 0.95, 'R'),
          (2.7, hd - 2.6, 27.5, 0.62, 'R'), (-2.7, hd - 2.6, 27.5, 0.62, 'R'),
          (5.2, hd - 1.6, 26.6, 0.55, 'R'), (-5.2, hd - 1.6, 26.6, 0.55, 'R')]
    for i, (x, y, z, r, col) in enumerate(EY):
        n_ = (Vector((x * 0.55, y - hd + 2.2, z - 23.3)).normalized())
        rot = axis_rot(n_, (0, 0, 1) if abs(n_.z) < 0.9 else (1, 0, 0))
        bz = torus(f'Eye{i}_bezel', r * 1.08, r * 0.2, (0, 0, 0), MT['STEEL'], seg=28, mseg=8)
        ir = cylz(f'Eye{i}_iris', r * 0.92, -0.35 * r, -0.05 * r, MT['EYE_C'] if col == 'C' else MT['EYE_R'], segs=28)
        ln = sphere(f'Eye{i}_lens', r, (0, 0, -0.2 * r), MT['LENS'], seg=24, scale=(1, 1, 0.62))
        g = group(f'Eye_{i}', [bz, ir, ln])
        g.rotation_euler = rot
        g.location = Vector((x, y, z)) + n_ * 0.1
        eyes.append(g)
    part(group('Eyes', eyes), 'センサーアイ ×8', 'センサー',
         '本物のクモと同じ8眼配置。正面2眼はシアンの広角カメラ、残り6眼は赤外線の測距センサー。サファイアレンズ付き。',
         (0, -14, 4), body)
    for s_ in (-1, 1):
        hp_.append(screw(f'Head_scr{s_}', 0.45, (s_ * 4.6, hd - 2.2, 27.0), MT['BLUE'], axis=(s_ * 0.4, 0, 1)))
    hp_.append(boxm('Head_neck', (6.6, 2.4, 3.0), (0, hd + 1.0, 23.4), MT['TID'], bv=0.3))
    part(group('HeadShell', hp_), 'ヘッドシェル（頭部）', 'センサー',
         '眼のセンサー群を収めるチタンのヘッド。ネックブロックで地板の前端に固定される。', (0, -9, 2), body)
    # chelicerae (fangs)
    fangs = []
    for s_ in (-1, 1):
        fangs.append(taper(f'Fang{s_}_base', [(s_ * 1.7, hd - 4.4, 20.2), (s_ * 1.8, hd - 5.6, 19.0), (s_ * 1.6, hd - 6.0, 17.6)], 0.95, 0.6, MT['TI'], n=6, ring=14))
        fangs.append(taper(f'Fang{s_}_tip', [(s_ * 1.6, hd - 5.9, 18.0), (s_ * 1.35, hd - 6.4, 16.6), (s_ * 0.9, hd - 6.0, 15.4), (s_ * 0.5, hd - 5.2, 14.9)], 0.42, 0.05, MT['STEEL'], n=6, ring=12))
        fangs.append(torus(f'Fang{s_}_ring', 0.85, 0.12, (s_ * 1.72, hd - 5.0, 19.6), MT['GOLD'], rot=(R(50), 0, 0), seg=20, mseg=6))
    part(group('Chelicerae', fangs), '鋏角（キバ）', 'センサー', '頭部下の一対のキバ。鏡面仕上げの鋼の先端を持つ。',
         (0, -10, -5), body)
    # pedipalps
    for s_ in (-1, 1):
        nmp = 'L' if s_ > 0 else 'R'
        jn = '左' if s_ > 0 else '右'
        pp_n = node(f'Palp_{nmp}', body, (s_ * 4.6, hd - 3.0, 21.0))
        pp = [sphere(f'Palp{s_}_j0', 0.6, (0, 0, 0), MT['STEEL'], seg=14),
              taper(f'Palp{s_}_s1', [(0, 0, 0), (s_ * 1.0, -2.2, 0.6), (s_ * 1.4, -4.2, 0.2)], 0.45, 0.36, MT['ANO'], n=6, ring=12),
              sphere(f'Palp{s_}_j1', 0.45, (s_ * 1.4, -4.2, 0.2), MT['STEEL'], seg=12),
              taper(f'Palp{s_}_s2', [(s_ * 1.4, -4.2, 0.2), (s_ * 1.3, -5.6, -1.4), (s_ * 1.0, -6.0, -3.6)], 0.36, 0.2, MT['ANO'], n=6, ring=12),
              sphere(f'Palp{s_}_tip', 0.3, (s_ * 1.0, -6.0, -3.6), MT['GOLD'], seg=12)]
        part(group(f'Pedipalp_{nmp}', pp), f'触肢（{jn}）', 'センサー', '頭部横の短い腕。先端の金メッキ接点で床面の振動と温度を拾う触覚センサー。',
             (s_ * 4, -12, 0), pp_n)

    # ===== dome canopy =====
    rings = []
    for i in range(13):
        ph = R(90) * i / 12
        rr = 14.7 * math.cos(ph)
        zz = 22.65 + 15.0 * math.sin(ph)
        if i == 12:
            rr = 0.01
        rings.append(circle_pts(rr, 64))
        rings[-1] = [(x, y, zz) for (x, y) in rings[-1]]
    dome = loft('Dome_glass', rings[:-1], MT['GLASS'], caps=(False, False))
    dome.data.shade_smooth()
    sol = dome.modifiers.new('sol', 'SOLIDIFY')
    sol.thickness = 0.35
    sol.offset = 1.0
    gd = group('DomeGlass', [dome])
    part(gd, 'サファイアガラス・ドーム', 'フレーム', '透明なサファイアの風防。内部の輪列とモーターが外から観察できる。',
         (0, 0, 38), body)
    rib_parts = [torus('Dome_ring', 14.75, 0.42, (0, 0, 22.75), MT['TI'], seg=96, mseg=10)]
    for k in range(6):
        a = R(30 + 60 * k)
        if k in (4,):
            pass
        pts = []
        for i in range(13):
            ph = R(90) * i / 12 * 0.93
            rr = 15.0 * math.cos(ph)
            zz = 22.7 + 15.3 * math.sin(ph)
            pts.append((rr * math.cos(a), rr * math.sin(a), zz))
        rib_parts.append(taper(f'Dome_rib{k}', pts, 0.36, 0.26, MT['TI'], n=3, ring=10, caps=True))
    rib_parts.append(cylz('Dome_cap', 1.9, 37.2, 37.9, MT['TI'], bv=0.2, segs=32))
    rib_parts.append(screw('Dome_scr', 0.6, (0, 0, 37.9), MT['BLUE']))
    part(group('DomeRibs', rib_parts), 'ドームフレーム', 'フレーム', 'ガラスドームを抱える6本のチタンリブと頂部キャップ。',
         (0, 0, 32), body)

    # ===== pedicel + abdomen =====
    ped = [taper('Ped_core', [(0, 13.8, 21.6), (0, 16.0, 22.2), (0, 18.6, 23.2)], 1.1, 1.0, MT['SATIN'], n=4, ring=20)]
    for i in range(6):
        t_ = i / 5
        ped.append(torus(f'Ped_bel{i}', 1.35, 0.32, (0, 14.4 + 3.6 * t_, 21.8 + 1.2 * t_), MT['ANO'], rot=(R(90 - 15), 0, 0), seg=24, mseg=8))
    part(group('Pedicel', ped), 'ペディセル（腰の関節）', 'フレーム', '胸部と腹部をつなぐ蛇腹カバー付きの可撓ジョイント。中を電源線が通る。',
         (0, 8, 0), body)
    abd = node('Abdomen', body, (0, 18.4, 23.2))
    AC = Vector((0, 29.0 - 18.4, 24.4 - 23.2))
    RX, RY, RZ = 10.0, 12.5, 9.0

    def ell_ring(y, sc, a0=None, a1=None, n=56):
        t = (y - AC.y) / RY
        k = math.sqrt(max(0.0, 1 - t * t)) * sc
        out_ = []
        if a0 is None:
            angs = [2 * math.pi * i / n for i in range(n)]
        else:
            angs = [a0 + (a1 - a0) * i / (n - 1) for i in range(n)]
        for ph in angs:
            out_.append(Vector((RX * k * math.cos(ph), y, AC.z + RZ * k * math.sin(ph))))
        return out_

    def band(name, y0, y1, sc, gap=None, material=MT['TI']):
        bm = bmesh.new()
        rws = []
        for i in range(7):
            y = y0 + (y1 - y0) * i / 6
            if gap:
                rws.append([bm.verts.new(p_) for p_ in ell_ring(y, sc, R(90) + gap, R(90) - gap + 2 * math.pi, 48)])
            else:
                rws.append([bm.verts.new(p_) for p_ in ell_ring(y, sc)])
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
    bands = []
    for i in range(5):
        y0 = ys[i] - (0.5 if i else 0)
        y1 = ys[i + 1] + 0.5
        gap = R(38) if i in (1, 2, 3) else None
        b_ = band(f'Abd_band{i}', y0, y1, 1.0 + 0.04 * (i % 2), gap, MT['TI'] if i % 2 == 0 else MT['TID'])
        g = group(f'AbdomenPlate_{i}', [b_])
        part(g, f'腹部装甲プレート {i + 1}', '電源・制御',
             'エビの殻のように重なる腹部の装甲リング。上部に窓があり、内部の基板とセルが見える。' if gap else 'エビの殻のように重なる腹部の装甲リング。',
             (0, 6 + 5 * i, 4 + 3 * (i % 2)), abd)
    # window glass
    bm = bmesh.new()
    rws = [[bm.verts.new(p_) for p_ in ell_ring(ys[1] + (ys[4] - ys[1]) * i / 8, 0.985, R(90) - R(40), R(90) + R(40), 18)] for i in range(9)]
    for a, b in zip(rws, rws[1:]):
        for k in range(17):
            bm.faces.new((a[k], a[k + 1], b[k + 1], b[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    win = new_obj('Abd_win', bm, MT['GLASS'])
    s = win.modifiers.new('sol', 'SOLIDIFY')
    s.thickness = 0.3
    part(group('AbdomenWindow', [win]), '腹部ガラス窓', '電源・制御', '基板を観察するためのサファイア窓。', (0, 10, 22), abd)
    # power cell
    cell = [cylz('Cell_can', 5.6, -1.1, 1.1, MT['CELL'], bv=0.3, segs=56),
            cylz('Cell_neg', 4.8, 1.05, 1.25, MT['CELL'], bv=0.1, segs=48)]
    cell.append(text('Cell_txt', 'KR-2032  3V', 0.9, (0, 0, -1.12), MT['CHIP'], rot=(R(180), 0, 0), extrude=0.02, align='CENTER'))
    cg = group('PowerCell', cell)
    cg.location = AC + Vector((0, 0.6, -3.6))
    part(cg, 'パワーセル（3Vコイン電池）', '電源・制御', '直径11mmのリチウムコインセル。約40分の連続歩行が可能。',
         (0, 4, -16), abd)
    # control board
    pcb_o = []
    w2, l2 = 6.1, 8.0
    for i in range(40):
        a = 2 * math.pi * i / 40
        c_, s__ = math.cos(a), math.sin(a)
        pcb_o.append((w2 * math.copysign(abs(c_) ** 0.5, c_), l2 * math.copysign(abs(s__) ** 0.5, s__)))
    pb_ = curve2d('PCB_p', [pcb_o] + [circle_pts(0.35, 10, 4.6 * sx, 6.4 * sy) for sx in (-1, 1) for sy in (-1, 1)], 0.6, MT['PCB'], bev=0.05)
    comp = [pb_]
    comp.append(boxm('PCB_mcu', (3.6, 3.6, 0.6), (0, -1.6, 0.6), MT['CHIP'], bv=0.08))
    for k in range(4):
        for j in range(8):
            off = -1.4 + j * 0.4
            if k < 2:
                x_, y_ = (1.95 if k else -1.95), -1.6 + off
                comp.append(boxm(f'PCB_pin{k}{j}', (0.42, 0.16, 0.12), (x_, y_, 0.36), MT['GOLD'], bv=0))
            else:
                x_, y_ = off, -1.6 + (1.95 if k == 3 else -1.95)
                comp.append(boxm(f'PCB_pin{k}{j}', (0.16, 0.42, 0.12), (x_, y_, 0.36), MT['GOLD'], bv=0))
    comp.append(text('PCB_logo', 'KAIRO', 0.55, (0, -1.6, 0.91), MT['SATIN'], rot=(0, 0, 0), extrude=0.0, align='CENTER'))
    comp.append(cylz('PCB_cap1', 0.9, 0.3, 2.4, MT['SATIN'], segs=24, bv=0.1, x=-3.2, y=2.8))
    comp.append(cylz('PCB_cap2', 0.7, 0.3, 1.8, MT['SATIN'], segs=24, bv=0.1, x=3.3, y=3.0))
    comp.append(torus('PCB_ind', 1.05, 0.42, (0.2, 3.8, 0.75), MT['COPPER'], seg=28, mseg=10))
    comp.append(boxm('PCB_xtal', (2.0, 0.9, 0.7), (3.0, -5.0, 0.6), MT['SATIN'], bv=0.2))
    comp.append(boxm('PCB_led', (0.8, 0.5, 0.35), (-3.0, -5.2, 0.45), MT['LED'], bv=0.05))
    for k in range(6):
        comp.append(boxm(f'PCB_r{k}', (0.6, 0.32, 0.25), (-3.5 + 0.0, -2.4 + k * 0.7, 0.42), MT['CERAMIC'], bv=0.04))
    tr_ = []
    for k in range(7):
        y_ = -4.0 + k * 1.2
        tr_.append(taper(f'PCB_tr{k}', [(2.4, -1.6 + (k - 3) * 0.4, 0.31), (3.6, y_ * 0.6, 0.31), (4.8, y_, 0.31)], 0.07, 0.07, MT['GOLD'], n=3, ring=4))
    comp += tr_
    pc_g = group('ControlBoard', comp)
    pc_g.location = AC + Vector((0, 0.3, 2.3))
    part(pc_g, 'コントロール基板', '電源・制御',
         '歩行パターンを生成するマイコン、モータードライバ、水晶振動子、パワーインダクタを載せた黒基板。緑LEDが動作状態を示す。',
         (0, 4, 18), abd)
    spin = [cylz('Spin_c', 1.5, 0, 1.4, MT['TID'], r2=0.9, bv=0.1, segs=28)]
    for k in range(3):
        a = R(120 * k + 90)
        spin.append(cylz(f'Spin_n{k}', 0.32, 1.2, 2.2, MT['GOLD'], segs=14, x=0.55 * math.cos(a), y=0.55 * math.sin(a)))
    sp_g = group('Spinneret', spin)
    sp_g.rotation_euler = (R(-90 + 12), 0, 0)
    sp_g.location = AC + Vector((0, RY - 1.2, -0.4))
    part(sp_g, '糸いぼ（ワイヤー射出ノズル）', '電源・制御', '腹部後端の3連ノズル。極細のアンカーワイヤーを射出して壁を登る、という設定の装置。',
         (0, 14, 0), abd)
    # power wires: motor -> pedicel -> board
    t0 = GM + Vector((0, 0, 26.7 + 7.4))
    wl = []
    for s_, mm_ in ((-1, MT['WIRE_K']), (1, MT['WIRE_R'])):
        pts = [t0 + Vector((1.3 * s_, 0.2, 0.3)), t0 + Vector((1.3 * s_ + 1.2, 1.6, 0.6)), Vector((3.5 + 0.4 * s_, 9.0, 31.2)),
               Vector((1.5 + 0.4 * s_, 12.6, 26.0)), Vector((0.35 * s_, 15.0, 22.6)), Vector((0.35 * s_, 18.6, 23.4)),
               Vector((0.6 * s_, 21.5, 25.6)), Vector((1.2 * s_, 24.4, 27.0))]
        wl.append(taper(f'Wire{s_}', pts, 0.24, 0.24, mm_, n=8, ring=8))
    part(group('PowerWires', wl), '電源ケーブル（赤・黒）', '電源・制御', '基板からペディセルを通ってモーター端子へ電力を送る極細ケーブル。',
         (0, 4, 14), body)

    return root, body, legs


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
